"""The music of CLASH: a tango in A minor, 125 beats per minute, for the three voices of the AY. Writes src/song.inc.
Voice A is hers, voice B is his, voice C is bass, chords and noise. His melody is made to fill the held notes of hers. Until the two screens are found he
plays it six semitones too high. A bar has 16 steps of 6 frames. `python3 song.py` also checks the length of every bar and the chords of both melodies."""
import os
UNIT = 3                                                       # units of 2 frames per step
NAMES = dict(zip('C C# D D# E F F# G G# A A# B'.split(), range(12)))
def number(s): return (int(s[-1]) * 12 + NAMES[s[:-1]]) - 9     # A0 = 0

T, N = 16, 32                                                  # tone, noise
def steps(*v): return [(q if isinstance(q, tuple) else (q | T, 0, 0)) for q in v]
def arp(notes, vols, loop=None): return [(x | T, notes[i % len(notes)], 0) for i, x in enumerate(vols)]
fall = [12, 12, 11, 11, 10, 9, 9, 8, 7, 7, 6, 5, 5, 4, 3, 3, 2, 2, 1, 1, 0]
SOFT = [7] * 6
# name: (frames before the vibrato, depth, steps, index to which it goes back)
INST = {
    'violin': (9, 1, steps((9 | T, -1, 0), 11, 13, 13, 13, 12), 5),
    'bandoneon': (14, 1, steps((12 | T, 12, 0), 13, 13, 12, 12, 11, (11 | T, 0, 0)), 6),
    'short': (99, 0, steps(13, 13, 12, 11, 9, 7, 4, 0), 7),
    'pizz': (99, 0, steps((14 | T, 12, 0), 13, 11, 9, 8, 6, 5, 4, 3, 2, 1, 0), 11),
    'bass': (99, 0, steps((15 | T | N, 12, 14), (15 | T, 0, 0), 14, 14, 13, 13, 12, 12, 11, 11, 10, 9, 9, 8, 7, 7, 6, 5, 4, 3, 2, 1, 0), 22),
    'min': (99, 0, [(13 | T | N, 0, 5)] + arp((3, 7, 0), fall), 21), 'maj': (99, 0, [(13 | T | N, 0, 5)] + arp((4, 7, 0), fall), 21), 'dom': (99, 0, [(13 | T | N, 0, 5)] + arp((4, 10, 0), fall), 21),
    'pmin': (99, 0, arp((0, 0, 3, 3, 7, 7), SOFT), 0), 'pmaj': (99, 0, arp((0, 0, 4, 4, 7, 7), SOFT), 0), 'pdom': (99, 0, arp((0, 0, 4, 4, 10, 10), SOFT), 0),
    'crash': (99, 0, [(15 | T | N, 0, 20), (15 | N, 0, 24), (14 | N, 0, 26), (13 | N, 0, 28)] + [(v | N, 0, 30) for v in (12, 11, 10, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0)], 24),
    'trill': (99, 0, arp((0, 0, 0, 1, 1, 1), [12] * 6), 0),
    'snap': (99, 0, [(12 | N, 0, 3), (9 | N, 0, 4), (6 | N, 0, 5), (3 | N, 0, 6), (0, 0, 0)], 4),
}
ORDER = list(INST)


def parse(text):
    """'@violin -2 E5:3 r:1' -> events; the lengths of a bar are 16 steps"""
    out, total = [], 0
    for w in text.split():
        if w[0] == '@': out.append(('i', ORDER.index(w[1:])))
        elif w[0] == '-': out.append(('q', int(w[1:])))
        else: n, l = w.split(':'); l = int(l); total += l; out.append(('n', None if n == 'r' else number(n), l))
    assert total == 16, (total, text); return out


