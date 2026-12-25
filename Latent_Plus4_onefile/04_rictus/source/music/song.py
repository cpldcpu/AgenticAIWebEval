"""RICTUS's music -> ../gen/song.inc. 125 beats per minute, a crooked fairground in D minor; a step is 6 frames or 12 ticks, a bar 96 frames.
Notes count semitones from A2 = 1, the lowest tone the TED can play."""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen')
N = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
note = lambda s: N[s[:-1]] + 12 * int(s[-1]) - 33 + 1                    # A2 = 1
LOOP = 'L'
INST = {                                                                  # semitones per tick; None: silent from here; ('L', n): on from place n
 'off': [None], 'saw': [12, 12, 0, 0, 0, 0, 12, 0, 0, 0, (LOOP, 6)], 'deep': [12, 0, 0, (LOOP, 2)], 'oct': [24, 12, 12, 0, 0, 0, 0, 0, 0, (LOOP, 3)],
 'stab': [12, 0, 0, 0, 0, 0, 0, 0, 0, None], 'wob': [0, 0, 0, 0, 0, 0, 12, 12, 12, 12, 12, 12, (LOOP, 0)],
 'lead': [12, 12, 0, 0, (LOOP, 3)], 'bell': [24, 12, 0, 0, 12, 0, 0, 0, 0, 0, 0, 0, 0, 0, None], 'pluck': [12, 0, 0, 0, 0, 0, 0, 0, 0, None], 'tick': [0, 0, 0, None],
 'min': [0, 0, 3, 3, 7, 7, 12, 12, (LOOP, 0)], 'maj': [0, 0, 4, 4, 7, 7, 12, 12, (LOOP, 0)], 'mins': [0, 3, 7, 12, 0, 3, 7, 12, None], 'majs': [0, 4, 7, 12, 0, 4, 7, 12, None],
 'sus': [0, 0, 5, 5, 7, 7, 12, 12, (LOOP, 0)], 'fall': [24, 23, 22, 21, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0, None], 'drop': [12, 7, 12, 0, 7, 0, (LOOP, 0)],
}
reg = lambda f: max(1, min(254, round((1023 - 110840 / max(f, 108.4)) / 4)))
nz = lambda r: round(r / 4)
KICK = [reg(f) for f in (520, 390, 300, 238, 194, 163, 141, 126, 118, 113, 110, 109)]; SN_A = [reg(f) for f in (330, 250, 205, 180)]
SN_B = [nz(r) for r in (985, 930, 968, 900, 955, 925, 960, 940, 972, 960, 980, 970)]; HAT = [nz(1016), nz(1012)]; OHAT = [nz(r) for r in (1016, 1010, 1014, 1008, 1013, 1010, 1015, 1012)]
CLAP = [nz(990), 1, nz(985), 1, nz(988), nz(975), nz(985), nz(970), nz(980), nz(976)]; TOM = [reg(max(110, 330 * .93 ** k)) for k in range(12)]; TOM2 = [reg(max(110, 220 * .94 ** k)) for k in range(12)]
SEA = [nz(r) for r in (900, 920, 936, 948, 960, 968, 976, 982, 988, 992, 996, 1000, 1002, 1004, 1006, 1008, 1010, 1011, 1012, 1013, 1014, 1015, 1016, 1016, 1017, 1018, 1018, 1019, 1019, 1020)]
SMP = {'k': 1, 's': 2, 'c': 2, 'A': 3, 'O': 4}
DR = {'k': (None, None, None), 's': (None, None, None), 'A': (None, None, None), 'O': (None, None, None), 'c': (None, None, None), 'h': (None, HAT, None), 'o': (None, OHAT, None), 't': (TOM, None, None), 'T': (TOM2, None, None), 'w': (None, SEA, None)}
pats, order = {}, []


def pat(kind, text):
    if kind == 'd': v = ['.kscohtTwAO'.index(c) if c in '.kscohtTwAO' else 0 for c in text.replace('-', '.')]
    else:
        v = []
        for w in text.split():
            if w == '.': v.append(0)
            elif w == '-': v.append(127)
            elif w[0] == '*': v.append(note(w[1:]) + 128)
            elif w.lstrip('+-').isdigit(): v.append(int(w) + 1)            # an interval above the root
            else: v.append(note(w))
    assert len(v) == 16, (kind, text, len(v)); return pats.setdefault(tuple(v), len(pats))


