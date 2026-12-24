"""RIPTIDE's music -> ../gen/song.inc. 125 beats per minute, A minor; a step is 6 frames or 12 ticks, a bar 96 frames.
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
DR = {'k': (KICK, [nz(900)], [6, 6, 6, 6, 5, 5, 6, 6, 7, 7]), 's': (SN_A, SN_B, None), 'c': (None, CLAP, None), 'h': (None, HAT, None), 'o': (None, OHAT, None), 't': (TOM, None, None), 'T': (TOM2, None, None), 'w': (None, SEA, None)}
pats, order = {}, []


def pat(kind, text):
    if kind == 'd': v = ['.kscohtTw'.index(c) if c in '.kscohtTw' else 0 for c in text.replace('-', '.')]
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


# bass lines as intervals above the root
HOLD = '0 . . . . . . . . . . . . . . .'; PULSE = '0 . . . 0 . . . 0 . . . 0 . . .'; EIGHT = '0 . 0 . 0 . 0 . 0 . 0 . 0 . 0 .'
RIDE = '0 . 0 12 . 0 12 . 0 . 0 12 . 0 10 12'; ROLL = '. . 0 0 . . 0 0 . . 0 0 . . 0 12'; JUMP = '0 . . 0 . . 12 . . 0 . 0 12 . 7 .'; ACID = '0 0 12 0 0 10 0 12 0 0 12 0 3 0 10 12'; WALK = '0 . . . . . 7 . 12 . . . 7 . 3 .'
K4 = 'k.h.k.h.k.h.k.h.'; BEAT = 'k.h.s.h.k.h.s.h.'; BEAT2 = 'k.hhs.h.k.k.s.oh'; BRK = 'k..ks..k.k..s..h'; BRK2 = 'k..ks..k.kh.s.ss'; FILL = 'k.s.k.s.stTsstTs'; FILL2 = 's.s.s.s.ssssssss'; HALF = 'k.......s.....h.'; HALF2 = 'k.....k.s...h.o.'
R = '. . . . . . . . . . . . . . . .'; Q = '- . . . . . . . . . . . . . . .'
# 0-7: the dragon over calm water: a deep drone, single bells; from bar 4 the storm
bar(HOLD, 'A2', 'wob', '- . . . . . . . E5 . . . . . . .', 'bell', 'bell', 'w...............'); bar(R, 'A2', 'wob', '. . . . C5 . . . . . . . B4 . . .', 'bell', 'bell', '................')
bar(HOLD, 'F3', 'wob', '. . . . . . . . A5 . . . G5 . . .', 'bell', 'bell', 'w...............'); bar(HOLD, 'E3', 'wob', '. . . . E5 . . . G#5 . . . B5 . . .', 'bell', 'bell', '............t.T.')
bar(PULSE, 'A2', 'deep', 'A4 . E5 . C5 . E5 . A5 . E5 . C5 . E5 .', 'bell', 'bell', 'k.......k.......'); bar(PULSE, 'A2', 'deep', 'A4 . E5 . C5 . E5 . B5 . E5 . C6 . B5 .', 'bell', 'bell', 'k...h...k...h...')
bar(EIGHT, 'F3', 'deep', 'A4 F5 C5 F5 A5 F5 C5 F5 A4 F5 C5 F5 C6 A5 F5 C5', 'pluck', 'bell', 'k...k...k...k...'); bar(EIGHT, 'E3', 'deep', 'B4 E5 G#5 E5 B5 G#5 E5 G#5 B4 E5 G#5 B5 E6 . . .', 'pluck', 'fall', FILL2)
# 8, 9: the title in the water: it opens
bar(HOLD, 'A2', 'wob', 'A5 . . . . . . . . . . . . . . .', 'fall', 'bell', 'w...............'); bar(R, 'A2', 'wob', '. . E5 . . . C5 . . . B4 . . . E5 .', 'bell', 'bell', '........h.h.hhhh')
H1 = ['*A4 . . A4 E5 . *A4 . C5 . B4 . *A4 . E4 .', '*A4 . . A4 E5 . *A4 . G5 . E5 . *A4 . B4 .', '*F4 . . A4 C5 . *F4 . F5 . E5 . *F4 . C5 .', '*E4 . . G#4 B4 . *E4 . E5 . D5 . *E4 . B4 .']
H2 = ['A5 . . . . . G5 . E5 . . . . . . .', 'D5 . . . E5 . G5 . . . . . E5 . D5 .', 'C5 . . . . . D5 . E5 . . . C5 . . .', 'B4 . . . D5 . . . G#5 . . . B5 . . .']
def tune(k, bass, ib, dr, roots=('A2', 'A2', 'F3', 'E3'), arp=('mins', 'mins', 'majs', 'majs'), h=H1, lead='pluck'): bar(bass, roots[k], ib, h[k], lead, arp[k], dr)
# 10-17: the tunnel
for i in range(8): tune(i % 4, RIDE, 'saw', (K4 if i < 2 else BEAT) if i % 4 < 3 else (BEAT2 if i < 7 else FILL))
# 18-25: two skies: wide lead
G = ('A2', 'G3', 'F3', 'E3')
for i in range(8): tune(i % 4, JUMP, 'oct', BRK if i % 4 < 3 else (BRK2 if i < 7 else FILL2), G, h=H2, lead='lead')
# 26-33: the pearl: half the speed
P = ['*A4 . . . E5 . A5 . . . G5 . E5 . . .', '*F4 . . . C5 . F5 . . . E5 . C5 . . .', '*C5 . . . G5 . C6 . . . B5 . G5 . . .', '*G4 . . . D5 . G5 . . . F#5 . D5 . . .']
for i in range(8): bar(WALK, ('A2', 'F3', 'C3', 'G3')[i % 4], 'deep', P[i % 4], 'bell', ('min', 'maj', 'maj', 'maj')[i % 4], (HALF if i % 2 else 'k.......s.......') if i < 7 else 'k...k...sstTsstT')
# 34-43: the rotozoomer: the bass runs
A = ['*A4 . *A4 . . *A4 . *A4 . *A4 . . *A4 . *A4 .', '*C5 . *C5 . . *C5 . *C5 . *C5 . . *B4 . *B4 .', '*D5 . *D5 . . *D5 . *D5 . *D5 . . *D5 . *D5 .', '*F4 . *F4 . . *F4 . *F4 . *E4 . . *E4 . *E4 .']
A2 = ['E5 E5 . A5 . . G5 . E5 . D5 . C5 . D5 .', 'E5 E5 . G5 . . E5 . C5 . B4 . G4 . B4 .', 'D5 D5 . F5 . . A5 . F5 . E5 . D5 . E5 .', 'F5 . A5 . C6 . A5 . G#5 . B5 . E6 . . .']
for i in range(10): bar(ACID, ('A2', 'C3', 'D3', 'F3')[i % 4] if i < 8 else ('F3', 'E3')[i - 8], 'saw', (A if i < 4 else A2)[i % 4] if i < 8 else A2[3] if i == 8 else A[3], 'lead', ('mins', 'majs', 'mins', 'majs')[i % 4], (BEAT if i % 4 != 3 else BEAT2) if i < 9 else FILL)
# 44-51: another picture of blocks: stabs and answers
S = ['*A4 . . *A4 . . E5 . *A4 . . *A4 . G5 E5 .', '*F4 . . *F4 . . C5 . *F4 . . *F4 . E5 C5 .', '*D4 . . *D4 . . A4 . *D4 . . *D4 . F5 D5 .', '*E4 . . *E4 . . B4 . *E4 . . *E4 . G#5 B5 .']
for i in range(8): tune(i % 4, ROLL if i < 4 else RIDE, 'oct', (K4, BEAT)[i > 3] if i < 7 else FILL2, ('A2', 'F3', 'D3', 'E3'), ('mins', 'majs', 'mins', 'majs'), S)
# 52-61: the maelstrom: everything
M = ['A5 . E5 A5 . E5 C6 . B5 . A5 . G5 . E5 .', 'F5 . C5 F5 . C5 A5 . G5 . F5 . E5 . C5 .', 'G5 . D5 G5 . D5 B5 . A5 . G5 . F#5 . D5 .', 'G#5 . E5 G#5 . E5 B5 . D6 . B5 . G#5 . E5 .']
for i in range(10): tune(i % 4 if i < 8 else (1, 3)[i - 8], ACID if i % 2 else RIDE, 'saw', (BRK if i < 4 else BEAT2) if i not in (3, 7, 9) else (BRK2 if i < 9 else FILL), ('A2', 'F3', 'G3', 'E3'), h=M, lead='lead')
# 62-73: the cube
C = ['A4 C5 E5 A5 E5 C5 A4 C5 E5 A5 C6 A5 E5 C5 E5 A5', 'G4 B4 D5 G5 D5 B4 G4 B4 D5 G5 B5 G5 D5 B4 D5 G5', 'F4 A4 C5 F5 C5 A4 F4 A4 C5 F5 A5 F5 C5 A4 C5 F5', 'E4 G#4 B4 E5 B4 G#4 E4 G#4 B4 E5 G#5 E5 B4 E5 G#5 B5']
for i in range(12): tune(i % 4, PULSE if i < 2 else (EIGHT if i < 4 else JUMP), 'oct', ('k...h...k...h...' if i < 4 else BEAT) if i not in (3, 7, 11) else ('k.h.k.h.k.k.s.ss' if i < 11 else FILL2), G, h=C if i < 8 else H2, lead='pluck' if i < 8 else 'lead')
LOOPBAR = len(order)
# 74-89: the name over the water; it loops
E_ = ['E5 . . . . . A5 . . . . . G5 . E5 .', 'F5 . . . . . A5 . . . . . C6 . A5 .', 'G5 . . . . . E5 . . . . . D5 . E5 .', 'D5 . . . . . B4 . . . . . D5 . G5 .']
for i in range(16): tune(i % 4, WALK if i < 8 else RIDE, 'deep' if i < 8 else 'saw', (HALF, HALF2, HALF, 'k.....k.s...stT.')[i % 4] if i < 8 else (BEAT if i % 4 < 3 else (BEAT2 if i < 15 else FILL)), ('A2', 'F3', 'C3', 'G3'), h=E_ if i < 12 else M[:2] + [H2[2], H2[3]], lead='lead' if i > 3 else 'bell')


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
    for c in 'kscohtTw':
        a, b, v = DR[c]
        for lst, x in ((da, a), (db, b)):
            lst.append(len(r) if x else 0)
            if x: r += x + [0]
        dv.append(len(vol) if v else 0)
        if v: vol += v + [128]
    assert len(r) < 256; t += [by('d_a', da), by('d_b', db), by('d_v', dv), by('d_reg', r), by('d_vol', vol)]
    f = [round(1023 - 110840 / (110 * 2 ** ((n - 1) / 12))) if n else 0 for n in range(80)]; t += [by('f_lo', [x & 255 for x in f]), by('f_hi', [x >> 8 for x in f])]
    open(os.path.join(OUT, 'song.inc'), 'w').write('\n'.join(t).replace('d_a:', '        .segment "CODE2"       ; the rest fits beside the program\nd_a:', 1) + '\n'); print(f'song: {len(order)} bars, {len(order) * 96 / 49.86:.0f} s, {len(ps)} patterns, about {len(order) * 8 + len(ps) * 18 + len(d) + len(r) + 200} bytes; loop from bar {LOOPBAR}')


if __name__ == '__main__': pack()
