"""SLOWER soundtrack: 65 bars, 125 BPM, sixteenths of 6 fields, E minor. A clock, a finger on the rim of a glass, a dive; the dive comes back backwards.
Everything is synthesised here -> data/snd.bin, src/song.h"""
from pathlib import Path
import sys, numpy as np
from scipy.signal import lfilter, butter
H = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(H)); import times; CLK = 3546895; T = 2 * np.pi; rng = np.random.default_rng(7); SND = {}; f0 = lambda m: 440 * 2 ** ((m - 69) / 12)
def filt(x, f, r, kind='low', o=2): b, a = butter(o, min(f / (r / 2), .98), kind); return lfilter(b, a, x)
norm = lambda x: x / np.abs(x).max()
def add(n, x, per, root=None, loop=None, gain=1, fade=200, kick=0):
    x = norm(np.asarray(x, float)) * gain
    if loop is None: k = min(fade, len(x)); x[-k:] *= np.linspace(1, 0, k)
    x = x[:len(x) // 2 * 2]; SND[n] = dict(d=np.clip(np.round(x * 126 + (rng.random(len(x)) - .5) * .7), -127, 127).astype(np.int8), per=per, root=root, loop=loop, kick=kick)
def back(n): s = SND[n]; x = s['d'][::-1].astype(float) / 126; x[:200] *= np.linspace(0, 1, 200); x[-24:] *= np.linspace(1, 0, 24); SND['r' + n] = dict(s, d=np.round(x * 126).astype(np.int8), kick=0)
# drums and the clock
R = CLK / 300; tt = lambda s, r=R: np.arange(int(r * s)) / r
t = tt(.30); add('kick', np.tanh(2.2 * np.sin(T * np.cumsum(46 + 150 * np.exp(-t * 34)) / R) * np.exp(-t * 8)) + .25 * rng.normal(size=len(t)) * np.exp(-t * 300), 300, kick=1); back('kick')
t = tt(.26); add('snare', .8 * np.tanh(2 * np.sin(T * 185 * t) * np.exp(-t * 22)) + filt(rng.normal(size=len(t)), 1400, R, 'high') * np.exp(-t * 14), 300, gain=.9); back('snare')
t = tt(.075); add('tick', np.sin(T * 2350 * t) * np.exp(-t * 90) + .7 * np.sin(T * 3410 * t) * np.exp(-t * 120) + .5 * rng.normal(size=len(t)) * np.exp(-t * 500), 300)
t = tt(.09); add('tock', np.sin(T * 1560 * t) * np.exp(-t * 80) + .6 * np.sin(T * 2480 * t) * np.exp(-t * 100) + .5 * rng.normal(size=len(t)) * np.exp(-t * 500), 300)
t = tt(.06); add('hat', filt(rng.normal(size=len(t)), 3500, R, 'high') * np.exp(-t * 60), 300, gain=.7)
# breaking glass: many small bells after a hard edge
r = CLK / 260; t = tt(.55, r); x = filt(rng.normal(size=len(t)), 1800, r, 'high') * (np.exp(-t * 30) + .12 * np.exp(-t * 5))
for _ in range(70): a = rng.exponential(.13); f = rng.uniform(1700, 6200); u = t - a; x += (u > 0) * np.sin(T * f * u) * np.exp(-np.clip(u, 0, 9) * rng.uniform(14, 40)) * rng.uniform(.15, .6) * np.exp(-a * 3)
add('crash', np.tanh(1.3 * x), 260); back('crash')
# a glass that is struck; a glass rubbed on the rim (a loop); bass; two chords
r = CLK / 256; t = tt(.5, r); m = 76; add('ting', sum(np.sin(T * f0(m) * k * t + k) * a * np.exp(-t * d) for k, a, d in ((1, 1, 4), (2.0, .35, 6), (2.76, .35, 9), (5.4, .2, 18))) * np.minimum(1, t * 900), 256, m); back('ting')
P = 16; n = P * 160; i = np.arange(P * 40 + n); x = np.sin(T * i / P) + .16 * np.sin(2 * T * i / P + 1) + .07 * np.sin(3 * T * i / P); x *= np.clip(i / (P * 40), 0, 1) * (1 + .22 * np.sin(T * (i - P * 40) / n * 2)); add('rim', x, CLK / (P * f0(76)), 76, (P * 40, n), .85)
P = 64; i = np.arange(P * 48); w = i / P; e = i / len(i); x = sum(np.sin(T * w * k) / k * np.exp(-e * k * 1.1) for k in range(1, 14)); add('bass', np.tanh(1.5 * x), CLK / (P * f0(40)), 40, (P * 40, P * 8))
RC = CLK / 428
def pad(notes):
    A = int(RC * .25) // 2 * 2; L = int(RC * .7) // 2 * 2; n = A + L; w = np.arange(n) - A; dur = L / RC; x = np.zeros(n)
    for m in notes:
        for det in (-.5, .5):
            c = max(1, round(f0(m) * dur + det)); ph = rng.random() * T
            for z in range(1, 12):
                if c * z / dur < RC * .42: x += np.sin(T * c * z * w / L + ph * z) / z / (1 + (c * z / dur / 1100) ** 2)
    return x * np.clip(np.arange(n) / (RC * .1), 0, 1), (A, L)
for n, q in (('minor', (52, 59, 62, 67)), ('major', (52, 59, 66, 71))): x, l = pad(q); add(n, x, 428, 52, l)
# ---------------------------------------------------------------- score: rows of (instrument, volume, period), 255: go on
N = 65 * 16; cells = [[[0, 255, 0] for _ in range(4)] for _ in range(N + 8)]; NAMES = {n: i + 1 for i, n in enumerate(SND)}
def period(n, m): s = SND[n]; return round(s['per'] if m is None or s['root'] is None else s['per'] * 2 ** ((s['root'] - m) / 12))
def play(c, row, n, v, m=None):
    p = period(n, m); assert 124 <= p <= 1000, (n, m, p); cells[row][c] = [NAMES[n], min(v, 64), p]
def vol(c, row, v):
    if not cells[row][c][0]: cells[row][c][1] = v
Em, C_, G_, D_, Am = (40, 'minor', 52), (36, 'major', 48), (43, 'major', 43), (38, 'major', 50), (45, 'minor', 45)
def swell(c, a, b, v0, v1):
    for r in range(a, b): vol(c, r, int(round(v0 + (v1 - v0) * (r - a) / max(b - a, 1))))
bar = lambda b: (b + 2 * (b > 14) + (b > 37)) * 16; ro = lambda k: int(round(times.T[k] / 6))
def clock(a, b, v, step=4):
    for i, r in enumerate(range(a, b, step)): play(0, r, 'tock' if i & 1 else 'tick', v)
def melody(b, notes, v, echo=True):
    for i, m in notes: play(3, bar(b) + i, 'ting', v, m)
    if echo:
        for i, m in notes:
            r = bar(b) + i + 3
            if not cells[r][3][0]: play(3, r, 'ting', v // 3, m)
# eyes closed. The clock stops together with the noise
clock(0, 64, 40); clock(72, 128, 44); play(2, bar(1), 'minor', 6, 52); swell(2, bar(1) + 1, 63, 6, 34); [vol(c, 64, 0) for c in (0, 2)]
play(2, 72, 'minor', 30, 52); play(2, 88, 'major', 36, 48); play(2, 104, 'major', 36, 50); play(2, 116, 'minor', 34, 52)
for b, n in ((5, [(8, 76), (12, 79)]), (6, [(0, 83), (6, 81), (12, 78)]), (7, [(0, 79), (6, 76)])): melody(b, n, 46)
# the eye: a phrase whose notes come further and further apart
CH8 = [Em, C_, G_, D_, Em, C_, G_, Am, D_]
for k, c in enumerate(CH8): r = (8 + k) * 16; play(2, r, c[1], 38, c[2]); play(1, r, 'bass', 40, c[0]); vol(1, r + 12, 14)
at = 128.; gap = 2.; line = [76, 79, 83, 88, 86, 83, 79, 81, 78, 76, 79, 83, 86, 88, 83, 79, 76]
for m in line:
    if at < 262: play(3, int(at), 'ting', 50, m); at += gap; gap *= 1.14
clock(128, 256, 26, 8)
for i, r in enumerate((256, 260, 264, 266, 268, 269, 270, 271)): play(0, r, 'snare', 26 + i * 4)
# the dive, nine bars; then the same nine bars backwards
def dive(b0, bars):
    for k in range(bars):
        b = b0 + k; c = [Em, Em, C_, D_, Em, G_, C_, D_, Em][k]; r = bar(b); play(2, r, c[1], 40, c[2])
        for i in range(0, 16, 2):
            if i % 8 == 0: play(0, r + i, 'kick', 64)
            elif i % 8 == 4: play(0, r + i, 'snare', 52)
            elif i == 14 or i == 6 and k & 1: play(0, r + i, 'kick', 50)
            else: play(0, r + i, 'hat', 34)
        for i in (0, 3, 6, 8, 11, 14): play(1, r + i, 'bass', 60 if i % 8 == 0 else 48, c[0] + (12 if i in (3, 11) else 0))
        tone = [0, 7, 12, 15 if c[1] == 'minor' else 16, 19, 24]; pat = [0, 2, 3, 4, 5, 4, 3, 2] if k & 1 == 0 else [5, 3, 4, 2, 3, 2, 4, 5]
        for i in range(16):
            if k < 2 and i & 1: continue
            m = c[0] + 36 + tone[pat[(i if k > 1 else i // 2) % 8]]; m -= 12 * (m > 88); m -= 12 * (m > 88); play(3, r + i, 'ting', (52 if i % 4 == 0 else 34) - (k < 2) * 6, m)
dive(15, 9); IDX = {v: k for k, v in NAMES.items()}
# the hold: only the rim of the glass, louder and louder, over a heartbeat
for c in (0, 1): vol(c, bar(24), 0)
play(1, bar(24), 'bass', 44, 40); swell(1, bar(24) + 1, bar(26), 40, 10); play(2, bar(24), 'minor', 34, 52); swell(2, bar(24) + 1, bar(26), 34, 12); play(3, bar(24), 'rim', 6, 76); swell(3, bar(24) + 1, bar(26), 8, 60)
for i in range(0, 32, 8): play(0, bar(24) + i, 'tock', 30)
# it breaks; everything sinks (music.h slides the pitch), stands, comes back
f = ro('FLASH'); fr = ro('FREEZE'); th = ro('THAW'); ge = ro('GLASSEND')
play(0, f, 'crash', 64); play(1, f, 'bass', 60, 40); play(2, f, 'minor', 50, 52); play(3, f, 'rim', 46, 88)
swell(3, f + 1, fr + 8, 46, 0); swell(2, f + 1, fr, 50, 30); swell(1, f + 1, fr, 56, 0)
for i, r in enumerate((f + 8, f + 17, f + 28, f + 42)): play(0, r, 'tock', 40 - i * 7)
swell(2, fr, fr + 10, 30, 16); play(3, fr + 12, 'rim', 2, 91); swell(3, fr + 13, fr + 46, 2, 44); swell(3, fr + 46, th, 44, 14); swell(2, fr + 10, th, 16, 40)
play(1, fr + 30, 'bass', 0, 40); play(2, th, 'minor', 40, 52); swell(2, th + 1, ge, 40, 56); play(3, th, 'rim', 14, 88); swell(3, th + 1, ge, 14, 48); play(1, th + 8, 'bass', 10, 40); swell(1, th + 9, ge, 12, 60)
def reverse(src0, src1, dst0):                           # a stretch of the score, mirrored: a note ends where it began
    for c in range(4):
        ev = [r for r in range(src0, src1) if cells[r][c][0]] + [src1]; new = {}
        for a, b in zip(ev, ev[1:]):
            n, v, p = cells[a][c]; name = IDX[n]; s = SND[name]
            if s['loop'] is None and 'r' + name in SND:
                L = len(s['d']) * p / CLK * 50 / 6; start = dst0 + (src1 - a) - L; k = int(np.floor(start)); lo = dst0 + (src1 - b)
                q = max(k, lo) if b - a >= L or c == 3 else max(k, dst0)
                # cut at its beginning, so that the blow comes at the right time
                skip = max(0, (q - start) * 6 / 50 * CLK / p); new[q] = (name, v, p, int(skip) // 2 * 2)
            else: new[dst0 + src1 - b] = (name, v, p, 0)
        for q, (name, v, p, skip) in sorted(new.items()):
            if skip > 40 and 'r' + name in SND:
                key = 'r' + name; best = min(((abs(o - skip), nm) for nm, o in PART.get(key, {}).items()), default=None)
                name2 = best[1] if best else key
            else: name2 = 'r' + name if 'r' + name in SND and SND[name]['loop'] is None else name
            cells[q][c] = [NAMES[name2], v, p]
# the reversed samples can also start later, in steps: more instruments, no more memory
PART = {}
for key in ('rting', 'rkick', 'rsnare'):
    L = len(SND[key]['d']); PART[key] = {}
    for z in range(8):
        nm = '%s%d' % (key, z); PART[key][nm] = L * z // 8 // 2 * 2; SND[nm] = dict(SND[key], alias=(key, PART[key][nm])); NAMES[nm] = len(NAMES) + 1
play(0, ge - int(round(len(SND['rcrash']['d']) * 260 / CLK * 50 / 6)), 'rcrash', 64)
for c in range(4): cells[ge][c] = [0, 0, 0]
play(3, ge, 'rim', 50, 76); swell(3, ge + 1, bar(38), 50, 4); play(2, ge, 'minor', 24, 52); play(0, ge + 6, 'tock', 30); play(0, ge + 14, 'tick', 30)
reverse(bar(15), bar(24), bar(38))
# out: the eye closes, the clock again
b = 47
for c in (0, 1, 3): cells[bar(47)][c] = [0, 0, 0]
play(2, bar(47), 'minor', 40, 52); play(2, bar(48), 'major', 38, 48); play(2, bar(49), 'major', 30, 50); clock(bar(47), bar(50), 32, 8); melody(47, [(4, 88), (10, 83)], 40); melody(48, [(0, 79), (8, 76)], 36)
for k in range(12):
    b = 50 + k; c = [Em, C_, G_, D_, Em, C_, D_, Em, Am, C_, D_, Em][k]; v = 40 if k < 10 else 40 - (k - 9) * 10; play(2, bar(b), c[1], v, c[2])
    if k < 10: play(1, bar(b), 'bass', 46, c[0]); play(1, bar(b) + 10, 'bass', 34, c[0] + 7); vol(1, bar(b) + 15, 10)
    melody(b, [[(0, 76), (6, 79), (10, 83)], [(0, 84), (6, 83), (12, 79)], [(0, 83), (6, 79), (10, 74)], [(0, 81), (8, 78)], [(0, 88), (6, 86), (10, 83)], [(0, 84), (6, 79), (12, 83)], [(0, 86), (6, 81), (12, 78)], [(0, 79), (8, 76)], [(0, 81), (6, 84), (10, 88)], [(0, 83), (8, 79)], [(0, 81), (8, 78)], [(0, 76)]][k], 46 if k < 10 else 36)
    if k < 9: [play(0, bar(b) + i, n, vv) for i, n, vv in ((0, 'kick', 46), (4, 'tick', 34), (8, 'snare', 30), (12, 'tock', 34))]
    else: clock(bar(b), bar(b) + (16 if k < 11 else 5), 36 - 6 * (k - 9))
swell(2, bar(61) + 1, N, 20, 0); vol(1, bar(60), 0); vol(3, N, 0)
# ---------------------------------------------------------------- out
for r in cells:                                          # both sides equally loud
    for c, k in enumerate((1.1, .8, .74, 1.2)):
        if r[c][1] != 255: r[c][1] = min(64, int(round(r[c][1] * k)))
pcm = bytearray(4); off = {}; table = []
for n, s in SND.items():
    if 'alias' not in s: off[n] = len(pcm); pcm += s['d'].tobytes()
for n, s in SND.items():
    if 'alias' in s: k, o = s['alias']; a = off[k] + o; table.append((a, 0, (len(s['d']) - o) // 2, 2, 0)); continue
    a = off[n]; l = s['loop']; table.append((a, a + l[0] if l else 0, (l[0] + l[1] if l else len(s['d'])) // 2, l[1] // 2 if l else 2, s['kick']))
(H / 'data/snd.bin').write_bytes(bytes(pcm))
# pitch: how far the whole sound has sunk, 256 = not at all; one value for every 4 fields
g = []
for t in range(times.T['FLASH'], times.T['GLASSEND'] + 4, 4):
    a = np.clip((t - times.T['FLASH']) / (times.T['FREEZE'] - times.T['FLASH']), 0, 1); b = np.clip((times.T['GLASSEND'] - t) / (times.T['GLASSEND'] - times.T['THAW'] - 40), 0, 1); g.append(int(round(256 * 2 ** (1.6 * min(a, b) ** 1.2))) if t < times.T['FREEZE'] + 60 or t > times.T['THAW'] else 256 * 2)
pers = sorted({c[2] for r in cells for c in r}); assert len(pers) < 256
stream = []
for r in cells:
    kind = [2 if c[0] else 1 if c[1] != 255 else 0 for c in r]; stream.append(sum(k << 2 * i for i, k in enumerate(kind)))
    for k, c in zip(kind, r): stream += [c[0], c[1], pers.index(c[2])] if k == 2 else [c[1]] if k else []
(H / 'src/song.h').write_text('// generated by song/song.py\ntypedef struct{u32 off,loop;u16 len,looplen;u8 kick,pad;}Ins;\n#define PCM %d\nstatic const u16 sink[]={%s};\nstatic const u16 pers[]={%s};\nstatic const Ins ins[]={' % (len(pcm), ','.join(map(str, g)), ','.join(map(str, pers))) + ','.join('{%d,%d,%d,%d,%d,0}' % i for i in table) + '};\n// a row: two bits a channel (0 nothing, 1 a volume, 2 a note: instrument, volume, period), then the bytes\nstatic const u8 song[]={' + ','.join(map(str, stream)) + '};\n')
print('score', len(stream), 'samples', len(pcm), {n: len(s['d']) for n, s in SND.items() if 'alias' not in s})