def bar(a, ta, ia, b, ib, ic, d, tb=0): order.append((pat('n', a), note(ta) - 1, list(INST).index(ia), pat('n', b), tb, list(INST).index(ib), list(INST).index(ic), pat('d', d)))


# the steps of a bar of 16; intervals above the root for the bass
SKANK = '0 . . . 7 . . . 0 . . . 7 . . .'; FUNK = '0 . . 0 . . 12 . 0 . 3 . 5 . 6 7'; FUNK2 = '0 . . 0 . . 12 . 10 . . 7 . 5 3 .'; CREEP = '0 . . . . . 1 . 0 . . . . . 6 .'; EIGHT = '0 . 0 . 0 . 0 . 0 . 0 . 0 . 0 .'
GALL = '0 . 0 0 7 . 0 0 0 . 0 0 7 . 6 5'; ROAR = '0 0 . 0 0 . 0 . 0 0 . 0 12 . 6 1'; HOLD = '0 . . . . . . . . . . . . . . .'; SLOW = '0 . . . . . . . 7 . . . . . . .'; OCT = '0 . 12 . 0 . 12 . 0 . 12 . 0 . 12 .'
R = '. . . . . . . . . . . . . . . .'; Q = '- . . . . . . . . . . . . . . .'
K2 = 'k.......k.......'; BEAT = 'k...s...k...s...'; BEATH = 'k.h.s.h.k.h.s.h.'; FNK = 'k.h.s..hh.k.s.h.'; FNK2 = 'k.hks.h..kk.s.oh'; FIL = 'k.s.k.s.stTss.ss'; ROLL = 's...s...s.s.ssss'; HALF = 'k.......s.......'; HALF2 = 'k.....k.s....h.h'
def seq(n, bass, ia, mel, ib, dr, roots, arps=None, d=None):
    """n bars: lists are walked through and repeated; the last bar takes the drums d"""
    at = lambda l, k: l[k % len(l)] if isinstance(l, (list, tuple)) else l
    for k in range(n): bar(at(bass, k), at(roots, k), ia, at(mel, k), at(ib, k), at(arps, k) if arps else 'bell', d if d and k == n - 1 else at(dr, k))
