"""The waltz of BETWEEN US. 3/4, 12 rows per bar, 5 frames per row = 150 quarters a minute. Writes gen_song.inc."""
import re
N = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def nn(s):                                                   # C4 = middle C = 48
    m = re.fullmatch(r'([A-G])([#b]?)(\d)', s); return N[m[1]] + (m[2] == '#') - (m[2] == 'b') + 12 * int(m[3])
BARS = 128
# ---------------------------------------------------------------- instruments: AD, SR, pulse, pulse speed, vibrato delay, vibrato shift, wave table
R = lambda n: n                                              # relative note
AB = lambda n: 0x80 | n                                      # absolute note
def arp(w, *o): return [(w, x) for x in o for _ in (0, 1)] + ['loop0']
INS = dict(
    bass=(0x09, 0x68, 0x60, 2, 0, 0, [(0x41, 12), (0x41, 0), 'loop1']),
    maj=(0x07, 0x22, 0x50, 1, 0, 0, arp(0x41, 0, 4, 7)), min=(0x07, 0x22, 0x50, 1, 0, 0, arp(0x41, 0, 3, 7)),
    maj1=(0x07, 0x22, 0x50, 1, 0, 0, arp(0x41, 0, 3, 8)), min1=(0x07, 0x22, 0x50, 1, 0, 0, arp(0x41, 0, 4, 9)),
    maj2=(0x07, 0x22, 0x50, 1, 0, 0, arp(0x41, 0, 5, 9)), min2=(0x07, 0x22, 0x50, 1, 0, 0, arp(0x41, 0, 5, 8)),
    lead=(0x18, 0xA9, 0x40, 3, 14, 3, [(0x41, 0), 'loop0']),
    soft=(0x39, 0x89, 0x80, 1, 16, 3, [(0x11, 0), 'loop0']),
    box=(0x09, 0x09, 0x80, 0, 0, 0, [(0x41, 12), (0x11, 12), (0x11, 0), 'loop2']),
    kick=(0x07, 0x00, 0x80, 0, 0, 0, [(0x81, AB(70)), (0x41, AB(34)), (0x41, AB(28)), (0x11, AB(22)), (0x11, AB(17)), (0x10, AB(12)), 'loop5']),
    brush=(0x04, 0x00, 0x80, 0, 0, 0, [(0x81, AB(84)), (0x81, AB(80)), (0x80, AB(86)), 'loop2']),
    snare=(0x06, 0x00, 0x80, 0, 0, 0, [(0x41, AB(44)), (0x81, AB(76)), (0x81, AB(80)), (0x80, AB(82)), 'loop3']),
    hat=(0x02, 0x00, 0x80, 0, 0, 0, [(0x81, AB(94)), (0x80, AB(94)), 'loop1']),
    pluck=(0x06, 0x00, 0x30, 4, 0, 0, [(0x41, 0), 'loop0']),
    voice=(0x12, 0xC4, 0x30, 9, 0, 0, [(0x41, 3), (0x41, 1), (0x41, 0), (0x41, 0), (0x41, 1), (0x41, 0), 'loop2']),
    voiceup=(0x12, 0xC4, 0x30, 9, 0, 0, [(0x41, 0), (0x41, 0), (0x41, 1), (0x41, 2), (0x41, 3), (0x41, 5), (0x41, 6), (0x41, 7), 'loop7']),
    drone=(0xA0, 0xFA, 0x40, 1, 0, 0, [(0x41, 0), 'loop0']),
    click=(0x03, 0x00, 0x80, 0, 0, 0, [(0x81, AB(60)), (0x41, AB(20)), (0x80, AB(40)), 'loop2']),
    fall=(0x0B, 0x00, 0x80, 0, 0, 0, [(0x41, x) for x in range(12, 0, -1) for _ in (0, 1)] + [(0x11, 0), 'loop24']),
    glit=(0x08, 0xAB, 0x40, 2, 0, 0, arp(0x41, 0, 4, 7, 12, 16, 19, 24, 19, 16, 12, 7, 4)),
    swell=(0x90, 0xF9, 0x30, 2, 8, 3, [(0x21, 0), 'loop0']))
