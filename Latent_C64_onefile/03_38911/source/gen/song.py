"""The tune of the town. 6/8, 12 rows per bar, 6 frames per row. Three voices are three musicians: fiddle, accordion, tuba."""
import re
N = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def nn(s): m = re.fullmatch(r'([A-G])([#b]?)(\d)', s); return N[m[1]] + (m[2] == '#') - (m[2] == 'b') + 12 * int(m[3])
BAR = 12; BARS = 32
INS = dict(                                                  # AD, SR, pulse, pulse speed, vibrato delay, vibrato shift, wave table
    fiddle=(0x48, 0xD8, 0x40, 2, 12, 3, [(0x21, 0), 'loop0']),
    solo=(0x39, 0x58, 0x58, 3, 14, 3, [(0x41, 0), 'loop0']),
    maj=(0x16, 0xA4, 0x60, 1, 0, 0, [(0x41, x) for x in (0, 0, 4, 4, 7, 7)] + ['loop0']), min=(0x16, 0xA4, 0x60, 1, 0, 0, [(0x41, x) for x in (0, 0, 3, 3, 7, 7)] + ['loop0']),
    maj1=(0x16, 0xA4, 0x60, 1, 0, 0, [(0x41, x) for x in (0, 0, 3, 3, 8, 8)] + ['loop0']), min1=(0x16, 0xA4, 0x60, 1, 0, 0, [(0x41, x) for x in (0, 0, 4, 4, 9, 9)] + ['loop0']),
    maj2=(0x16, 0xA4, 0x60, 1, 0, 0, [(0x41, x) for x in (0, 0, 5, 5, 9, 9)] + ['loop0']), min2=(0x16, 0xA4, 0x60, 1, 0, 0, [(0x41, x) for x in (0, 0, 5, 5, 8, 8)] + ['loop0']),
    tuba=(0x28, 0xD6, 0x80, 0, 0, 0, [(0x41, 12), (0x11, 0), (0x11, 0), (0x11, 0), 'loop1']),
    box=(0x0A, 0x0A, 0x80, 0, 0, 0, [(0x41, 12), (0x11, 12), (0x11, 0), 'loop2']))
IN = list(INS); V = [{}, {}, {}]; CUT = {0: (0xB0, 4), 18 * BAR: (0xD0, 1)}
def put(v, r, note, ins=None, tie=False): V[v][r] = (nn(note) if isinstance(note, str) else note, ins, tie)
def off(v, r): V[v].setdefault(r, (None, None, False))
def line(v, bar, ins, text, tr=0):
    r = bar * BAR
    for tok in text.replace('|', ' ').split():
        n, d = tok.split(':'); tie = n[0] == '~'; n = n.lstrip('~'); put(v, r, None if n == '-' else nn(n) + tr, ins, tie); r += int(d)
    return r
# chord: tuba note, fifth, lowest note of the accordion, shape, tones
CH = {'G': ('G1', 'D2', 'D4', 'maj2'), 'Em': ('E2', 'B1', 'E4', 'min'), 'C': ('C2', 'G1', 'E4', 'maj1'), 'D': ('D2', 'A1', 'D4', 'maj'), 'B7': ('B1', 'F#2', 'D#4', 'maj1'), 'Am': ('A1', 'E2', 'E4', 'min2'), 'A7': ('A1', 'E2', 'E4', 'maj2'), 'G/B': ('B1', 'D2', 'D4', 'maj2')}
TONES = {'G': 'G B D', 'Em': 'E G B', 'C': 'C E G', 'D': 'D F# A C', 'B7': 'B D# F# A', 'Am': 'A C E', 'A7': 'A C# E G', 'G/B': 'G B D'}
A1 = 'B4:4 D5:2 G5:4 F#5:2 | E5:6 B4:6 | C5:4 E5:2 A5:4 G5:2 | F#5:6 D5:6 | G5:4 D5:2 B5:4 A5:2 | A5:2 G5:2 F#5:2 D#5:6 | E5:4 F#5:2 G5:4 E5:2 | A5:6 F#5:4 D5:2 |'
A2 = 'B4:4 D5:2 G5:4 F#5:2 | E5:6 G5:6 | C6:4 B5:2 A5:4 G5:2 | F#5:4 A5:2 D6:6 | B5:4 G5:2 E5:4 G5:2 | A5:4 C6:2 F#5:4 A5:2 | G5:12 | -:6 D5:2 E5:2 F#5:2 |'
BB = 'G5:6 E5:4 G5:2 | D5:6 B4:6 | C5:4 E5:2 A5:4 C6:2 | B5:6 G5:6 | E5:4 G5:2 C6:4 B5:2 | B5:4 A5:2 G5:4 D5:2 | C#5:4 E5:2 A5:4 G5:2 | F#5:4 A5:2 C6:6 |'
CO = 'B5:4 D5:2 G5:4 F#5:2 | E5:4 G5:2 C6:4 B5:2 | A5:6 F#5:4 D5:2 | G5:12 | ~G5:6 -:6'
C_A1 = 'G Em C D G B7 C D'; C_A2 = 'G Em C D G Am G D'; C_B = 'C G Am Em C G A7 D'; C_CO = 'G C D G G'
HALF = {}
def tuba(bar, chords, soft=False):
    for i, c in enumerate(chords.split()):
        a, b, *_ = CH[c]; x = (bar + i) * BAR; put(2, x, a, 'tuba'); off(2, x + 4)
        if not soft: put(2, x + 6, b, 'tuba'); off(2, x + 10)
