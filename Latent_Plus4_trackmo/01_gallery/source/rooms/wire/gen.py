"""Wire: twelve corners on a ball, always (0, +-cos w, +-sin w) and the same with the axes in turn. While w swings to and fro the solid opens from an
octahedron to an icosahedron and almost to a cuboctahedron, and closes again. w never goes round: half a turn later every corner would be the
opposite one. Stored: the corners every 4 frames, the edges on the near side for every frame."""
import itertools, math, os, sys, numpy as np
from scipy import ndimage as ndi
D = os.path.dirname(os.path.abspath(__file__)); G = D + '/../../gen/'
N, KEY, R, DIST = 760, 4, 50., 5.
SG = [(ax, s, t) for ax in range(3) for s in (1, -1) for t in (1, -1)]


def corners(w):
    P = np.zeros((12, 3))
    for i, (ax, s, t) in enumerate(SG): P[i, (ax + 1) % 3] = s * math.cos(w); P[i, (ax + 2) % 3] = t * math.sin(w)
    return P


def rot(a, b, c):
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])


def faces(w):                                                                # hull of a general member, once for each half
    P = corners(w); F = []
    for t in itertools.combinations(range(12), 3):
        n = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]); d = (P - P[t[0]]) @ n
        if d.max() < 1e-6 or d.min() > -1e-6: F.append(t if n @ P[t[0]] > 0 else (t[0], t[2], t[1]))
    assert len(F) == 20, len(F); return F


def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
SIZE = np.ones(N + 1); LIMIT = float(os.environ.get('LIMIT', 14700))                       # the size follows the load: smaller while many long lines are to be seen
def shape(f): return .03 + .355 * (1 - math.cos(.6 + f * .0195))                             # w: an octahedron at 0, an icosahedron at 32 degrees, a cuboctahedron at 45
def view(f): return rot(.45 + f * .0113, f * .0171, f * .0071)


def frame(f):
    w = shape(f); P = corners(w) @ view(f).T; z = SIZE[min(f, N)] * R * ease(f / 70) * ease((N - 6 - f) / 60) / (1 + P[:, 2] / DIST); return np.c_[64 + P[:, 0] * z, 64 + P[:, 1] * z], P, w


def visible(P, w):
    """the edges of all faces that look at us"""
    F = HULL; eye = np.array([0, 0, -DIST]); r = set()
    for t in F:
        v = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]); v = v if v @ P[t[0]] > 0 else -v
        if v @ (eye - P[t[0]]) > 0: r |= {tuple(sorted(p)) for p in zip(t, t[1:] + t[:1])}
    return r


def check():                                                                 # against another program's hull; no corner may jump
    from scipy.spatial import ConvexHull
    far = 0; n = 0; last = None
    for f in range(N):
        S, P, w = frame(f); far = max(far, 0 if last is None else np.linalg.norm(P - last, axis=1).max()); last = P
        h = ConvexHull(P); t = set()
        for q, v in zip(h.equations, h.simplices):
            if q[:3] @ [0, 0, -DIST] + q[3] > 1e-9: t |= {tuple(sorted(p)) for p in itertools.combinations(v.tolist(), 2)}
        assert visible(P, w) == t, (f, w, visible(P, w) ^ t); n += 1
    print(f'wire: near edges right in {n} pictures, furthest step of a corner {far:.3f}'); assert far < .06


HULL = faces(math.pi / 8 + .05); E = sorted({tuple(sorted(p)) for t in HULL for p in zip(t, t[1:] + t[:1])}); assert len(E) == 30
BUF = (0x2000, 0x2800); FR, SL = 8, 32                                         # places between two lines, slopes
GR = (2, 3, 5, 8)
def masks():                                                                 # row r of the 8 dots of a byte, for slope k and place f
    T = np.zeros((8, 256), np.uint8)
    for k in range(SL):
        for f in range(FR):
            for j in range(8): T[min(7, int((f + .5) / FR + j * (k + .5) / SL)), f * 32 + k] |= 128 >> j
    return T


