"""The tune. Bars of 12 triplets; one side of the pillar is one bar, one lap is four bars: Am F Dm G7. G7 leads to C minor, the key of the
next room; after four rooms (Am Cm Ebm F#m) the last chord, E7, leads home."""
import math
N = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def bar(s):
    o = [0 if t == '-' else 1 if t == 'x' else 2 + N[t[:-1]] + 12 * int(t[-1]) for t in s.split()]; assert len(o) == 12, (len(o), s); return o      # 0 nothing new, 1 off, else 2 + semitones from C0
BARS = {'_': 'x - - - - - - - - - - -',
 'M1': 'A4 - C5 E5 - - D5 - C5 B4 - -', 'M2': 'C5 - - A4 - F4 A4 - - - - -', 'M3': 'D5 - F5 A5 - - G5 - F5 E5 - D5', 'M4': 'B4 - D5 F5 - - E5 - D5 B4 - G4',
 'A1': 'A2 E3 A3 C4 A3 E3 A2 E3 A3 C4 A3 E3', 'A2': 'F2 C3 F3 A3 F3 C3 F2 C3 F3 A3 F3 C3', 'A3': 'D3 A3 D4 F4 D4 A3 D3 A3 D4 F4 D4 A3', 'A4': 'G2 D3 G3 B3 G3 D3 F3 D3 G3 B3 F3 D3',
 'B1': 'A1 - - - - - A1 - - - - E1', 'B2': 'F1 - - - - - F1 - - - - C2', 'B3': 'D2 - - - - - D2 - - - - A1', 'B4': 'G1 - - - - - G1 - - F1 - D1',
 'I1': 'A5 - - - - - E5 - - - - -', 'I2': 'A4 - - - - - - - - - - -',                     # the title: two drops
 'K1': 'A3 - C4 - E4 - A4 - - - - -', 'K2': 'A4 - E4 - C4 - A3 - - - - -', 'K3': 'F3 - A3 - C4 - F4 - - - - -',    # a few steps there, a few steps back
 'C1': 'A4 - - C5 - - B4 - - E5 - -', 'C2': 'D5 - - C5 - - G#4 - - B4 - -', 'D1': 'A1 - - - - - - - - - - -', 'D2': 'A1 - - - - - E1 - - - - -',
 'E1': 'A4 - C5 E5 - A5 - - - - - -', 'H1': 'A4 - - - - - - - - - - -', 'H2': 'E3 - - - - - - - - - - -'}
ID = {k: i for i, k in enumerate(BARS)}
ROOM, MAJOR, SHEP = 1, 2, 4
# name: flags, frames per triplet, filter goal, delay of voice 2 in triplets, instruments, bars (voice 1, 2, 3, transposition), loop from
SECTIONS = {
 'title': (0, 7, 70, 0, (0, 1, 2), ['I1 _ D1 0', 'I2 A1 B1 0', '_ A4 B4 -3'], 1),
 'ring': (ROOM, 7, 84, 0, (0, 1, 2), ['M1 A1 B1 0', 'M2 A2 B2 0', 'M3 A3 B3 0', 'M4 A4 B4 0'], 0),
 'there': (0, 7, 76, 0, (0, 1, 2), ['K1 _ D1 0', 'K1 _ D1 3', 'K3 A2 B2 0', 'K2 A1 B1 0'], 0),
 'climb': (SHEP, 7, 140, 0, (3, 3, 3), ['_ _ _ 0'], 0),
 'home': (0, 7, 60, 0, (0, 1, 2), ['H1 H2 D1 0', '_ - D1 0'.replace('-', '_')], 1),
 'follow': (0, 7, 90, 6, (0, 4, 2), ['C1 C1 D1 0', 'C2 C2 D2 0'], 0),
 'alone': (0, 14, 50, 0, (0, 4, 2), ['_ _ D1 0'], 0),
 'you': (0, 9, 84, 0, (0, 4, 2), ['C1 C1 D1 0', 'C2 C2 D2 0', 'H1 H1 D1 0', '_ _ D1 0'], 3),
 'light': (MAJOR, 7, 140, 0, (0, 1, 2), ['_ A1 B1 0', 'M1 A1 B1 0', 'M2 A2 B2 0', 'M3 A3 B3 0', 'M4 A4 B4 0'], 1),
 'outside': (MAJOR, 9, 110, 0, (0, 1, 2), ['E1 A1 B1 0', 'H1 A1 B1 0', '_ _ D1 0'], 2)}
SEC = {k: i for i, k in enumerate(SECTIONS)}
# instruments: attack/decay, sustain/release, waveform, 1 = begins an octave higher (bell), 2 = begins with a click (a step)
INS = [(0x0A, 0x09, 0x11, 1), (0x09, 0x08, 0x41, 0), (0x0B, 0x3A, 0x21, 2), (0x30, 0x04, 0x11, 0), (0x09, 0x07, 0x41, 1)]
FREQ = [round(440 * 2 ** ((n - 9) / 12 + 2) * 16777216 / 985248) for n in range(12)]                   # octave 6; the others by shifting
BELL = [round(15 * math.sin(math.pi * (p + .5) / 36) ** 2) for p in range(36)]                           # loudness of the endless scale: faint at both ends
def data(by, out):
    by('FREQL', FREQ); by('FREQH', [f >> 8 for f in FREQ]); by('BARS', [b for k in BARS for b in bar(BARS[k])]); by('BELL', [v << 4 | 4 for v in BELL])
    o = []; head = []
    for f, sp, cut, dl, ins, bars, lp in SECTIONS.values():
        head.append((len(o) // 4, len(bars), lp, f, sp, cut, dl, *ins))
        for b in bars: a = b.split(); o += [ID[a[0]], ID[a[1]], ID[a[2]], int(a[3])]
    by('ORDER', o); [by('SEC' + n, [h[i] for h in head]) for i, n in enumerate(('BEG', 'LEN', 'LOOP', 'FLAG', 'SPD', 'CUT', 'DEL', 'I1', 'I2', 'I3'))]
    for i, n in enumerate(('IAD', 'ISR', 'IWA', 'IFX')): by(n, [x[i] for x in INS])
