"""The worlds of CAROUSEL: 0 title, 1 chapel, 2 lighthouse, 3 city, 4 forest, 5 desk, 6 flight into the monitor, 7 end card"""
import math, numpy as np
from geo import *
SNOW, OCHRE, RED, STONE, WOOD, FIR, GROUND, WIN, PATH, WATER = 1, 2, 3, 4, 5, 6, 7, 8, 11, 12
LEAF, GRASS, TIP, POND, CONC, BRICK, ASPH, PLAST, DARK, KEYS_, LETTER, LSIDE, FLOOR, TOPS = 10, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25
WA, WB, WC, NEON, TEXT, LED, SLOT = 30, 31, 32, 33, 34, 35, 36
TEX = 40                                                      # 40...: colours of the title as the monitor shows them
EMIT = {WIN, WA, WB, WC, NEON, TEXT, LED} | set(range(TEX, TEX + 16)); E9 = .0009
def new(): s = Scene(); s.emit = EMIT; return s
def chapel():
    s = new(); Q = dict(w=0.19704186005445765, t0=0.1515201518403256, t1=0.5597727619535796, th=0.8578596069346751, sp=1.16, sr=0.35260101247472386, x=0.2625864173197361, h=0.30107523980431583, r=0.6158586225923759, e=0.3372100323925247, z0=-0.6300725430361321, X1=0.61186905799598, Z1=0.32, S1=0.9017166025904372, X2=0.6910888624960219, Z2=-0.3533662980106672, S2=1.08, cap=0.27999999999999997)      # found by a search for few cells with three faces
    s.table(GROUND, WOOD); s.out([(-.10, 0, .52), (.10, 0, .52), (.13, 0, .92), (-.13, 0, .92)], (0, -1, 0), PATH, E9)
    x, z0, z1, h, r = Q['x'], Q['z0'], .22, Q['h'], Q['r']; s.box(-x, x, 0, h, z0, z1, OCHRE); e, f = Q['e'], .06; ye = h - (e - x) * (r - h) / x
    for q in (-1, 1): s.out([(0, r, z0 - f), (0, r, z1), (q * e, ye, z1), (q * e, ye, z0 - f)], (0, 0, -.2), SNOW)
    s.out([(-x, h, z0), (x, h, z0), (0, r, z0)], (0, .3, 0), OCHRE)
    for q in (-1, 1):
        for zc in (-.42, -.10): s.out([(q * x, .08, zc - .07), (q * x, .23, zc - .07), (q * x, .23, zc + .07), (q * x, .08, zc + .07)], (0, .1, zc), WIN, E9)
    w = Q['w']; t0, t1, th = Q['t0'], Q['t1'], Q['th']; s.box(-w, w, 0, th, t0, t1, STONE); s.pyramid(0, (t0 + t1) / 2, Q['sr'], th - .04, Q['sp'], 4, RED); s.out([(-.085, 0, t1), (.085, 0, t1), (.085, .24, t1), (-.085, .24, t1)], (0, .1, 0), WOOD, E9)
    for q in (-1, 1): s.out([(q * w, .54, .28), (q * w, .72, .28), (q * w, .72, .42), (q * w, .54, .42)], (0, .6, .35), WIN, E9)
    s.out([(-.07, .54, t1), (.07, .54, t1), (.07, .72, t1), (-.07, .72, t1)], (0, .6, 0), WIN, E9)
    for q in (-1, 1):
        for X, Z, S in ((Q['X1'], Q['Z1'], Q['S1']), (Q['X2'], Q['Z2'], Q['S2'])): fir(s, q * X, Z, S, SNOW, Q['cap'])
    return s.finish()
