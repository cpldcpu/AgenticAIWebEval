"""Everything that the show reads: data/*.bin and src/tables.h, from the results of lit.py, smoke_*.py and room.py."""
import numpy as np, math, heapq, sys, struct
sys.path.insert(0, '../../tools'); from lzmain import encode as lz
from show import *
WIN = 36                                        # bands of the window of a light step
# ---- the light: levels 0..63 that move only when they must, their steps in a prefix code of at most 8 bits
SC = {}
for n in ('wall', 'cred', 'desk'):
    z = np.load(f'data/{n}.npz'); lev, cam = z['lev'], z['cam']; NB, _, NS = lev.shape; full = np.zeros((max(NB, WIN) + 5, 28, NS)); full[:NB] = lev
    b0 = lambda t, e=0: (max(0, int(cam[int(np.clip(t, 0, len(cam) - 1))]) + e) + 2) >> 3; w = [min(b0(8 * s + d, -1) for d in (-8, 0, 4)) for s in range(NS)]
    for s in range(NS):
        assert max(b0(8 * s + d, 1) for d in (-8, 0, 4)) + 34 <= w[s] + WIN, (n, s)
    st = np.zeros(full.shape[:2], int); D = []
    for s in range(NS):
        x = full[w[s]:w[s] + WIN, :, s]; o = st[w[s]:w[s] + WIN]; v = np.where(np.abs(x - o) > .85, np.rint(x), o).astype(int); D.append((v - o).reshape(-1).copy()); st[w[s]:w[s] + WIN] = v
    SC[n] = (w, D, full.shape[0]); assert w[-1] + WIN <= full.shape[0]
