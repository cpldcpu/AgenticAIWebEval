"""SLIVER's music -> ../gen/song.inc: what the TED's sound registers do, 100 times per second.
150 beats per minute: 16 steps per bar, a step is 5 frames or 10 ticks. Voice A: bass and kick. Voice B: everything else; the noise is there."""
import math, os, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen')
N = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
TICKS = 10


def note(s): return N[s[:-1]] + 12 * int(s[-1]) - 57 - 7                   # A4 = 0. Written in E minor, played in A minor: the TED's lowest tone is 108 Hz
def hz(n): return 440 * 2 ** (n / 12)
def reg(f):
    assert f > 107.9, f'{f:.0f} Hz is too low for the TED'
    return min(1022, round(1023 - 110840 / max(f, 108.4)))


# voices as lists of (register or None, noise)
class Song:
    def __init__(s, bars):
        s.n = bars * 16 * TICKS; s.a = [None] * s.n; s.b = [None] * s.n; s.v = [8] * s.n

    def put(s, voice, t, seq):
        w = s.a if voice == 'a' else s.b
        for i, x in enumerate(seq):
            if t + i < s.n and x != 'keep': w[t + i] = x

    def vol(s, t, seq):
        for i, x in enumerate(seq):
            if t + i < s.n: s.v[t + i] = min(s.v[t + i], x)


T = lambda n: (reg(hz(n)), 0)
F = lambda f: (reg(f), 0)
R = lambda r: (r, 1)
Z = None


def bass(n, l, kind):
    if kind == 'saw': p = [12, 12, 0, 0]; p = [12] * 2 + [0, 0, 12, 0] * 99                # a rough edge: the octave flickers
    elif kind == 'deep': p = [12] + [0] * 999
    elif kind == 'oct': p = [24, 12] + [0, 0, 0, 12] * 99
    elif kind == 'wob': p = ([0] * 5 + [12] * 5) * 99
    return [T(n + p[i]) for i in range(l)]


def lead(n, l, kind, prev=None):
    r = []
    for i in range(l):
        if kind == 'lead':
            k = 0 if i > 1 else 12
            vib = .22 * math.sin((i - 26) * 2 * math.pi / 16) if i > 26 else 0
            if prev is not None and i < 5 and i > 1: k = max(-2, min(2, prev - n)) * (5 - i) / 5 * .8
            r.append(T(n + k + vib))
        elif kind == 'echo':                                                                    # the note before answers in the gaps
            r.append(T(n + (12 if i < 1 else 0)) if i < 6 or prev is None else (T(prev) if i % 4 == 1 else T(n)))
        elif kind == 'pluck': r.append(T(n + (12 if i < 2 else 0)) if i < min(l, 13) else Z)
        elif kind == 'bell': r.append(T(n + [24, 12, 0, 12, 0, 0][min(i, 5)]) if i % 20 < 14 else Z)
    return r


