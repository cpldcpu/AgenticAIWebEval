"""GALLERY's music -> ../gen/song.inc. D minor, 125 beats per minute, half-time drums; a step is 6 frames, a bar 96. Before each exhibit a few
bars repeat until the disk has brought the next room ("V_name"), then its own part follows ("R_name" ... "E_name").
Notes count semitones from A2 = 1, the lowest tone the TED can play."""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen')
N = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
note = lambda s: N[s[:-1]] + 12 * int(s[-1]) - 33 + 1
INST = {                                                                  # semitones per frame; None: silent from here; ('L', n): on from place n
 'off': [None], 'bass': [12, 0, 0, ('L', 2)], 'oct': [12, 12, 0, 0, ('L', 0)], 'sub': [0, ('L', 0)], 'stab': [12, 0, 0, 0, None],
 'lead': [12, 0, 0, ('L', 2)], 'bell': [24, 12, 12, 0, 0, 0, 0, 0, 0, 0, 0, 0, None], 'pluck': [12, 0, 0, 0, 0, None], 'tick': [0, 0, None],
 'min': [0, 3, 7, 12, ('L', 0)], 'maj': [0, 4, 7, 12, ('L', 0)], 'mins': [0, 3, 7, 12, 0, 3, 7, None], 'majs': [0, 4, 7, 12, 0, 4, 7, None],
 'm7': [0, 0, 3, 3, 7, 7, 10, 10, ('L', 0)], 'M7': [0, 0, 4, 4, 7, 7, 11, 11, ('L', 0)], 'm7s': [0, 3, 7, 10, 0, 3, 7, 10, None], 'M7s': [0, 4, 7, 11, 0, 4, 7, 11, None],
 'fall': [24, 22, 20, 18, 16, 14, 12, 10, 8, 6, 4, 2, 0, None],
}
reg = lambda f: max(1, min(254, round((1023 - 110840 / max(f, 108.4)) / 4)))
nz = lambda r: round(r / 4)
KICK = [reg(f) for f in (460, 270, 178, 134, 115, 109)]; SN_A = [reg(f) for f in (300, 200)]
SN_B = [nz(r) for r in (985, 950, 965, 940, 970, 975)]; HAT = [nz(1016)]; OHAT = [nz(r) for r in (1016, 1012, 1014, 1010)]; RIM = [reg(1700), reg(850)]; STEP = [nz(900), 1, nz(940)]
WASH = [nz(r) for r in (980, 990, 998, 1004, 1008, 1011, 1013, 1015, 1016, 1017, 1018, 1018, 1019, 1019)]; TOM = [reg(max(110, 300 * .87 ** k)) for k in range(7)]
DUCK = [8, 5, 5, 6, 7]; PIANO = [8, 8, 8, 7, 7, 7, 7, 6, 6, 6, 6, 6, 6, 5, 5, 5, 5, 5, 5, 5, 5, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4]; SWELL = [3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 8]
KEYS = 'kshopvrfwtb'                                                      # b: kick with the piano's volume
DR = {'k': (KICK, None, DUCK), 's': (SN_A, SN_B, None), 'h': (None, HAT, None), 'o': (None, OHAT, None), 'p': (None, None, PIANO), 'v': (None, None, SWELL), 'r': (None, RIM, None), 'f': (None, STEP, None), 'w': (None, WASH, None), 't': (TOM, None, None), 'b': (KICK, None, PIANO)}
pats, order, names = {}, [], {}


def pat(kind, text):
    if kind == 'd': v = [KEYS.index(c) + 1 if c in KEYS else 0 for c in text]
    else:
        v = []
        for w in text.split():
            if w == '.': v.append(0)
            elif w == '-': v.append(127)
            elif w[0] == '*': v.append(note(w[1:]) + 128)
            elif w.lstrip('+-').isdigit(): v.append(int(w) + 1)
            else: v.append(note(w))
    assert len(v) == 16, (kind, text, len(v)); return pats.setdefault(tuple(v), len(pats))


def bar(a, ta, ia, b, ib, ic, d): order.append((pat('n', a), note(ta) - 1, list(INST).index(ia), pat('n', b), list(INST).index(ib), list(INST).index(ic), pat('d', d)))
def seq(n, bass, ia, mel, ib, dr, roots, arps='pluck', d=None):
    at = lambda l, k: l[k % len(l)] if isinstance(l, (list, tuple)) else l
    for k in range(n): bar(at(bass, k), at(roots, k), at(ia, k), at(mel, k), at(ib, k), at(arps, k), d if d and k == n - 1 else at(dr, k))