IN = list(INS)
V = [{}, {}, {}]                                             # row -> (note or None, instrument, tie)
CUT = {}
def put(v, row, note, ins=None, tie=False): V[v][row] = (nn(note) if isinstance(note, str) else note, ins, tie)
def off(v, row): V[v].setdefault(row, (None, None, False))
def line(v, bar, ins, text, tr=0):                           # "A4:4 D5:4 F5:4 | ..." ; - = rest, ~ = tied
    r = bar * 12
    for tok in text.replace('|', ' ').split():
        n, d = tok.split(':'); tie = n[0] == '~'; n = n.lstrip('~')
        put(v, r, None if n == '-' else nn(n) + tr, ins, tie); r += int(d)
    return r // 12
# chord name -> bass note, second bass note, (root of the stab, shape)
CH = {'Dm': ('D2', 'A1', 'D4', 'min'), 'Gm': ('G1', 'D2', 'D4', 'min2'), 'C': ('C2', 'G1', 'C4', 'maj'), 'F': ('F1', 'C2', 'C4', 'maj2'), 'Bb': ('Bb1', 'F1', 'D4', 'maj1'),
      'A': ('A1', 'E2', 'C#4', 'maj1'), 'Am': ('A1', 'E2', 'C4', 'min1'), 'D': ('D2', 'A1', 'D4', 'maj'), 'G': ('G1', 'D2', 'D4', 'maj2'), 'Em': ('E2', 'B1', 'E4', 'min')}
TONES = {'Dm': 'D F A', 'Gm': 'D G Bb', 'C': 'E G C', 'F': 'F A C', 'Bb': 'D F Bb', 'A': 'C# E A', 'Am': 'C E A', 'D': 'D F# A', 'G': 'D G B', 'Em': 'E G B'}
def oompah(bar, chords, stabs=True, alt=True):
    last = None
    for i, c in enumerate(chords.split()):
        b, b2, r, s = CH[c]; x = (bar + i) * 12
        put(1, x, b2 if (c == last and alt) else b, 'bass'); last = c if last != c else None
        if stabs:
            for k in (4, 8): put(1, x + k, r, s); off(1, x + k + 3)
def runs(bar, chords, drums=True, octv=5):
    for i, c in enumerate(chords.split()):
        x = (bar + i) * 12; t = [nn(n + str(octv)) for n in TONES[c].split()]
        t = [t[0], t[1] if t[1] > t[0] else t[1] + 12, t[2] if t[2] > t[0] else t[2] + 12]
        seq = [t[0], t[1], t[2], t[0] + 12, t[2], t[1]] if (i & 1) == 0 else [t[0] + 12, t[2], t[1], t[0], t[1], t[2]]
        for k in range(6): put(2, x + 2 * k, seq[k], 'pluck')
        if drums:
            put(2, x, 'C4', 'kick'); put(2, x + 4, 'C4', 'brush'); put(2, x + 8, 'C4', 'snare')
            if i % 4 == 3: put(2, x + 10, 'C4', 'snare'); put(2, x + 11, 'C4', 'brush')
def brushes(bar, n):
    for i in range(n):
        x = (bar + i) * 12; put(2, x + 4, 'C4', 'brush'); put(2, x + 8, 'C4', 'brush')
        if i % 4 == 3: put(2, x + 10, 'C4', 'hat')
A_CH = 'Dm Dm Gm Gm C C F F Bb Bb Gm Gm A A Dm A'
A_ME = ('A4:4 D5:4 F5:4 | E5:6 D5:2 A4:4 | Bb4:4 D5:4 G5:4 | F5:6 E5:2 D5:4 | E5:4 C5:4 E5:4 | G5:6 F5:2 E5:4 | F5:8 C5:4 | A4:4 C5:4 F5:4 |'
        'Bb5:6 A5:2 G5:4 | F5:4 D5:4 Bb4:4 | A5:6 G5:2 F5:4 | D5:4 Bb4:4 G4:4 | A4:4 C#5:4 E5:4 | G5:6 F5:2 E5:4 | D5:8 A4:4 | A4:2 C#5:2 E5:2 A5:2 G5:2 E5:2')
