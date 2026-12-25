"""The music of FLYBACK: E minor, bars of 32 rows, 5 frames per row (3.19 s). Writes gen/song.inc and gen/bars.inc. The player and its format: player.s."""
import re, os
H = os.path.dirname(os.path.abspath(__file__)); N = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def nn(s): m = re.fullmatch(r'([A-G])([#b]?)(\d)', s); return N[m[1]] + (m[2] == '#') - (m[2] == 'b') + 12 * int(m[3])   # C4 = middle C = 48
# ---- the film: name, bars
PARTS = [('title', 4), ('board', 10), ('filament', 4), ('rays', 2), ('neck', 4), ('bars', 2), ('rubber', 4), ('mask', 3), ('phosphor', 3), ('lines', 8), ('room', 7), ('off', 3)]
START = {}; b = 0
for p, n in PARTS: START[p] = b; b += n
BARS = b
AB = lambda n: 0x80 | n
def arp(w, *o): return [(w, x) for x in o for _ in (0, 1)] + ['loop0']
INS = dict(                                                  # AD, SR, pulse, pulse speed, vibrato delay, vibrato shift, wave table
    bass=(0x09, 0x58, 0x60, 2, 0, 0, [(0x41, 12), (0x21, 0), 'loop1']),
    coil=(0x08, 0xA8, 0x40, 1, 0, 0, [(0x21, 0), 'loop0']),
    drone=(0xA0, 0xFA, 0x40, 1, 0, 0, [(0x41, 0), 'loop0']),
    lead=(0x18, 0xA9, 0x40, 3, 12, 3, [(0x41, 0), 'loop0']),
    soft=(0x39, 0x89, 0x80, 1, 16, 3, [(0x11, 0), 'loop0']),
    glow=(0x5A, 0xA9, 0x30, 1, 0, 0, arp(0x41, 0, 7, 12, 7)),
    maj=(0x06, 0x42, 0x50, 1, 0, 0, arp(0x41, 0, 4, 7)), min=(0x06, 0x42, 0x50, 1, 0, 0, arp(0x41, 0, 3, 7)),
    pluck=(0x06, 0x00, 0x30, 4, 0, 0, [(0x41, 12), (0x41, 0), 'loop1']),
    box=(0x09, 0x09, 0x80, 0, 0, 0, [(0x41, 12), (0x11, 12), (0x11, 0), 'loop2']),
    kick=(0x07, 0x00, 0x80, 0, 0, 0, [(0x81, AB(70)), (0x41, AB(34)), (0x41, AB(28)), (0x11, AB(22)), (0x11, AB(17)), (0x10, AB(12)), 'loop5']),
    snare=(0x08, 0x00, 0x80, 0, 0, 0, [(0x41, AB(46)), (0x81, AB(74)), (0x41, AB(40)), (0x81, AB(80)), (0x80, AB(82)), 'loop4']),
    hat=(0x02, 0x00, 0x80, 0, 0, 0, [(0x81, AB(94)), (0x80, AB(94)), 'loop1']),
    tick=(0x03, 0x00, 0x80, 0, 0, 0, [(0x81, AB(60)), (0x41, AB(20)), (0x80, AB(40)), 'loop2']),
    rise=(0x90, 0xF9, 0x30, 5, 0, 0, [(0x21, x) for x in range(0, 25) for _ in range(3)] + ['loop72']),
    fall=(0x0D, 0x0D, 0x80, 0, 0, 0, [(0x21, x) for x in range(36, 0, -1) for _ in (0, 1)] + [(0x11, 0), 'loop72']),
    crash=(0x0B, 0x00, 0x80, 0, 0, 0, [(0x81, AB(90)), (0x81, AB(84)), (0x81, AB(78)), 'loop2']))
IN = list(INS); V = [{}, {}, {}]; CUT = {}; RES = {}
def put(v, row, note, ins, tie=False): V[v][row] = (nn(note) if isinstance(note, str) else note, ins, tie)
def off(v, row): V[v].setdefault(row, (None, None, False))
def line(v, bar, ins, text, tr=0):                           # "A4:4 D5:4 | ..." ; - = rest, ~ = tied
    r = bar * 32
    for tok in text.replace('|', ' ').split():
        n, d = tok.split(':'); tie = n[0] == '~'; n = n.lstrip('~'); put(v, r, None if n == '-' else nn(n) + tr, ins, tie); r += int(d)
    assert r % 32 == 0, (bar, r); return r // 32
def hold(v, bar, n, note, ins):
    for i in range(n): put(v, (bar + i) * 32, note, ins, i > 0)