def mark(s): names[s] = len(order)


R = '. . . . . . . . . . . . . . . .'; Q = '- . . . . . . . . . . . . . . .'
HOLD = '0 . . . . . . . . . . . . . . .'; TWO = '0 . . . . . . . . . 7 . 12 . 7 .'; WALK = '0 . . . . . 0 . . . 7 . . . 10 .'; PULSE = '0 . . 0 . . 0 . . . 0 . 7 . 5 .'
RUN = '0 . 0 12 . 0 . 0 10 . 0 . 7 . 5 3'; RUNM = '0 . 0 12 . 0 . 0 7 . 0 . 7 . 4 2'; EIG = '0 . 12 . 0 . 12 . 0 . 12 . 0 . 7 .'; OFFB = '. . 0 . . . 0 . . . 0 . . . 0 .'
P1 = ('D3', 'A#2', 'F3', 'C3'); A1 = ('m7s', 'M7s', 'M7s', 'majs'); H1 = ('m7', 'M7', 'M7', 'maj'); P2 = ('G3', 'D3', 'A#2', 'A2'); A2 = ('m7s', 'm7s', 'M7s', 'majs'); H2 = ('m7', 'm7', 'M7', 'maj')
NONE = '................'; PN = 'p.......p.......'; HALF = 'b.......s.......'; HALFH = 'b.h.h.h.s.h.h.hh'; HALF2 = 'b.h.h.k.s.h.k.o.'; BEAT = 'k.h.s.h.k.h.s.h.'; BEAT2 = 'k.hhs.h.k.k.s.oh'; DRIVE = 'k.h.s.hkk.h.s.hh'; FILL = 'k...s...s.t.t.ss'; WASHB = 'w.......p.......'
# steps in an empty hall: what is heard while the label is read
V1 = 'f.....r.p.....r.'; V2 = 'f.....r.p...r.r.'
def vamp(name, roots, ch, mel): mark('V_' + name); seq(2, HOLD, 'sub', mel, 'bell', [V1, V2], roots, ch)
def room(name): mark('R_' + name)
def done(name): mark('E_' + name)


# the theme: five notes that climb and turn back
T1 = ['*D4 . A5 . D5 . F5 . E5 . . . C5 . D5 .', '*A#3 . A5 . D5 . F5 . G5 . . . F5 . D5 .', '*F4 . C6 . F5 . A5 . G5 . . . E5 . F5 .', '*C4 . G5 . E5 . C5 . D5 . . . E5 . G5 .']
T2 = ['*G4 . A#5 . G5 . D5 . F5 . . . G5 . A#5 .', '*D4 . A5 . F5 . D5 . E5 . . . F5 . A5 .', '*A#3 . D6 . A#5 . F5 . A5 . . . G5 . F5 .', '*A3 . C#6 . A5 . E5 . G5 . . . F5 . E5 .']
L1 = ['A5 . . . . . F5 . D5 . . . E5 . F5 .', 'G5 . . . . . F5 . D5 . . . . . . .', 'C6 . . . . . A5 . F5 . . . G5 . A5 .', 'G5 . . . . . E5 . C5 . . . . . E5 .']
L2 = ['D6 . . . A#5 . . . G5 . . . A5 . A#5 .', 'A5 . . . F5 . . . D5 . . . E5 . F5 .', 'D6 . . . C6 . A#5 . A5 . . . F5 . . .', 'E5 . . . . . G5 . C#6 . . . E6 . . .']
AR = ['D4 A4 F5 A5 E5 A4 F5 C6 D4 A4 F5 A5 E5 C5 A4 C5', 'A#3 F4 D5 A5 F5 D5 F4 D5 A#3 F4 D5 A5 G5 D5 F4 D5', 'F4 C5 A5 C6 G5 C5 A5 E6 F4 C5 A5 C6 G5 E5 C5 E5', 'C4 G4 E5 G5 D5 G4 E5 C6 C4 G4 E5 G5 D5 C5 G4 E5']
AR2 = ['G4 D5 A#5 D6 A5 D5 A#5 F6 G4 D5 A#5 D6 A5 G5 D5 A#4', 'D4 A4 F5 D6 E5 A4 F5 C6 D4 A4 F5 A5 E5 D5 A4 F4', 'A#3 F4 D5 A#5 A5 D5 F5 D6 A#3 F4 D5 A#5 A5 F5 D5 F4', 'A3 E4 C#5 A5 G5 C#5 E5 C#6 A3 E4 C#5 G5 A5 E5 G5 C#6']
S1 = ['*D4 . . A5 *D4 . F5 . *D4 . . E5 *C4 . D5 .', '*A#3 . . F5 *A#3 . D5 . *A#3 . . G5 *A#3 . F5 .', '*F4 . . A5 *F4 . C6 . *F4 . . G5 *F4 . E5 .', '*C4 . . E5 *C4 . G5 . *C4 . . D5 *C4 . E5 .']
S2 = ['*G4 . . D6 *G4 . A#5 . *G4 . . A5 *G4 . G5 .', '*D4 . . A5 *D4 . F5 . *D4 . . E5 *D4 . D5 .', '*A#3 . . D6 *A#3 . F5 . *A#3 . . A5 *A#3 . G5 .', '*A3 . . C#6 *A3 . E5 . *A3 . . G5 *A3 . E5 .']