al = np.concatenate([d for _, D, _ in SC.values() for d in D]); ESC = 64
cnt = {}
for v, c in zip(*np.unique(al, return_counts=True)): k = int(v) if abs(v) <= 20 else ESC; cnt[k] = cnt.get(k, 0) + int(c)
cnt.setdefault(ESC, 1)
def lengths(cnt):                               # Huffman, flattened until no code is longer than 8 bits
    f = dict(cnt)
    while True:
        h = [(c, i, [k]) for i, (k, c) in enumerate(f.items())]; heapq.heapify(h); L = dict.fromkeys(f, 0); i = 1000
        while len(h) > 1:
            a, b = heapq.heappop(h), heapq.heappop(h); i += 1
            for k in a[2] + b[2]: L[k] += 1
            heapq.heappush(h, (a[0] + b[0], i, a[2] + b[2]))
        if max(L.values()) <= 8: return L
        f = {k: c // 2 + 1 for k, c in f.items()}
Ln = lengths(cnt); code = {}; c = 0; pl = 0; lut = np.zeros((256, 2), np.int8)
for k in sorted(Ln, key=lambda k: (Ln[k], k)):
    c <<= Ln[k] - pl; pl = Ln[k]; code[k] = c; a = c << (8 - pl); lut[a:a + (1 << (8 - pl))] = (k, pl); c += 1
def enc(w, D, nb):                              # u16 steps, then a step: u16 window, codes, filled up to a word
    out = bytearray(struct.pack('>H', len(w)))
    for a, d in zip(w, D):
        out += struct.pack('>H', a); s = ''
        for v in d.tolist(): s += format(code[v], f'0{Ln[v]}b') if v in code and v != ESC else format(code[ESC], f'0{Ln[ESC]}b') + format(v & 255, '08b')
        s += '0' * (-len(s) % 16); out += int(s, 2).to_bytes(len(s) // 8, 'big')
    return bytes(out) + bytes(4)
tot = 0
def put(n, b, pack=True):
    global tot
    z = lz(b) if pack else b; z = z + bytes(len(z) % 2); open(f'data/{n}.bin', 'wb').write(z); tot += len(z); print(f'{n:8} {len(b):7} -> {len(z):7}')
GAP = 0
def inplace(n, b):                              # how far behind the end of the result the packed data must end, so that it is never overtaken
    global GAP
    z = open(f'data/{n}.bin', 'rb').read(); i = o = 0; need = 0
    while i < len(z) and o < len(b):
        k = z[i]; i += 1; l = k >> 4
        if l == 15:
            while True:
                v = z[i]; i += 1; l += v
                if v != 255: break
        i += l; o += l; need = max(need, (o - i))
        if o >= len(b): break
        i += 2; m = k & 15
        if m == 15:
            while True:
                v = z[i]; i += 1; m += v
                if v != 255: break
        o += m + 4; need = max(need, o - i)
    GAP = max(GAP, need - (len(b) - len(z)))
def pic(n):
    a = np.fromfile(f'data/{n}.pic', np.uint8).reshape(6, -1, 40).transpose(1, 0, 2); return a.tobytes()
for n in SC:
    put(n + '_l', enc(*SC[n]), False); b = pic(n); cut = 272 * 240 if n == 'wall' else len(b); put(n + '_p', b[:cut]); inplace(n + '_p', b[:cut])
    if cut < len(b): put(n + '_q', b[cut:]); inplace(n + '_q', b[cut:])
put('tiles', open('data/tiles.bin.raw', 'rb').read()); put('stream', open('data/stream.raw', 'rb').read(), False); 
for n, f in (('tiles', 'tiles.bin.raw'), ('room', 'room.raw'), ('roomnear', 'roomnear.raw')): b = open('data/' + f, 'rb').read(); n == 'tiles' or put(n, b); inplace(n, b)
assert GAP < 500, GAP; print('in place: gap', GAP)
# ---- tables
def arr(n, v, ty, dim=''): return f'static const {ty} {n}[]{dim} = {{' + ','.join(str(int(x)) for x in v) + '};\n'
h = '// made by source/pack.py\n' + ''.join(f'#define {k} {v}\n' for k, v in dict(T_WALL=T_WALL, T_SMOKE=T_SMOKE, T_ROOM=T_ROOM, T_CRED=T_CRED, T_DESK=T_DESK, T_END=T_END, BLOW=BLOW, WALLH=WALLH, CREDH=CREDH, WIN=WIN, STATE=max(s[2] for s in SC.values()) * 28).items())
h += arr('patch', [i for i in range(1, 32) if i not in (17, 18, 19)], 'u8') + arr('huff', lut.reshape(-1), 's8')
p = [spark(t) for t in range(0, T_END + 104, 4)]; h += arr('sparkx', [round(a[0] * 16) for a in p], 's16') + arr('sparky', [round(a[1] * 16) for a in p], 's16')       # 1/16 pixels, every 4th field
for n in ('wall', 'cred'): h += arr('cam_' + n, [int(v) for v in np.load(f'data/{n}.npz')['cam'][::4]], 'u16')
AMBER = [(0, (0, 0, 1)), (.1, (1.2, 1.4, 3.6)), (.2, (2.2, 2, 4.2)), (.34, (4.6, 2.7, 3.4)), (.52, (8.6, 5, 3)), (.74, (13, 8.6, 4)), (.9, (15, 12, 7)), (1, (15, 13.6, 9.4))]
STONE = [(0, (0, 0, 1)), (.1, (1.4, 1.6, 3)), (.25, (3.2, 3, 4.4)), (.45, (6.6, 5.4, 5)), (.65, (10.5, 8.4, 6.2)), (.85, (14.5, 12.4, 8.4)), (1, (15, 14.4, 11.6))]
DAWN = [(0, (0, 0, 1)), (.2, (3, 1.8, 4)), (.4, (6.4, 3.6, 5.6)), (.65, (12, 7, 6)), (.85, (15, 11, 7.6)), (1, (15, 13.4, 10))]
NOON = [(0, (0, 0, 1)), (.2, (2.2, 2.4, 4)), (.4, (5.4, 5.6, 6.6)), (.65, (11, 10.6, 8.6)), (.85, (15, 14, 10.6)), (1, (15, 15, 13))]
DUSK = [(0, (0, 0, 1)), (.2, (2.6, 1.2, 3.6)), (.4, (6.4, 2.6, 4)), (.65, (13, 5.6, 3)), (.85, (15, 9.6, 4)), (1, (15, 12, 6))]
NIGHT = [(0, (0, 0, 1)), (.2, (.6, 1.2, 3.6)), (.4, (1.6, 3.6, 6)), (.6, (6, 6.4, 6)), (.8, (13, 10, 5)), (1, (15, 14, 10))]
def ramp(K): return np.stack([np.interp(np.arange(127) / 126, [a for a, _ in K], [c[j] for _, c in K]) for j in range(3)], 1)
def word(r): r = np.clip(np.rint(r), 0, 15).astype(int); return (r[:, 0] << 8 | r[:, 1] << 4 | r[:, 2]).tolist()
R = word(ramp(AMBER)) + word(ramp(STONE)); day = []
for K0, K1 in ((DAWN, NOON), (NOON, DUSK), (DUSK, NIGHT)): day += [ramp(K0) * (1 - i / 16) + ramp(K1) * i / 16 for i in range(16)]
for r in day + [ramp(NIGHT)]: R += word(r)
h += arr('ramps', R, 'u16')                    # amber, stone, then 49 of the day
bay = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
def orb(R, r2, r1):                             # two sprites of 32 lines side by side, three colours
    w = [[], []]
    for y in range(32):
        for s in range(2):
            a = b = 0
            for x in range(16):
                r = math.hypot(x + s * 16 - 15.5, y - 15.5); d = bay[y % 4, x % 4]; v = 0
                if r < R: v = int((R - r) / (R - r2) > d + .05)
                if r < r2: v = 2 if (r2 - r) / 2.5 > d else 1
                if r < r1: v = 3
                a = a * 2 + (v & 1); b = b * 2 + (v >> 1)
            w[s] += [a, b]
    return w[0] + w[1]
h += arr('orbs', sum([orb(*q) for q in ((16, 8, 4.6), (14.5, 7.4, 4.3), (8, 4, 2.4), (6.6, 3.4, 2), (3.4, 2, 1.2))], []), 'u16', '[128]')
open('src/tables.h', 'w').write(h); print('sum', tot, 'bits a value', sum(cnt[k] * Ln[k] for k in cnt) / sum(cnt.values()))