CH = {'Em': ('E1', 'E4 G4 B4', 'E4', 'min'), 'C': ('C1', 'E4 G4 C5', 'C4', 'maj'), 'G': ('G1', 'D4 G4 B4', 'G4', 'maj'), 'D': ('D1', 'D4 F#4 A4', 'D4', 'maj'),
      'Am': ('A1', 'E4 A4 C5', 'A4', 'min'), 'B': ('B1', 'D#4 F#4 B4', 'B3', 'maj')}
def bass(bar, chords, ins='bass', hits=((0, 0), (3, 0), (6, 12), (10, 0), (12, 7), (16, 0), (19, 0), (22, 12), (26, 0), (28, 10))):
    for i, c in enumerate(chords.split()):
        x = (bar + i) * 32; r = nn(CH[c][0])
        for k, (h, o) in enumerate(hits): put(1, x + h, r + (11 if o == 10 and c in ('B',) else o), ins); e = hits[k + 1][0] if k + 1 < len(hits) else 32; off(1, x + min(e, h + 3)) if e - h > 3 else 0
DR = {'drive': {0: 'kick', 8: 'snare', 14: 'kick', 16: 'kick', 24: 'snare', 30: 'hat'}, 'half': {0: 'kick', 10: 'kick', 16: 'snare', 26: 'hat', 28: 'kick'}, 'heart': {0: 'kick', 3: 'kick'}, 'none': {}, 'hats': {4: 'hat', 12: 'hat', 20: 'hat', 28: 'hat'}}
def drums(bar, chords, kind, plucks=True, step=2, fill=0, octv=12):
    cs = chords.split()
    for i, c in enumerate(cs):
        x = (bar + i) * 32; t = [nn(n) + octv for n in CH[c][1].split()]; seq = [t[0], t[1], t[2], t[0] + 12, t[2], t[1], t[0], t[2]]
        if plucks:
            for k in range(0, 32, step): put(2, x + k, seq[(k // step) % 8], 'pluck')
        for k, d in DR[kind].items():
            put(2, x + k, 'C4', d)
            if not plucks: off(2, x + k + 3)
        if fill and i % fill == fill - 1:
            for k in (24, 26, 28, 29, 30, 31): put(2, x + k, 'C4', 'snare' if k != 29 else 'kick')
S = START
# ---- title: the coil's tone from the slow beam stays as a drone
hold(1, 0, 4, 'E1', 'drone'); CUT[0] = (0x10, 1); CUT[64] = (0x60, 1)
line(0, 0, 'box', '-:16 B4:6 E5:10 | F#5:16 G5:16 | -:8 E5:8 B4:16 | D5:16 F#5:16')
drums(2, 'Em D', 'hats', step=4); put(2, 3 * 32 + 24, 'C4', 'snare'); put(2, 3 * 32 + 28, 'C4', 'snare'); put(2, 3 * 32 + 30, 'C4', 'snare')
# ---- board: the theme
A_CH = 'Em C G D Em C Am B'
A_ME = ('B4:6 E5:6 F#5:4 G5:12 F#5:4 | E5:10 D5:2 C5:4 D5:12 B4:4 | B4:6 D5:6 G5:4 A5:10 G5:6 | F#5:12 E5:4 D5:12 -:4 |'
        'B4:6 E5:6 F#5:4 G5:12 A5:4 | B5:10 A5:2 G5:4 E5:12 G5:4 | A5:8 G5:4 F#5:4 E5:8 C5:8 | D#5:8 F#5:8 B5:12 -:4')
x = S['board']; CUT[x * 32] = (0x70, 4); bass(x, A_CH + ' C D'); drums(x, A_CH + ' C D', 'drive', fill=4); line(0, x, 'lead', A_ME + ' | G5:4 E5:4 C5:4 E5:4 G5:8 C6:8 | F#5:4 D5:4 A4:4 D5:4 A5:8 D6:8')
CUT[(x + 4) * 32] = (0x98, 2)
# ---- filament: warmth
x = S['filament']; CUT[x * 32] = (0x20, 3); CUT[(x + 1) * 32] = (0x70, 1)
for i, n in enumerate(('E1', 'C1', 'A1', 'B1')): put(1, (x + i) * 32, n, 'drone')
line(0, x, 'soft', 'G5:16 F#5:8 E5:8 | G5:24 E5:8 | A5:16 G5:8 E5:8 | F#5:20 D#5:12'); drums(x, 'Em C Am B', 'heart', plucks=False)
for i in range(4):
    c = 'Em C Am B'.split()[i]; put(2, (x + i) * 32 + 8, CH[c][2], CH[c][3]); put(2, (x + i) * 32 + 16, CH[c][2], CH[c][3]); off(2, (x + i) * 32 + 12); off(2, (x + i) * 32 + 22)
put(2, (x + 3) * 32 + 16, 'B3', 'rise')
# ---- rays: heavy
x = S['rays']; CUT[x * 32] = (0xA0, 8); CUT[x * 32 + 16] = (0x30, 4); CUT[(x + 1) * 32] = (0xA0, 8); CUT[(x + 1) * 32 + 16] = (0x30, 4)
HV = ((0, 0), (4, 0), (6, 12), (14, 0), (16, 0), (20, 7), (22, 10), (28, 0)); bass(x, 'Em C', 'coil', HV); drums(x, 'Em C', 'half'); line(0, x, 'lead', 'E5:12 -:4 B5:8 A5:8 | G5:12 -:4 E5:8 G5:8')
# ---- neck: the other theme
B_ME = 'E5:4 A5:4 C6:8 B5:4 A5:4 E5:8 | G5:4 E5:4 C5:8 E5:4 G5:4 C6:8 | B5:12 G5:4 E5:12 F#5:4 | D#5:8 F#5:8 B5:8 A5:8'
x = S['neck']; CUT[x * 32] = (0x88, 3); bass(x, 'Am C Em B'); drums(x, 'Am C Em B', 'drive', fill=4); line(0, x, 'lead', B_ME)
# ---- bars: they turn; the lead leaves room
x = S['bars']; CUT[x * 32] = (0x50, 6); CUT[(x + 1) * 32] = (0x90, 2); bass(x, 'Em D', 'coil', HV); drums(x, 'Em D', 'half'); line(0, x, 'box', 'E5:6 B5:6 E6:20 | D5:6 A5:6 D6:20')
# ---- rubber: the filter wobbles
x = S['rubber']; bass(x, 'C D Em B', 'coil', HV); drums(x, 'C D Em B', 'drive', fill=4); line(0, x, 'lead', 'E5:10 G5:6 C6:16 | D6:10 C6:6 A5:16 | B5:10 A5:6 G5:16 | F#5:10 A5:6 B5:16')
for k in range(0, 4 * 32, 8): CUT[x * 32 + k] = ((0xB0, 10) if (k // 8) % 2 == 0 else (0x28, 7))
# ---- mask: closer and closer, then nothing
x = S['mask']; CUT[x * 32] = (0x30, 2); CUT[x * 32 + 16] = (0xC0, 1); bass(x, 'Am C', 'coil', tuple((k, 0 if k % 8 else 12) for k in range(0, 32, 2))); line(0, x, 'lead', 'E5:16 A5:16 | G5:16 C6:16')
for k in range(0, 64, 4 if 1 else 2): put(2, x * 32 + k, 'C4', 'kick' if k % 8 == 0 else 'hat')
for k in range(32, 64, 2): put(2, x * 32 + k, 'C4', 'snare')
y = (x + 2) * 32; put(0, y, 'E5', 'fall'); put(1, y, 'E1', 'drone'); put(2, y, 'C4', 'crash'); CUT[y] = (0x18, 3)
# ---- phosphor: three colours, three notes
x = S['phosphor']; CUT[x * 32] = (0x40, 1); hold(1, x, 2, 'E1', 'drone'); put(1, (x + 2) * 32, 'D1', 'drone')
line(0, x, 'box', 'E5:4 G5:4 B5:24 | E5:4 G5:4 C6:24 | D5:4 F#5:4 A5:24'); drums(x, 'Em C D', 'heart', plucks=False)
for i in range(3): [put(2, (x + i) * 32 + k, 'C4', 'tick') for k in (16, 20, 24, 28)]
put(2, (x + 2) * 32 + 8, 'A3', 'rise')
# ---- lines: everything
x = S['lines']; CUT[x * 32] = (0xA8, 6); bass(x, A_CH); drums(x, A_CH, 'drive', fill=4); line(0, x, 'lead', A_ME)
# ---- room: the picture has arrived
x = S['room']; CUT[x * 32] = (0x30, 4); R = 'Em C G D Em C D'
for i, c in enumerate(R.split()):
    put(1, (x + i) * 32, CH[c][0], 'drone'); t = [nn(n) for n in CH[c][1].split()]
    for k, m in enumerate((0, 1, 2, 1, 0, 2, 1, 2)): put(2, (x + i) * 32 + 4 * k, t[m], 'box')
line(0, x, 'soft', 'B4:6 E5:6 F#5:4 G5:12 F#5:4 | E5:10 D5:2 C5:4 D5:12 B4:4 | B4:6 D5:6 G5:4 A5:10 G5:6 | F#5:12 E5:4 D5:12 -:4 | B4:6 E5:6 F#5:4 G5:12 A5:4 | B5:10 A5:2 G5:4 E5:16 | D5:8 F#5:8 A5:16')
# ---- off
x = S['off']; CUT[x * 32] = (0x60, 2); put(1, x * 32, 'E1', 'fall'); put(0, x * 32, 'B4', 'fall'); put(2, x * 32, 'C4', 'tick'); off(2, x * 32 + 4); off(0, x * 32 + 28); off(1, x * 32 + 28)
line(0, x + 1, 'box', '-:16 E5:4 B5:12 | -:32'); off(1, (x + 1) * 32); off(2, (x + 1) * 32)
# ---------------------------------------------------------------- streams: a pattern for each bar, equal bars once
def bar_code(v, b):
    ev = sorted((r, V[v][r]) for r in V[v] if b * 32 <= r < b * 32 + 32); cu = {r: c for r, c in CUT.items() if v == 1 and b * 32 <= r < b * 32 + 32}
    if not ev or ev[0][0] != b * 32: ev = [(b * 32, (None, None, False))] + ev
    if v == 1:                                               # a change of the filter needs an event: split a note with a tie
        rows = [r for r, _ in ev]
        for r in cu:
            if r not in rows: p = max(q for q in rows if q < r); e = dict(ev)[p]; ev.append((r, (e[0], e[1], True) if e[0] is not None else e)); ev.sort(); rows = [q for q, _ in ev]
    out = []; ln = ins = None
    for i, (r, (n, k, tie)) in enumerate(ev):
        L = (ev[i + 1][0] if i + 1 < len(ev) else b * 32 + 32) - r
        if r in cu: out += [0xE0, *cu[r]]
        if L != ln: out.append(0x80 + L); ln = L
        if n is None: out.append(0x60); continue
        if k != ins: out.append(0xC0 + IN.index(k)); ins = k
        out += [0x61, n] if tie else [n]
        assert 0 <= n < 0x60, n
    return tuple(out)
pats = {}; order = []; use = {}
for v in range(3):
    for b in range(BARS): c = bar_code(v, b); use[c] = use.get(c, 0) + 1; order.append((v, b, c))
FR = [min(65535, round(16.35160 * 2 ** (n / 12) * 2 ** 24 / 985248)) for n in range(97)]
o = ['; generated by song.py', 'freqlo: .byte ' + ','.join(str(f & 255) for f in FR), 'freqhi: .byte ' + ','.join(str(f >> 8) for f in FR)]
wt = []; iw = []
for k in IN:
    base = len(wt); iw.append(base)
    for w in INS[k][6]: wt.append((0xFF, base + int(w[4:])) if isinstance(w, str) else w)
assert len(wt) < 256, len(wt); by = lambda l, v: o.append(f'{l}: .byte ' + ','.join(str(int(x)) for x in v))
by('wtwave', [w[0] for w in wt]); by('wtnote', [w[1] for w in wt]); by('iwave', iw)
for l, i in (('iad', 0), ('isr', 1), ('ipul', 2), ('ipspd', 3), ('ivdel', 4), ('ivib', 5)): by(l, [INS[k][i] for k in IN])
body = []; name = {}; size = 0
for v in range(3):
    body.append(f'str{v}:')
    for vv, b, c in order:
        if vv != v: continue
        if use[c] > 1 and len(c) > 3:
            if c not in name: name[c] = f'p{len(name)}'
            body.append(f'        .byte $E1\n        .addr {name[c]}'); size += 3
        else: body.append('        .byte ' + ','.join(map(str, c))); size += len(c)
    body.append('        .byte $60,$FF'); size += 2
for c, n in name.items(): body.append(f'{n}:  .byte ' + ','.join(map(str, c)) + ',$E2'); size += len(c) + 1
o += ['strlo: .lobytes str0,str1,str2', 'strhi: .hibytes str0,str1,str2'] + body
os.makedirs(os.path.join(H, '../gen'), exist_ok=True); open(os.path.join(H, '../gen/song.inc'), 'w').write('\n'.join(o) + '\n')
open(os.path.join(H, '../gen/bars.inc'), 'w').write('\n'.join(f'R_{p} = {START[p] * 32}' for p in START) + f'\nR_end = {BARS * 32}\n')
print(f'song: {BARS} bars, {BARS * 32 * 5 / 50.125:.0f} s, notes {size} bytes, {len(name)} patterns, wave table {len(wt)}'); print(START)
