"""Builds all data of OUTSIDE: picture, sprites, the raster program in two variants, the figure's way, the script and the song."""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../../tools')); sys.path.insert(0, HERE)
from beam import Beam
import land, figure
from land import SKY, FAR, NEAR, LAMP, SHORE, WATER, Y0, H, LAMPS, HOME, MOON
OUT = os.path.join(HERE, '../src')
def put(n, d): open(os.path.join(OUT, n), 'wb').write(bytes(int(v) & 255 for v in d))
def by(name, v, per=40): v = [str(x) for x in v]; return f'{name}:\n' + '\n'.join('        .byte ' + ','.join(v[i:i + per]) for i in range(0, len(v), per)) + '\n'
im, ram = land.full()
FIRST, LAST = 15, 277
# ---------------------------------------------------------------- characters of the landscape
win = im[51 - Y0:251 - Y0, 24:184]
chars, screen, index = [], [], {}
for r in range(25):
    for c in range(40):
        k = tuple(sum(int(win[r * 8 + y, c * 4 + p]) << (6 - 2 * p) for p in range(4)) for y in range(8))
        if k not in index: index[k] = len(chars); chars.append(k)
        screen.append(index[k])
LIMIT = 238                                                  # 239: solid window colour, 240-255: letters
n0 = len(chars); cost = 0
if n0 > LIMIT:                                               # merge those that differ least, rare ones first
    use = np.bincount(screen, minlength=n0).astype(float); A = np.array([[(b >> s) & 3 for b in k for s in (6, 4, 2, 0)] for k in chars])
    D = (A[:, None] != A[None]).sum(2).astype(float) + 40 * ((A[:, None] == 3) != (A[None] == 3)).sum(2); np.fill_diagonal(D, 1e9); alive = np.ones(n0, bool); to = np.arange(n0)
    while alive.sum() > LIMIT:
        C = D * use[:, None]; C[~alive] = 1e9; C[:, ~alive] = 1e9; a, b = np.unravel_index(C.argmin(), C.shape); cost += C[a, b]
        alive[a] = False; to[to == a] = b; use[b] += use[a]
    ren = {k: i for i, k in enumerate(np.where(alive)[0])}; screen = [ren[to[s]] for s in screen]; chars = [chars[k] for k in np.where(alive)[0]]
