"""What happens (scripts) and what is heard (songs), world by world.
A line of a script: pictures, view, first step of the light, its change every n pictures, orbit, command (1 the table stands still, 3 next world, 4 next world without darkness),
if nothing is loaded yet go back to line n-1, weather (1 snow 2 rain 3 petals 4 leaves), 1 thunder 2 music fades"""
N = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; mid = lambda s: N[s[:-1]] + 12 * (int(s[-1]) + 1); LO = 44
CH = dict(Em='E3 G4 B4', C='C4 G4 E4', G='G3 B4 D4', D='D4 F#4 A4', Am='A3 C5 E4', B='B3 D#4 F#4', Dm='D4 F4 A4', F='F3 A4 C5', E='E3 G#4 B4')
THEME = '''E5 . G5 . B5 . | A5 . G5 . E5 . | D5 . G5 . B5 . | A5 . . . F#5 . | G5 . B5 . E6 . | D6 . C6 . G5 . | A5 . C6 . B5 A5 | B5 . . . . . |
E6 . D#6 . E6 . | C6 . B5 . A5 . | B5 . D6 . G5 . | A5 . B5 . F#5 . | G5 . E5 . G5 . | C6 . B5 . A5 . | F#5 . A5 . D#5 . | E5 . . . . .'''; TCH = 'Em C G D Em C Am B Em C G D C Am B Em'
SONG = {  # tempo, order of the chord's notes (3: none), tune, chords
    0: (14, (0, 3, 1, 3, 2, 3), THEME, TCH), 1: (12, (0, 2, 1, 2, 1, 2), THEME, TCH), 7: (12, (0, 1, 2, 1, 2, 1), THEME, TCH),
    2: (9, (0, 1, 2, 0, 2, 1), '''A4 . E5 . A5 . | G5 . E5 . C5 . | D5 . F5 . A5 . | E5 . . . C5 . | F5 . A5 . C6 . | B5 . G5 . E5 . | G#5 . B5 . E6 . | E6 . D6 . B5 . |
C6 . A5 . E5 . | B5 . G5 . D5 . | A5 . F5 . C5 . | G#5 . E5 . B4 . | A4 C5 E5 A5 C6 E6 | F6 . D6 . A5 . | B5 . G#5 . E5 . | A5 . . . . .''', 'Am Am Dm Am F C E E Am G F E Am Dm E Am'),
    3: (10, (0, 3, 1, 0, 2, 1), '''E5 . . G5 . B5 | . A5 . . E5 . | F#5 . . A5 . D6 | . B5 . . G5 . | E5 . G5 . . C6 | . B5 . A5 . . | B5 . . D#5 . F#5 | . A5 . B5 . . |
B5 . . D6 . E6 | . C6 . . A5 . | A5 . . F#5 . D5 | . G5 . B5 . . | G5 . E5 . . C5 | . D#5 . F#5 . A5 | G5 . . E5 . . | . . B4 . E5 .''', 'Em Am D G C Am B B Em Am D G C B Em Em'),
    4: (13, (0, 1, 2, 1, 2, 1), '''B5 . . A5 G5 . | E5 . G5 . . . | C6 . . B5 A5 . | F#5 . A5 . . . | D6 . . B5 G5 . | B5 . E5 . . . | A5 . B5 . C6 . | A5 . . . D5 . |
E5 . G5 . C6 . | B5 . . . D5 . | C5 . E5 . A5 . | G5 . . . B4 . | E5 . D5 . E5 . | F#5 . A5 . C6 . | B5 . A5 . F#5 . | G5 . . . . .''', 'G Em C D G Em Am D C G Am Em C D G G'),
    5: (12, (0, 2, 1, 2, 1, 2), '''D5 . G5 . B5 . | E5 . G5 . C6 . | B5 . G5 . E5 . | F#5 . . . D5 . | D5 . G5 . B5 D6 | E6 . C6 . G5 . | A5 . C6 . E6 . | D6 . . . . . |
B5 . D6 . G6 . | E6 . B5 . G5 . | C6 . E6 . C6 . | A5 . D6 . F#5 . | G5 . E5 . C5 . | C5 . E5 . A5 . | F#5 . A5 . C6 . | G5 . . . . .''', 'G C Em D G C Am D G Em C D C Am D G'),
    6: (6, (0, 1, 2, 1, 2, 1), '''E5 F#5 G5 A5 B5 C6 | D6 E6 F#6 G6 F#6 E6 | B5 . E6 . G6 . | F#6 . D6 . B5 . | C6 . E6 . G6 . | E6 . C6 . A5 . | B5 . D#6 . F#6 . | A5 . B5 . D#6 . |
E6 . B5 . G5 . | E6 . C6 . G5 . | D6 . B5 . G5 . | D6 . A5 . F#5 . | E5 G5 B5 E6 G6 E6 | A5 C6 E6 C6 A5 E5 | B5 . F#5 . D#5 . | E5 . . . . .''', 'Em Em Em G C Am B B Em C G D Em Am B Em')}
def songbytes(w):
    tempo, arp, t, c = SONG[w]; t = t.replace('|', ' ').split(); c = c.split(); assert len(t) == 96 and len(c) == 16, (w, len(t), len(c)); return bytes(arp) + bytes(0 if x == '.' else mid(x) - LO for x in t) + bytes(v for x in c for v in [mid(q) - LO for q in CH[x].split()] + [0]), tempo