def fir(s, x, z, S, tip, cap=.36): s.pyramid(x, z, .24 * S, .05, .55 * S + .05 * (1 - S), 4, FIR, rot=math.pi / 4); s.pyramid(x, z, .18 * S, .33 * S + .05 * (1 - S), .705 * S + .05 * (1 - S), 4, FIR, cap, tip, rot=math.pi / 4)
def lighthouse():
    s = new(); s.table(WATER, WOOD); s.frustum(0, -.05, .74, .60, 0, .13, 6, STONE, top=GROUND); zt = .22; ra, rb, ya, yb = .23, .145, .13, .82; B = 4
    for i in range(B): u, v = i / B, (i + 1) / B; s.frustum(0, zt, ra + (rb - ra) * u, ra + (rb - ra) * v, ya + (yb - ya) * u, ya + (yb - ya) * v, 6, RED if i % 2 == 0 else SNOW)
    w = .095; s.box(-w, w, yb, yb + .14, zt - w, zt + w, WIN); s.pyramid(0, zt, .20, yb + .13, yb + .28, 4, RED)
    x, z0, z1, h, r = .20, -.50, -.06, .33, .50; s.box(-x, x, .13, h, z0, z1, OCHRE); e = .25; ye = h - (e - x) * (r - h) / x
    for q in (-1, 1): s.out([(0, r, z0 - .05), (0, r, z1 + .05), (q * e, ye, z1 + .05), (q * e, ye, z0 - .05)], (0, 0, -.3), SNOW); s.out([(q * x, .18, -.36), (q * x, .27, -.36), (q * x, .27, -.22), (q * x, .18, -.22)], (0, .2, -.29), WIN, E9)
    for zz in (z0, z1): s.out([(-x, h, zz), (x, h, zz), (0, r, zz)], (0, .4, (z0 + z1) / 2), OCHRE)
    return s.finish()
def city():
    s = new(); s.table(ASPH, WOOD)
    def tower(x, z, w, d, h, m, rows, ws, y0=.0):
        s.box(x - w, x + w, y0, h, z - d, z + d, m, TOPS); hh = (h - y0) / (rows + .35)
        for r in range(rows):
            a = y0 + hh * (r + .55); b = a + hh * .48; q = ws[r % len(ws)]; u, v = w * .72, d * .72
            for g in (-1, 1): s.out([(x - u, a, z + g * d), (x + u, a, z + g * d), (x + u, b, z + g * d), (x - u, b, z + g * d)], (x, a, z), q, E9); s.out([(x + g * w, a, z - v), (x + g * w, a, z + v), (x + g * w, b, z + v), (x + g * w, b, z - v)], (x, a, z), q, E9)
    tower(0, .02, .20, .20, .86, CONC, 4, (WA, WB, WC, WA)); s.box(-.13, .13, .86, 1.10, -.11, .15, NEON, TOPS)
    for q in (-1, 1): tower(q * .55, -.30, .19, .22, .58, BRICK, 2, (WB, WA)); tower(q * .52, .40, .17, .17, .30, CONC, 1, (WC,))
    tower(0, -.64, .19, .15, .44, BRICK, 1, (WC,)); return s.finish()
def forest():
    s = new(); s.table(GRASS, WOOD); n = 8; s.out([(.27 * math.sin((k + .5) * math.pi / 4), 0, .64 + .21 * math.cos((k + .5) * math.pi / 4)) for k in range(n)], (0, -1, .6), POND, E9)
    def tree(x, z, S, y=.30): s.box(x - .055 * S, x + .055 * S, 0, (y + .06) * S, z - .055 * S, z + .055 * S, WOOD); s.frustum(x, z, .20 * S, .36 * S, y * S, (y + .22) * S, 6, LEAF); s.pyramid(x, z, .36 * S, (y + .22) * S, (y + .74) * S, 6, LEAF)
    tree(0, -.16, 1.12)
    for q in (-1, 1): tree(q * .64, .22, .68); fir(s, q * .56, -.52, 1.05, TIP)
    return s.finish()