def code(T, touched):
    o = ['; made by gen.py']; w = o.append
    for d, name in enumerate(('inc', 'dec')):                                  # steep lines: a piece of 18 bytes for each x, one after the other
        for b, B in enumerate(BUF):
            w(f' .segment "ST{b * 2 + d}"')
            for i in range(128):
                x = 127 - i if d else i; q = f'${B + (x >> 3) * 128:04X}'; w(f': lda {q},y\n ora #{128 >> (x & 7)}\n sta {q},y\n iny\n txa\n sbc dx\n tax\n bcs :-\n adc dy\n tax')
    nk = [max(r + 1 for r in range(8) if T[r, [f * 32 + k for f in range(FR)]].any()) for k in range(SL)]; gk = [next(i for i, g in enumerate(GR) if g >= n) for n in nk]
    w(' .segment "FLAT"')                                                     # flat lines: a piece for each byte column, number of rows, direction, bitmap
    for b, B in enumerate(BUF):
        for d in (0, 1):
            for g, n in enumerate(GR):
                for c in range(16):
                    w(f'fl{(b * 2 + d) * 64 + g * 16 + c}: lda yf\n clc\n adc sf\n sta yf\n and #$e0\n ora sl\n tax\n lda yi\n adc si\n sta yi' + ('\n eor #$7f' if d else '') + '\n tay')
                    for r in range(n): q = f'${B + c * 128 + (-r if d else r):04X}'; w(f' lda {q},y\n ora MA+{r * 256},x\n sta {q},y')
    w(' rts\n .segment "TAB"'); w('FLL: .lobytes ' + ','.join(f'fl{i}' for i in range(256))); w('FLH: .hibytes ' + ','.join(f'fl{i}' for i in range(256)))
    w('GRP: .byte ' + ','.join(str(g * 16) for g in gk)); off = [(j * (k + .5) / SL) for k in range(SL) for j in range(8)]; w('OFL: .byte ' + ','.join(str(int(v * 256) & 255) for v in off)); w('OFH: .byte ' + ','.join(str(int(v)) for v in off))
    w(f'SL0: .lobytes ' + ','.join(str(i * 18) for i in range(128))); w('SH0: .hibytes ' + ','.join(str(i * 18) for i in range(128)))
    lg = [0] + [round(64 * math.log2(i)) for i in range(1, 128)]; w('LGL: .byte ' + ','.join(str(v & 255) for v in lg)); w('LGH: .byte ' + ','.join(str(v >> 8) for v in lg))          # slopes by logarithms
    ex = [min(2048, round(2048 * 2 ** (-i / 64))) for i in range(512)]
    for n, v in (('EXF', [e & 255 for e in ex]), ('EXI', [e >> 8 for e in ex]), ('EXS', [min(31, e >> 6) for e in ex])): w(f'{n}: .byte ' + ','.join(map(str, v)))
    w(' .code')
    for d in (0, 1):                                                         # the ends of a flat line: with a mask
        for g, n in enumerate(GR):
            w(f'en{d * 4 + g}:'); [w(f' lda MA+{r * 256},x\n and em\n ora (p),y\n sta (p),y' + ('' if r == n - 1 else '\n dey' if d else '\n iny')) for r in range(n)]; w(' rts')
    w('ENL: .lobytes ' + ','.join(f'en{i}' for i in range(8)) + '\nENH: .hibytes ' + ','.join(f'en{i}' for i in range(8)))
    for b, B in enumerate(BUF): w(f'wipe{b}: lda #0'); [w(f' sta ${B + a:04X}') for a in touched]; w(' rts')
    return '\n'.join(o) + '\n'


def load():
    r = []
    for f in range(N + 1): S, P, w = frame(f); v = visible(P, w); r.append(sum(340 + 20 * np.abs(S[a] - S[b]).max() for a, b in v))
    return np.array(r)


if __name__ == '__main__':
    check(); q = np.minimum(1, LIMIT / np.maximum(load(), 1)); SIZE = ndi.gaussian_filter1d(ndi.minimum_filter1d(q, 25), 9); c = load(); print(f'size {SIZE.min():.2f}-{SIZE.max():.2f}, load {c.mean():.0f}, {c.max():.0f}')
    fix = lambda S: np.round((S + 0) * 256).astype(int); S, P, w = frame(0); pos = fix(S); start = pos.copy(); keys = []; seen = set(); ev = []; px = []; rad = 0; ne = []; real = []
    for k in range(0, N, KEY):
        d = np.clip(np.round((fix(frame(k + KEY)[0]) - pos) / KEY / 4), -127, 127).astype(int); keys.append(d)
        for f in range(k, k + KEY):
            pos = pos + d * 4; q = pos >> 8; real.append(q); S, P, w = frame(f + 1); v = visible(P, w) if f < N - 6 else set(); e = [E.index(i) for i in sorted(v ^ seen, key=E.index)]; seen = v
            ev += [255] if not e else [i for i in e[:-1]] + [e[-1] | 128]; px.append(sum(np.abs(q[a] - q[b]).max() + 1 for a, b in v)); ne.append(len(v)); rad = max(rad, np.hypot(*(q - 63.5).T).max())
    touched = [c * 128 + y for c in range(16) for y in range(128) if math.hypot(min(abs(c * 8 + i - 63.5) for i in range(8)), y - 63.5) <= rad + .8]; T = masks(); T.tofile(G + 'wire_masks.bin')
    open(G + 'wire_code.inc', 'w').write(code(T, touched))
    pos = start.ravel(); by = lambda n, v: f'{n}: .byte ' + ','.join(str(int(i) & 255) for i in v); n = np.arange(256); s = np.where(n > 127, n - 256, n)
    open(G + 'wire_data.inc', 'w').write('\n'.join([by('POSL', pos & 255), by('POSH', pos >> 8), by('KEYS', np.array(keys).ravel()), by('EV', ev), by('EA', [a * 2 for a, _ in E]), by('EB', [b * 2 for _, b in E]), by('SG6', s >> 6), f'NE = {len(E)}', f'NFR = {N}']) + '\n')
    np.save(G + 'wire_plan.npy', np.array(real)); print(f'wire: {len(E)} edges, seen {min(ne)}-{max(ne)}, dots mean {np.mean(px):.0f} max {max(px)}, radius {rad:.1f}, wiped {len(touched)} bytes, events {len(ev)}')