# ---- the themes, four bars each: chords Am Dm E7 Am and Dm Am E7 Am
HER = ['r:2 E5:1 D#5:1 E5:3 C5:1 B4:2 A4:2 C5:4', 'r:2 D5:1 C#5:1 D5:3 F5:1 E5:2 D5:2 A4:4', 'r:2 B4:1 A#4:1 B4:3 D5:1 C5:2 B4:2 G#4:4', 'A4:3 B4:1 C5:2 E5:2 A5:4 E5:4']
HIS = ['A3:4 C4:4 E4:4 E4:1 F4:1 E4:1 D4:1', 'D4:4 F4:4 A3:4 D4:1 E4:1 F4:1 D4:1', 'G#3:4 D4:4 E4:4 E4:1 D4:1 C4:1 B3:1', 'C4:4 A3:4 C4:1 D4:1 E4:2 C4:4']
HER2 = ['F5:3 E5:1 D5:2 F5:2 A5:4 G5:2 F5:2', 'E5:3 D5:1 C5:2 E5:2 A5:4 E5:4', 'D5:2 C5:2 B4:2 D5:2 G#4:2 B4:2 D5:2 F5:2', 'E5:2 C5:2 A4:4 G#4:2 r:2 A4:2 r:2']
HIS2 = ['D4:4 A3:4 F4:1 E4:1 F4:1 A4:1 D4:4', 'C4:4 E4:4 E4:1 F4:1 E4:1 D#4:1 C4:4', 'F4:4 D4:4 E4:4 D4:2 B3:2', 'C4:4 E4:4 D4:2 r:2 C4:2 r:2']
HER_K = ['A4:1 C5:1 F5:1 r:5 A4:1 C5:1 F5:1 r:5', 'G4:1 C5:1 E5:1 r:5 G4:1 C5:1 E5:1 r:5', 'G#4:1 B4:1 D5:1 r:5 B4:1 D5:1 F5:1 r:5', 'A4:1 B4:1 C5:1 D5:1 E5:1 F#5:1 G#5:1 B5:1 A5:4 E5:2 r:2']
HIS_K = ['r:4 F4:1 A4:1 C5:1 r:5 A4:1 F4:1 C4:1 r:1', 'r:4 E4:1 G4:1 C5:1 r:5 G4:1 E4:1 C4:1 r:1', 'r:4 E4:1 G#4:1 B4:1 r:5 D4:1 E4:1 G#4:1 r:1', 'C4:1 D4:1 E4:1 F#4:1 G#4:1 A4:1 B4:1 D5:1 C5:4 C5:2 r:2']
def major(s): return s.replace('C5', 'C#5').replace('C4', 'C#4').replace('F5', 'F#5').replace('F4', 'F#4').replace('C#5:1 D5:3', 'C#5:1 D5:3')
def up(text, k):
    """the same notes k semitones higher"""
    o = []
    for w in text.split():
        if w[0] in '@-r': o.append(w); continue
        n, l = w.split(':'); q = number(n) + k + 9; o.append(f'{list(NAMES)[q % 12]}{q // 12}:{l}')
    return ' '.join(o)
# ---- the accompaniment: root and fifth in turn with the chord, or the rhythm 3 + 3 + 2
CH = {'Am': ('A2', 'E2', 'min', 'A3'), 'Dm': ('D2', 'A2', 'min', 'D4'), 'E7': ('E2', 'B2', 'dom', 'E3'), 'F': ('F2', 'C3', 'maj', 'F3'), 'C': ('C3', 'G2', 'maj', 'C4'), 'A': ('A2', 'E2', 'maj', 'A3'), 'D': ('D2', 'A2', 'maj', 'D4'), 'Ebm': ('D#2', 'A#2', 'min', 'D#3'), 'Abm': ('G#2', 'D#2', 'min', 'G#3'), 'Bb7': ('A#2', 'F2', 'dom', 'A#3')}
def four(c, q=0): r, f, k, n = CH[c]; return f'-{q} @bass {r}:4 @{k} {n}:4 @bass {f}:4 @{k} {n}:4'
def three(c, q=0): r, f, k, n = CH[c]; return f'-{q} @bass {r}:3 {f}:1 @{k} {n}:2 @bass {f}:2 {r}:3 {f}:1 @{k} {n}:4'
def soft(c, q=0): r, f, k, n = CH[c]; return f'-{q} @bass {r}:4 @p{k} {n}:4 @bass {f}:4 @p{k} {n}:4'
def pad(c, q=0): r, f, k, n = CH[c]; return f'-{q} @p{k} {n}:16'
REST = 'r:16'
A, B, C = {}, {}, {}
def put(d, at, bars, pre=''):
    for i, b in enumerate(bars): d[at + i] = pre + ' ' + b

