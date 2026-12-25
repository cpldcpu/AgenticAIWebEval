"""The music of PILOT TONE: C sharp minor, bars of 96 frames, 16 steps of 6 frames. Writes src/song.inc.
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
    'flute': (12, 1, steps(8, 10, 12, 12, 13, 13, 12), 6),
    'bit': (99, 0, steps(12, 12, 11, 10, 8, 6, 4, 2, 0), 8),
    'last': (99, 0, [(max(0, 11 - i // 8) | T, 0, 0) for i in range(84)] + [(0, 0, 0)], 84),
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
    for i, b in enumerate(bars): assert at + i not in d, at + i; d[at + i] = (pre + ' ' + b).strip()
def up(n, k): v = NAMES[n[:-1]] + 12 * int(n[-1]) + k; return list(NAMES)[v % 12] + str(v // 12)
# chords: kind, bass note, note for the chord voice
CH = {'C#m': ('min', 'C#2', 'C#4'), 'A': ('maj', 'A1', 'A3'), 'E': ('maj', 'E2', 'E4'), 'B': ('maj', 'B1', 'B3'), 'F#m': ('min', 'F#1', 'F#3'), 'G#': ('maj', 'G#1', 'G#3'), 'C#': ('maj', 'C#2', 'C#4')}
TONES = {'min': (0, 3, 7, 12, 15), 'maj': (0, 4, 7, 12, 16)}
def bass(c): return CH[c][1]
def beat(c): b = bass(c); return f'@kick {b}:2 @bass {b}:1 @hat C4:1 @bass {b}:2 @hat C4:1 @bass {b}:1 @snare C4:2 @bass {b}:1 @hat C4:1 @kick {b}:1 @bass {b}:1 @hat C4:1 @bass {b}:1'
def drive(c): b, o = bass(c), up(bass(c), 12); return f'@kick {b}:1 @bass {b}:1 {o}:1 {b}:1 @snare C4:1 @bass {b}:1 {o}:1 {b}:1 @kick {b}:1 @bass {b}:1 {o}:1 @kick {b}:1 @snare C4:1 @bass {b}:1 {o}:1 @hat C4:1'
def light(c): b = bass(c); return f'@bass {b}:3 @hat C4:1 {"C4"}:2 @bass {b}:2 {up(b, 7)}:3 @hat C4:1 C4:2 @bass {b}:2'
def slow(c): b = bass(c); return f'@bass {b}:6 {up(b, 7)}:2 {up(b, 12)}:4 {up(b, 7)}:4'
def hop(c): b = bass(c); return f'@kick {b}:2 @hat C4:2 @bass {b}:1 r:1 @bass {up(b, 12)}:2 @snare C4:2 @hat C4:2 @bass {up(b, 7)}:1 r:1 {b}:2'
def fill(c): b = bass(c); return f'@kick {b}:2 @bass {b}:2 @snare C4:2 @bass {b}:2 @snare C4:1 C4:1 @kick {b}:1 @snare C4:1 C4:1 C4:1 C4:1 C4:1'
def stab(c): k, _, n = CH[c]; return f'@{k} {n}:3 {n}:3 {n}:2 {n}:3 {n}:3 {n}:2'
def hold(c): k, _, n = CH[c]; return f'@{k} {n}:8 {n}:8'
def tick(c): k, _, n = CH[c]; return f'@{k} r:2 {n}:2 r:2 {n}:2 r:2 {n}:2 r:2 {n}:2'
def run(c, order=(0, 2, 3, 4, 2, 3, 4, 3), inst='pluck', l=2): k, _, n = CH[c]; t = TONES[k]; return f'@{inst} ' + ' '.join(f'{up(n, t[i])}:{l}' for i in order * (16 // l // len(order)))
def fast(c): return run(c, (0, 1, 2, 3, 4, 3, 2, 1), 'pluck', 1)
def low(c): k, _, n = CH[c]; t = TONES[k]; return f'@pluck ' + ' '.join(f'{up(n, t[i] - 12)}:2' for i in (0, 2, 3, 2, 4, 3, 2, 3))
def each(f, names): return [f(c) for c in names.split()]

# 0-3 a tape is loading. 4 the band gets narrower, 5-6 it rolls up. The tone is held all the time
put(A, 0, ['G#5:16'] * 7, '-0 @pilot'); put(B, 0, [REST, REST, '-6 @soft C#3:16', '-4 @soft C#3:8 G#2:8', '-3 @soft A2:16', '-3 @soft F#2:16', '-2 @soft G#2:16']); put(C, 0, [REST, '@wind A3:16', '@wind A3:16', '@bass C#2:16', '@bass A1:4 r:4 A1:4 E2:4', '@bass F#1:4 r:4 F#1:4 C#2:4', '@bass G#1:2 G#1:2 G#1:2 G#1:2 G#1:2 G#1:2 @snare C4:1 C4:1 C4:1 C4:1'])
# 7-10 the cylinder, 11 it becomes a square
put(A, 7, ['-2 @lead G#5:6 E5:2 C#5:8', '-2 @lead A5:4 G#5:4 E5:8', '-2 @lead F#5:4 E5:4 C#5:4 B4:4', '-2 @lead D#5:8 G#5:8', '-1 @lead G#5:16']); put(B, 7, each(run, 'C#m A F#m G# G#'), '-2'); put(C, 7, each(light, 'C#m A F#m G#') + [fill('G#')])
# 12-19 the cube: the theme
THEME = ['G#5:6 E5:2 C#5:4 D#5:2 E5:2', 'C#5:6 E5:2 A5:6 G#5:2', 'B5:6 G#5:2 E5:4 F#5:2 G#5:2', 'D#5:6 F#5:2 B5:4 A5:2 F#5:2', 'G#5:6 E5:2 C#6:4 B5:2 A5:2', 'A5:6 G#5:2 E5:4 C#5:4', 'F#5:3 A5:3 C#6:2 A5:3 G#5:3 F#5:2', 'G#5:8 C5:4 D#5:4']
put(A, 12, THEME, '-0 @lead'); put(B, 12, each(stab, 'C#m A E B C#m A F#m G#'), '-1'); put(C, 12, each(beat, 'C#m A E B C#m A F#m') + [fill('G#')])
# 20-27 the tower
put(A, 20, ['C#5:2 F#5:4 A5:4 G#5:4 F#5:2', 'E5:6 G#5:6 C#5:4', 'E5:2 A5:4 C#6:4 B5:4 A5:2', 'G#5:12 F#5:2 D#5:2', 'C#5:2 F#5:4 A5:4 C#6:4 A5:2', 'G#5:6 E5:6 C#5:4', 'A5:3 G#5:3 E5:2 A5:3 B5:3 C#6:2', 'C6:8 G#5:4 D#5:4'], '-1 @lead'); put(B, 20, each(low, 'F#m C#m A G# F#m C#m A G#'), '-1'); put(C, 20, each(drive, 'F#m C#m A G# F#m C#m A') + [fill('G#')])
# 28-35 the ribbon: calm, without drums
put(A, 28, ['E5:8 C#5:4 E5:4', 'B4:8 G#4:8', 'A4:4 C#5:4 F#5:8', 'E5:6 D#5:2 C#5:8', 'C#5:4 E5:4 A5:8', 'G#5:8 E5:4 B4:4', 'D#5:4 F#5:4 B5:8', 'G#5:16'], '-1 @flute'); put(B, 28, each(run, 'A E F#m C#m A E B G#'), '-2'); put(C, 28, each(slow, 'A E F#m C#m A E B') + ['@bass G#1:8 @snare C4:2 r:2 C4:1 C4:1 C4:1 C4:1'])
# 36-41 the ring
put(A, 36, ['C#6:4 B5:4 G#5:4 E5:4', 'F#5:6 D#5:2 B4:4 D#5:4', 'E5:4 A5:4 C#6:4 A5:4', 'B5:6 F#5:2 D#5:4 F#5:4', 'C#6:6 A5:2 E5:4 A5:4', 'G#5:4 C5:4 D#5:4 G#5:4'], '-1 @lead'); put(B, 36, each(tick, 'C#m B A B A G#'), '-0'); put(C, 36, each(hop, 'C#m B A B A') + [fill('G#')])
# 42-49 the tunnel
put(A, 42, ['G#5:16', 'G#5:8 B5:8', 'A5:16', 'A5:8 G#5:8', 'F#5:16', 'F#5:4 A5:4 C#6:8', 'C6:16', 'D#6:8 C6:4 G#5:4'], '-2 @lead'); put(B, 42, each(fast, 'C#m C#m A A F#m F#m G# G#'), '-1'); put(C, 42, each(drive, 'C#m C#m A A F#m F#m G#') + [fill('G#')])
# 50-52 data: the tone is back, and bits; 53 the stripes lie down
put(A, 50, ['G#5:16'] * 3 + ['-1 @pilot G#5:8 B5:8'], '-1 @pilot'); BITS = '@bit ' + ' '.join(f'{n}:1' for n in 'C#5 C#6 C#5 C#5 C#6 C#6 C#5 C#6 C#5 C#5 C#5 C#6 C#5 C#6 C#6 C#5'.split()); put(B, 50, [BITS, BITS, BITS.replace('C#5', 'G#4').replace('C#6', 'G#5'), '-2 @pluck B3:2 F#4:2 B4:2 D#5:2 F#4:2 B4:2 D#5:2 F#5:2']); put(C, 50, ['@bass C#2:16', '@wind A3:16', '@bass G#1:8 G#1:8', '@bass B1:4 B1:4 B1:2 B1:2 @snare C4:1 C4:1 C4:1 C4:1'])
# 54-61 the hills: E major
put(A, 54, ['G#5:6 F#5:2 E5:4 B5:4', 'A5:4 F#5:4 D#5:8', 'E5:4 G#5:4 C#6:6 B5:2', 'A5:12 G#5:2 F#5:2', 'G#5:6 F#5:2 E5:4 E6:4', 'D#6:6 B5:2 F#5:8', 'C#6:4 B5:4 A5:4 E5:4', 'F#5:8 D#5:4 F#5:4'], '-0 @lead'); put(B, 54, each(stab, 'E B C#m A E B A B'), '-1'); put(C, 54, each(beat, 'E B C#m A E B A') + [fill('B')])
# 62-69 the cassette: short notes
def short(t): return ' '.join(f'{n}:1 r:1' if n != '-' else 'r:2' for n in t.split())
put(A, 62, [short(t) for t in ('E5 - A5 E5 C#5 - E5 A5', 'G#5 - B5 G#5 E5 - G#5 B5', 'F#5 - B5 F#5 D#5 - F#5 B5', 'A5 - C#6 A5 F#5 - A5 -', 'E5 - A5 E5 C#5 - E5 A5', 'G#5 - B5 G#5 E5 - B5 G#5', 'G#5 - D#6 C6 G#5 - D#5 G#5', 'C6 - G#5 D#5 C5 - D#5 -')], '-0 @bit'); put(B, 62, each(tick, 'A E B F#m A E G# G#'), '-0'); put(C, 62, each(hop, 'A E B F#m A E G#') + [fill('G#')])
# 70-73 the cube again
put(A, 70, [THEME[4], THEME[5], THEME[6], 'G#5:16'], '-0 @lead'); put(B, 70, each(stab, 'C#m A F#m G#'), '-1'); put(C, 70, each(beat, 'C#m A F#m') + [fill('G#')])
# 74-77 back into the cylinder and the band, 78-82 the border opens, the stripes slow down, the tape stops
put(A, 74, ['G#5:16'] * 8 + ['-2 @last G#5:16'], '-1 @pilot'); put(B, 74, each(run, 'C#m A F#m G#'), '-2'); put(B, 78, ['-3 @soft C#3:16', '-3 @soft A2:16', '-4 @soft F#2:16', '-5 @soft G#2:16', '-3 @maj C#4:16']); put(C, 74, each(light, 'C#m A F#m G#')); put(C, 78, ['@bass C#2:16', '@bass A1:16', '@bass F#1:16', '@wind A3:16', '@bass C#2:16'])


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
    good = bad = 0
    names = {}
    for i in range(bars):                                       # do the melody's long notes belong to the chord?
        t = [w for w in B[i].split() if w[0] == '@' and w[1:] in ('min', 'maj')]
        if not t: continue
        root = next(e[1] for e in parse(B[i]) if e[0] == 'n' and e[1] is not None); tones = {(root + q) % 12 for q in ((0, 3, 7) if t[0] == '@min' else (0, 4, 7))}
        for n in grid(A[i]):
            if n is not None: good += n % 12 in tones; bad += n % 12 not in tones
    print('melody on notes of the chord: %d %%' % (100 * good / (good + bad)))


if __name__ == '__main__': main()
