"""Two old carols: Jingle Bells (James Lord Pierpont, 1857) and Deck the Halls (Welsh, 16th century). Bars of eight eighths."""
N = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def note(t): return 0 if t == '-' else 1 + N[t[:-1]] + 12 * int(t[-1])
CH = {'C': (0, 4, 7), 'F': (5, 9, 12), 'G': (7, 11, 14), 'D': (2, 6, 9), 'Am': (9, 12, 16)}; CID = {k: i for i, k in enumerate(CH)}
JINGLE = ['E5 - E5 - E5 - - - |C', 'E5 - E5 - E5 - - - |C', 'E5 - G5 - C5 - - D5 |C', 'E5 - - - - - - - |C', 'F5 - F5 - F5 - - F5 |F', 'F5 - E5 - E5 - E5 E5 |C', 'E5 - D5 - D5 - E5 - |D', 'D5 - - - G5 - - - |G',
          'E5 - E5 - E5 - - - |C', 'E5 - E5 - E5 - - - |C', 'E5 - G5 - C5 - - D5 |C', 'E5 - - - - - - - |C', 'F5 - F5 - F5 - - F5 |F', 'F5 - E5 - E5 - E5 E5 |C', 'G5 - G5 - F5 - D5 - |G', 'C5 - - - G4 - C5 - |C']
DECK = ['G5 - - F5 E5 - D5 - |C', 'C5 - D5 - E5 - C5 - |C', 'D5 E5 F5 D5 E5 - - D5 |G', 'C5 - B4 - C5 - - - |G'] * 2 + ['D5 - - E5 F5 - D5 - |G', 'E5 - - F5 G5 - D5 - |C', 'E5 F#5 G5 - A5 B5 C6 - |C', 'B5 - A5 - G5 - - - |G', 'G5 - - F5 E5 - D5 - |C', 'C5 - D5 - E5 - C5 - |C', 'A5 A5 A5 A5 G5 - - F5 |F', 'E5 - D5 - C5 - - - |C']
LIMP = list(JINGLE)                                          # what the machine makes of it: the eighth beat is missing in every bar, and some notes
LIMP[2] = 'E5 - G5 - C#5 - - - |C'; LIMP[6] = 'E5 - D5 - D#5 - E5 - |D'; LIMP[11] = 'E5 - - F5 - F#5 - - |Am'; LIMP[14] = 'G5 - G#5 - F5 - D5 - |G'
SONGS = [(LIMP, 7, 7, 0), (JINGLE + DECK, 8, 7, 1)]          # bars, eighths per bar, frames per eighth, full arrangement
FREQ = [round(440 * 2 ** ((n - 9) / 12 + 2) * 16777216 / 985248) for n in range(12)]
def data(by):
    B = []; o = []
    for bars, *_ in SONGS:
        for b in bars:
            m, c = b.split('|'); m = [note(t) for t in m.split()]; assert len(m) == 8, b
            if m not in B: B.append(m)
            o.append((B.index(m), CID[c.strip()]))
    by('MBARS', [n for b in B for n in b]); by('OBAR', [a for a, _ in o]); by('OCHO', [c for _, c in o]); by('FREQL', FREQ); by('FREQH', [f >> 8 for f in FREQ])
    n = 0; T = []
    for bars, ln, sp, full in SONGS: T.append((n, n + len(bars), ln, sp, full)); n += len(bars)
    for i, k in enumerate(('SBEG', 'SEND', 'SLEN', 'SSPD', 'SFULL')): by(k, [t[i] for t in T])
    by('CROOT', [c[0] for c in CH.values()]); by('CARP', [x for c in CH.values() for x in (*c, c[1])])
