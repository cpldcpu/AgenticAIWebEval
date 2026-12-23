"""The music of OUTSIDE. 4/4, 16 rows per bar, 6 frames per row = 125 beats a minute. It starts with one voice in the middle; the floor brings
the bass, the ceiling the high register, the sides the rest. Writes gen_song.inc for music.s."""
import re
N = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def nn(s): m = re.fullmatch(r'([A-G])([#b]?)(\d)', s); return N[m[1]] + (m[2] == '#') - (m[2] == 'b') + 12 * int(m[3])   # C4 = 48
BARS = 80; BAR = 16
AB = lambda n: 0x80 | n                                      # absolute note in a wave table
def arp(w, *o, d=2): return [(w, x) for x in o for _ in range(d)] + ['loop0']
INS = dict(                                                  # AD, SR, pulse, pulse speed, vibrato delay, vibrato shift, wave table
    step=(0x08, 0x00, 0x80, 0, 0, 0, [(0x41, 0), (0x11, 0), 'loop1']),
    voice=(0x09, 0x26, 0x50, 2, 12, 3, [(0x41, 0), 'loop0']),
    bass=(0x09, 0x58, 0x70, 2, 0, 0, [(0x41, 12), (0x41, 0), 'loop1']),
    sub=(0x1A, 0xA9, 0x60, 1, 0, 0, [(0x41, 0), 'loop0']),
    bell=(0x0A, 0x0A, 0x80, 0, 0, 0, [(0x41, 12), (0x11, 12), (0x11, 0), 'loop2']),
    lead=(0x18, 0xA8, 0x38, 3, 14, 3, [(0x41, 0), 'loop0']),
    pluck=(0x06, 0x00, 0x28, 4, 0, 0, [(0x41, 0), 'loop0']),
    maj=(0x08, 0x33, 0x50, 1, 0, 0, arp(0x41, 0, 4, 7)), min=(0x08, 0x33, 0x50, 1, 0, 0, arp(0x41, 0, 3, 7)),
    pad=(0x98, 0xAA, 0x40, 1, 0, 0, arp(0x41, 0, 4, 7, 11, d=3)), padm=(0x98, 0xAA, 0x40, 1, 0, 0, arp(0x41, 0, 3, 7, 10, d=3)),
    kick=(0x07, 0x00, 0x80, 0, 0, 0, [(0x81, AB(70)), (0x41, AB(36)), (0x41, AB(29)), (0x11, AB(23)), (0x11, AB(18)), (0x10, AB(12)), 'loop5']),
    snare=(0x07, 0x00, 0x80, 0, 0, 0, [(0x41, AB(46)), (0x81, AB(76)), (0x81, AB(81)), (0x81, AB(84)), (0x80, AB(82)), 'loop4']),
    hat=(0x02, 0x00, 0x80, 0, 0, 0, [(0x81, AB(94)), (0x80, AB(94)), 'loop1']),
    thud=(0x08, 0x00, 0x80, 0, 0, 0, [(0x81, AB(50)), (0x41, AB(26)), (0x41, AB(22)), (0x81, AB(40)), (0x11, AB(17)), (0x10, AB(12)), 'loop5']),
    crash=(0x0C, 0x00, 0x80, 0, 0, 0, [(0x81, AB(60 - i // 2)) for i in range(60)] + [(0x80, AB(20)), 'loop60']),
    whoosh=(0x7A, 0x00, 0x80, 0, 0, 0, [(0x81, AB(40 + i // 2)) for i in range(80)] + [(0x80, AB(90)), 'loop80']),
    blip=(0x03, 0x00, 0x80, 0, 0, 0, [(0x41, 0), (0x41, 12), (0x40, 12), 'loop2']),
    water=(0x46, 0x00, 0x80, 0, 0, 0, [(0x81, AB(88)), (0x81, AB(91)), 'loop0']))
IN = list(INS); V = [{}, {}, {}]; CUT = {}; KN = []; BL = []
def knock(row, kind): KN.append((row, kind))
def bell(row, i): BL.append((row, i))
def put(v, r, note, ins, tie=False): V[v][r] = (nn(note) if isinstance(note, str) else note, ins, tie)
def off(v, r): V[v].setdefault(r, (None, None, False))
def line(v, bar, ins, text, tr=0, row=0):
    r = bar * BAR + row
    for tok in text.replace('|', ' ').split():
        n, d = tok.split(':'); tie = n[0] == '~'; n = n.lstrip('~')
        put(v, r, None if n == '-' else nn(n) + tr, ins, tie); r += int(d)
    return r
CH = {'C': ('C2', 'maj', 'C E G'), 'Am': ('A1', 'min', 'A C E'), 'F': ('F1', 'maj', 'F A C'), 'G': ('G1', 'maj', 'G B D'), 'Em': ('E2', 'min', 'E G B'), 'Dm': ('D2', 'min', 'D F A')}
def basswalk(bar, chords):                                   # two octaves, off the beat
    for i, c in enumerate(chords.split()):
        b = nn(CH[c][0]); x = (bar + i) * BAR
        for r, o, d in ((0, 0, 3), (3, 12, 1), (6, 0, 2), (8, 7, 2), (10, 12, 2), (14, 7, 2)): put(1, x + r, b + o, 'bass'); off(1, x + r + d)
def groove(bar, chords, last=False):                         # bass and drums share one voice
    for i, c in enumerate(chords.split()):
        b = nn(CH[c][0]); x = (bar + i) * BAR
        for r, k in ((0, 'kick'), (4, 'snare'), (8, 'kick'), (10, 'kick'), (12, 'snare')): put(1, x + r, 'C4', k)
        for r, o in ((2, 0), (3, 12), (6, 0), (7, 12), (11, 0), (14, 7), (15, 12)): put(1, x + r, b + o, 'bass')
        if i % 4 == 3: put(1, x + 14, 'C4', 'snare'); put(1, x + 15, 'C4', 'snare')
def runs(bar, chords, octv=5, ins='pluck'):
    for i, c in enumerate(chords.split()):
        t = [nn(n + str(octv)) for n in CH[c][2].split()]; t = [t[0]] + [n if n > t[0] else n + 12 for n in t[1:]]; x = (bar + i) * BAR
        for k, j in enumerate((0, 1, 2, 3, 2, 1, 2, 3)): put(2, x + 2 * k, t[0] + 12 if j == 3 else t[j], ins)
def pads(v, bar, chords, octv=4, ins=None):
    for i, c in enumerate(chords.split()): put(v, (bar + i) * BAR, CH[c][2].split()[0] + str(octv), 'pad' if CH[c][1] == 'maj' else 'padm')


# ---- 0-3 the cursor wakes up
for r in (24, 28, 36): put(0, r, {24: 'C5', 28: 'G4', 36: 'E5'}[r], 'blip')
# ---- 4-11 one voice, in the middle
line(0, 4, 'step', 'C4:2 E4:2 G4:2 E4:2 A4:2 G4:2 E4:2 D4:2 | C4:2 E4:2 G4:2 E4:2 A4:4 G4:4 | C4:2 E4:2 G4:2 E4:2 A4:2 B4:2 A4:2 G4:2')
line(0, 7, 'voice', '-:6 E4:4 D4:4 -:2')
line(0, 8, 'step', 'A4:2 G4:2 E4:2 D4:2 C4:2 D4:2 E4:2 G4:2 | A4:2 G4:2 E4:2 D4:2 E4:4 C4:4 | A4:2 G4:2 E4:2 D4:2 C4:2 E4:2 D4:2 G4:2')
line(0, 11, 'voice', '-:6 F4:4 E4:6')
line(0, 12, 'voice', 'C4:4 -:6 C4:4 -:4 D4:4 -:4 E4:4 -:4 F4:4 -:2 F#4:4 -:2 G4:8 -:6')
# ---- 16-25 the floor is gone: the bass
CUT[0] = (0x50, 4); CUT[16 * BAR] = (0x38, 2); CUT[20 * BAR] = (0x58, 1)
line(1, 16, 'sub', 'C1:16 ~C1:12 -:4'); basswalk(18, 'C Am F G C Am F G')
line(0, 18, 'voice', 'E4:6 G4:2 C5:8 | A4:6 G4:2 E4:8 | F4:4 A4:4 C5:4 A4:4 | G4:8 D4:4 F4:4 | E4:4 G4:4 C5:4 B4:4 | A4:8 E4:8 | F4:4 A4:4 G4:4 F4:4 | D4:4 E4:4 G4:8')
for b in range(19, 26): put(2, b * BAR + 8, 'C4', 'water')
# ---- 26-31 the climb
SC = [0, 2, 4, 5, 7, 9, 11]
for k in range(23): put(0, 26 * BAR + 0 + 2 * k, nn('C3') + SC[k % 7] + 12 * (k // 7), 'step'); 
for b in (26, 27, 28): put(1, b * BAR, 'G1', 'bass'); put(1, b * BAR + 8, 'G1', 'bass'); off(1, b * BAR + 4); off(1, b * BAR + 12)
off(0, 28 * BAR + 14); off(1, 29 * BAR)
line(1, 30, 'sub', 'G1:16 ~G1:14 -:2')
# ---- 32-41 the ceiling is gone: the high voice
CUT[32 * BAR] = (0x30, 3)
for i, c in enumerate('C Am F G C Am F G C G'.split()): put(1, (32 + i) * BAR, CH[c][0], 'sub')
pads(0, 33, 'Am F G C Am F G C G')
line(2, 33, 'bell', '-:4 E6:4 C6:4 A5:4 | F5:4 A5:4 C6:4 F6:4 | D6:8 B5:8 | E6:6 D6:2 C6:4 G5:4 | A5:8 C6:4 E6:4 | F6:6 E6:2 C6:4 A5:4 | B5:8 D6:8 | G6:6 E6:2 C6:8 | D6:4 B5:4 G5:8')
# ---- 42-47 the wall
CUT[42 * BAR] = (0x20, 2); CUT[45 * BAR] = (0x60, 2)
line(1, 42, 'sub', 'G1:16 G#1:16 A1:16 A#1:16 B1:16 ~B1:16'); off(0, 42 * BAR); off(2, 42 * BAR)
line(0, 45, 'voice', '-:8 G4:2 A4:2 B4:2 D5:2 | G5:8 -:8')
for r, k in ((0, 0), (2, 0), (4, 0), (6, 0), (8, 1), (9, 0), (10, 1), (11, 0), (12, 1), (13, 1), (14, 1), (15, 1)): put(2, 47 * BAR + r, 'C4', 'snare' if k else 'hat')
line(0, 47, 'lead', 'D5:2 E5:2 F5:2 G5:2 A5:2 B5:2 C6:2 D6:2')
# ---- 48-59 all sides open: everything
CUT[48 * BAR] = (0x90, 6); PR = 'C Am F G C Em F G F G Em Am'
groove(48, PR); runs(48, PR)
line(0, 48, 'lead', 'E5:6 G5:2 C6:8 | A5:6 G5:2 E5:8 | F5:4 A5:4 C6:4 A5:4 | G5:8 D5:4 F5:4 | E5:4 G5:4 C6:4 D6:4 | E6:6 D6:2 B5:8 | C6:4 A5:4 F5:4 A5:4 | G5:6 A5:2 B5:4 D6:4 |'
     'C6:6 A5:2 F5:8 | D6:6 B5:2 G5:8 | B5:6 G5:2 E5:4 G5:4 | A5:12 -:4')
# ---- 60-69 the other windows: bells come from story.py
PR = 'F G C Am F G Em Am F G'; CUT[60 * BAR] = (0x60, 1); basswalk(60, PR); pads(0, 60, PR)
for r in range(58 * BAR, 70 * BAR): V[2].pop(r, None)
off(2, 58 * BAR)
# ---- 70-79 together
CUT[70 * BAR] = (0x48, 1)
for k in range(12):
    c = ('C', 'Am', 'F', 'G', 'C', 'Am', 'F', 'G', 'F', 'G', 'C', 'C')[k]; x = 70 * BAR + 8 * k
    put(1, x, CH[c][0], 'bass'); off(1, x + 6); put(0, x, CH[c][2].split()[0] + '4', CH[c][1]); off(0, x + 4)
line(2, 70, 'bell', 'E5:4 G5:4 C6:4 A5:4 | F5:4 A5:4 G5:4 D6:4 | E6:4 C6:4 A5:4 E5:4 | F5:4 C6:4 B5:4 D6:4 | A5:4 C6:4 D6:4 B5:4 | C6:16')
line(0, 76, 'pad', 'C4:20 -:12'); line(1, 76, 'sub', 'C2:20 -:12'); put(2, 78 * BAR, 'C5', 'blip'); off(2, 78 * BAR + 2)


def finish():
    for r, k in KN:                                          # knocks: against walls, floor, ceiling, door
        v = 2; put(v, r, 'C4', 'thud')
        for q in range(r + 1, r + 3): V[v].pop(q, None)
        off(v, r + 3)
    put(2, 16 * BAR, 'C4', 'crash'); [V[2].pop(r, None) for r in range(16 * BAR + 1, 17 * BAR + 8)]
    put(2, 32 * BAR, 'C4', 'whoosh'); [V[2].pop(r, None) for r in range(32 * BAR + 1, 33 * BAR + 4)]
    for r, i in BL:
        c = 'F G C Am F G Em Am F G'.split()[max(0, min(9, r // BAR - 60))] if r >= 60 * BAR else ('Em', 'Am')[r // BAR - 58]
        t = CH[c][2].split(); put(2, r, t[i % 3] + str(5 + (i % 2)), 'bell'); put(2, r + 4, t[(i + 1) % 3] + '6', 'bell')


def compile_():
    finish(); out = ['; generated by gen/build.py from gen/song.py']; size = 0
    for v in range(3):
        V[v].setdefault(0, (None, None, False)); rows = sorted(V[v]); b = []; ln = ins = None; cuts = sorted(CUT.items()) if v == 1 else []
        rows = sorted(set(rows) | {c for c, _ in cuts})
        for c, _ in cuts:
            if c not in V[v]: V[v][c] = (None, None, False)
        for i, r in enumerate(rows):
            end = rows[i + 1] if i + 1 < len(rows) else BARS * BAR
            note, I, tie = V[v][r]; d = end - r; part = 0
            while d > 0:
                k = min(d, 63)
                for at, (goal, st) in list(cuts):
                    if at <= r: b += [0xE0, goal, st]; cuts.remove((at, (goal, st)))
                if k != ln: b.append(0x80 | k); ln = k
                if note is None: b.append(0x60)
                else:
                    if I and I != ins: b.append(0xC0 | IN.index(I)); ins = I
                    if tie or part: b.append(0x61)
                    assert 0 <= note < 96, note
                    b.append(note)
                d -= k; r += k; part = 1
        b.append(0xFF); size += len(b); out += [f'str{v}:'] + ['        .byte ' + ','.join(map(str, b[i:i + 32])) for i in range(0, len(b), 32)]
    wt = []; start = []
    for n in IN:
        base = len(wt); start.append(base)
        for e in INS[n][6]: wt.append((0xFF, base + int(e[4:])) if isinstance(e, str) else e)
    assert len(wt) < 256, len(wt)
    by = lambda name, v: out.append(f'{name}: .byte ' + ','.join(str(x) for x in v))
    by('strlo', [f'<str{v}' for v in range(3)]); by('strhi', [f'>str{v}' for v in range(3)]); by('wtwave', [w for w, _ in wt]); by('wtnote', [n for _, n in wt]); by('iwave', start)
    for j, name in enumerate(('iad', 'isr', 'ipul', 'ipspd', 'ivdel', 'ivib')): by(name, [INS[n][j] for n in IN])
    fr = [min(65535, round(440 * 2 ** ((n - 57) / 12) * 2 ** 24 / 985248)) for n in range(130)]; by('freqlo', [f & 255 for f in fr]); by('freqhi', [f >> 8 for f in fr])
    print('song:', size, 'bytes of notes,', len(wt), 'wave table steps'); return '\n'.join(out) + '\n'
