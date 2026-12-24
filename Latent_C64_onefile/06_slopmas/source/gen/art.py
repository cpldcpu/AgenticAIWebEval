"""The pictures: flat shapes in C64 colours, drawn large and reduced to 160 x 160 double-wide dots, then to four colours per cell."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
K = 4; W, H = 320, 160; BG = 6; LAMP = 16                    # colour 16: a fairy light, always the colour RAM's colour of its cell
class Pic:
    def __init__(s, base=None): s.im = Image.new('L', (W * K, H * K), BG) if base is None else base.im.copy(); s.d = ImageDraw.Draw(s.im)
    p = staticmethod(lambda L: [(x * K, y * K) for x, y in L])
    def poly(s, L, c): s.d.polygon(s.p(L), fill=c)
    def ell(s, x, y, rx, ry, c, o=None, w=1.6):
        if o is not None: s.d.ellipse([(x - rx - w) * K, (y - ry - w) * K, (x + rx + w) * K, (y + ry + w) * K], fill=o)
        s.d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=c)
    def line(s, L, w, c, o=None, ow=1.7):
        for ww, cc in (((w + 2 * ow, o), (w, c)) if o is not None else ((w, c),)):
            P = s.p(L); s.d.line(P, fill=cc, width=int(ww * K), joint='curve'); r = ww * K / 2
            for x, y in P: s.d.ellipse([x - r, y - r, x + r, y + r], fill=cc)
    def dots(s): return s.mc()
    def mc(s):
        a = np.array(s.im).reshape(H, K, W // 2, 2 * K).transpose(0, 2, 1, 3).reshape(H, W // 2, -1); o = np.zeros((H, W // 2), int); best = np.zeros((H, W // 2))
        for c in np.unique(a):
            n = (a == c).sum(2) * (1.7 if c == LAMP else 1.); m = n > best; o[m] = c; best[m] = n[m]
        return o
def curve(P, n=14):
    """a smooth line through the points"""
    P = np.array([P[0], *P, P[-1]], float); o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o + [tuple(P[-2])]
def night(s):
    r = np.random.default_rng(4)
    for _ in range(46): x, y = r.uniform(4, 316), r.uniform(4, 100); s.d.rectangle([x * K, y * K, (x + 2) * K, (y + 1.2) * K], fill=int(r.choice([1, 15, 14, 3])))
    s.ell(296, 44, 14, 14, 7); s.ell(289, 40, 12, 12, BG)
    s.poly([(0, 118)] + curve([(0, 118), (50, 98), (110, 114), (170, 100), (240, 112), (290, 96), (320, 104)]) + [(320, 160), (0, 160)], 14)
    for x, h in ((12, 16), (28, 11), (148, 13), (232, 12), (246, 17), (312, 14)):                                    # far firs
        y = 112; [s.poly([(x - w, y - j * h / 3), (x + w, y - j * h / 3), (x, y - j * h / 3 - h * .6)], 4) for j, w in enumerate((7, 5.5, 4))]
    s.poly([(0, 132)] + curve([(0, 132), (70, 124), (150, 131), (230, 122), (320, 130)]) + [(320, 160), (0, 160)], 1)
    for a, b, y in ((0, 90, 150), (110, 190, 154), (210, 320, 148)): s.poly(curve([(a, y + 2), ((a + b) / 2, y - 3), (b, y + 2)]) + [(b, y + 5), (a, y + 5)], 15)
def santa(s, fingers=7, tilt=0., both=False):
    x = 144
    # arm that waves, behind the body
    hx, hy = x + 62 + 5 * tilt, 56
    s.line([(x + 18, 90), (x + 46, 92), (hx - 2, hy + 20)], 13, 2, 0); s.line([(x + 22, 87), (x + 45, 88), (hx - 5, hy + 21)], 4, 10)
    s.line([(hx - 9, hy + 13), (hx + 6, hy + 16)], 7, 1, 0)
    hand(s, hx, hy, fingers, tilt)
    # the other arm, on the belly
    # legs
    for d in (-1, 1): s.line([(x + 11 * d, 128), (x + 12 * d, 143)], 12, 2, 0); s.poly([(x + 5 * d, 141), (x + 19 * d, 141), (x + 27 * d, 150), (x + 27 * d, 153), (x + 4 * d, 153)], 0); s.line([(x + 6 * d, 140), (x + 18 * d, 140)], 4, 1, 0)
    # coat
    s.ell(x, 106, 31, 30, 2, 0); s.poly([(x - 33, 108), (x + 33, 108), (x + 35, 130), (x - 35, 130)], 0); s.poly([(x - 31, 106), (x + 31, 106), (x + 33, 129), (x - 33, 129)], 2)
    s.ell(x - 14, 96, 9, 13, 10); s.ell(x - 11, 98, 9, 13, 2)
    s.line([(x - 31, 129), (x + 31, 129)], 7, 1, 0); s.line([(x, 90), (x, 128)], 5, 1)
    s.poly([(x - 32, 109), (x + 32, 109), (x + 33, 118), (x - 33, 118)], 0); s.poly([(x - 8, 107), (x + 8, 107), (x + 8, 120), (x - 8, 120)], 7); s.poly([(x - 4, 110.5), (x + 4, 110.5), (x + 4, 116.5), (x - 4, 116.5)], 0)
    s.line([(x - 22, 88), (x - 38, 99), (x - 25, 110)], 13, 2, 0); s.line([(x - 24, 86), (x - 38, 96)], 3.5, 10); s.line([(x - 29, 103), (x - 23, 111)], 6, 1, 0); s.ell(x - 18, 113, 6, 5.5, 5, 0)
    # head: beard, face, hat
    s.poly(curve([(x - 21, 62), (x - 25, 78), (x - 14, 94), (x, 101), (x + 14, 94), (x + 25, 78), (x + 21, 62)]), 0)
    s.ell(x, 62, 19, 19, 10, 0); s.poly(curve([(x - 19, 62), (x - 22, 78), (x - 13, 91), (x, 98), (x + 13, 91), (x + 22, 78), (x + 19, 62), (x + 13, 70), (x, 66), (x - 13, 70)]), 1)
    for a in (-10, 0, 10): s.line(curve([(x + a, 80), (x + a * 1.05 + 2, 86), (x + a * .9, 92 - abs(a) * .3)]), 1.6, 15)
    s.line(curve([(x - 13, 72), (x - 6, 69), (x, 71), (x + 6, 69), (x + 13, 72)]), 5.5, 1, 15, 1.1); s.ell(x, 75.5, 4.5, 2.4, 2); s.ell(x, 65.5, 5, 4, 2, 0, 1.2); s.ell(x - 1.5, 64.5, 2, 1.4, 10)
    for d in (-1, 1): s.ell(x + 8 * d, 58, 3.4, 3.8, 1, 0, 1.2); s.ell(x + 8 * d + 1, 58.6, 1.9, 2.4, 0); s.ell(x + 15 * d, 66.5, 3, 2., 2)
    m = lambda L: [(2 * x - a, b) for a, b in L]
    s.poly(m(curve([(x - 20, 50), (x - 15, 34), (x + 2, 25), (x + 20, 28), (x + 33, 42)]) + curve([(x + 33, 42), (x + 24, 40), (x + 18, 42), (x + 20, 50)])), 0)
    s.poly(m(curve([(x - 18, 50), (x - 13, 36), (x + 2, 27.5), (x + 19, 30.5), (x + 31, 41)]) + curve([(x + 31, 41), (x + 23, 37.5), (x + 15, 40), (x + 18, 50)])), 2); s.line(m(curve([(x - 11, 43), (x - 6, 36), (x + 3, 32)])), 3, 10)
    s.line([(x - 19, 48), (x + 19, 48)], 7.5, 1, 0); s.ell(x - 33, 45, 6, 6, 1, 0); s.ell(x - 34, 47, 3.5, 3, 15)
def hand(s, hx, hy, n, tilt=0.):
    """an open mitten-less hand with n fingers. The model has seen many hands"""
    sp = min(208., 27. * (n - 1)); tips = []
    for i in range(n):
        r = math.radians(-90 + 12 * tilt - sp / 2 + sp * i / (n - 1)); l = 21 - 2.5 * abs(i / (n - 1) - .5); tips.append((hx + math.cos(r) * l * 1.25, hy + 4 + math.sin(r) * l))
    s.ell(hx, hy + 4, 11.5, 9.5, 0)
    for t in tips: s.line([(hx, hy + 4), t], 5.2, 10, 0, 2.)
    s.ell(hx, hy + 4, 9.5, 8, 10); s.line(curve([(hx - 5, hy + 5), (hx, hy + 8), (hx + 5, hy + 5)]), 1.6, 2)
def deer(s, nod=0):
    x, y = 276, 100
    for i, lx in enumerate((-25, -13, 1, 14, 26)): s.line([(x + lx * .85, y + 14), (x + lx + (2 if i & 1 else -2), y + 32), (x + lx, y + 50)], 6.5, 9, 0); s.line([(x + lx - 1.5, y + 50.5), (x + lx + 1.5, y + 50.5)], 6.5, 0)
    s.line([(x + 31, y + 2), (x + 37, y - 5)], 7, 1, 0)
    s.ell(x, y + 9, 33, 15.5, 8, 0); s.ell(x + 2, y + 17, 25, 6, 9); s.line([(x - 22, y + 4), (x - 30, y - 14 + nod)], 15, 8, 0)
    hx, hy = x - 34, y - 22 + nod
    for d, tx in ((-1, -9), (1, 9)):
        b = [(hx + 4 + 3 * d, hy - 9), (hx + 4 + tx, hy - 21), (hx + 4 + tx * 2.1, hy - 31)]; s.line(b, 3.4, 15, 0, 1.4); s.line([b[1], (b[1][0] + 8 * d, b[1][1] + 2)], 3.2, 15, 0, 1.4); s.line([b[1], (b[1][0] - 2 * d, b[1][1] - 11)], 3.2, 15, 0, 1.4)
    s.line([(hx + 15, hy - 4), (hx + 23, hy - 8)], 5.5, 8, 0)
    s.ell(hx + 3, hy, 13, 11, 8, 0); s.ell(hx - 9, hy + 6, 9.5, 7, 7, 0); s.ell(hx - 15, hy + 3.5, 3.6, 2.8, 0)
    for e in (-2, 7): s.ell(hx + e, hy - 4, 3.2, 3.6, 1, 0, 1.2); s.ell(hx + e - 1, hy - 3.4, 1.7, 2.1, 0)
    s.line([(hx - 11, hy + 9.5), (hx - 5, hy + 9)], 1.6, 9)
    s.line([(x - 36, y - 11 + nod), (x - 20, y - 8 + nod)], 6, 5, 0); s.line([(x - 23, y - 6 + nod), (x - 20, y + 8 + nod)], 6, 5, 0)
def tree(s, up=True):
    f = (lambda x, y: (x, y)) if up else (lambda x, y: (x, 182 - y)); x = 56; P = lambda L: [f(*q) for q in L]
    s.poly(P([(x - 6, 134), (x + 6, 134), (x + 6, 147), (x - 6, 147)]), 0); s.poly(P([(x - 4, 134), (x + 4, 134), (x + 4, 145), (x - 4, 145)]), 9)
    for y, w, h in ((138, 40, 36), (114, 32, 34), (91, 24, 30), (70, 16, 26)):
        e = [(x - w, y)] + [(x - w + 2 * w * i / 6, y + (4 if i & 1 else -1)) for i in range(1, 6)] + [(x + w, y)]
        s.poly(P([(x, y - h - 2.5)] + [(x + w + 3, y + 1.5)] + [(a, b + 2) for a, b in e[::-1]] + [(x - w - 3, y + 1.5)]), 0); s.poly(P([(x, y - h)] + e[::-1]), 5)
        s.poly(P([(x - 1, y - h + 4), (x - w * .75, y - 3), (x - w * .35, y - 2)]), 13)
        s.line([f(x - w + 2, y - 1), f(x - w * .55, y - 4)], 3.4, 1)
    for a, b in ((-24, 130), (-8, 133), (9, 127), (25, 131), (-17, 108), (0, 112), (17, 106), (-10, 87), (9, 85), (0, 66), (-2, 97), (4, 120)): s.ell(*f(x + a, b), 3.7, 3.3, LAMP, 0, 1.2)
    q = [(x + (9 if i % 2 == 0 else 3.8) * math.sin(i * math.pi / 5) * 1.1, 42 - (9 if i % 2 == 0 else 3.8) * math.cos(i * math.pi / 5)) for i in range(10)]
    s.poly([((a - x) * 1.3 + x, (b - f(x, 42)[1]) * 1.3 + f(x, 42)[1]) for a, b in P(q)], 0); s.poly(P(q), 7)
def banner(s, text, lamps=True):
    s.poly([(6, 1), (314, 1), (314, 23.5), (6, 23.5)], 0); s.poly([(9, 3), (311, 3), (311, 21.5), (9, 21.5)], 2)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 96); n = len(text); cw = 16; x0 = 160 - n * cw / 2; x0 = round(x0 / 8) * 8
    for i, ch in enumerate(text):
        if ch == ' ': continue
        g = Image.new('L', (140, 140), 0); ImageDraw.Draw(g).text((70, 100), ch, font=f, fill=255, anchor='ms'); bb = g.getbbox(); g = g.crop((bb[0], 29, bb[2], 101)); w = 13.6 if ch not in 'I' else 6
        g = g.resize((int(w * K), 15 * K)).point(lambda v: 255 if v > 120 else 0); X = int((x0 + i * cw + (cw - w) / 2) * K); s.im.paste(1, (X, int(4.6 * K)), g)
    if lamps:
        for x in range(12, 316, 16): pass
def cells(a, bg=BG, box=(0, 0, 40, 20)):
    """160 x 160 dots -> for each cell of the box: 8 bitmap bytes, screen byte, colour RAM byte, holds a lamp?"""
    from itertools import combinations
    P = np.array([[0, 0, 0], [255, 255, 255], [129, 51, 56], [117, 206, 200], [142, 60, 151], [86, 172, 77], [46, 44, 155], [237, 241, 113], [142, 80, 41], [85, 56, 0], [196, 108, 113], [74, 74, 74], [123, 123, 123], [169, 255, 159], [112, 109, 235], [178, 178, 178], [255, 255, 0]], float)
    D = ((P[:, None] - P[None]) ** 2).sum(2); D[LAMP] = 9e5; D[LAMP, LAMP] = 0; x0, y0, x1, y1 = box; o = []
    for cy in range(y0, y1):
        for cx in range(x0, x1):
            c = a[cy * 8:cy * 8 + 8, cx * 4:cx * 4 + 4]; u, n = np.unique(c, return_counts=True); lamp = LAMP in u; free = [k for k in u if k not in (bg, LAMP)]; m = 2 if lamp else 3
            if len(free) > m: free = min(combinations(free, m), key=lambda s: sum(k * D[z, list(s) + [bg]].min() for z, k in zip(u, n) if z != LAMP))
            free = sorted(int(k) for k in free); S = [bg, *free] + [bg] * (3 - len(free))
            if lamp: S = [bg, *free, *[bg] * (2 - len(free)), LAMP]
            z = np.array([[int(np.argmin([D[v, k] for k in S])) for v in r] for r in c]); by = [int(r[0] << 6 | r[1] << 4 | r[2] << 2 | r[3]) for r in z]
            o.append((by, S[1] << 4 | S[2], 7 if S[3] == LAMP else S[3], lamp))
    return o
def show(C, w, bg=BG):
    """back to dots, to look at"""
    a = np.zeros((len(C) // w * 8, w * 4), int)
    for i, (by, sc, co, _) in enumerate(C):
        S = [bg, sc >> 4, sc & 15, co]
        for y, b in enumerate(by):
            for x in range(4): a[i // w * 8 + y, i % w * 4 + x] = S[b >> 6 - 2 * x & 3]
    return a