# 0-15: the mask. Out of the dark: a musical box that does not know its key; it laughs; then the fairground starts
bar(HOLD, 'D3', 'wob', Q, 'bell', 'bell', 'O.....O.........'); bar(R, 'D3', 'wob', 'A5 . . G#5 . . A5 . . . F5 . . . C#5 .', 'bell', 'bell', '................')
bar(HOLD, 'A#2', 'wob', 'D5 . . . . . . . A5 . G#5 . F5 . C#5 .', 'bell', 'bell', 'O...............'); bar(HOLD, 'A2', 'wob', 'E5 . . . . . . . . . . . . . . .', 'fall', 'bell', 'A.A.A.A.A.A.A.A.')
WZ = ['*D4 . A5 . *D4 . F5 . *D4 . A5 G#5 *D4 . F5 .', '*D4 . A5 . *D4 . D6 . *D4 . C#6 . *A4 . A5 .', '*G4 . A#5 . *G4 . G5 . *G4 . A#5 A5 *G4 . D5 .', '*A4 . G5 . *A4 . E5 . *A4 . C#5 . *A4 . E5 .']
RD = ('D3', 'D3', 'G3', 'A2'); AD = ('mins', 'mins', 'mins', 'majs')
seq(3, SKANK, 'deep', WZ, 'pluck', [K2, BEAT, BEAT], RD, AD); bar(SKANK, 'A2', 'deep', WZ[3], 'pluck', 'majs', 'k...s...A.A.A.A.')
seq(4, [FUNK, FUNK2], 'saw', WZ, 'pluck', [FNK, FNK2], RD, AD)
MA = ['D5 . . F5 . . A5 . G#5 . . . A5 . . .', 'D6 . . C#6 . . A5 . F5 . . . E5 . D5 .']
seq(2, [FUNK, FUNK2], 'saw', MA, 'lead', FNK, ('D3', 'A#2')); bar(FUNK, 'G3', 'saw', 'G5 . . A#5 . . D6 . C#6 . . . A#5 . . .', 'lead', 'bell', 'A.A.A.A.A.A.A.A.'); bar(HOLD, 'A2', 'wob', 'A5 . . . . . . . . . . . . . . .', 'lead', 'bell', ROLL)
# 16-21: the column: the bass turns, a high line winds with it
TW = ['D5 F5 A5 D6 A5 F5 D5 F5 G#5 D6 G#5 F5 D5 F5 A5 D6', 'D5 F5 A#5 D6 A#5 F5 D5 F5 A5 D6 A5 F5 E5 G5 A5 C#6']
TW2 = ['D5 G5 A#5 D6 A#5 G5 D5 G5 A#5 D6 A#5 G5 F5 G5 A#5 D6', 'C#5 E5 A5 C#6 A5 E5 C#5 E5 G5 C#6 G5 E5 C#5 E5 A5 E6']
def wind(up=0, last=ROLL): seq(6, [OCT, OCT, GALL], 'oct' if up else 'deep', [TW[0], TW[1], TW2[0], TW2[1], TW[0], TW2[1]], 'pluck', [K2, BEAT, BEATH, BEATH, BEATH, BEATH] if up < 2 else [BEATH, FNK2], ('D3', 'A#2', 'G3', 'A2', 'D3', 'A2'), None, last)
wind()
# 22-29: the name
NM = ['D6 . . . . . A5 . . . F5 . . . A5 .', 'A#5 . . . . . A5 . . . G5 . F5 . E5 .', 'G5 . . . . . A#5 . . . D6 . . . A#5 .', 'A5 . . . . . C#6 . . . E6 . . . . .']
seq(8, [FUNK, FUNK2], 'saw', NM, 'lead', [FNK, FNK, FNK, FNK2], ('D3', 'A#2', 'G3', 'A2'), None, FIL)
wind(1)
# 36-47: the weeping one: half as fast, long notes that sink
WP = ['A5 . . . . . . . G#5 . . . G5 . . .', 'F5 . . . . . . . E5 . . . D5 . . .', 'A#5 . . . . . . . A5 . . . G5 . . .', 'C#6 . . . . . . . A5 . . . . . . .']
WB = ['*D4 . . . F5 . A5 . *D4 . . . D5 . F5 .', '*A#3 . . . F5 . D5 . *A#3 . . . D5 . A#4 .', '*G3 . . . A#4 . D5 . *G3 . . . G5 . D5 .', '*A3 . . . C#5 . E5 . *A3 . . . G5 . E5 .']
RW = ('D3', 'A#2', 'G3', 'A2')
seq(4, SLOW, 'deep', WP, 'lead', ['O...............', '................', HALF, HALF], RW); seq(3, SLOW, 'deep', WB, 'bell', [HALF, HALF2], RW, ('min', 'maj', 'min')); bar(SLOW, 'A2', 'deep', WB[3], 'bell', 'maj', 'O.O.O.O.O.......')
seq(3, [SLOW, CREEP], 'wob', WP, 'lead', HALF2, RW); bar(HOLD, 'A2', 'wob', 'C#6 . . . A5 . . . G5 . . . E5 . . .', 'fall', 'bell', ROLL)
wind(1)
# 54-67: the roaring one: everything at once, on the wrong notes
RG = ['*D4 . *D4 . . *D4 . *D4 . *D4 . . G#5 . A5 .', '*D4 . *D4 . . *D4 . *D4 . *D4 . . D6 . C#6 .', '*F4 . *F4 . . *F4 . *F4 . *F4 . . B5 . C6 .', '*E4 . *E4 . . *E4 . *E4 . *C#5 . . E6 . D6 .']
RG2 = ['A5 . G#5 A5 . D6 . A5 G#5 . F5 . D5 . F5 G#5', 'A5 . G#5 A5 . F6 . D6 C#6 . A5 . F5 . E5 D5', 'C6 . B5 C6 . F6 . C6 B5 . G#5 . F5 . G#5 B5', 'C#6 . A5 C#6 . E6 . C#6 A5 . G5 . E5 . C#5 E5']
RR = ('D3', 'D3', 'F3', 'A2'); AR = ('mins', 'mins', 'mins', 'majs')
bar(HOLD, 'D3', 'drop', 'D6 . . . . . . . . . . . . . . .', 'fall', 'bell', 'k...O...O...O...'); bar(HOLD, 'D3', 'drop', Q, 'fall', 'bell', 'O...O...O.O.ssss')
seq(2, ROAR, 'saw', RG, 'lead', [BEATH, FNK2], RR, AR); bar(ROAR, 'F3', 'saw', RG[2], 'lead', 'mins', 'A.A.A.A.A.A.A.A.'); bar(ROAR, 'A2', 'saw', RG[3], 'lead', 'majs', FNK2)
seq(3, ROAR, 'saw', RG2, 'lead', FNK2, RR); bar(ROAR, 'A2', 'saw', RG2[3], 'lead', 'bell', 'O.O.O.O.A.A.A.A.')
seq(2, ROAR, 'saw', RG2, 'lead', FNK2, RR); bar(HOLD, 'F3', 'drop', 'C6 . . . . . . . B5 . . . . . . .', 'fall', 'bell', 'O...O...O...O...'); bar(HOLD, 'A2', 'drop', 'E6 . . . . . . . . . . . . . . .', 'fall', 'bell', FIL)
wind(2)
# 74-: the group. The fairground plays on, and laughs now and then
seq(2, [FUNK, FUNK2], 'saw', NM, 'lead', FNK, RW)
LOOPBAR = len(order)
seq(3, SKANK, 'deep', WZ, 'pluck', BEAT, RD, AD); bar(SKANK, 'A2', 'deep', WZ[3], 'pluck', 'majs', 'k...s...k.k.A.A.')
seq(8, [FUNK, FUNK2], 'saw', MA + NM[2:], 'lead', [FNK, FNK, FNK, FNK2], RW); seq(4, SLOW, 'deep', WB, 'bell', [HALF, HALF2], RW, ('min', 'maj', 'min', 'maj'), 'k...s...O.O.O.O.')