def accordion(bar, chords, soft=False):
    for i, c in enumerate(chords.split()):
        _, _, n, s = CH[c]; x = (bar + i) * BAR
        for k in ((2, 8) if soft else (2, 4, 8, 10)): put(1, x + k, n, s); off(1, x + k + (4 if soft else 1))
# 0-3 the melody alone, then the fiddle is joined by the accordion and the tuba
line(0, 0, 'box', '-:12 | -:6 D5:2 E5:2 F#5:2'); line(0, 2, 'solo', A1); line(0, 10, 'fiddle', A2); line(0, 18, 'fiddle', BB); line(0, 26, 'fiddle', CO)
accordion(6, 'G B7 C D', True); accordion(10, C_A2); accordion(18, C_B); accordion(26, C_CO[:7]); tuba(10, C_A2, True); tuba(18, C_B); tuba(26, C_CO)
off(1, 30 * BAR); off(2, 31 * BAR)


LOOP = 10 * BAR                                              # the tune goes back to here for as long as there is something left of it
LAST = [(None, 2, 0), ('D5', 2, 0), ('E5', 2, 0), ('F#5', 2, 0), ('B4', 4, 0), ('D5', 2, 0), ('G5', 4, 0), ('F#5', 2, 0), ('E5', 18, 0), (None, 60, 0)]
def compile_(base):
    """The notes lie in the memory that is forgotten. Returns the tables, the bytes, and where each voice and each note is."""
    data = []; at = []; notes = {0: [], 1: [], 2: []}; loops = []
    for v in range(3):
        for r in (0, LOOP): V[v].setdefault(r, (None, None, False))
        cuts = sorted(CUT.items()) if v == 1 else []; rows = sorted(V[v]); b = []; ln = ins = None; loop = 0; org = base + len(data); at.append(org)
        for i, r in enumerate(rows):
            end = rows[i + 1] if i + 1 < len(rows) else BARS * BAR; note, I, tie = V[v][r]; d = end - r; part = 0
            if r == LOOP: loop = org + len(b); ln = ins = None
            while d > 0:
                k = min(d, 63)
                for c, (goal, st) in list(cuts):
                    if c <= r: b += [0xE0, goal, st]; cuts.remove((c, (goal, st)))
                if k != ln: b.append(0x80 | k); ln = k
                if note is None: b.append(0x60)
                else:
                    if I and I != ins: b.append(0xC0 | IN.index(I)); ins = I
                    if tie or part: b.append(0x61)
                    notes[v].append((r, org + len(b))); b.append(note)
                d -= k; r += k; part = 1
        b += [0xE1, loop & 255, loop >> 8]; data += b
    at.append(base + len(data)); b = [0xC0 | IN.index('box')]
    for n, k, _ in LAST: b += [0x80 | k, 0x60 if n is None else nn(n)]
    data += b + [0xFF]
    out = ['; generated by gen/build.py from gen/song.py']; wt = []; start = []
    for n in IN:
        q = len(wt); start.append(q)
        for e in INS[n][6]: wt.append((0xFF, q + int(e[4:])) if isinstance(e, str) else e)
    by = lambda name, v: out.append(f'{name}: .byte ' + ','.join(str(x) for x in v))
    by('strlo', [x & 255 for x in at]); by('strhi', [x >> 8 for x in at]); by('wtwave', [w for w, _ in wt]); by('wtnote', [n for _, n in wt]); by('iwave', start)
    for j, name in enumerate(('iad', 'isr', 'ipul', 'ipspd', 'ivdel', 'ivib')): by(name, [INS[n][j] for n in IN])
    fr = [min(65535, round(440 * 2 ** ((n - 57) / 12) * 2 ** 24 / 985248)) for n in range(110)]; by('freqlo', [f & 255 for f in fr]); by('freqhi', [f >> 8 for f in fr])
    return '\n'.join(out) + '\n', data, at, notes


if __name__ == '__main__':                                   # long notes that rub against the chord
    ch = {}
    for bar, t in ((2, C_A1), (10, C_A2), (18, C_B), (26, C_CO)):
        for i, x in enumerate(t.split()): ch[bar + i] = x
    rows = sorted(V[0])
    for a, b in zip(rows, rows[1:]):
        n = V[0][a][0]
        if n is None or a // 12 not in ch: continue
        T = [nn(x + '4') % 12 for x in TONES[ch[a // 12]].split()]
        if n % 12 not in T and b - a >= 4: print('bar', a // 12, 'row', a % 12, ch[a // 12], 'note', n % 12, 'rows', b - a)