B_CH = 'F C Dm Am Bb F Gm A F C Dm Am Bb A Dm Dm'
B_ME = ('A5:6 G5:2 F5:4 | G5:6 F5:2 E5:4 | F5:6 E5:2 D5:4 | E5:8 C5:4 | D5:4 F5:4 Bb5:4 | A5:6 C6:2 A5:4 | Bb5:4 A5:4 G5:4 | A5:8 E5:2 C#5:2 |'
        'A5:2 C6:2 A5:2 G5:2 F5:4 | G5:2 C6:2 G5:2 F5:2 E5:4 | F5:2 A5:2 F5:2 E5:2 D5:4 | E5:2 A5:2 E5:2 D5:2 C5:4 | D5:2 F5:2 Bb5:4 D6:4 | C#6:4 A5:4 E5:4 | D5:12 | - :12').replace('- :12', '-:12')
# ---------------------------------------------------------------- the piece
# 0-7: dark; the wheel starts
line(1, 0, 'drone', 'D2:96'); CUT[0] = (0x20, 1); CUT[3 * 12] = (0x48, 1)
line(0, 0, 'box', '-:12 | A4:4 D5:4 F5:4 | E5:12 | -:12 | A4:4 D5:4 F5:4 | A5:12 | G5:6 F5:2 E5:4 | C#5:12')
for b in range(4, 8): put(2, b * 12, 'C4', 'kick'); off(2, b * 12 + 3)
# 8-23: theme A, light
CUT[8 * 12] = (0x58, 4); oompah(8, A_CH); line(0, 8, 'soft', A_ME); brushes(8, 16)
for b in range(16, 24): put(2, b * 12, 'C4', 'kick')
# 24-27: it falls over
put(0, 24 * 12, 'A5', 'fall'); off(0, 24 * 12 + 10); put(1, 24 * 12, 'A2', 'fall'); off(1, 24 * 12 + 11); put(2, 24 * 12 + 10, 'C4', 'kick')
off(2, 24 * 12 + 1); off(2, 25 * 12)
line(0, 26, 'box', 'E5:4 -:4 C#5:4 | A4:4 E5:4 A5:4'); put(1, 26 * 12, 'A1', 'bass'); put(1, 27 * 12, 'A1', 'bass'); put(1, 27 * 12 + 4, 'C#4', 'maj1'); put(1, 27 * 12 + 8, 'C#4', 'maj1')
for k in (0, 4, 6, 8, 9, 10, 11): put(2, 27 * 12 + k, 'C4', 'snare' if k > 4 else 'brush')
# 28-59: theme B twice, everything
CUT[28 * 12] = (0x80, 3); CUT[44 * 12] = (0xA8, 2)
for b0 in (28, 44):
    oompah(b0, B_CH); line(0, b0, 'lead', B_ME); runs(b0, B_CH)
line(0, 43, 'lead', 'D5:2 E5:2 F5:2 G5:2 A5:2 B5:2')
# 60-67: the finished vase
CUT[60 * 12] = (0x50, 3); oompah(60, 'Dm Dm Gm Gm A A Dm Dm'); brushes(60, 6)
line(0, 60, 'soft', 'A4:4 D5:4 F5:4 | E5:6 D5:2 A4:4 | Bb4:4 D5:4 G5:4 | F5:6 E5:2 D5:4 | C#5:4 E5:4 G5:4 | F5:6 E5:2 C#5:4 | D5:12 | -:12')
off(2, 66 * 12)
# 68-71: the light goes out
put(0, 68 * 12, 'C4', 'click'); off(0, 68 * 12 + 2); off(2, 68 * 12); CUT[68 * 12] = (0x18, 6); line(1, 68, 'drone', 'D2:48')
# 72-103: they talk; the notes of the dialogue come from story.py (speak)
def tick_(bar, n, chords):
    for i, c in enumerate((chords.split() * n)[:n]):
        x = (bar + i) * 12; b, b2, r, s = CH[c]
        put(1, x, b, 'bass'); off(1, x + 3); put(2, x + 4, 'C4', 'hat'); put(2, x + 8, 'C4', 'hat')
        if i % 2: put(1, x + 8, r, s); off(1, x + 10)