def pack():
    by = lambda n, v: f'{n}: .byte ' + ','.join(map(str, v)); t = [f'SONGEND = {len(order)}', f'SONGLOOP = {LOOPBAR}']
    for k, n in enumerate(('o_a', 'o_ta', 'o_ia', 'o_b', 'o_tb', 'o_ib', 'o_ic', 'o_d')): t.append(by(n, [o[k] for o in order]))
    ps = list(pats); t += ['p_lo: .byte ' + ','.join(f'<(p_d+{i * 16})' for i in range(len(ps))), 'p_hi: .byte ' + ','.join(f'>(p_d+{i * 16})' for i in range(len(ps))), 'p_d:'] + ['        .byte ' + ','.join(map(str, p)) for p in ps]
    d = [128]; pos = []
    for k, q in INST.items():
        base = len(d); pos.append(base)
        for v in q: d += [128] if v is None else ([129, base + v[1]] if isinstance(v, tuple) else [v & 255])
    assert len(d) < 256; t += [by('i_pos', pos), by('inst', d)]
    r, vol, da, db, dv = [0], [0], [0], [0], [0]
    for c in 'kscohtTwAO':
        a, b, v = DR[c]
        for lst, x in ((da, a), (db, b)):
            lst.append(len(r) if x else 0)
            if x: r += x + [0]
        dv.append(len(vol) if v else 0)
        if v: vol += v + [128]
    assert len(r) < 256; t += [by('d_a', da), by('d_b', db), by('d_v', dv), by('d_s', [0] + [SMP.get(c, 0) for c in 'kscohtTwAO']), by('d_reg', r), by('d_vol', vol)]
    f = [round(1023 - 110840 / (110 * 2 ** ((n - 1) / 12))) if n else 0 for n in range(80)]; t += [by('f_lo', [x & 255 for x in f]), by('f_hi', [x >> 8 for x in f])]
    open(os.path.join(OUT, 'song.inc'), 'w').write('\n'.join(t).replace('d_a:', '        .segment "CODE2"       ; the rest fits beside the program\nd_a:', 1) + '\n'); print(f'song: {len(order)} bars, {len(order) * 96 / 49.86:.0f} s, {len(ps)} patterns, about {len(order) * 8 + len(ps) * 18 + len(d) + len(r) + 200} bytes; loop from bar {LOOPBAR}')


if __name__ == '__main__': pack()
