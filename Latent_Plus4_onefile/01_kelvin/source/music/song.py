"""KELVIN's music, as text -> ../gen/song.inc. 24 frames per beat, 96 per bar, 16 steps of 6 frames.
Voice A plays the bass and gives way to the kick, voice B plays melody, chords and all other drums."""
import os

N = {n: i for i, n in enumerate(['A', 'A#', 'B', 'C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#'])}


def note(s):                                                             # A2 = 0; the octave changes at C, as usual
    k = N[s[:-1].upper()]
    return k + 12 * (int(s[-1]) - 2 - (1 if k >= 3 else 0))


# instruments: semitones above the note, one per frame; from '|' on it repeats; '-' is silence
INS = dict(
    bass='12 0 | 0', short='12 0 0 0 0 | -', growl='12 0 0 0 | 0 0 0 0 12 0 0 0',
    lead='0 0 0 0 0 0 0 0 0 0 | 0', pluck='12 0 0 0 0 0 0 | -', glass='0 0 12 12 24 24 - - - - - - 0 0 12 12 | -',
    minor='0 0 3 3 7 7 12 12 | 0 0 3 3 7 7 12 12', major='0 0 4 4 7 7 12 12 | 0 0 4 4 7 7 12 12',
    stabm='0 3 7 12 0 3 7 12 0 3 7 12 | -', stabj='0 4 7 12 0 4 7 12 0 4 7 12 | -', ping='24 24 24 12 | -', slide='-5 -4 -3 -2 -1 0 | 0')

PAT = dict(
    rest='- . . . . . . . . . . . . . . .',
    hold='. . . . . . . . . . . . . . . .',
    drone='A2 . . . . . . . . . . . . . . .',
    pulse='A2 . . . A2 . . . A2 . . . A2 . . .',
    heart='A2 . A2 . . . . . . . . . . . . .',
    gallop='A2 . A2 A3 . A2 A3 A2 A2 . A2 A3 . A3 A2 A3',
    eight='A2 . A3 . A2 . A3 . A2 . A3 . A2 . A3 A2',
    acid='A2 A2 C3 A2 D#3 . D3 C3 A2 A2 G3 A2 E3 . D3 C3',
    acid2='A2 A2 C3 A2 D#3 . D3 C3 A2 A3 G3 E3 D#3 D3 C3 A2',
    stomp='A2 . . A2 . . A2 . A2 . . A2 . . G3 A3',
    ice1='E5 . . B5 . . A5 . . C6 . . B5 . . .', ice2='E5 . . B5 . . A5 . . D6 . . C6 . B5 .',
    ice3='F5 . . C6 . . A5 . . E6 . . C6 . . .', ice4='E5 . . B5 . . G#5 . . B5 . . E6 . D6 .',
    ping1='- . . . . . E6 . . . . . . . B5 .', ping2='- . . . A6 . . . . . . . . . . .',
    riff1='A4 . A4 C5 . A4 . D#5 . . D5 . C5 . G4 .', riff2='A4 . A4 C5 . A4 . E5 . . D#5 . D5 C5 G4 .',
    riff3='A4 A4 . G4 A4 . C5 . A4 A4 . G4 D#5 D5 C5 G4',
    chop='A3 . . A3 . . A3 . . . A3 . . A3 . .', chop2='A3 . . A3 . . A3 . A3 . . A3 . A3 A3 .', long='A3 . . . . . . . . . . . . . . .',
    drg1='E5 . . . F5 . E5 . . . G#4 . . . A4 .', drg2='B4 . . . C5 . B4 . A4 . . . G#4 . . .',
    drg3='E5 . . . F5 . G#5 . . . A5 . . . G#5 .', drg4='F5 . E5 . D5 . E5 . . . . . B4 . G#4 .',
    sun1='A4 . . C5 . . F5 . E5 . . . C5 . D5 .', sun2='D5 . . B4 . . G4 . . . B4 . D5 . E5 .',
    sun3='C5 . . A4 . . E5 . . . . . D5 . C5 .', sun4='B4 . . . . . A4 . . . . . . . . .',
    sun5='A4 . . C5 . . F5 . G5 . . . A5 . G5 .', sun6='D5 . . G5 . . B5 . A5 . . . G5 . D5 .',
    sun7='E5 . . C5 . . G5 . . . . . E5 . F5 .', sun8='E5 . . . G#5 . . . B5 . . . E6 . . .',
    run1='A4 C5 E5 A5 G5 E5 C5 A4 F4 A4 C5 F5 E5 C5 A4 F4', run2='G4 B4 D5 G5 F5 D5 B4 G4 E4 G#4 B4 E5 G#5 B5 E6 .',
    end1='C5 . . E5 . . G5 . . . E5 . . . D5 .', end2='B4 . . D5 . . G5 . . . . . F5 . D5 .',
    end3='C5 . . E5 . . A5 . . . G5 . . . E5 .', end4='F5 . . E5 . . C5 . . . . . D5 . B4 .')