# 0 title: red climbs, cyan falls, they meet and fight
put(A, 0, ['@pizz A3:2 C4:2 E4:2 A4:2 C5:2 E5:2 A5:2 B5:2', '@trill E5:6 r:2 @short E5:1 r:1 E5:1 r:3 E5:1 r:1', '@short E5:1 r:1 C5:1 r:3 A4:1 r:1 r:4 E5:1 r:1 r:2', '@short A4:1 r:3 E5:1 r:3 @violin E5:4 r:4'])
put(B, 0, ['@pizz D#6:2 A#5:2 F#5:2 D#5:2 A#4:2 F#4:2 D#4:2 D4:2', '@trill D#5:6 r:4 @short D#5:1 r:1 r:2 D#5:1 r:1', '@short r:2 D#5:1 r:1 r:2 A#4:1 r:1 F#4:1 r:1 D#5:1 r:1 r:2 D#4:1 r:1', '@short r:2 D#4:1 r:3 A#4:1 r:1 @bandoneon D#4:4 r:4'])
put(C, 0, ['-3 @bass A1:4 A1:4 A1:4 A1:4', '-0 @crash A1:8 @bass A1:4 D#2:4', '@bass A1:4 D#2:4 A1:4 D#2:4', '@bass A1:4 D#2:4 @crash A1:8'])
# 4 red alone, 8 cyan alone in his own key
put(A, 4, HER, '-0 @violin'); put(B, 4, [pad(c, 2) for c in ('Am', 'Dm', 'E7', 'Am')]); put(C, 4, [four(c, 1) for c in ('Am', 'Dm', 'E7', 'Am')])
put(B, 8, [up(b, 6) for b in HIS], '-0 @bandoneon'); put(A, 8, [pad(c, 2) for c in ('Ebm', 'Abm', 'Bb7', 'Ebm')]); put(C, 8, [three(c, 1) for c in ('Ebm', 'Abm', 'Bb7', 'Ebm')])
# 12 the touch: at bar 14 the hands meet, two beats later they jump back
put(A, 12, ['-2 @pizz E5:4 r:4 C5:4 r:4', '-1 @violin r:8 C5:4 D5:4', '-0 @trill E5:8 @short B5:1 r:7', '-3 @pizz E5:2 D#5:2 r:4 E5:2 D#5:2 r:4'])
put(B, 12, ['-2 @pizz r:4 A#4:4 r:4 F#4:4', '-1 @bandoneon r:8 F#4:4 G#4:4', '-0 @trill A#4:8 @short F5:1 r:7', '-3 @pizz r:4 A#4:2 A4:2 r:4 A#4:2 A4:2'])
put(C, 12, ['-3 @bass A1:8 A1:8', '-2 @bass A1:4 A1:4 A1:4 A1:4', '-0 @crash D#2:8 @crash A1:8', '-4 r:8 @snap A3:8'])
# 16 the close-up: a plucked bass. From bar 19 on, one cell changes on every beat and each change has its own note
walk = ['@pizz A2:4 E3:4 C3:4 E3:4', '@pizz A2:4 E3:4 D3:4 E3:4', '@pizz D3:4 A2:4 F3:4 E3:4', '@pizz E3:4 @snap A3:4 A3:4 A3:4', '@snap A3:4 A3:4 A3:4 A3:4', '-0 @bass E2:4 E2:4 E2:2 E2:2 E2:2 E2:2']
put(C, 16, walk, '-1')
put(A, 16, ['r:8 E5:2 r:2 A5:2 r:2', 'r:4 C5:2 r:6 E5:2 r:2', REST, 'E5:4 r:4 E5:4 r:4', 'E5:4 r:4 E5:4 r:4', 'r:4 B4:2 C5:2 D5:2 E5:2 F5:2 G#5:2'], '-1 @pizz')
put(B, 16, [REST, REST, 'r:4 A#4:2 r:2 F#4:2 r:2 A#4:2 r:2', 'r:4 D#5:4 r:4 D#5:4', 'r:4 D#5:4 r:4 D#5:4', 'r:4 F4:2 F#4:2 G#4:2 A#4:2 C5:2 D5:2'], '-1 @pizz')
# 22 they dance anyway: both melodies at the same time, six semitones apart
put(A, 22, HER + HER2, '-0 @violin'); put(B, 22, [up(b, 6) for b in HIS + HIS2], '-0 @bandoneon'); put(C, 22, [four(c) for c in ('Am', 'Dm', 'E7', 'Am', 'Dm', 'Am', 'E7')] + ['@bass A2:4 E2:4 @dom E3:4 @min A3:4'])
# 30 they part
put(A, 30, ['-1 @violin E5:6 D5:2 C5:8', '-2 @violin B4:6 A4:2 G#4:8', '-3 @violin A4:12 r:4', REST]); put(B, 30, ['-1 @bandoneon r:4 A#4:6 G#4:2 F#4:4', '-2 @bandoneon F4:8 D4:8', REST, '-3 @bandoneon D#4:12 r:4'])
put(C, 30, ['-2 @bass A1:8 E2:8', '-3 @bass E2:8 E2:8', '-4 @bass A1:16', '-5 @bass A1:16'])
# 34 two screens: never at the same time, then faster and faster in turn, and his notes are in her key now
put(C, 34, ['-3 @pizz A2:4 E3:4 A2:4 E3:4', '-3 @pizz A2:4 E3:4 A2:4 E3:4', '-3 @pizz D3:4 A2:4 D3:4 A2:4', '-3 @pizz E3:4 B2:4 E3:4 B2:4', '-2 @bass A2:4 A2:4 A2:4 A2:4', '-2 @bass D2:4 D2:4 D2:4 D2:4', '-1 @bass E2:4 E2:4 E2:4 E2:4', '-0 @bass E2:4 E2:4 E2:2 E2:2 E2:2 E2:2'])
put(A, 34, [REST, HER[0], REST, 'B4:2 D5:2 r:4 C5:2 B4:2 r:4', '@short A4:2 C5:2 r:4 E5:2 C5:2 r:4', '@short D5:2 r:2 F5:2 r:2 A5:2 r:2 F5:2 r:2', '@short E5:1 r:1 D5:1 r:1 E5:1 r:1 G#5:1 r:1 @trill B5:8', '@violin E5:4 F5:4 G#5:4 B5:4'], '-0 @violin')
put(B, 34, [REST, REST, up(HIS[1], 0), 'r:4 D4:2 E4:2 r:4 G#4:2 E4:2', '@short r:4 E4:2 A4:2 r:4 C5:2 A4:2', '@short r:2 D4:2 r:2 F4:2 r:2 A4:2 r:2 D5:2', '@short r:1 B4:1 r:1 G#4:1 r:1 B4:1 r:1 D5:1 @trill G#5:8', '@bandoneon G#4:4 A4:4 B4:4 D5:4'], '-0 @bandoneon')
# 42 the embrace, 46 the last dance: the melodies fit
put(A, 42, HER, '-1 @violin'); put(B, 42, HIS, '-0 @bandoneon'); put(C, 42, [soft(c, 1) for c in ('Am', 'Dm', 'E7', 'Am')])
put(A, 46, HER, '-0 @violin'); put(B, 46, HIS, '-0 @bandoneon'); put(C, 46, [four(c) for c in ('Am', 'Dm', 'E7', 'Am')])
put(A, 50, HER_K, '-0 @short'); put(B, 50, HIS_K, '-0 @short'); put(C, 50, [three(c) for c in ('F', 'C', 'E7')] + ['@bass A2:4 E2:4 @min A3:4 @dom E3:4'])
# 54 the dip: at the end of bar 54 she leans back, all wait during bar 55 and half of bar 56
put(A, 54, ['@violin F5:3 E5:1 D5:2 F5:2 A5:8', '@violin A5:16', '@violin G#5:4 r:4 E5:2 D5:2 B4:2 G#4:2', '@violin A4:2 C5:2 E5:4 G#4:2 r:2 A4:2 r:2'], '-0')
put(B, 54, ['@bandoneon D4:4 A3:4 F4:8', '@bandoneon E4:8 D#4:8', '@bandoneon D4:4 r:4 C5:2 B4:2 G#4:2 E4:2', '@bandoneon C4:4 E4:4 D4:2 r:2 C4:2 r:2'], '-0')
put(C, 54, ['@bass D2:4 @min D4:4 @bass D2:4 @min D4:4', '-2 @bass C2:8 @bass B1:8', '-0 @bass E2:4 r:4 @dom E3:4 @dom E3:4', '-0 @bass A2:4 E2:4 @dom E3:4 @min A3:4'])
# 58 the end, in major
E1, E2 = [major(b) for b in HER], [major(b) for b in HIS]
put(A, 58, E1 + E1[:3] + ['A4:3 B4:1 C#5:2 E5:2 A5:8', 'r:4 G#5:4 A5:8', REST], '-2 @violin'); put(B, 58, E2 + E2[:3] + ['C#4:4 A3:4 C#4:8', 'r:4 D5:4 C#5:8', REST], '-1 @bandoneon')
put(C, 58, [soft(c, 2) for c in ('A', 'D', 'E7', 'A', 'A', 'D', 'E7')] + ['-2 @bass A2:4 @pmaj A3:4 @bass A2:8', '-0 r:4 @dom E3:4 @maj A3:8', REST])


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
            key = tuple(out + [0xFF]); o.append(pats.setdefault(key, len(pats)))
        orders.append(o)
    w = ['; written by song/song.py', 'periods: DW ' + ','.join(str(min(4095, round(1773450 / 16 / (27.5 * 2 ** (n / 12))))) for n in range(96)), 'instruments: DW ' + ','.join(f'ins{i}' for i in range(len(INST)))]
    size = 192 + 2 * len(INST)
    for i, (delay, depth, st, back) in enumerate(INST.values()):
        b = [delay, depth] + [x & 255 for s in st for x in s] + [255]; b.append((2 + back * 3 - len(b)) & 255); w.append(f'ins{i}: DB ' + ','.join(map(str, b))); size += len(b)
    for k, i in pats.items(): w.append(f'pat{i}: DB ' + ','.join(map(str, k))); size += len(k)
    for n, o in zip('abc', orders): w.append(f'order_{n}:'); w += [f' DW pat{i}\n DB 0' for i in o] + [' DW 0']; size += 3 * len(o) + 2
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/song.inc'), 'w').write('\n'.join(w) + '\n'); print(bars, 'bars,', len(pats), 'patterns,', size, 'bytes')
    # how well do the two melodies fit? share of the time in which both sound a third, sixth, fifth, fourth or octave
    def grid(t): return [e[1] for e in parse(t) if e[0] == 'n' for _ in range(e[2])]
    def share(a, b): q = [abs(x - y) % 12 for s, t in zip(a, b) for x, y in zip(grid(s), grid(t)) if x is not None and y is not None]; return sum(x in (0, 3, 4, 5, 7, 8, 9) for x in q) / len(q)
    print('consonant: clash %.0f %%, embrace %.0f %%, end %.0f %%' % tuple(100 * share([A[i] for i in r], [B[i] for i in r]) for r in (range(22, 30), range(42, 50), range(58, 67))))


if __name__ == '__main__': main()
