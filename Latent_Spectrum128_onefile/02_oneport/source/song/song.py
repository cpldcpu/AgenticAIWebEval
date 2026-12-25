"""The music of ONE PORT: a barcarole in D minor, 6/8, 83 bars of 72 frames. Writes src/song.inc.
Voice B is the ship: a shanty that is only heard while the dark picture is seen. Whenever the light shows the wreck, it is silent. Voice A is the keeper of
the light. Voice C has the bass, broken chords, the sea, thunder and the bell. A bar has 12 steps of 6 frames.
`python3 song.py` checks the length of every bar and how well the two melodies fit where they sound together."""
import math, os
UNIT = 3                                                       # units of 2 frames per step
NAMES = dict(zip('C C# D D# E F F# G G# A A# B'.split(), range(12)))
def number(s): return (int(s[-1]) * 12 + NAMES[s[:-1]]) - 9     # A0 = 0

T, N = 16, 32                                                  # tone, noise
def steps(*v): return [(q if isinstance(q, tuple) else (q | T, 0, 0)) for q in v]
def arp(notes, vols): return [(x | T, notes[i % len(notes)], 0) for i, x in enumerate(vols)]
fall = [11, 11, 10, 10, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0]
SOFT = [6] * 6
def sea(low, high, n, p0, p1): return [(round(low + (high - low) * math.sin(math.pi * i / n) ** 2) | N, 0, round(p0 + (p1 - p0) * i / n)) for i in range(n)]
# name: (frames before the vibrato, depth, steps, index to which it goes back)
INST = {
    'flute': (12, 1, steps(8, 10, 12, 12, 13, 13, 12), 6),
    'reed': (16, 1, steps((11 | T, 12, 0), (13 | T, 12, 0), 13, 13, 12, 12, 12, 11), 7),
    'far': (16, 1, steps(5, 7, 8, 8, 7), 4),
    'pluck': (99, 0, steps((13 | T, 12, 0), 13, 12, 11, 10, 9, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0), 21),
    'bell': (99, 0, [((14 - i // 6) | T, 19 if i % 2 and i < 24 else 12 if i % 4 == 2 and i < 48 else 0, 0) for i in range(78)] + [(0, 0, 0)], 78),
    'bass': (99, 0, steps((14 | T, 12, 0), 14, 14, 13, 13, 13, 12, 12, 12, 11, 11, 11, 10, 10, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0), 32),
    'min': (99, 0, arp((0, 3, 7), fall), 22), 'maj': (99, 0, arp((0, 4, 7), fall), 22), 'dom': (99, 0, arp((0, 4, 10), fall), 22), 'dim': (99, 0, arp((0, 3, 6), fall), 22),
    'pmin': (99, 0, arp((0, 0, 3, 3, 7, 7), SOFT), 0), 'pmaj': (99, 0, arp((0, 0, 4, 4, 7, 7), SOFT), 0), 'pdom': (99, 0, arp((0, 0, 4, 4, 10, 10), SOFT), 0),
    'light': (99, 0, [(15 | T | N, 12, 4), (15 | T | N, 0, 6)] + arp((4, 7, 12, 0), [14, 14, 13, 13, 12, 12, 11, 11, 10, 10, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0]), 30),
    'wave': (99, 0, sea(1, 7, 72, 12, 26), 0), 'swell': (99, 0, sea(3, 10, 72, 8, 30), 0),
    'thunder': (99, 0, [(15 | T | N, i % 3 - 12, 31 - 6 * (i < 4)) for i in range(10)] + [(max(0, 14 - i // 5 - (i % 7 == 3) * 2) | N, 0, 31) for i in range(66)] + [(0, 0, 0)], 76),
    'tick': (99, 0, [(12 | N, 0, 2), (7 | N, 0, 3), (3 | N, 0, 4), (0, 0, 0)], 3),
    'drone': (99, 0, [(9 | T, 0, 0), (9 | T, 0, 0), (8 | T, 12, 0), (9 | T, 0, 0), (9 | T, 0, 0), (8 | T, 0, 0)], 0),
}
ORDER = list(INST); STEPS = 12


def parse(text):
    out, total = [], 0
    for w in text.split():
        if w[0] == '@': out.append(('i', ORDER.index(w[1:])))
        elif w[0] == '-': out.append(('q', int(w[1:])))
        else: n, l = w.split(':'); l = int(l); total += l; out.append(('n', None if n == 'r' else number(n), l))
    assert total == STEPS, (total, text); return out


REST = 'r:12'
SHANTY = ['D4:2 F4:2 A4:2 D5:4 C5:2', 'A4:4 F4:2 G4:4 E4:2', 'F4:2 G4:2 A4:2 B4:2 A4:2 G4:2', 'A4:6 D4:6', 'D5:4 D5:2 C5:4 A4:2', 'B4:2 A4:2 G4:2 A4:4 F4:2', 'E4:4 F4:2 G4:2 F4:2 E4:2', 'D4:10 r:2']
# the keeper: three phrases of three bars; on the third bar the light looks at us
KEEP = ['A4:6 D5:4 E5:2', 'F5:6 E5:2 D5:4', 'A5:12', 'D5:6 F5:4 G5:2', 'A5:4 G5:2 E5:6', 'F5:12', 'D5:6 F5:4 A5:2', 'G5:4 E5:2 C#5:6', 'D5:12']
CHORDS = ['Dm', 'Bb', 'F', 'Gm', 'C', 'F', 'Bb', 'A7', 'D']
UNDER = ['D4:2 F4:2 A4:2 F4:4 D4:2', 'D4:2 F4:2 A#4:2 F4:4 D4:2', REST, 'D4:2 G4:2 A#4:2 G4:4 D4:2', 'E4:2 G4:2 C5:2 G4:4 E4:2', REST, 'F4:2 A#4:2 D5:2 A#4:4 F4:2', 'E4:2 G4:2 A4:2 G4:4 E4:2', REST]
CH = {'Dm': ('D2', 'A2', 'min', 'D4'), 'Bb': ('A#1', 'F2', 'maj', 'A#3'), 'F': ('F2', 'C3', 'maj', 'F3'), 'Gm': ('G1', 'D2', 'min', 'G3'), 'C': ('C2', 'G2', 'maj', 'C4'), 'A7': ('A1', 'E2', 'dom', 'A3'), 'D': ('D2', 'A2', 'maj', 'D4'),
      'G': ('G1', 'D2', 'maj', 'G3'), 'A': ('A1', 'E2', 'maj', 'A3'), 'Bdim': ('B1', 'F2', 'dim', 'B3')}
def row(c, q=0): r, f, k, n = CH[c]; return f'-{q} @bass {r}:4 @{k} {n}:2 @bass {f}:4 @{k} {n}:2'
def bright(c, q=0): r, f, k, n = CH[c]; return f'-{q} @light {n}:12'
def pad(c, q=0): r, f, k, n = CH[c]; return f'-{q} @p{k} {n}:12'
def low(c, q=0): r, f, k, n = CH[c]; return f'-{q} @bass {r}:6 {f}:6'
def fast(c, q=0): r, f, k, n = CH[c]; return f'-{q} @bass {r}:2 @{k} {n}:1 {n}:1 {n}:2 @bass {f}:2 @{k} {n}:1 {n}:1 {n}:2'
SEA, SWELL = '@wave A3:12', '@swell A3:12'
A, B, C = {}, {}, {}
def put(d, at, bars, pre=''):
    for i, b in enumerate(bars): d[at + i] = (pre + ' ' + b).strip()

# 0 the ship sails, the light comes up over it and sinks again: no shanty while it is there
put(A, 0, [REST] * 8); put(B, 0, SHANTY[:2] + ['F4:2 G4:2 A4:2 r:6', REST, REST, 'r:6 D5:4 D5:2'] + ['C5:4 A4:2 G4:2 F4:2 E4:2', SHANTY[7]], '-2 @reed')
put(C, 0, [SEA, SEA, SEA, SWELL, SWELL, SEA, SEA, SEA]); put(A, 3, ['r:6 A5:6', 'E5:12'], '-4 @far')
# 8 the lamp catches, 9 the first turn
put(A, 8, ['@tick A3:3 A3:4 A3:1 A3:2 A3:1 A3:1', '-2 @flute D4:12', '-1 @flute A4:12', '-0 @flute D5:12']); put(B, 8, [REST, '-4 @far r:6 A3:6', '-3 @far D4:6 F4:6', REST]); put(C, 8, [SEA, low('Dm', 2), low('Dm', 1), bright('D')])
# 12 three turns, three phrases
put(A, 12, KEEP, '-0 @flute'); put(B, 12, UNDER, '-1 @reed'); put(C, 12, [bright(c) if i % 3 == 2 else row(c) for i, c in enumerate(CHORDS)])
# 21 the lamp stops, finds the ship and opens; from bar 23 on nothing is left of the shanty
put(A, 21, ['-0 @flute A4:6 D5:6', '-1 @flute E5:12', '-1 @flute F5:12', '-3 @far E5:12', '-0 @flute G5:4 E5:2 C#5:6', '-0 @flute D5:6 E5:6', '-0 @flute A5:12'])
put(B, 21, ['-1 @reed ' + UNDER[0], '-1 @reed D4:2 F4:2 A4:2 r:6', '-2 @reed D4:2 r:10', REST, REST, '-1 @reed r:6 D4:2 F4:2 A4:2', '-1 @reed ' + REST]); put(C, 21, [row('Dm'), '-1 @bass D2:6 D2:6', '-0 @bass C#2:6 C#2:6', '-0 @bass C2:12', low('A7'), row('Dm'), bright('F')])
# 28 the storm; the thunder comes with the lightning: bar 30 step 8, bar 32 step 2, bar 34 step 5, bar 37
STORM = ['Dm', 'Bdim', 'Bb', 'Gm', 'Bdim', 'A7', 'Dm', 'Bb', 'A7']
put(A, 28, ['D5:2 D5:1 E5:1 F5:2 E5:2 D5:1 C5:1 D5:2', 'F5:2 F5:1 G5:1 G#5:2 F5:2 D5:1 B4:1 D5:2', 'A#5:4 A5:2 F5:6', 'G5:2 G5:1 A5:1 A#5:2 A5:2 G5:1 F5:1 G5:2', 'G#5:2 F5:2 D5:2 B4:2 D5:2 F5:2', 'E5:4 G5:2 C#5:6', 'D5:2 D5:1 E5:1 F5:2 A5:2 F5:1 E5:1 D5:2', 'A#4:2 D5:2 F5:2 A#5:6', 'A5:2 G5:1 F5:1 E5:2 C#5:2 A4:2 r:2'], '-0 @flute')
put(B, 28, ['D4:2 F4:2 A4:2 D5:4 C5:2', 'B4:4 F4:2 G#4:4 D4:2', 'D4:2 F4:2 A#4:2 r:6', 'D4:2 G4:2 A#4:2 G4:2 D4:2 A#3:2', 'B3:2 D4:2 F4:2 G#4:2 F4:2 D4:2', 'E4:4 C#4:2 A3:6', 'D4:2 F4:2 A4:2 D5:4 C5:2', 'A#4:4 F4:2 D4:6', 'C#4:4 E4:2 r:6'], '-1 @reed')
C.update({28 + i: fast(c) for i, c in enumerate(STORM)})
C[30] = '@bass A#1:2 @maj A#3:1 A#3:1 @bass F2:2 @maj A#3:1 A#3:1 @thunder D2:4'; C[31] = '-5 @thunder D2:4 -0 @bass G1:2 D2:2 @min G3:1 G3:1 G3:2'; C[32] = '@bass B1:2 @thunder D2:10'; C[34] = '@bass D2:5 @thunder D2:7'; C[37] = '@thunder D2:12'
# 37 the lamp is out. A rough sea; 40 fog and bells; 43 both pictures at once: now both melodies are heard to the end
put(A, 37, [REST, '-4 @far D5:12', '-4 @far C#5:12', '-2 @bell A4:12', '-3 @bell D#5:12', '-2 @bell A4:12']); put(B, 37, [REST, '-5 @reed r:6 A4:6', '-5 @reed F4:12', '-4 @far D4:12', '-4 @far D#4:12', '-4 @far D4:12']); put(C, 38, [SWELL, SWELL, SEA, SEA, SEA])
put(A, 43, ['A4:12', 'C5:6 E5:6', 'D5:6 D5:6', 'A5:6 F5:6', 'F5:6 E5:6', 'D5:6 F5:6'], '-3 @flute'); put(B, 43, SHANTY[:6], '-3 @reed'); put(C, 43, [low(c, 3) for c in ('Dm', 'C', 'G', 'Dm', 'C', 'G')])
# 49 the ship alone, 53 the morning comes and takes the shanty away, note by note
put(A, 49, [REST] * 4); put(B, 49, SHANTY[4:8], '-0 @reed'); put(C, 49, [SEA] * 4)
put(B, 53, ['D4:2 F4:2 A4:2 D5:4 r:2', 'A4:4 F4:2 G4:4 r:2', 'F4:2 r:2 A4:2 r:2 A4:2 r:2', 'A4:6 r:6', 'D5:4 r:8', 'r:6 A4:4 r:2', REST, 'D4:4 r:8', REST], '-1 @reed')
put(A, 53, [REST, '-6 @far D5:12', '-5 @far E5:12', '-4 @far F#5:12', '-3 @far A5:12', '-3 @flute G5:6 F#5:6', '-2 @flute E5:12', '-2 @flute D5:6 E5:6', '-1 @flute F#5:12']); put(C, 53, [SEA, pad('D', 3), pad('A', 2), pad('D', 2), pad('D', 1), low('G', 2), low('A', 2), low('G', 1), low('A', 1)])
# 62 the day: the melody of the light in major, no ship
DAY = ['A4:6 D5:4 E5:2', 'F#5:6 E5:2 D5:4', 'A5:12', 'D5:6 F#5:4 G5:2', 'A5:4 G5:2 E5:6', 'F#5:12', 'D5:6 F#5:4 A5:2', 'G5:4 E5:2 C#5:6', 'D5:12']; DC = ['D', 'G', 'A', 'G', 'A', 'D', 'G', 'A7', 'D']
put(A, 62, DAY, '-1 @flute'); put(B, 62, [pad(c, 2) for c in DC]); put(C, 62, [low(c, 1) for c in DC])
# 71 night falls: there it is again; 74 two turns, 80 the lamp goes out, the ship sails on
put(A, 71, [REST, REST, '@tick A3:3 A3:4 A3:1 A3:2 A3:1 A3:1']); put(B, 71, ['r:6 D4:2 F4:2 A4:2', 'D5:4 C5:2 A4:4 F4:2', 'G4:4 E4:2 D4:6'], '-1 @reed'); put(C, 71, [SEA, SEA, SEA])
put(A, 74, KEEP[3:6] + KEEP[6:9], '-0 @flute'); put(B, 74, UNDER[3:6] + UNDER[6:9], '-1 @reed'); put(C, 74, [bright(c) if i % 3 == 2 else row(c) for i, c in enumerate(CHORDS[3:])])
put(A, 80, [REST] * 3); put(B, 80, [SHANTY[5], SHANTY[6], SHANTY[7]], '-1 @reed'); put(C, 80, [SEA, SEA, SEA])


def main():
    bars = max(A) + 1; pats, text, orders = {}, [], []
    for d in (A, B, C):
        o = []; assert sorted(d) == list(range(bars)), sorted(set(range(bars)) - set(d))
        for i in range(bars):
            ev, out, length = parse(d[i]), [], None
            for e in ev:
                if e[0] == 'i': out.append(0x60 + e[1])
                elif e[0] == 'q': out.append(0xD0 + e[1])
                else:
                    if e[2] != length: length = e[2]; out.append(0x7F + length * UNIT)
                    out.append(0xC0 if e[1] is None else e[1])
            if d is C and not any(e[0] == 'q' for e in ev): out.insert(0, 0xD0)
            key = tuple(out + [0xFF]); o.append(pats.setdefault(key, len(pats)))
        orders.append(o)
    w = ['; written by song/song.py', 'periods: DW ' + ','.join(str(min(4095, round(1773450 / 16 / (27.5 * 2 ** (n / 12))))) for n in range(96)), 'instruments: DW ' + ','.join(f'ins{i}' for i in range(len(INST)))]
    size = 192 + 2 * len(INST)
    for i, (delay, depth, st, back) in enumerate(INST.values()):
        b = [delay, depth] + [x & 255 for s in st for x in s] + [255]; b.append((2 + back * 3 - len(b)) & 255); assert len(b) - 1 - (2 + back * 3) <= 256; w += [f'ins{i}: DB ' + ','.join(map(str, b[j:j + 40])) if j == 0 else ' DB ' + ','.join(map(str, b[j:j + 40])) for j in range(0, len(b), 40)]; size += len(b)
    for k, i in pats.items(): w.append(f'pat{i}: DB ' + ','.join(map(str, k))); size += len(k)
    for n, o in zip('abc', orders): w.append(f'order_{n}:'); w += [f' DW pat{i}\n DB 0' for i in o] + [' DW 0']; size += 3 * len(o) + 2
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/song.inc'), 'w').write('\n'.join(w) + '\n'); print(bars, 'bars,', len(pats), 'patterns,', size, 'bytes')
    def grid(t): return [e[1] for e in parse(t) if e[0] == 'n' for _ in range(e[2])]
    def share(r): q = [abs(x - y) % 12 for i in r for x, y in zip(grid(A[i]), grid(B[i])) if x is not None and y is not None]; return 100 * sum(x in (0, 3, 4, 5, 7, 8, 9) for x in q) / max(1, len(q))
    print('consonant steps: turns %.0f %%, storm %.0f %%, both pictures %.0f %%, end %.0f %%' % tuple(share(r) for r in (range(12, 21), range(28, 37), range(43, 49), range(74, 80))))


if __name__ == '__main__': main()