vamp('ENT', ('D3', 'D3'), 'm7s', [Q, 'D5 . . . . . . . . . A5 . . . . .'])
room('ENT'); seq(4, HOLD, 'sub', T1, 'bell', PN, P1, A1); seq(4, TWO, 'bass', T1, 'pluck', [HALF, HALF, HALF, HALFH], P1, A1); done('ENT')
vamp('DRUM', ('D3', 'D3'), 'm7s', ['*D4 . . . . . . . A5 . . . . . . .', '*D4 . . . . . . . E5 . . . F5 . . .'])
room('DRUM'); seq(4, WALK, 'bass', S1, 'pluck', HALFH, P1, A1); seq(4, WALK, 'bass', S2, 'pluck', [HALFH, HALF2], P2, A2, FILL); done('DRUM')
vamp('FLIP', ('D3', 'A#2'), ('m7s', 'M7s'), ['*D4 . . . . . . . F5 . . . . . . .', '*A#3 . . . . . . . D5 . . . F5 . . .'])
room('FLIP'); seq(4, TWO, 'sub', L1, 'lead', HALF, P1); seq(2, TWO, 'sub', L2, 'lead', HALFH, P2); seq(2, TWO, 'sub', L2[2:], 'lead', HALFH, P2[2:]); done('FLIP')
vamp('MIRR', ('D3', 'D3'), 'm7s', ['*D4 . . . . . . . A5 . . . . . . .', '*D4 . . . . . . . E5 . . . F5 . . .'])
room('MIRR'); seq(4, TWO, 'sub', L2, 'lead', HALF, P2); seq(4, TWO, 'bass', L1, 'lead', HALFH, P1); done('MIRR')
vamp('DOTS', ('D3', 'C3'), ('m7s', 'majs'), ['*D4 . . . . . D5 . . . A5 . . . . .', '*C4 . . . . . E5 . . . G5 . . . . .'])
room('DOTS'); seq(4, OFFB, 'pluck', AR, 'pluck', [PN, PN, HALFH, HALFH], P1); seq(4, PULSE, 'bass', AR2, 'pluck', [HALFH, HALF2], P2); done('DOTS')
vamp('WIRE', ('D3', 'D3'), 'm7s', ['*D4 . . . . . . . A5 . . . . . . .', '*D4 . . . . . . . E5 . . . F5 . . .'])
room('WIRE'); seq(8, EIG, 'bass', AR, 'pluck', [BEAT, BEAT, BEAT, BEAT2], P1, 'pluck', FILL); done('WIRE')
vamp('FILL', ('G3', 'D3'), 'm7s', ['*G4 . . . . . D6 . . . A#5 . . . . .', '*D4 . . . . . A5 . . . F5 . . . . .'])
room('FILL'); seq(4, RUN, 'bass', S2, 'pluck', DRIVE, P2, A2); seq(4, RUN, 'bass', L2, 'lead', [DRIVE, BEAT2], P2, 'pluck', FILL); done('FILL')
vamp('TEX', ('D3', 'D3'), 'm7s', ['*D4 . . . . . . . A5 . . . . . . .', '*D4 . . . . . . . E5 . . . F5 . . .'])
room('TEX'); seq(4, RUNM, 'oct', T1, 'pluck', [DRIVE, BEAT2], P1, A1); seq(4, RUNM, 'oct', L1, 'lead', [DRIVE, BEAT2], P1, 'pluck', FILL); done('TEX')
vamp('TWIST', ('D3', 'C3'), ('m7s', 'majs'), ['*D4 . . . . . D5 . . . A5 . . . . .', '*C4 . . . . . E5 . . . G5 . . . . .'])
room('TWIST'); seq(4, EIG, 'oct', AR, 'pluck', BEAT, P1); seq(4, EIG, 'oct', AR2, 'pluck', BEAT2, P2, 'pluck', FILL); done('TWIST')
vamp('PAINT', ('A#2', 'C3'), ('M7s', 'majs'), ['*A#3 . . . . . D5 . . . F5 . . . . .', '*C4 . . . . . E5 . . . G5 . . . . .'])
room('PAINT'); seq(4, HOLD, 'sub', H1 and ['*D4 . . . . . . . A5 . . . F5 . . .', '*A#3 . . . . . . . D5 . . . A5 . . .', '*F4 . . . . . . . C6 . . . A5 . . .', '*C4 . . . . . . . G5 . . . E5 . . .'], 'bell', WASHB, P1, H1); done('PAINT')
vamp('FLOOR', ('G3', 'A2'), ('m7s', 'majs'), ['*G4 . . . . . D6 . . . A#5 . . . . .', '*A3 . . . . . C#5 . . . E5 . . . . .'])
room('FLOOR'); seq(4, RUN, 'bass', S1, 'pluck', DRIVE, P1, A1); seq(4, RUN, 'bass', L1, 'lead', [DRIVE, BEAT2], P1); seq(4, RUN, 'oct', L2, 'lead', [DRIVE, BEAT2], P2, 'pluck', FILL); done('FLOOR')
vamp('EXIT', ('D3', 'A#2'), ('m7s', 'M7s'), ['*D4 . . . . . . . F5 . . . . . . .', '*A#3 . . . . . . . D5 . . . F5 . . .'])
room('EXIT'); seq(4, TWO, 'bass', T1, 'pluck', HALF, P1, A1); seq(4, TWO, 'bass', T2, 'pluck', HALFH, P2, A2); seq(4, HOLD, 'sub', T1, 'bell', PN, P1, A1); done('EXIT')