CUT[72 * 12] = (0x40, 2); tick_(72, 32, 'Dm Dm Gm Gm A A Dm Dm')
# 104-111: closer
CUT[104 * 12] = (0x90, 1); oompah(104, 'Bb Bb C C Gm Gm A A'); runs(104, 'Bb Bb C C Gm Gm A A', drums=False)
line(0, 104, 'swell', 'F4:12 | Bb4:12 | G4:12 | C5:12 | Bb4:12 | D5:12 | C#5:12 | E5:12')
# 112-115: the kiss
line(0, 112, 'glit', 'D4:42'); off(0, 112 * 12 + 42); line(1, 112, 'bass', 'D2:48'); line(2, 112, 'glit', 'F#4:40'); off(2, 112 * 12 + 40)
# 116-127: the small vase, D major
CUT[116 * 12] = (0x50, 2); oompah(116, 'D D G G A A D D'); brushes(116, 7)
line(0, 116, 'box', 'A4:4 D5:4 F#5:4 | E5:6 D5:2 A4:4 | B4:4 D5:4 G5:4 | F#5:6 E5:2 D5:4 | C#5:4 E5:4 A5:4 | G5:6 F#5:2 E5:4 | D5:8 A4:4 | F#4:4 A4:4 D5:4')
oompah(124, 'G A D'); line(0, 124, 'box', 'B4:4 D5:4 G5:4 | A5:6 G5:2 E5:4 | D5:24'); off(1, 126 * 12 + 11); line(2, 126, 'box', 'F#5:4 A5:4 D6:16'); off(2, 124 * 12)


def speak(row, syl):                                         # syllables: (note, rows, instrument) on voices 1 and 3, a third or a fourth apart
    for r in range(row, row + sum(d for _, d, _ in syl)): V[0].pop(r, None); V[2].pop(r, None)
    for note, d, ins in syl:
        n = nn(note); put(0, row, n, ins); put(2, row, n - 12 if ins == 'voice' else n - 5, ins); row += d
    off(0, row); off(2, row)


def compile_():
    out = ['; generated by gen/gen.py from gen/song.py', '        .segment "MUSIC"']
    size = 0
    for v in range(3):
        rows = sorted(V[v]); b = []; ln = ins = None
        cuts = sorted(CUT.items()) if v == 1 else []
        if not rows or rows[0] != 0: rows = [0] + rows; V[v][0] = (None, None, False)
        for i, r in enumerate(rows):
            end = rows[i + 1] if i + 1 < len(rows) else BARS * 12
            note, I, tie = V[v][r]; d = end - r; firstpart = True
            while d > 0:
                k = min(d, 63)
                for at, (goal, st) in list(cuts):
                    if at <= r: b += [0xE0, goal, st]; cuts.remove((at, (goal, st)))
                if k != ln: b.append(0x80 | k); ln = k
                if note is None: b.append(0x60)
                else:
                    if I and I != ins: b.append(0xC0 | IN.index(I)); ins = I
                    if tie or not firstpart: b.append(0x61)
                    assert 0 <= note < 96, note
                    b.append(note)
                d -= k; r += k; firstpart = False
        b.append(0xFF); size += len(b)
        out += [f'str{v}:'] + ['        .byte ' + ','.join(map(str, b[i:i + 32])) for i in range(0, len(b), 32)]
    wt = []; start = []
    for n in IN:
        base = len(wt); start.append(base)
        for e in INS[n][6]: wt.append((0xFF, base + int(e[4:])) if isinstance(e, str) else e)
    assert len(wt) < 256
    by = lambda name, vals: out.append(f'{name}: .byte ' + ','.join(str(x) for x in vals))
    by('strlo', [f'<str{v}' for v in range(3)]); by('strhi', [f'>str{v}' for v in range(3)])
    by('wtwave', [w for w, _ in wt]); by('wtnote', [n for _, n in wt]); by('iwave', start)
    for j, name in enumerate(('iad', 'isr', 'ipul', 'ipspd', 'ivdel', 'ivib')): by(name, [INS[n][j] for n in IN])
    fr = [min(65535, round(440 * 2 ** ((n - 57) / 12) * 2 ** 24 / 985248)) for n in range(130)]
    by('freqlo', [f & 255 for f in fr]); by('freqhi', [f >> 8 for f in fr])
    print('song:', size, 'bytes of notes,', len(wt), 'wave table steps')
    return '\n'.join(out) + '\n'
