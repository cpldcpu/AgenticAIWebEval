"""KHEPRI soundtrack: 86 bars, 125 BPM, sixteenths of 6 fields, D phrygian dominant. A drum, a machine, a reed.
Everything is synthesised here -> data/snd0.bin (needed from the start), data/snd1.bin (drums, bass, reed), src/song.h; check/preview.wav with --wav"""
from pathlib import Path
import sys, numpy as np
from scipy.signal import lfilter, butter
H = Path(__file__).resolve().parents[1]; CLK = 3546895; T = 2 * np.pi; rng = np.random.default_rng(11); SND = {}; f0 = lambda m: 440 * 2 ** ((m - 69) / 12)
def filt(x, f, r, kind='low', o=2): b, a = butter(o, np.minimum(np.array(f) / (r / 2), .98), kind); return lfilter(b, a, x)
norm = lambda x: x / np.abs(x).max()
def add(n, x, per, root=None, loop=None, gain=1, fade=200, pump=0, vib=0, bank=1):
    x = norm(np.asarray(x, float)) * gain
    if loop is None and fade: k = min(fade, len(x)); x[-k:] *= np.linspace(1, 0, k)
    x = x[:len(x) // 2 * 2]; SND[n] = dict(d=np.clip(np.round(x * 126 + (rng.random(len(x)) - .5) * .7), -127, 127).astype(np.int8), per=per, root=root, loop=loop, pump=pump, vib=vib, bank=bank)
# ---- drums: half bars of 15024 samples at period 227. A field is 313 samples, so a sixteenth is 1878
R = CLK / 227; ST = 1878; tt = lambda s, r=R: np.arange(int(r * s)) / r
def noise(t): return rng.normal(size=len(t))
def kick(): t = tt(.26); return np.tanh(2.6 * np.sin(T * np.cumsum(47 + 190 * np.exp(-t * 42)) / R) * np.exp(-t * 9)) + .3 * noise(t) * np.exp(-t * 400)
def clap(): t = tt(.2); e = sum(np.where(t >= d, np.exp(-(t - d) * k), 0) for d, k in ((0, 160), (.011, 160), (.023, 26))); return filt(noise(t), (900, 5200), R, 'band', 1) * e * 1.1 + .3 * np.sin(T * 190 * t) * np.exp(-t * 30)
def dum(): t = tt(.3); return np.sin(T * np.cumsum(88 + 50 * np.exp(-t * 40)) / R) * np.exp(-t * 11) + .25 * filt(noise(t), 900, R) * np.exp(-t * 60)
def tek(f=1): t = tt(.12); return sum(np.sin(T * q * f * t + q) * a * np.exp(-t * d) for q, a, d in ((410, .5, 40), (930, .8, 55), (1710, .6, 70), (2630, .4, 90))) + .8 * filt(noise(t), 2200, R, 'high') * np.exp(-t * 110)
def hat(d=70): t = tt(.2); return filt(noise(t), 4800, R, 'high') * np.exp(-t * d) * .7
def sis(): t = tt(.16); return sum(np.sin(T * q * t + q) for q in (3120, 4170, 5230, 5870, 6690)) * .22 * np.exp(-t * 26) * (.6 + .4 * np.sin(T * 34 * t)) + .3 * hat(30)[:len(t)]
def half(hits):
    x = np.zeros(8 * ST + 6000)
    for s, f, v in hits: q = f(); i = int(s * ST); x[i:i + len(q)] += q * v
    y = x[:8 * ST]; y[-60:] *= np.linspace(1, 0, 60); return np.tanh(1.15 * y)
H16 = [(s, hat, .22 + .12 * (s % 2 == 0)) for s in range(8)]; OH = [(2, lambda: hat(22), .55), (6, lambda: hat(22), .55)]; hi = lambda: tek(1.18)
add('beat1', half([(0, kick, 1), (4, kick, 1), (4, clap, .8), (2, tek, .5), (6, tek, .55), (7, hi, .3), *H16, *OH]), 227, pump=1, fade=0)
add('beat2', half([(0, kick, 1), (4, kick, 1), (4, clap, .8), (0, dum, .35), (3, hi, .4), (5, tek, .4), (6, sis, .5), (7, tek, .5), *H16, *OH]), 227, pump=1, fade=0)
add('fill', half([(0, kick, 1), (3, kick, .9), (6, kick, .9), (4, clap, .8), (7, clap, .6), (1, tek, .5), (2, hi, .55), (4.5, tek, .5), (5, hi, .6), (5.5, tek, .5), (6.5, hi, .6), *H16]), 227, fade=0)
add('hand', half([(0, dum, .95), (2, tek, .7), (3, hi, .25), (5, hi, .3), (6, tek, .7), (4, sis, .4), (7, sis, .22), *[(s + .5, hat, .12) for s in range(0, 8, 2)]]), 227, fade=0)
ALIAS = {}
for n in ('beat1', 'beat2', 'fill', 'hand'):
    for k in range(1, 8): ALIAS['%s_%d' % (n, k)] = (n, k * ST)
RC = CLK / 340; t = tt(1.05, RC); x = filt(noise(t), 1500, RC, 'high') * (np.exp(-t * 7) + .15 * np.exp(-t * 2)) + sum(np.sin(T * q * t) for q in (1130, 1790, 2510, 3370, 4210)) * .12 * np.exp(-t * 4); add('crash', np.tanh(1.5 * x), 340, 60, gain=.95, fade=4000)
# ---- a deep drum, a struck bar, two chords and a drone: these are there from the first bar
r = CLK / 400; t = tt(.6, r); add('boom', np.tanh(1.8 * np.sin(T * np.cumsum(41 + 60 * np.exp(-t * 26)) / r) * np.exp(-t * 4.5)) + .3 * filt(noise(t), 500, r) * np.exp(-t * 40), 400, 50, bank=0, fade=600)
r = CLK / 240; t = tt(.62, r); m = 76; x = sum(np.sin(T * f0(m) * k * d * t + k * 2) * a * np.exp(-t * q) for d in (1, 1.0035) for k, a, q in ((1, 1, 5), (2, .6, 7), (3.01, .45, 9), (4.03, .3, 13), (5.4, .22, 20), (7.1, .15, 30))) + .5 * filt(noise(t), 2500, r, 'high') * np.exp(-t * 260); add('santur', np.tanh(.7 * x) * np.minimum(1, t * 1500), 240, m, bank=0, fade=900)
PR = CLK / 428
def choir(notes, wide, bright, L=.95, seed=1):           # voices with two formants, over whole cycles: the loop has no seam
    g = np.random.default_rng(seed); A = int(PR * .12) // 2 * 2; n = int(PR * L) // 2 * 2; w = np.arange(A + n) - A; dur = n / PR; x = np.zeros(A + n)
    for m in notes:
        for det in wide:
            c = max(1, round(f0(m) * dur + det)); ph = g.random() * T
            for z in range(1, 26):
                f = c * z / dur
                if f < PR * .45: x += np.sin(T * c * z * w / n + ph * z + z * z * .3) / z ** .8 * (.12 + np.exp(-((f - 640) / 210) ** 2) + bright * np.exp(-((f - 1150) / 260) ** 2) + .25 * bright * np.exp(-((f - 2700) / 400) ** 2) + .8 * np.exp(-(f / 260) ** 2))
    return np.tanh(2.1 * norm(x)) * np.clip(np.arange(A + n) / (PR * .08), 0, 1), (A, n)
x, l = choir((50, 57, 62, 66), (-1, 1), .8); add('major', x, 428, 50, l, bank=0)
x, l = choir((52, 59, 64, 67), (-1, 1), .8, seed=2); add('minor', x, 428, 52, l, bank=0)
x, l = choir((38, 45, 50, 57), (-1, 0, 1), .3, 1.1, seed=3); add('drone', x, 428, 38, l, bank=0)
# ---- bass: a sawtooth through a filter that closes; a square with a resonance that falls (acid). A reed: odd harmonics, breath
P = 128
def low(cyc, fc, res, odd, drive):
    i = np.arange(P * cyc); w = i / P; e = i / len(i); x = np.zeros(len(i)); f = fc(e)
    for k in range(1, 60, 2 if odd else 1):
        g = 1 / np.sqrt((1 - (k / f) ** 2) ** 2 + (k / f / res) ** 2); x += np.sin(T * w * k) / k * g
    return np.tanh(drive * norm(x))
def tail(x, cyc): return x, (P * (cyc - 6), P * 6)
x = low(30, lambda e: 2.2 + 16 * np.exp(-e * 6), 1.0, 0, 1.8); x[P * 24:] = np.tile(x[P * 24:P * 25], 6); add('bass', x, CLK / (P * f0(38)), 38, tail(x, 30)[1])
x = low(34, lambda e: 2.5 + 26 * np.exp(-e * 4.2), 6, 1, 2.4); x[P * 28:] = np.tile(x[P * 28:P * 29], 6); add('acid', x, CLK / (P * f0(38)), 38, tail(x, 34)[1])
P2 = 24; n1 = P2 * 60; n2 = P2 * 120; i = np.arange(n1 + n2); w = i / P2; e = np.clip(i / n1, 0, 1); x = sum(np.sin(T * w * k + .4 * k) * a * (e ** (.3 + k * .12)) for k, a in ((1, 1), (2, .28), (3, .75), (4, .16), (5, .42), (6, .1), (7, .24), (9, .13), (11, .07)))
b = np.fft.rfft(rng.normal(size=n2)); q = np.arange(len(b)); b *= np.exp(-((q - 330) / 160.) ** 2); b = np.fft.irfft(b, n2); b = np.r_[b[-n1:], b]; x = norm(x) + .07 * norm(b) + .5 * norm(b) * np.exp(-i / 700); x *= 1 + .06 * np.sin(T * (i - n1) / n2 * 3); add('reed', x * np.clip(i / 260, 0, 1), CLK / (P2 * f0(76)), 76, (n1, n2), vib=1)
# ---------------------------------------------------------------- score: (kind, instrument, volume, period): 1 volume, 2 note, 3 glide to a pitch
N = 87 * 16; cells = [[[0, 0, 0, 0] for _ in range(4)] for _ in range(N + 16)]; NAMES = {n: k + 1 for k, n in enumerate([*SND, *ALIAS])}; last = {}
base = lambda n: ALIAS[n][0] if n in ALIAS else n
def period(n, m): s = SND[base(n)]; return round(s['per'] if m is None or s['root'] is None else s['per'] * 2 ** ((s['root'] - m) / 12))
def play(c, row, n, v, m=None): p = period(n, m); assert 124 <= p <= 1000, (n, m, p); cells[int(row)][c] = [2, NAMES[n], int(np.clip(v, 0, 64)), p]
def glide(c, row, n, m): cells[row][c] = [3, 0, 0, period(n, m)]
def vol(c, row, v):
    if cells[row][c][0] < 2: cells[row][c] = [1, 0, int(np.clip(round(v), 0, 64)), 0]
def swell(c, a, b, v0, v1):
    for r in range(a, b): vol(c, r, v0 + (v1 - v0) * (r - a) / max(b - a, 1))
def free(c, row): return cells[row][c][0] < 2
D, Eb, Cm, Gm, Bb = ('major', 50, 38), ('major', 51, 39), ('minor', 48, 36), ('minor', 55, 43), ('major', 46, 34)
def pad(b, c, v, n=1): play(2, b * 16, c[0], v, c[1])
def santur(b, notes, v, echo=(3, .42)):
    for i, m in notes: play(3, b * 16 + i, 'santur', v if i % 4 == 0 else v * .85, m)
    if echo:
        for i, m in notes:
            for k in (1, 2):
                r = b * 16 + i + echo[0] * k
                if free(3, r): play(3, r, 'santur', v * echo[1] ** k, m)
def reed(b, notes, v):                                    # (sixteenth, note, 'g' glides there)
    for q in notes:
        r = b * 16 + q[0]
        if len(q) > 2: glide(3, r, 'reed', q[1])
        else: play(3, r, 'reed', v, q[1])
def drums(b, a='beat1', z='beat2', v=62):
    for k, n in ((0, a), (8, z)):
        if n: play(0, b * 16 + k, n, v)
def chop(b, seq, v=62):                                   # sixteenths of the loops in a new order: (at, loop, from)
    for at, n, k in seq: play(0, b * 16 + at, n + ('_%d' % k if k else ''), v)
def bass(b, c, v=56, kind='bass', pat=None):
    root = c[2]; root += 12 * (root < 36)
    for i, d, a in pat or ((0, 0, 1), (3, 0, .7), (6, 12, .8), (8, 0, .9), (10, 0, .6), (11, 12, .75), (14, 0, .8)): play(1, b * 16 + i, kind, v * a, root + (7 if d == 1 and c[2] != 38 else d))
ROLL = ((0, 0, 1), (2, 0, .75), (3, 0, .7), (4, 0, .55), (6, 12, .9), (7, 0, .65), (8, 0, .95), (10, 0, .75), (11, 12, .8), (12, 0, .55), (13, 1, .75), (14, 0, .85), (15, 0, .6))
A = [[(0, 74), (6, 75), (8, 78), (12, 75, 'g'), (14, 74, 'g')], [(0, 72), (4, 74), (6, 75, 'g'), (8, 74, 'g')], [(0, 79), (4, 78, 'g'), (6, 75), (8, 79), (12, 81, 'g'), (14, 82, 'g')], [(0, 78), (3, 75), (6, 74, 'g')]]
B = [[(0, 81), (3, 82, 'g'), (6, 81, 'g'), (8, 79), (11, 78), (14, 79)], [(0, 79), (6, 78), (8, 75, 'g'), (12, 72), (14, 75)], [(0, 82), (4, 81, 'g'), (6, 79), (8, 78), (10, 79), (12, 75)], [(0, 74), (8, 74), (10, 75), (12, 78), (13, 79), (14, 81), (15, 82)]]
B4 = [(0, 75), (2, 74, 'g'), (8, 69), (12, 70, 'g'), (14, 69, 'g')]
MOTIF = [[(0, 74), (6, 75), (8, 78)], [(0, 75), (8, 74)], [(0, 79), (6, 78), (8, 75)], [(0, 74), (10, 69)]]
RIFF = [0, 12, 0, 13, 0, 12, 16, 12, 0, 13, 12, 0, 16, 13, 12, 7]
def riff(b, root, v, every=1):
    for i, d in enumerate(RIFF):
        if root and d == 13: d = 11                      # stay in the scale
        if i % every == 0: play(3, b * 16 + i, 'santur', v * (1 if i % 4 == 0 else .62 if i & 1 else .8), 62 + root + d)
def arp(b, tones, v, step=2):
    for i in range(0, 16, step): play(3, b * 16 + i, 'santur', v * (1 if i % 8 == 0 else .72), tones[(i // step) % len(tones)])
# logo: a drone comes up, a heartbeat, the first notes. The lamp finds the letters
play(2, 0, 'drone', 2, 38); swell(2, 1, 32, 3, 40); swell(2, 32, 112, 40, 46)
for b in range(8): play(1, b * 16, 'boom', 60, 50); play(1, b * 16 + 3, 'boom', 38, 50)
for k in range(6): santur(2 + k, MOTIF[k % 4], 44 + k * 2)
play(2, 6 * 16, 'major', 34, 51); play(2, 7 * 16, 'major', 40, 50); chop(7, [(8, 'hand', 0), (12, 'hand', 6), (13, 'hand', 6), (14, 'fill', 5), (15, 'fill', 5)], 46)
# title: drums; the riff; from bar 12 the bass
play(1, 8 * 16, 'boom', 64, 50)
for b in range(8, 16):
    c = [D, D, Eb, D][b % 4]; pad(b, c, 30 if b < 12 else 34); riff(b, c[1] - 50, 40, 2 if b < 10 else 1)
    drums(b, 'hand' if b < 10 else 'beat1', 'hand' if b < 10 else 'fill' if b == 15 else 'beat2')
    if b > 8 and b < 12: play(1, b * 16, 'boom', 60, 50); play(1, b * 16 + 10, 'boom', 40, 50)
    if b >= 12: bass(b, c)
# X-ray: the reed sings
for b in range(16, 24):
    c = [D, D, Eb, D, D, Cm, Eb, D][b - 16]; pad(b, c, 34); bass(b, c); reed(b, A[b % 4], 46); drums(b, z='fill' if b in (19, 23) else 'beat2')
# water: everything heavy is gone
play(0, 24 * 16, 'crash', 44); vol(1, 24 * 16, 0)
W = [(Gm, (67, 74, 79, 82, 79, 74)), (D, (66, 74, 78, 81, 78, 74)), (Eb, (67, 75, 79, 82, 79, 75)), (D, (66, 69, 74, 78, 81, 78)), (Gm, (67, 70, 74, 79, 82, 79)), (Cm, (67, 72, 75, 79, 84, 79)), (Eb, (70, 75, 79, 82, 87, 82)), (D, (69, 74, 78, 81, 86, 81))]
for k, (c, q) in enumerate(W):
    b = 24 + k; pad(b, c, 38); arp(b, q, 42 if k < 7 else 38, 2); play(1, b * 16, 'boom', 46, 50 + (c[2] - 38) * .5)
    if k >= 4: drums(b, 'hand', 'hand', 30 + (k - 4) * 8)
chop(31, [(0, 'hand', 0), (4, 'hand', 2), (6, 'hand', 6), (8, 'fill', 4), (10, 'fill', 4), (12, 'fill', 4), (13, 'fill', 4), (14, 'fill', 5), (15, 'fill', 5)], 54)
# the first maze: acid
for b in range(32, 44):
    c = [D, D, Eb, D, D, Cm, Eb, D][b % 8 if b < 40 else b - 36]; bass(b, c, 58, 'acid', ROLL); pad(b, c, 28 if b < 36 else 32); drums(b, z='fill' if b % 4 == 3 else 'beat2')
    if b < 36: santur(b, [[(0, 74), (3, 74), (6, 75)], [(0, 78), (3, 75), (6, 74)], [(0, 75), (3, 75), (6, 79)], [(0, 78), (3, 75), (6, 74), (11, 86)]][b % 4], 46)
    elif b < 40: reed(b, A[b % 4], 46)
    else: reed(b, B[b % 4] if b < 43 else B4, 48)
# the second maze: the riff in sixteenths against the bass, broken drums; then the second theme, and the first above it
for b in range(44, 60):
    c = [D, D, Eb, D, Gm, Cm, Eb, D][b % 8]; bass(b, c, 58, 'acid' if b < 52 else 'bass', ROLL if b < 52 else None); pad(b, c, 30 if b < 52 else 36)
    if b % 4 == 3: chop(b, [(0, 'beat1', 0), (4, 'beat2', 4), (6, 'beat1', 0), (8, 'beat1', 4), (10, 'beat2', 5), (12, 'fill', 4), (14, 'fill', 5)])
    elif b % 4 == 1: chop(b, [(0, 'beat1', 0), (8, 'beat2', 0), (11, 'beat1', 0), (14, 'beat2', 6)])
    else: drums(b)
    if b < 52: riff(b, 0 if c[1] in (50, 55, 48) else 1, 46) if b % 8 < 4 else arp(b, {55: (67, 70, 74, 79, 82, 79, 74, 70), 48: (67, 72, 75, 79, 84, 79, 75, 72), 51: (67, 70, 75, 79, 82, 79, 75, 70), 50: (66, 69, 74, 78, 81, 78, 75, 74)}[c[1]], 46, 1)
    else: reed(b, (B if b < 56 else A)[b % 4] if b != 59 else B4, 50)
# the walls fall: nothing but the room
play(0, 960, 'crash', 60); play(1, 960, 'boom', 64, 50); play(2, 960, 'drone', 48, 38); play(3, 960, 'reed', 44, 86); glide(3, 964, 'reed', 82); glide(3, 970, 'reed', 79); glide(3, 976, 'reed', 74); swell(3, 977, 992, 42, 0)
for r in (976, 979): play(1, r, 'boom', 50, 50)
chop(61, [(8, 'hand', 0), (12, 'hand', 2), (14, 'hand', 6)], 40)
# the floor tips up; then it turns
for b in range(62, 72):
    c = [Gm, D, Eb, D, Gm, Cm, Eb, D, Gm, D][b - 62]; pad(b, c, 38 if b < 66 else 34)
    if b < 66: drums(b, 'hand', 'hand' if b < 65 else 'fill', 48); play(1, b * 16, 'bass', 52, c[2]); play(1, b * 16 + 10, 'bass', 40, c[2] + 7 if c[2] < 43 else 38); arp(b, [W[k][1] for k in (0, 1, 2, 3)][b - 62], 40)
    else: drums(b, z='fill' if b in (69, 71) else 'beat2'); bass(b, c); reed(b, [B[0], B[1], B[2], B4, B[0], A[3]][b - 66], 48)
# night: a lamp in the dark
play(0, 72 * 16, 'crash', 40); play(2, 72 * 16, 'drone', 42, 38); play(2, 74 * 16, 'major', 30, 51); play(2, 75 * 16, 'drone', 42, 38); play(2, 77 * 16, 'major', 32, 51)
for b in range(72, 78):
    play(1, b * 16, 'boom', 60, 50); play(1, b * 16 + 3, 'boom', 38, 50); santur(b, MOTIF[b % 4], 44)
    if b > 72: play(0, b * 16 + 4, 'hand_4', 34); vol(0, b * 16 + 8, 0); play(0, b * 16 + 12, 'hand_6', 40)
# the makers
for b in range(78, 86):
    k = b - 78; c = [D, D, Eb, D, Gm, Cm, Eb, D][k]; pad(b, c, 34)
    if k < 7: bass(b, c, 50); drums(b, 'beat1' if k & 1 == 0 or k > 3 else 'beat1', 'beat2' if k != 3 else 'fill', 52)
    if k < 4: santur(b, [(q[0], q[1]) for q in A[k]], 46)
    elif k < 7: reed(b, [B[0], B[1], B[2]][k - 4], 46)
b = 85 * 16; play(0, b, 'hand', 46); play(1, b, 'bass', 50, 38); swell(1, b + 4, b + 16, 40, 0); play(3, b, 'reed', 46, 75); glide(3, b + 3, 'reed', 74); swell(3, b + 8, b + 18, 44, 0); play(2, b + 8, 'drone', 44, 38); swell(2, b + 9, b + 20, 42, 0); play(1, b + 16, 'boom', 60, 50); vol(0, b + 8, 0)
# ---------------------------------------------------------------- out
for r in cells:                                          # the balance of the channels
    for c, k in enumerate((1, .78, .92, 1)):
        if r[c][0] in (1, 2): r[c][2] = min(64, int(round(r[c][2] * k)))
pcm = [bytearray(4), bytearray(4)]; off = {}
for n, s in SND.items(): off[n] = (s['bank'], len(pcm[s['bank']])); pcm[s['bank']] += s['d'].tobytes()
RAW0 = len(pcm[0]); at = lambda n: off[n][1]; table = []
for n in NAMES:
    s = SND[base(n)]; o = ALIAS[n][1] if n in ALIAS else 0; a = at(base(n)); l = s['loop']; flag = s['pump'] | s['vib'] << 1 | s['bank'] << 2
    table.append((a + o, a + l[0] if l else 0, ((l[0] + l[1] if l else len(s['d'])) - o) // 2, l[1] // 2 if l else 2, flag))
for k in (0, 1): (H / f'data/snd{k}.bin').write_bytes(bytes(pcm[k]))
pers = sorted({c[3] for r in cells for c in r if c[0] > 1}); assert len(pers) < 256
first = min(i for i, r in enumerate(cells) for c in r if c[0] == 2 and SND[base(list(NAMES)[c[1] - 1])]['bank'])
stream = []
for r in cells[:N]:
    stream.append(sum(c[0] << 2 * i for i, c in enumerate(r)))
    for c in r: stream += [[], [c[2]], [c[1], c[2], pers.index(c[3]) if c[0] == 2 else 0], [pers.index(c[3]) if c[0] == 3 else 0]][c[0]]
(H / 'src/song.h').write_text('// made by song/song.py\ntypedef struct { u32 off, loop; u16 len, looplen; u8 flag, pad; } Ins;\n#define SONG_ROWS %d\nstatic const u16 pers[] = {%s};\nstatic const Ins ins[] = {%s};\nstatic const u8 song[] = {%s};\n' % (N, ','.join(map(str, pers)), ','.join('{%d,%d,%d,%d,%d,0}' % q for q in table), ','.join(map(str, stream))))
print('score', len(stream), 'samples', RAW0, '+', len(pcm[1]), 'first of the second part: bar %.1f' % (first / 16), {n: len(s['d']) for n, s in SND.items()})
if '--wav' in sys.argv:                                  # what Paula will play, roughly
    SR = 31250; F = 625; out = np.zeros((4, N * 6 * F)); mem = np.frombuffer(bytes(pcm[0] + pcm[1]), np.int8).astype(float); table = [(a + RAW0 * (f >> 2), l + RAW0 * (f >> 2), *q, f) for a, l, *q, f in table]; st = [dict(v=0, p=400., g=400., i=None, pos=0., age=0) for _ in range(4)]; pump = 0
    for t in range(N * 6):
        if t % 6 == 0:
            for c, q in enumerate(cells[t // 6]):
                s = st[c]
                if q[0] == 1: s['v'] = q[2]
                if q[0] == 2: s.update(v=q[2], p=float(q[3]), g=float(q[3]), i=table[q[1] - 1], pos=0., age=0); pump = (s['i'][4] & 1) if c == 0 else pump
                if q[0] == 3: s['g'] = float(q[3])
        for c, s in enumerate(st):
            if s['i'] is None: continue
            a, l, n, ln, fl = s['i']; l = l not in (0, RAW0); s['age'] += 1; d = s['g'] - s['p']; s['p'] += d if abs(d) < 3 else d / 3; p = s['p'] * (1 + (.009 * np.sin(s['age'] * .72) if fl & 2 and s['age'] > 14 else 0))
            step = CLK / p / SR; x = s['pos'] + np.arange(F) * step; s['pos'] += F * step; n *= 2; ln *= 2; j = np.where(x < n, x, n - ln + (x - n) % ln if l else 0).astype(int); v = s['v'] * ((.45 + .55 * min(1, (t % 24) / 14)) if c == 2 and pump else 1)
            out[c, t * F:t * F + F] = np.where((x < n) | (l > 0), mem[np.clip(a + j, 0, len(mem) - 1)], 0) * v / 64
    from scipy.io import wavfile
    L, Rr = out[0] + out[3], out[1] + out[2]; k = .3; m = np.stack([L * (1 - k) + Rr * k, Rr * (1 - k) + L * k], 1); wavfile.write(H.parent / 'check/preview.wav', SR, (m / 256 * 32000).clip(-32000, 32000).astype(np.int16))
    for c in range(4): print('channel', c, 'rms per 4 bars', [int(round(float(np.sqrt((out[c, b * 96 * F:(b + 4) * 96 * F] ** 2).mean())))) for b in range(0, 86, 4)])