def chord(ns, l, rate=2, gate=999): return [T(ns[(i // rate) % len(ns)]) if i < gate else Z for i in range(l)]


KICK = [F(520), F(390), F(300), F(238), F(194), F(163), F(141), F(126), F(116), F(110), F(108.5), F(108.5)]
SNARE_B = [R(985), R(930), R(968), R(900), R(955), R(925), R(960), R(940), R(972), R(960), R(980), R(970)]
SNARE_A = [F(330), F(250), F(205), F(180)]
HAT = [R(1016), R(1012)]
OHAT = [R(1016), R(1010), R(1014), R(1008), R(1013), R(1010), R(1015)]
CLAP = [R(990), Z, R(985), Z, R(988), R(975), R(985), R(970), R(980)]
RIDE = [R(1018), R(1014), R(1019)]


def drums(s, t, pat, pump=True):
    for i, c in enumerate(pat):
        p = t + i * TICKS
        if c in 'kK':
            s.put('a', p, KICK); s.put('b', p, [R(900)])
            if pump: s.vol(p + 12, [5, 5, 6, 6, 7, 7])
        elif c == 's': s.put('b', p, SNARE_B); s.put('a', p, SNARE_A)
        elif c == 'c': s.put('b', p, CLAP)
        elif c == 'h': s.put('b', p, HAT)
        elif c == 'o': s.put('b', p, OHAT)
        elif c == 'r': s.put('b', p, RIDE)
        elif c == 't': s.put('a', p, [F(max(108.5, 300 * .93 ** k)) for k in range(12)])
        elif c == 'T': s.put('a', p, [F(max(108.5, 200 * .93 ** k)) for k in range(12)])


def line(s, voice, t, text, f, kind, tr=0):
    """notes in steps: name, '.' holds, '-' rests"""
    w = text.split(); i = 0; prev = None
    while i < len(w):
        j = i + 1
        while j < len(w) and w[j] == '.': j += 1
        if w[i] not in '-.':
            n = note(w[i]) + tr
            s.put(voice, t + i * TICKS, f(n, (j - i) * TICKS, kind, prev) if f is lead else f(n, (j - i) * TICKS, kind)); prev = n
        elif w[i] == '-': s.put(voice, t + i * TICKS, [Z] * ((j - i) * TICKS))
        i = j


CH = dict(Em=['E4', 'G4', 'B4', 'E5'], C=['C4', 'E4', 'G4', 'C5'], G=['G4', 'B4', 'D5', 'G5'], D=['D4', 'F#4', 'A4', 'D5'], Am=['A4', 'C5', 'E5', 'A5'], B=['B4', 'D#5', 'F#5', 'B5'], Fs=['F#4', 'A4', 'C5', 'F#5'])
ROOT = dict(Em='E3', C='C4', G='G3', D='D4', Am='A3', B='B3', Fs='F#3')           # as written: A2, F3, C3, G3, D3, E3, B2
OPEN = 4; BARS = 94 + OPEN                                             # four bars for the opening picture; bar 0 of the show follows
s = Song(BARS)
B = lambda b: (b + OPEN) * 16 * TICKS


def bassline(b, c, pat, kind):
    r = note(ROOT[c])
    for i, x in enumerate(pat):
        if x == '.': continue
        l = 1
        while i + l < len(pat) and pat[i + l] == '.': l += 1
        if x == '-': s.put('a', B(b) + i * TICKS, [Z] * l * TICKS); continue
        n = r + dict(zip('0123456789', (0, 12, 7, 10, 3, 5, 15, 19, 1, 2)))[x]
        s.put('a', B(b) + i * TICKS, bass(n, l * TICKS - 1, kind) + [Z])


def arps(b, c, pat, rate=2, up=0, gate=999):
    ns = [note(x) + up for x in CH[c]]
    for i, x in enumerate(pat):
        if x == '.': continue
        l = 1
        while i + l < len(pat) and pat[i + l] == '.': l += 1
        if x == '-': s.put('b', B(b) + i * TICKS, [Z] * l * TICKS); continue
        s.put('b', B(b) + i * TICKS, chord(ns, l * TICKS, rate, gate))


def fade(b0, b1, v0, v1):
    for t in range(B(b0), B(b1)): s.v[t] = min(s.v[t], round(v0 + (v1 - v0) * (t - B(b0)) / (B(b1) - B(b0))))


ROLL = '0.1.0.1.0.1.0.1.'; GAL = '0.010.010.010.13'; SYN = '0..0..1.0.0.1.31'; SYN2 = '0..0..1.0..2.31.'
FOUR = 'k.h.s.h.k.h.s.hh'; FOUR2 = 'k.h.s.h.k.k.s.ss'; HALF = 'k.....h.s.....h.'
# 0-9: a drone, the pulse comes in, the title appears
for b in range(10):
    c = ['Em', 'Em', 'Em', 'Em', 'Em', 'Em', 'C', 'D', 'Em', 'B'][b]
    bassline(b, c, '0...............' if b < 2 else ('0.......0.......' if b < 4 else '0.0.0.0.0.0.0.0.'), 'wob' if b < 4 else 'deep')
    s.put('b', B(b), [Z] * 160)
    if b >= 2: line(s, 'b', B(b), {0: '- . . . B4 . . . - . . . E5 . . .', 1: '- . . . G5 . . . - . . . F#5 . . .'}[b % 2] if b < 8 else ('E5 . G5 . B5 . E6 . G5 . B5 . E6 . G6 .' if b == 8 else 'D#5 . F#5 . B5 . D#6 . F#5 . B5 . D#6 . F#6 .'), lead, 'bell')
    if b >= 4: drums(s, B(b), 'k...h...k...h...' if b < 8 else ('k...k...k...k...' if b == 8 else 's.s.s.s.ssssssss'))
# -4 to -1: the picture: a drone, single high tones, a roll into the show
for b in range(-4, 0):
    bassline(b, 'Em', '0...............', 'wob'); s.put('b', B(b), [Z] * 160)
    line(s, 'b', B(b), ['- . . . . . . . . . . . E6 . . .', '- . . . B5 . . . - . . . G5 . . .', '- . . . F#5 . . . - . . . E6 . . .', '- . . . B5 . . . - . - . - . - .'][b + 4], lead, 'bell')
drums(s, B(-4), 'c...............'); drums(s, B(-2), 'k...............'); drums(s, B(-1), '........h.h.hhhh')
fade(-4, -3, 2, 8)
MEL1 = ['E5 . . G5 . . B5 . A5 . G5 . F#5 . G5 .', 'E5 . . D5 . . G5 . F#5 . E5 . D5 . B4 .', 'C5 . . E5 . . G5 . C6 . B5 . A5 . G5 .', 'F#5 . . A5 . . D6 . C6 . B5 . A5 . F#5 .']
MEL2 = ['B5 . . A5 . . G5 . F#5 . . . E5 . F#5 .', 'G5 . . F#5 . . E5 . D5 . . . B4 . D5 .', 'E5 . . D5 . . C5 . E5 . G5 . C6 . B5 .', 'A5 . F#5 . D5 . F#5 . A5 . D6 . F#6 . D6 .']
# 10-17: the cube
for b in range(10, 18):
    c = ['Em', 'Em', 'C', 'D'][(b - 10) % 4]
    bassline(b, c, GAL, 'saw'); arps(b, c, '0.-0.-0.-.0.-.0.' if b % 2 else '0.-0.-0.-.0.0.-.', 2)
    if b >= 14: line(s, 'b', B(b), MEL1[b - 14], lead, 'lead')
    drums(s, B(b), FOUR if b % 4 != 1 else FOUR2)
# 18-25: it changes its shape on every bar: stabs
for b in range(18, 26):
    c = ['Em', 'G', 'Am', 'B'][(b - 18) % 4]
    bassline(b, c, SYN, 'oct'); arps(b, c, '0--.0--.0--.0-0-', 1); line(s, 'b', B(b) + 60, ['B5 . A5 G5 -', 'D6 . B5 G5 -', 'C6 . A5 E5 -', 'B5 . F#5 D#5 -'][(b - 18) % 4], lead, 'pluck')
    drums(s, B(b), 'k..hs..hk.k.s.oh' if b < 25 else 'k.s.k.s.ssssssss')
# 26-33: the board: a chain of sixteenths
RUN = ['E5 B4 G4 E5 B4 G4 E5 B4 F#5 B4 G4 F#5 G5 B4 F#5 E5', 'D5 B4 G4 D5 B4 G4 D5 G5 B5 G5 D5 B5 A5 G5 D5 B4', 'C5 A4 E4 C5 A4 E4 C5 E5 A5 E5 C5 A5 G5 E5 C5 A4', 'D#5 B4 F#4 D#5 B4 F#4 D#5 F#5 B5 F#5 D#5 B5 A5 F#5 D#5 B4']
for b in range(26, 34):
    c = ['Em', 'G', 'Am', 'B'][(b - 26) % 4]
    bassline(b, c, SYN2, 'saw'); line(s, 'b', B(b), RUN[(b - 26) % 4], lead, 'pluck')
    drums(s, B(b), 'k...s...k.k.s...' if b < 30 else ('k.o.s.o.k.k.s.o.' if b < 33 else 'k.s.k.s.ssksssks'))
# 34-41: the gem
for b in range(34, 42):
    c = ['C', 'D', 'Em', 'G', 'C', 'D', 'B', 'B'][b - 34]
    bassline(b, c, ROLL, 'saw'); line(s, 'b', B(b), (MEL2 if b < 38 else MEL1)[[2, 3, 0, 1][(b - 34) % 4]] if b < 40 else 'D#5 . F#5 . B5 . A5 . F#5 . D#5 . B4 . . .', lead, 'lead')
    drums(s, B(b), 'k.h.s.h.k.h.s.o.' if b != 41 else 'k.h.s.h.sksksskk')
# 42-49: glass: the drums leave
for b in range(42, 50):
    c = ['Am', 'Am', 'C', 'C', 'G', 'G', 'D', 'B'][b - 42]
    bassline(b, c, '0.......1.......' if b < 46 else '0...0...0...0...', 'deep')
    n = CH[c]; a = [n[k] for k in (0, 1, 2, 3, 2, 1, 2, 3)]
    line(s, 'b', B(b), ' '.join(f'{x} .' for x in a), lead, 'bell')
    if b >= 46: drums(s, B(b), 'k...r...k...r...')
# 50-57: the ribbon: half the speed, then all of it
for b in range(50, 58):
    c = ['Em', 'D', 'C', 'B', 'Em', 'D', 'C', 'B'][b - 50]
    bassline(b, c, '0.....0...1...0.' if b < 54 else '0.0.0.1.0.0.1.0.', 'oct')
    line(s, 'b', B(b), ['G5 . . . . . F#5 . E5 . . . B4 . . .', 'F#5 . . . . . E5 . D5 . . . A4 . . .', 'E5 . . . . . D5 . C5 . . . G4 . C5 .', 'D#5 . . . . . F#5 . B5 . . . A5 . F#5 .'][(b - 50) % 4], lead, 'lead')
    drums(s, B(b), 'k.......s.......' if b < 54 else ('k...s...k.k.s...' if b < 57 else 'k.k.k.k.ssssssss'))
# 58-65: two solids in each other
for b in range(58, 66):
    c = ['Em', 'C', 'Am', 'B'][(b - 58) % 4]
    bassline(b, c, SYN2, 'saw'); arps(b, c, '0.0.-.0.0.-.0.0.', 1, 12 if b >= 62 else 0)
    if b >= 62: line(s, 'b', B(b), ['E6 . B5 . G5 . B5 . E6 . D6 . B5 . G5 .', 'E6 . C6 . G5 . C6 . E6 . D6 . C6 . G5 .', 'E6 . C6 . A5 . C6 . E6 . F#6 . G6 . E6 .', 'F#6 . D#6 . B5 . D#6 . F#6 . A5 . B5 . D#6 .'][b - 62], lead, 'echo')
    drums(s, B(b), 'k.hhs.h.kkh.s.hh' if b < 65 else 'k.h.s.s.s.ssssss')
# 66-77: six letters
for b in range(66, 78):
    c = ['Em', 'G', 'D', 'C', 'Em', 'G', 'D', 'B', 'C', 'D', 'Em', 'B'][b - 66]
    bassline(b, c, GAL if b % 2 else ROLL, 'oct')
    m = (MEL1[0], 'D6 . . B5 . . G5 . B5 . A5 . G5 . D5 .', 'A5 . . F#5 . . D5 . F#5 . A5 . D6 . A5 .', 'G5 . . E5 . . C5 . E5 . G5 . C6 . G5 .')[(b - 66) % 4] if b < 74 else MEL2[[2, 3, 0][b - 74]] if b < 77 else 'B5 . D#6 . F#6 . B5 . D#6 . F#6 . A6 . F#6 .'
    line(s, 'b', B(b), m, lead, 'lead'); drums(s, B(b), FOUR if b % 4 != 1 else FOUR2)
# 78-93: the name; it loops here
for b in range(78, 94):
    c = ['Em', 'C', 'G', 'D', 'Em', 'C', 'Am', 'B'][(b - 78) % 8]
    bassline(b, c, SYN if b < 86 else GAL, 'saw')
    if b < 86: arps(b, c, '0.0.-0.0.-0.0.0.', 2); line(s, 'b', B(b), ['B5 . . . . . G5 . . . . . F#5 . G5 .', 'E5 . . . . . G5 . . . . . C6 . B5 .', 'D6 . . . . . B5 . . . . . A5 . G5 .', 'A5 . . . . . F#5 . . . . . D5 . F#5 .', 'B5 . . . . . E6 . . . . . D6 . B5 .', 'C6 . . . . . G5 . . . . . E5 . G5 .', 'A5 . . . . . C6 . . . . . E6 . C6 .', 'B5 . . . . . D#6 . . . . . F#6 . D#6 .'][b - 78], lead, 'lead')
    else: line(s, 'b', B(b), ['E5 . . G5 . . B5 . A5 . G5 . F#5 . G5 .', 'C5 . . E5 . . G5 . C6 . B5 . A5 . G5 .', 'D5 . . G5 . . B5 . D6 . C6 . B5 . G5 .', 'F#5 . . A5 . . D6 . C6 . B5 . A5 . F#5 .', 'B5 . . A5 . . G5 . F#5 . . . E5 . F#5 .', 'E5 . . D5 . . C5 . E5 . G5 . C6 . B5 .', 'A5 . E5 . C5 . E5 . A5 . C6 . E6 . C6 .', 'B5 . D#6 . F#6 . B5 . D#6 . F#6 . B6 . . .'][b - 86], lead, 'echo')
    drums(s, B(b), ('k.h.s.h.k.k.s.hh' if b % 4 != 1 else 'k.h.s.h.k.k.s.ss'))
LOOP = 78 + OPEN


def pack():
    # a table of the register values in use per voice, so a tick is a single byte; a silent voice keeps its pitch register: no click
    def vals(w, on):
        r = []; last = 0
        for x in w:
            if x: last = x[0]
            r.append((last & 255, last >> 8 | ((0x40 if x[1] else on) if x else 0)))
        return r
    row = lambda v: '        .byte ' + ','.join(map(str, v)); cut = lambda w: [tuple(w[i:i + TICKS]) for i in range(0, len(w), TICKS)]
    txt = [f'SONGEND = {BARS}', f'SONGLOOP = {LOOP}']; total = 0; W = []
    for q, w in (('a', vals(s.a, 0x10)), ('b', vals(s.b, 0x20))):
        vt = sorted(set(w)); vi = {v: i for i, v in enumerate(vt)}; assert len(vt) <= 256, (q, len(vt), 'values')
        txt += [f'm_lo{q}:', row([v[0] for v in vt]), f'm_hi{q}:', row([v[1] for v in vt])]; total += 2 * len(vt); W.append([vi[x] for x in w]); print('voice', q, len(vt), 'register values')
    A, BB = W
    bs = cut(BB); SPLIT = min(range(1, BARS), key=lambda k: max(len(set(bs[:k * 16])), len(set(bs[k * 16:]))))
    for name, st in (('a', cut(A)), ('b', cut(BB)), ('v', cut(s.v))):
        n1 = SPLIT * 16; one, two = set(st[:n1]), set(st[n1:]); blocks = sorted(one - two) + sorted(one & two) + sorted(two - one)
        k = len(one - two); ix = {b: i for i, b in enumerate(blocks)}                      # two overlapping halves of up to 256 steps
        assert max(len(one), len(two)) <= 256, (name, len(one), len(two), 'steps')
        bars = [tuple(ix[x] - (k if i >= SPLIT else 0) for x in st[i * 16:i * 16 + 16]) for i in range(BARS)]; pats = sorted(set(bars)); px = {p: i for i, p in enumerate(pats)}
        txt += [f'M_K{name} = {k}', f'm_o{name}:'] + [row([px[b] for b in bars])]
        for h, op in (('l', '<'), ('h', '>')):
            txt += [f'm_p{name}{h}:'] + [f'        .byte {op}(m_p{name}+{i * 16})' for i in range(len(pats))] + [f'm_b{name}{h}:'] + [f'        .byte {op}(m_b{name}+{i * TICKS})' for i in range(len(blocks))]
        txt += [f'm_p{name}:'] + [row(p) for p in pats] + [f'm_b{name}:'] + [row(b) for b in blocks]
        z = len(blocks) * (TICKS + 2) + len(pats) * 18 + BARS; total += z; print(f'voice {name}: {len(one)} + {len(two)}, together {len(blocks)} steps, {len(pats)} bars, {z} bytes')
    txt += [f'M_SPLIT = {SPLIT}']; print(f'song: {BARS} bars, {BARS * 1.6:.0f} s, {total} bytes'); open(os.path.join(OUT, 'song.inc'), 'w').write('\n'.join(txt) + '\n')


if __name__ == '__main__': pack()