def pack():
    by = lambda n, v: f'{n}: .byte ' + ','.join(map(str, v)); t = [f'SONGEND = {len(order)}', f'SONGLOOP = {names["R_EXIT"]}']
    vs = [names[k] for k in names if k[0] == 'V']; ve = [names['R' + k[1:]] for k in names if k[0] == 'V']; t += [by('v_s', vs), by('v_e', ve + [255])]
    for k, n in enumerate(('o_a', 'o_ta', 'o_ia', 'o_b', 'o_ib', 'o_ic', 'o_d')): t.append(by(n, [o[k] for o in order]))
    ps = list(pats); t += ['p_lo: .byte ' + ','.join(f'<(p_d+{i * 16})' for i in range(len(ps))), 'p_hi: .byte ' + ','.join(f'>(p_d+{i * 16})' for i in range(len(ps))), 'p_d:'] + ['        .byte ' + ','.join(map(str, p)) for p in ps]
    d = [128]; pos = []
    for k, q in INST.items():
        base = len(d); pos.append(base)
        for v in q: d += [128] if v is None else ([129, base + v[1]] if isinstance(v, tuple) else [v & 255])
    assert len(d) < 256; t += [by('i_pos', pos), by('inst', d)]
    r, vol, da, db, dv = [0], [0], [0], [0], [0]; seen = {}
    for c in KEYS:
        a, b, v = DR[c]
        for lst, x, st, end in ((da, a, r, 0), (db, b, r, 0), (dv, v, vol, 128)):
            if not x: lst.append(0); continue
            k = (id(st), tuple(x))
            if k not in seen: seen[k] = len(st); st += x + [end]
            lst.append(seen[k])
    assert len(r) < 256 and len(vol) < 256; t += [by('d_a', da), by('d_b', db), by('d_v', dv), by('d_reg', r), by('d_vol', vol)]
    f = [round(1023 - 110840 / (110 * 2 ** ((n - 1) / 12))) if n else 0 for n in range(80)]; t += [by('f_lo', [x & 255 for x in f]), by('f_hi', [x >> 8 for x in f])]
    open(os.path.join(OUT, 'song.inc'), 'w').write('\n'.join(t) + '\n'); open(os.path.join(OUT, 'bars.inc'), 'w').write('\n'.join(f'{k} = {v}' for k, v in names.items()) + '\n')
    print(f'song: {len(order)} bars, {len(order) * 96 / 49.86:.0f} s without repeats, {len(ps)} patterns, about {len(order) * 7 + len(ps) * 18 + len(d) + len(r) + len(vol) + 200} bytes')


if __name__ == '__main__': pack()