fr = lambda n: 1024 - round(110840.45 / (440 * 2 ** ((n - 69) / 12))); FREQ = [0] + [fr(LO + i) for i in range(1, 49)]; assert all(0 < x < 1024 for x in FREQ[1:])
L = lambda n, dv, st, ds=0, per=1, orb=0, cmd=0, back=0, wx=0, fx=0: (n, dv, st, ds, per, orb, cmd, back, wx, fx)
def stand(wx, light=23, night=20, line=0, orb=4, n=64): return [L(1, 0, 19 if light == 23 else night, wx=wx), L(8, 0, night, 1, 2, cmd=1, wx=wx), L(n, 0, light, orb=orb, back=line + 3, wx=wx)]
OUT = lambda wx: [L(8, 0, 23, -1, 2, wx=wx, fx=2), L(8, 0, 24, 1, 2), L(1, 0, 27, cmd=3)]
SCRIPT = {
    0: [L(2, 0, 0), L(12, 0, 1, 1, 2, cmd=1, wx=1), L(32, 0, 6, orb=3, wx=1), L(32, 0, 7, 1, 8, -3, wx=1), L(32, 0, 10, orb=3, wx=1), L(32, 0, 10, orb=-3, back=5, wx=1), L(20, 0, 10, -1, 2, wx=1, fx=2), L(4, 0, 0), L(1, 0, 0, cmd=3)],
    1: [L(8, 1, 27, -1, 2), L(60, 1, 19, -1, 3, wx=1), L(13, 1, 0, wx=1), L(60, 1, 0, 1, 3, wx=1)] + stand(1, line=4) + OUT(1),
    2: [L(8, 1, 27, -1, 2), L(24, 1, 18, wx=2), L(1, 1, 19, wx=2, fx=1), L(2, 1, 18, wx=2), L(1, 1, 19, wx=2), L(30, 1, 18, wx=2), L(36, 1, 18, -1, 2, wx=2), L(3, 1, 0, wx=2), L(36, 1, 0, 1, 2, wx=2)] + [L(1, 0, 18, wx=2), L(8, 0, 20, 1, 2, cmd=1, wx=2), L(1, 0, 19, wx=2, fx=1), L(64, 0, 23, orb=4, wx=2, back=12)] + OUT(2),
    3: [L(8, -1, 27, -1, 2), L(133, -1, 0, 1, 7, wx=2)] + stand(2, line=2) + OUT(2),
    4: [L(8, 1, 27, -1, 2), L(8, 1, 19, -1, 2, wx=1), L(21, 1, 0, 1, 8, wx=1), L(32, 1, 3, 1, 8, wx=3), L(32, 1, 7, 1, 8), L(32, 1, 11, 1, 8, wx=4), L(8, 1, 16, 1, 2, wx=1)] + stand(1, line=7) + OUT(1),
    5: [L(8, 1, 27, -1, 2), L(16, 1, 0, 1, 4), L(6, 0, 4), L(24, -1, 4, 1, 6), L(8, 0, 8), L(24, 1, 8, 1, 6), L(6, 0, 12), L(24, -1, 12, 1, 4)] + stand(0, line=8) + [L(8, 0, 23, -1, 2), L(1, 0, 19, cmd=4)],
    6: [L(6, 0, 0), L(17, 1, 0), L(2, 0, 0), L(8, 0, 0, cmd=1), L(8, 0, 0, back=5), L(1, 0, 0, cmd=4)],
    7: [L(4, 0, 20), L(8, 0, 20, cmd=1), L(9, 0, 21, 1, 3), L(32, 0, 23, orb=3), L(32, 0, 23, orb=-3, back=4), L(1, 0, 23)]}
NSEG = 16
def scriptbytes(w):
    s = SCRIPT[w]; assert len(s) <= NSEG, (w, len(s)); return b''.join(bytes([l[0], l[1] & 255, l[2], l[3] & 255, l[4], l[5] & 255, l[6], (l[7] - 1) * 10 + 1 if l[7] else 0, l[8], l[9]]) for l in s).ljust(NSEG * 10, b'\0')
def block(w): s, t = songbytes(w); return bytes([t, 0 if w in (0, 6, 7) else 255]) + s + scriptbytes(w)