# ---- the title: letters on the rim of a large table
BAR = {'C': [(0, 0, .3, 1), (0, .8, 1, 1), (0, 0, 1, .2)], 'A': [(0, 0, .3, 1), (.7, 0, 1, 1), (0, .8, 1, 1), (0, .36, 1, .54)], 'R': [(0, 0, .3, 1), (0, .8, 1, 1), (0, .38, 1, .56), (.7, .38, 1, 1), ((.34, .40), (.66, .40), (1, 0), (.66, 0))], 'O': [(0, 0, .3, 1), (.7, 0, 1, 1), (0, .8, 1, 1), (0, 0, 1, .2)],
       'U': [(0, 0, .3, 1), (.7, 0, 1, 1), (0, 0, 1, .2)], 'S': [(0, .8, 1, 1), (0, .41, 1, .59), (0, 0, 1, .2), (0, .41, .3, 1), (.7, 0, 1, .59)], 'E': [(0, 0, .3, 1), (0, .8, 1, 1), (0, .41, .86, .59), (0, 0, 1, .2)], 'L': [(0, 0, .3, 1), (0, 0, 1, .2)]}
LP = dict(w=0.2, h=0.5333319654228075, d=0.11, gap=8.300962366242052, fov=566.4458393481849, cy=78.89790876688951, t=0.33219136077897804, u=0.19558703843520014, dist=4.6, R=2.38)      # found by a search, too
def letters(text=(), Q=None):
    Q = Q or LP; s = new(); s.n = 1; s.sym = False; R = 2.2; s.table(None, WOOD, 32, Q['R'], .16); w, h, d = Q['w'], Q['h'], Q['d']; N = 'CAROUSEL'; tu = {.3: Q['t'], .7: 1 - Q['t'], .2: Q['u'], .8: 1 - Q['u'], .41: .5 - Q['u'] / 2, .59: .5 + Q['u'] / 2, .36: .46 - Q['u'] / 2, .54: .46 + Q['u'] / 2, .38: .47 - Q['u'] / 2, .56: .47 + Q['u'] / 2}
    for i, ch in enumerate(N):
        t = math.radians((i - 3.5) * Q['gap']); c, sn = math.cos(t), math.sin(t); T = lambda u, y, z: ((u * c) + (R + z) * sn, y, -u * sn + (R + z) * c); fr = (sn, 0, c)
        for b in BAR[ch]:
            if not isinstance(b[0], tuple): b = tuple(tu.get(v, v) for v in b)
            q = [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])] if not isinstance(b[0], tuple) else list(b); q = [((u - .5) * w, y * h) for u, y in q]; mid = np.mean(q, 0); ctr = T(mid[0], mid[1], -d / 2); s.out([T(u, y, 0) for u, y in q], ctr, LETTER, E9)
            for k in range(4):
                a, e = q[k], q[(k + 1) % 4]; nx, ny = e[1] - a[1], -(e[0] - a[0]); l = math.hypot(nx, ny); nx /= l; ny /= l
                if ny < -.5: continue                                  # undersides are not seen
                if ny > .5: s.out([T(*a, 0), T(*e, 0), T(*e, -d), T(*a, -d)], ctr, LSIDE, n=(0, 1, 0))
                else: g = 1 if nx > 0 else -1; s.out([T(*a, 0), T(*e, 0), T(*e, -d), T(*a, -d)], ctr, LSIDE, n=(g * c, 0, -g * sn))
    s.cam = lambda k: dict(a=0., pitch=math.radians(17), dist=Q['dist'], fov=Q['fov'], cy=Q['cy'], at=(0, .22, 2.2 - .28)); s.text = [(r, (40 - len(t)) // 2, t, TEXT) for r, t in text]; return s.finish(.12)
def titletex():
    """the end card without its text, as colours: what the monitor shows and what the flight ends on"""
    s = prune(letters()); return np.array([0] + [TEX + TEXM.index(int(m)) for m in s.MAT[1:]], np.uint8)[s.V[0]], [FLAT[m] for m in TEXM]
TEXM = [LETTER, LSIDE, WOOD]; FLAT = {LETTER: 0x67, LSIDE: 0x22, WOOD: 0x29}      # the end card's first light: even, one colour for each material
SCR = (.30, .1875, .475, .031)                                   # monitor: half width and half height of the picture, its middle, its depth
def desk():
    s = new(); s.sym = False; s.plain = 99; s.tex, s.texcol = titletex();                       # small, the letters are shown without their sides
    s.table(WOOD, DARK); hw, hh, yc, zf = SCR
    s.box(-.375, .375, .22, .73, -.28, zf - .001, PLAST, TOPS); s.box(-.24, .24, .24, .66, -.52, -.28, PLAST, TOPS); s.box(-.16, .16, 0, .22, -.36, -.06, DARK)
    s.out([(-hw, yc + hh, zf), (hw, yc + hh, zf), (hw, yc - hh, zf), (-hw, yc - hh, zf)], (0, yc, -1), 0, .0006, (s.tex, [(0, 0), (320, 0), (320, 200), (0, 200)]))
    x, z0, z1, y0, y1 = .36, .28, .72, .05, .12; s.out([(-x, y1, z0), (x, y1, z0), (x, y0, z1), (-x, y0, z1)], (0, -1, .5), DARK); s.out([(-x, 0, z1), (x, 0, z1), (x, y0, z1), (-x, y0, z1)], (0, 0, 0), DARK)
    for q in (-1, 1): s.out([(q * x, 0, z0), (q * x, y1, z0), (q * x, y0, z1), (q * x, 0, z1)], (0, 0, .5), DARK)
    s.out([(-x, 0, z0), (x, 0, z0), (x, y1, z0), (-x, y1, z0)], (0, 0, .5), DARK); g = lambda z: y1 + (y0 - y1) * (z - z0) / (z1 - z0)
    for a, b, l, r in ((.36, .41, -.31, .31), (.44, .49, -.31, .31), (.52, .57, -.31, .10), (.60, .65, -.20, .06), (.55, .64, .16, .28)): s.out([(l, g(a), a), (r, g(a), a), (r, g(b), b), (l, g(b), b)], (0, -1, .5), KEYS_, E9)
    for q in (-1, 1): s.box(q * .66 - .12, q * .66 + .12, 0, .15, -.30, .22, PLAST, TOPS); s.out([(q * .66 - .09, .075, .22), (q * .66 + .09, .075, .22), (q * .66 + .09, .105, .22), (q * .66 - .09, .105, .22)], (q * .66, .1, 0), DARK, E9)
    s.out([(-.66 - .09, .025, .22), (-.66 - .05, .025, .22), (-.66 - .05, .05, .22), (-.66 - .09, .05, .22)], (-.66, .1, 0), LED, E9)
    return s.finish()
NZ = 18
def flight():
    s = desk(); s.n = NZ; s.plain = 8; hw, hh, yc, zf = SCR; end = 550. * 2 * hw / 320                          # the picture is 320 dots wide at this distance
    def cam(k):
        f = min(1, k / (NZ - 1)); e = f * f * (3 - 2 * f); d0, d1 = 4.3, end + zf; d = d0 * (d1 / d0) ** e; g = (d0 - d) / (d0 - d1); g2 = g ** 1.0
        return dict(a=0., pitch=math.radians(25 * (1 - e)), dist=d if f < 1 else d1, fov=550., cy=117 + (100 - 117) * g2, at=(0, .30 + (yc - .30) * g2, 0))
    s.cam = cam; return s
_c = {}
def get(w):
    if w not in _c: _c[w] = prune(make(w))
    return _c[w]
def make(w):
    if w == 0: return letters([(20, 'A MUSIC BOX'), (22, 'FOR THE COMMODORE PLUS/4')])
    if w == 7: return letters([(19, 'MODELS, CODE AND MUSIC'), (21, 'CLAUDE OPUS 5.6'), (23, 'PROMPTS AZURE - LATENT 2026')])
    return [None, chapel, lighthouse, city, forest, desk, flight][w]()
