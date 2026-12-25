"""The music of PILOT TONE, prototype: C sharp minor, bars of 96 frames, 16 steps of 6 frames. Writes src/song.inc.
The loading tone, a high G sharp, is held from the first moment (main.asm starts it, voice A takes it over), and everything else is built below it."""
import math, os
UNIT = 3                                                       # units of 2 frames per step
NAMES = dict(zip('C C# D D# E F F# G G# A A# B'.split(), range(12)))
def number(s): return (int(s[-1]) * 12 + NAMES[s[:-1]]) - 9     # A0 = 0

T, N = 16, 32                                                  # tone, noise
def steps(*v): return [(q if isinstance(q, tuple) else (q | T, 0, 0)) for q in v]
def arp(notes, vols): return [(x | T, notes[i % len(notes)], 0) for i, x in enumerate(vols)]
fall = [12, 12, 11, 11, 10, 10, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0]
# name: (frames before the vibrato, depth, steps, index to which it goes back)
INST = {
    'pilot': (99, 0, steps(11), 0),
    'soft': (99, 0, steps(8), 0),
    'lead': (10, 1, steps((12 | T, 12, 0), 13, 13, 12, 12, 11), 5),
    'pluck': (99, 0, steps((12 | T, 12, 0), 12, 11, 10, 9, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0), 20),
    'bass': (99, 0, steps((14 | T, 12, 0), 14, 14, 13, 13, 12, 12, 11, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0), 19),
    'min': (99, 0, arp((0, 3, 7), fall), 24), 'maj': (99, 0, arp((0, 4, 7), fall), 24),
    'kick': (99, 0, [(15 | T, 12, 0), (15 | T, 5, 0), (14 | T, 0, 0), (13 | T, -4, 0), (11 | T, -7, 0), (8 | T, -9, 0), (5 | T, -10, 0), (0, 0, 0)], 7),
    'snare': (99, 0, [(14 | T | N, 24, 6), (13 | T | N, 19, 8), (11 | N, 0, 9), (9 | N, 0, 10), (7 | N, 0, 11), (5 | N, 0, 12), (3 | N, 0, 12), (0, 0, 0)], 7),
    'hat': (99, 0, [(9 | N, 0, 1), (5 | N, 0, 1), (2 | N, 0, 1), (0, 0, 0)], 3),
    'wind': (99, 0, [(round(1 + 7 * math.sin(math.pi * i / 80) ** 2) | N, 0, round(24 - 14 * math.sin(math.pi * i / 80))) for i in range(80)], 0),
}
ORDER = list(INST); STEPS = 16


def parse(text):
    out, total = [], 0
    for w in text.split():
        if w[0] == '@': out.append(('i', ORDER.index(w[1:])))
        elif w[0] == '-': out.append(('q', int(w[1:])))
        else: n, l = w.split(':'); l = int(l); total += l; out.append(('n', None if n == 'r' else number(n), l))
    assert total == STEPS, (total, text); return out


REST = 'r:16'
A, B, C = {}, {}, {}
def put(d, at, bars, pre=''):
    for i, b in enumerate(bars): d[at + i] = (pre + ' ' + b).strip()

# 0 the stripes get narrower, 1 they roll up, 2-3 the cylinder turns, 4 it becomes a square: the tone is held all the time
put(A, 0, ['G#5:16'] * 5, '-0 @pilot')
put(B, 0, [REST, REST, '-3 @pluck C#4:2 G#4:2 C#5:2 E5:2 G#4:2 C#5:2 E5:2 G#4:2', '-2 @pluck A3:2 E4:2 A4:2 C#5:2 E4:2 A4:2 C#5:2 E4:2', '-1 @pluck F#3:2 C#4:2 F#4:2 A4:2 G#3:2 D#4:2 G#4:2 C5:2'])
put(C, 0, ['@wind A3:16', '@bass C#2:16', '@bass C#2:4 r:4 C#2:4 G#1:4', '@bass A1:4 r:4 A1:4 E2:4', '@bass F#1:4 F#1:4 G#1:2 G#1:2 @snare C4:1 C4:1 C4:1 C4:1'])
# 5 the cube turns
CH = [('C#', 'min', 'C#2', 'C#4'), ('A', 'maj', 'A1', 'A3'), ('E', 'maj', 'E2', 'E4'), ('G#', 'maj', 'G#1', 'G#3')]
def beat(b): return f'@kick {b}:2 @bass {b}:1 @hat C4:1 @bass {b}:2 @hat C4:1 @bass {b}:1 @snare C4:2 @bass {b}:1 @hat C4:1 @kick {b}:1 @bass {b}:1 @hat C4:1 @bass {b}:1'
put(C, 5, [beat(c[2]) for c in CH * 2])
put(B, 5, [f'-1 @{c[1]} {c[3]}:3 {c[3]}:3 {c[3]}:2 {c[3]}:3 {c[3]}:3 {c[3]}:2' for c in CH * 2])
put(A, 5, ['G#5:6 E5:2 C#5:4 D#5:2 E5:2', 'C#5:6 E5:2 A5:6 G#5:2', 'B5:6 G#5:2 E5:4 F#5:2 G#5:2', 'D#5:6 F#5:2 G#5:8', 'G#5:6 E5:2 C#6:4 B5:2 A5:2', 'A5:6 G#5:2 E5:4 C#5:4', 'E5:3 F#5:3 G#5:2 B5:3 G#5:3 F#5:2', 'G#5:16'], '-1 @lead')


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
    for n, o in zip('abc', orders): w.append(f'order_{n}:'); w += sum(([f'loop_{n}:'] * (k == 5) + [f' DW pat{i}\n DB 0'] for k, i in enumerate(o)), []) + [' DW 0']; size += 3 * len(o) + 2
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/song.inc'), 'w').write('\n'.join(w) + '\n'); print(bars, 'bars,', len(pats), 'patterns,', size, 'bytes')
    # the cube's part is played again and again


if __name__ == '__main__': main()