print(f'characters: {n0} -> {len(chars)}, pixels changed: {int(cost)}')
SOLID = 239
cs = np.zeros(2048, int)
for i, k in enumerate(chars): cs[i * 8:i * 8 + 8] = k
cs[SOLID * 8:SOLID * 8 + 8] = 255
put('gen_chars.bin', cs); put('gen_screen.bin', screen); put('gen_ram.bin', (ram | 8).ravel())
BLANK = screen[index and next(i for i in range(200) if (win[i // 40 * 8:i // 40 * 8 + 8, i % 40 * 4:i % 40 * 4 + 4] == SKY).all())]
# ---------------------------------------------------------------- sprites, from $5800
SPR = (0x5800 - 0x4000) // 64; sprites = []
def spr(bits):
    d = [int(''.join('1' if v else '0' for v in row[b * 8:b * 8 + 8]), 2) for row in np.asarray(bits) for b in range(3)] + [0]
    if d not in sprites: sprites.append(d)
    return SPR + sprites.index(d)
EMPTY = spr(np.zeros((21, 24), bool))
def strip(y, col, x):                                        # sprite with Y = y, x = first double pixel of the picture
    b = np.zeros((21, 24), bool)
    for j in range(21):
        l = y + 1 + j
        if Y0 <= l < Y0 + H: b[j] = im[l - Y0, x:x + 24] == col
        elif l >= Y0 + H: b[j] = True
    return spr(b)
FIG = {n: spr(figure.F[n]) for n in figure.NAMES}
yy, xx = np.mgrid[0:21, 0:24]
m = (xx - 11.5) ** 2 + (yy - 10) ** 2 < 104; m &= ~((xx - 16.5) ** 2 + (yy - 7.5) ** 2 < 74) | False
MOONP = spr(m)
rng = np.random.default_rng(5)
def stars(n):
    b = np.zeros((21, 24), bool)
    for _ in range(n): b[rng.integers(1, 20), rng.integers(1, 23)] = True
    return spr(b)
ST = [stars(5), stars(5), stars(6)]
TUFTS = [(64, 1), (200, 2), (264, 6)]              # x and sprite of the grass between the sides
# ---------------------------------------------------------------- colours of the world outside, one per line
def grad(stops, soft=9):                                     # (line, colour)...; borders are mixed over `soft` lines
    g = np.zeros(LAST + 1 - FIRST, int); pat = (3, 1, 4, 0, 2)
    stops = [(max(FIRST, l), c) for l, c in stops]
    for (l0, c0), (l1, c1) in zip(stops, stops[1:] + [(LAST + 9, 0)]):
        for l in range(l0, min(l1, LAST + 1)):
            k = l - (l1 - soft); g[l - FIRST] = c1 if k >= 0 and l1 <= LAST and soft and pat[l % 5] * soft / 5 < k else c0
    return g
def world(sky_, water):                                      # nothing changes from 14 to 50 and from 257 to the shore
    g = grad(sky_ + [(WATER, water[0][1])]); w = grad(water + [(257, water[-1][1])]); g[WATER - FIRST:] = w[WATER - FIRST:]
    g[:51 - FIRST] = sky_[0][1]; g[257 - FIRST:] = water[-1][1]; g[SHORE - FIRST:] = 0; return g
PAL = dict(
    night=world([(14, 0), (124, 4)], [(171, 4), (186, 11), (236, 11)]),                  # no blue while the window stands in front of it
    deep=world([(14, 0), (72, 6), (112, 4), (132, 14)], [(171, 14), (178, 4), (196, 6), (236, 6)]),
    dawn1=world([(14, 6), (80, 4), (108, 2), (124, 10)], [(171, 10), (178, 2), (190, 4), (214, 6)]),
    dawn2=world([(14, 6), (66, 4), (88, 2), (100, 8), (114, 10), (126, 7)], [(171, 7), (175, 10), (184, 8), (196, 2), (212, 4), (236, 6)]))
BAD = set(range(51, 251, 8))
elig = [l for l in range(FIRST + 1, LAST + 1) if l not in BAD and l - 1 not in BAD]


def beam(name, scr, hires):
    b = Beam(FIRST, LAST, 0xC8 if hires else 0xD8, BAD); first = {}
    P = lambda n: scr + 0x3F8 + n
    ys = [25 + 21 * k for k in range(12)]           # none before line 26: the raster is made stable on line 13
    for k, y in enumerate(ys):
        near = (strip(y, NEAR, 0), strip(y, NEAR, 184)); b.sprite(3, y); b.sprite(5, y)
        if k == 0: prev = near; first['s3'], first['s5'] = near; continue
        e = y
        if near != prev:
            assert e not in BAD, (e, 'pointer change on a badline')
            for n, q, o in zip((3, 5), near, prev):
                if q != o: b.write(e, P(n), q)
        for n in (3, 5):                                     # the next vertical position, soon after the sprite has started
            l = y - 21 + 4 + n
            while l in BAD or l < FIRST: l += 1
            b.write(l, 0xD001 + 2 * n, y & 255)
        prev = near
    far = [88 + 21 * k for k in range(6)]
    b.sprite(6, MOON[1] - 1); b.sprite(1, 18); b.sprite(2, 26)            # not 7: it would push the colour changes into the picture
    for r, v in ((0xD00D, 88), (0xD00C, 344 - 256), (P(6), strip(88, FAR, 184)), (0xD02D, 'FARCOL'), (0xD01D, 0b01101110), (0xD010, 0b01101000)):
        b.write(next(l for l in range(56, 87) if l not in BAD and len(b.w.get(l, ())) < 4), r, v, {0xD010: name + '_d10a', 0xD02D: name + '_farcol'}.get(r))
    for y in far:
        b.sprite(6, y)
        if y > 88:
            b.write(y, P(6), strip(y, FAR, 184)); l = y - 15
            while l in BAD: l += 1
            b.write(l, 0xD00D, y)
    msb = 0b00101000; l = 217
    def later(r, v, lab=None):
        nonlocal l
        while l in BAD or l - 1 in BAD or len(b.w.get(l, ())) >= 4: l += 1
        b.write(l, r, v, lab)
    for x, n in TUFTS:
        b.sprite(n, 257); msb |= (x > 255) << n
    for x, n in TUFTS:
        later(0xD000 + 2 * n, x & 255); later(P(n), EMPTY if hires else strip(257, NEAR, (x + 24) // 2), f'{name}_tuft{n}'); later(0xD027 + n, 0)
    later(0xD01D, 0b01101110); later(0xD010, msb, name + '_d10b')
    for x, n in TUFTS: later(0xD001 + 2 * n, 257 & 255)     # line 257; line 1 is over
    for l_ in elig: b.d021[l_] = int((WALL if hires else PAL['night'])[l_ - FIRST])
    if hires: b.d021[LAST + 1] = 14                          # loaded in time for the border colour below the last line
    ecm = 0x40 if hires else 0
    b.write(249, 0xD011, 0x1B | ecm if hires else 0x13, name + '_d11'); b.write(253, 0xD011, 0x1B | ecm)
    loose = set(range(FIRST, 51)) | set(range(257, LAST + 1))
    return b, b.compile(name, loose), first, msb


WALL = PAL['night'].copy(); WALL[:51 - FIRST] = 14; WALL[251 - FIRST:] = 14


win_b, win_code, first, MSB_B = beam('win', 0x4000, True)
fin_b, fin_code, _, _ = beam('fin', 0x4400, False)
N = LAST + 1 - FIRST
def bgtab(name): return [f'{name}_bg_{l}' if l in set(elig) else 'dummy' for l in range(FIRST, LAST + 1)]
ops = {l: (lab, o, c) for l, lab, o, c in win_b.shutters}
# in the first variant every shutter starts closed
closed = win_code
for l, (lab, o, c) in ops.items():
    if o == 0x8E: closed = closed.replace(f'{lab} = *\n        stx $d016\n', f'{lab} = *\n        sty $d016\n')
    else: closed = closed.replace(f'{lab} = * + 1\n        lda #${o:02x}\n', f'{lab} = * + 1\n        lda #${c:02x}\n')
assert closed.count('stx $d016') == 0
# column 39 while the window is still there: what is outside, in black, with up to five letters redrawn that nobody needs there
c39, r39, glyph = [], [], []
for r in range(25):
    cell = win[r * 8:r * 8 + 8, 156:160]; near = cell == NEAR
    if near.all(): c39.append(0); r39.append(0)
    elif near.sum() < 3 or r > 17: c39.append(32); r39.append(0)
    else:
        g_ = [int(''.join('11' if v else '00' for v in row), 2) for row in near]
        if g_ not in glyph: glyph.append(g_)
        c39.append(27 + glyph.index(g_)); r39.append(0)
assert len(glyph) <= 5, len(glyph)
import story
S = story.build(dict(FIG=FIG, TUFT={n: strip(257, NEAR, (x + 24) // 2) for x, n in TUFTS}, MOONP=MOONP, ST=ST, EMPTY=EMPTY, BLANK=BLANK, stars=[bool((win[r * 8:r * 8 + 8, c * 4:c * 4 + 4] != FAR).all() and (win[r * 8:r * 8 + 8, c * 4:c * 4 + 4] == LAMP).sum() < 3) for r in range(25) for c in range(40)], SOLID=SOLID, screen=screen, ram=ram, chars=chars, land=land))
with open(os.path.join(OUT, 'gen_beams.s'), 'w') as f:
    f.write('        .export runwin, runfin, win_d20\n        .exportzp dummyz\n        .include "gen_const.inc"\ndummy = $0350\ndummyz = 0\n        .segment "WIN"\nrunwin:\n        nop\n        nop\n' + closed + '        sta $d020\nwin_d20 = win_bg_%d\n' % (LAST + 1) + '        rts\n        .segment "FIN"\nrunfin:\n        nop\n        nop\n' + fin_code + '        rts\n        .segment "RODATA"\n')
    for nm in ('win', 'fin'):
        t = bgtab(nm); f.write(f'        .export {nm}_bgl, {nm}_bgh, {nm}_d10a, {nm}_d10b, {nm}_farcol, {nm}_d11\n' + by(f'{nm}_bgl', [f'<{x}' for x in t], 10) + by(f'{nm}_bgh', [f'>{x}' for x in t], 10))
    f.write('        .export win_opl, win_oph, win_opv\n' + by('win_opl', [f'<{ops[l][0]}' for l in range(FIRST, LAST + 1)], 10) + by('win_oph', [f'>{ops[l][0]}' for l in range(FIRST, LAST + 1)], 10) + by('win_opv', [ops[l][1] for l in range(FIRST, LAST + 1)]))
    f.write('        .export c39, glyphs\n' + by('c39', c39) + by('glyphs', [v for g_ in glyph for v in g_]))
    f.write('        .export ' + ', '.join(f'win_tuft{n}' for _, n in TUFTS) + '\n')
    f.write('        .export ' + ', '.join('pal_' + n for n in PAL) + '\n' + ''.join(by('pal_' + n, v) for n, v in PAL.items()))
with open(os.path.join(OUT, 'gen_const.inc'), 'w') as f:
    f.write(f'; generated by gen/build.py\nFARCOL = 11\nFIRST = {FIRST}\nLAST = {LAST}\nNLINES = {N}\nP_EMPTY = {EMPTY}\nP_S3 = {first["s3"]}\nP_S5 = {first["s5"]}\nMOONX = {MOON[0]}\nMOONY = {MOON[1] - 1}\nMSB_BOT = {MSB_B}\nSOLID = {SOLID}\nNLAMPS = {len(LAMPS)}\nNGLYPH = {8 * len(glyph)}\n')
open(os.path.join(OUT, 'gen_story.s'), 'w').write(S)
put('gen_sprites.bin', [v for x in sprites for v in x])
import song
open(os.path.join(OUT, 'gen_song.inc'), 'w').write(song.compile_())
print('sprites:', len(sprites), ' raster code lines:', win_code.count('\n'), fin_code.count('\n'))