# drums: k kick, s snare, h hat, o open hat, a anvil, t tom, . nothing
DRM = dict(none='................', kick1='k...............', anvil='a...............', beat='k...k...k...k...',
           ham='k...a...k.k.a...', work='k.h.a.h.k.k.a.hh', drive='k.h.s.h.k.h.s.hh', fill='k.h.s.h.k.s.ssss', full='khhosh.ok.hosh.o',
           heavy='k.....h.s..k..h.', heavy2='k..k..h.s..k.tt.', roll='ssssssssssssssss', slow='k.......s.....h.', tick='h...h...h...h.h.', last='k...............')

Am, C, D, E, F, G = 0, 3, 5, 7, 8, 10
S = []                                                                   # one entry per bar


def bar(a, ta, ia, b, tb, ib, d='none', v=8):
    S.append((a, ta, ia, b, tb, ib, d, v))


# 0-1: 3 K
bar('drone', 0, 'bass', 'rest', 0, 'ping', 'anvil', 4)
bar('hold', 0, 'bass', 'ping1', 0, 'ping', 'none', 5)
# 2-9: ice
for i, (t, p) in enumerate(((Am, 'ice1'), (Am, 'ice2'), (F, 'ice3'), (E, 'ice4'), (Am, 'ice1'), (C, 'ice2'), (F, 'ice3'), (E, 'ice4'))):
    bar('heart' if i < 4 else 'pulse', t, 'bass', p, 0, 'glass', 'none' if i < 4 else 'tick', 5 + i // 3)
# 10-21: the bar
for i in range(4):
    bar('acid' if i < 3 else 'acid2', 0, 'short', 'ping2' if i % 2 else 'rest', 0, 'ping', 'ham', 7 + i // 2)
for i in range(8):
    bar('acid2' if i % 4 == 3 else 'acid', (0, 0, 3, 0)[i % 4], 'short', ('riff1', 'riff2', 'riff1', 'riff3')[i % 4], (0, 0, 3, 0)[i % 4], 'pluck', 'fill' if i == 7 else 'work')
# 22-33: the furnace
for i in range(12):
    t = (Am, Am, F, G)[i % 4]
    if i < 4:
        b = ('chop', 0, 'stabm') if t == Am else ('chop2', t, 'stabj')
    else:
        b = (('riff2', 0, 'pluck'), ('riff3', 0, 'pluck'), ('run1', 0, 'pluck'), ('run2', 0, 'pluck'))[i % 4]
    bar('gallop', t, 'short', *b, 'fill' if i in (3, 11) else 'drive' if i < 8 else 'full')
# 34-44: the dragon
for i in range(11):
    t = (E, E, F, E)[i % 4]
    b = ('long', t, 'major') if i < 2 else (('drg1', 'drg2', 'drg3', 'drg4')[(i - 2) % 4], 0, 'slide')
    bar('stomp', t, 'growl', *b, 'roll' if i == 10 else ('heavy', 'heavy2')[i % 2])
# 45-56: the sun
for i in range(12):
    t = (F, G, Am, Am, F, G, C, E)[i % 8]
    bar('eight', t, 'short', 'sun%d' % (i % 8 + 1), 0, 'lead', 'fill' if i in (7, 11) else 'full')
# 57-68: the mould, the metal
for i, t in enumerate((Am, Am, F, E)):
    bar('drone', t, 'bass', 'long', t, 'minor' if t == Am else 'major', 'kick1' if i % 2 == 0 else 'none', 5)
for i, t in enumerate((Am, F, C, G, Am, F, D, E)):
    bar('pulse' if i < 4 else 'eight', t, 'short', 'chop' if i < 6 else 'chop2', t, 'stabm' if t in (Am, D) else 'stabj', ('kick1', 'none', 'beat', 'beat', 'ham', 'ham', 'work', 'roll')[i], min(8, 5 + i // 2))
# 69-: the logo; the last eight bars repeat
LOOP = len(S)
for i, t in enumerate((C, G, Am, F, C, G, Am, E)):
    bar('eight', t, 'short', 'end%d' % (i % 4 + 1) if i < 7 else 'run2', 0, 'lead', 'fill' if i == 7 else 'drive', 8)

FREQ = [1023 - round(110840 / (110 * 2 ** (i / 12))) for i in range(66)]
out = []


def table(name, v):
    v = [x & 255 for x in v]
    out.append(f'{name}:' + ''.join(('\n        .byte ' if i % 24 == 0 else ',') + str(x) for i, x in enumerate(v)))


pats = sorted({x[i] for x in S for i in (0, 3)})
inss = sorted({x[i] for x in S for i in (2, 5)})
drms = sorted({x[6] for x in S})
data, st, en, lo = [], [], [], []
for n in inss:
    a, b = INS[n].split('|')
    a, b = a.split(), b.split()
    st.append(len(data)); lo.append(len(data) + len(a)); en.append(len(data) + len(a) + len(b))
    data += [128 if x == '-' else int(x) for x in a + b]
assert len(data) < 256
table('ins_d', data); table('ins_s', st); table('ins_l', lo); table('ins_e', en)
for n in pats:
    c = PAT[n].split()
    assert len(c) == 16, n
    table('p_' + n, [0 if x == '.' else 255 if x == '-' else note(x) + 1 for x in c])
for n in drms:
    assert len(DRM[n]) == 16, n
    table('d_' + n, ['.kshoat'.index(x) for x in DRM[n]])
out.append('pat_l:  .lobytes ' + ','.join('p_' + n for n in pats) + '\npat_h:  .hibytes ' + ','.join('p_' + n for n in pats))
out.append('drm_l:  .lobytes ' + ','.join('d_' + n for n in drms) + '\ndrm_h:  .hibytes ' + ','.join('d_' + n for n in drms))
table('s_ap', [pats.index(x[0]) for x in S]); table('s_at', [x[1] for x in S]); table('s_ai', [inss.index(x[2]) for x in S])
table('s_bp', [pats.index(x[3]) for x in S]); table('s_bt', [x[4] for x in S]); table('s_bi', [inss.index(x[5]) for x in S])
table('s_d', [drms.index(x[6]) for x in S]); table('s_v', [x[7] for x in S])
table('frq_l', FREQ); table('frq_h', [x >> 8 for x in FREQ])
out.append(f'SONGEND = {len(S)}\nSONGLOOP = {LOOP}\nLEADINS = {inss.index("lead")}')
top = max([note(x) + 1 + 24 for n in pats for x in PAT[n].split() if x not in '.-'])
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen', 'song.inc'), 'w').write('\n'.join(out) + '\n')
print('song:', len(S), 'bars,', len(pats), 'patterns,', len(inss), 'instruments')
