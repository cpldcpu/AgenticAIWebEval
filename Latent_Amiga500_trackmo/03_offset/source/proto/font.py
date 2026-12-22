#!/usr/bin/env python3
"""OFFSET text face: a stroke-built proportional sans (our own drawing).

Glyphs are defined as centre-line stroke paths in a design grid (cap height 100, y up),
rendered at 8x supersampling and reduced:
  text face: hires 640 wide, pixel aspect 2:1 (pixel twice as tall as wide), cap 15 rows,
             x-height 11 rows, 2-bit coverage (4 levels), integer advances, kerning from profiles.
  bold face: cap height 44 pixels, 1 bit, same stroke definitions with a heavier pen.
Outputs data/font_text.bin, data/font_bold.bin (format: proto/font_format.md) and
check/offline/font_specimen.png.   Usage: python font.py
"""
import math, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, '..', 'data'))
CHK = os.path.normpath(os.path.join(HERE, '..', '..', 'check', 'offline'))
Q = 8                       # supersampling per physical unit
FIRST, NCH = 32, 95


class M:
    """weight/metrics: design units are square, cap = 100."""
    def __init__(self, name, u, ar, w, xh_rows, cap_rows, planes, s0px, thr=None):
        self.name, self.u, self.ar, self.planes = name, u, ar, planes
        self.w = w
        self.hw = w / 2
        self.cap_rows = cap_rows
        self.xh_rows = xh_rows
        self.XH = xh_rows * ar / u                    # outer x-height in design units
        self.DOUT = -27.0                             # outer descender
        self.B = self.hw
        self.X = self.XH - self.hw
        self.C = 100 - self.hw
        self.Dc = self.DOUT + self.hw
        self.s0 = s0px / u                            # side bearing of a plain stem, design units
        self.desc_rows = int(math.ceil(-self.DOUT * u / ar)) + 1
        self.sy = u / ar                              # rows per design unit

    def bar(self, y):
        """snap a horizontal bar centre line so that its edges sit on row boundaries"""
        th = self.w * self.sy
        n = round(y * self.sy - th / 2)
        return (n + th / 2) / self.sy

    def wscale(self, w0):
        if isinstance(w0, tuple):
            return w0[1] * self.w
        return w0 * (1 + (self.w - 10) / 10 * 0.30)


TEXT = M('text', 0.30, 2.0, 10.0, 11, 15, 2, 2.8)
BOLD = M('bold', 0.44, 1.0, 10 / 0.44, 32, 44, 1, 3.4)


# ------------------------------------------------------------ geometry helpers
def arc(cx, cy, rx, ry, a0, a1, step=3.0):
    n = max(6, int(abs(a1 - a0) / step))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def ell(cx, cy, rx, ry):
    return arc(cx, cy, rx, ry, 90, 450)


class G:
    def __init__(s):
        s.st, s.dots = [], []

    def s(s_, *pts):
        s_.st.append(list(pts))

    def p(s_, pts):
        s_.st.append(list(pts))

    def dot(s_, x, y, r):
        s_.dots.append((x, y, r))


GLY = {}


def glyph(ch, w0, top='C', bot='B'):
    def deco(f):
        GLY[ch] = (f, w0, top, bot)
        return f
    return deco


# ------------------------------------------------------------ uppercase
@glyph('A', 70)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    yb = m.bar(B + 0.30 * (C - B))
    k = (yb - B) / (C - B)
    xl, xr = l + (Wd / 2 - l) * k, r - (r - Wd / 2) * k
    g.s((l, B), (Wd / 2, C), (r, B))
    g.s((xl, yb), (xr, yb))


def bowl_pair(m, Wd, g, ym, rb):
    """B P R: stem and upper bowl; returns nothing"""
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    ry = (C - ym) / 2
    rx = min(ry * 0.95, r - l - 6)
    xa = r - rx
    g.p([(l, C), (xa, C)] + arc(xa, (C + ym) / 2, rx, ry, 90, -90)[1:] + [(l, ym)])
    return l, r, ry


@glyph('B', 56)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    ym = m.bar((B + C) / 2 + 3)
    g.s((l, B), (l, C))
    ry1 = (C - ym) / 2; rx1 = min(ry1 * 0.95, r - l - 8)
    xa = r - 5 - rx1
    g.p([(l, C), (xa, C)] + arc(xa, (C + ym) / 2, rx1, ry1, 90, -90)[1:] + [(l, ym)])
    ry2 = (ym - B) / 2; rx2 = min(ry2 * 0.95, r - l - 6)
    xb = r - rx2
    g.p([(l, ym), (xb, ym)] + arc(xb, (ym + B) / 2, rx2, ry2, 90, -90)[1:] + [(l, B)])


@glyph('C', 62)
def _(m, Wd, g):
    g.p(arc(Wd / 2, (m.B + m.C) / 2, Wd / 2 - m.hw, (m.C - m.B) / 2, 42, 318))


@glyph('D', 62)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    rx = min((r - l) * 0.62, (C - B) / 2)
    xa = r - rx
    g.p([(l, B), (l, C), (xa, C)] + arc(xa, (B + C) / 2, rx, (C - B) / 2, 90, -90)[1:] + [(l, B)])


@glyph('E', 50)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    ym = m.bar((B + C) / 2)
    g.p([(r, C), (l, C), (l, B), (r, B)])
    g.s((l, ym), (r - 5, ym))


@glyph('F', 46)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    ym = m.bar((B + C) / 2 + 2)
    g.p([(l, B), (l, C), (r, C)])
    g.s((l, ym), (r - 5, ym))


@glyph('G', 66)
def _(m, Wd, g):
    B, C = m.B, m.C
    ym = m.bar((B + C) / 2 - 2)
    g.p(arc(Wd / 2, (B + C) / 2, Wd / 2 - m.hw, (C - B) / 2, 42, 360)[:-1] + [(Wd - m.hw, ym), (Wd / 2 + 2, ym)])


@glyph('H', 60)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    g.s((l, B), (l, C)); g.s((r, B), (r, C))
    ym = m.bar((B + C) / 2)
    g.s((l, ym), (r, ym))


@glyph('I', ('w', 1))
def _(m, Wd, g):
    g.s((Wd / 2, m.B), (Wd / 2, m.C))


@glyph('J', 42)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    rj = (r - l) / 2
    g.p([(r, C), (r, B + rj)] + arc(r - rj, B + rj, rj, rj, 0, -180)[1:] + [(l, B + rj + 8)])


@glyph('K', 58)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    yj = B + 0.40 * (C - B)
    g.s((l, B), (l, C))
    g.s((r, C), (l + 3, yj))
    g.s((l + 0.28 * (r - l), yj + 0.28 * (C - yj)), (r, B))


@glyph('L', 44)
def _(m, Wd, g):
    g.p([(m.hw, m.C), (m.hw, m.B), (Wd - m.hw, m.B)])


@glyph('M', 78)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    g.p([(l, B), (l, C), (Wd / 2, B + 14), (r, C), (r, B)])


@glyph('N', 62)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    g.p([(l, B), (l, C), (r, B), (r, C)])


@glyph('O', 70)
def _(m, Wd, g):
    g.p(ell(Wd / 2, (m.B + m.C) / 2, Wd / 2 - m.hw, (m.C - m.B) / 2))


@glyph('P', 54)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    ym = m.bar((B + C) / 2 - 4)
    g.s((l, B), (l, C))
    ry = (C - ym) / 2; rx = min(ry * 0.95, r - l - 6)
    xa = r - rx
    g.p([(l, C), (xa, C)] + arc(xa, (C + ym) / 2, rx, ry, 90, -90)[1:] + [(l, ym)])


@glyph('Q', 70)
def _(m, Wd, g):
    B, C = m.B, m.C
    g.p(ell(Wd / 2, (B + C) / 2, Wd / 2 - m.hw, (C - B) / 2))
    g.s((Wd * 0.58, B + 16), (Wd - m.hw, B))


@glyph('R', 58)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    ym = m.bar((B + C) / 2 - 3)
    g.s((l, B), (l, C))
    ry = (C - ym) / 2; rx = min(ry * 0.95, r - l - 6)
    xa = r - rx
    g.p([(l, C), (xa, C)] + arc(xa, (C + ym) / 2, rx, ry, 90, -90)[1:] + [(l, ym)])
    g.s((l + (r - l) * 0.42, ym), (r, B))


def s_shape(m, Wd, g, top, bot, mid):
    hw = m.hw
    rx = Wd / 2 - hw
    g.p(arc(Wd / 2, (top + mid) / 2, rx, (top - mid) / 2, 28, 270)[:-1] +
        arc(Wd / 2, (mid + bot) / 2, rx, (mid - bot) / 2, 90, -152))


@glyph('S', 54)
def _(m, Wd, g):
    s_shape(m, Wd, g, m.C, m.B, (m.B + m.C) / 2 + 1)


@glyph('T', 56)
def _(m, Wd, g):
    g.s((m.hw, m.C), (Wd - m.hw, m.C)); g.s((Wd / 2, m.C), (Wd / 2, m.B))


@glyph('U', 60)
def _(m, Wd, g):
    l, r = m.hw, Wd - m.hw
    rx = (r - l) / 2
    g.p([(l, m.C), (l, m.B + rx)] + arc(Wd / 2, m.B + rx, rx, rx, 180, 360)[1:] + [(r, m.C)])


@glyph('V', 66)
def _(m, Wd, g):
    g.p([(m.hw, m.C), (Wd / 2, m.B), (Wd - m.hw, m.C)])


@glyph('W', 96)
def _(m, Wd, g):
    l, r = m.hw, Wd - m.hw
    g.p([(l, m.C), (Wd * 0.27, m.B), (Wd / 2, m.C - 8), (Wd * 0.73, m.B), (r, m.C)])


@glyph('X', 62)
def _(m, Wd, g):
    g.s((m.hw, m.C), (Wd - m.hw, m.B)); g.s((m.hw, m.B), (Wd - m.hw, m.C))


@glyph('Y', 62)
def _(m, Wd, g):
    ym = m.B + 0.42 * (m.C - m.B)
    g.p([(m.hw, m.C), (Wd / 2, ym), (Wd - m.hw, m.C)])
    g.s((Wd / 2, ym), (Wd / 2, m.B))


@glyph('Z', 56)
def _(m, Wd, g):
    g.p([(m.hw, m.C), (Wd - m.hw, m.C), (m.hw, m.B), (Wd - m.hw, m.B)])


# ------------------------------------------------------------ digits
@glyph('0', 52)
def _(m, Wd, g):
    g.p(ell(Wd / 2, (m.B + m.C) / 2, Wd / 2 - m.hw, (m.C - m.B) / 2))


@glyph('1', 34)
def _(m, Wd, g):
    xs = Wd - m.hw
    g.p([(m.hw, m.C - 17), (xs, m.C), (xs, m.B)])


@glyph('2', 50)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    yb = B + 0.52 * (C - B)
    g.p(arc(Wd / 2, (C + yb) / 2, Wd / 2 - m.hw, (C - yb) / 2, 168, -35) + [(l, B), (r, B)])


@glyph('3', 50)
def _(m, Wd, g):
    B, C = m.B, m.C
    mid = m.bar((B + C) / 2 + 3)
    rx = Wd / 2 - m.hw
    g.p(arc(Wd / 2, (C + mid) / 2, rx - 2, (C - mid) / 2, 155, -90) +
        arc(Wd / 2, (mid + B) / 2, rx, (mid - B) / 2, 90, -155)[1:])


@glyph('4', 54)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    yf = m.bar(B + 0.30 * (C - B))
    xs = r - 12
    g.p([(xs, B), (xs, C), (l, yf), (r, yf)])


@glyph('5', 50)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    mb = B + 0.62 * (C - B)
    cy = (mb + B) / 2 + 3
    rx, ry = Wd / 2 - m.hw, (mb - B) / 2 + 3
    a0 = arc(Wd / 2, cy, rx, ry, 142, -150)
    g.p([(r, C), (l + 2, C), (l + 2, a0[0][1] + 4), a0[0]] + a0[1:])


@glyph('6', 50)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    yb = B + 0.62 * (C - B)
    g.p(ell(Wd / 2, (B + yb) / 2, Wd / 2 - m.hw, (yb - B) / 2))
    rt = (r - l) * 0.62
    g.p([(l, (B + yb) / 2)] + [(l, C - 14)] + arc(l + rt, C - 14, rt, 14, 180, 62)[1:])


@glyph('7', 48)
def _(m, Wd, g):
    g.p([(m.hw, m.C), (Wd - m.hw, m.C), (Wd * 0.34, m.B)])


@glyph('8', 50)
def _(m, Wd, g):
    B, C = m.B, m.C
    mid = (B + C) / 2 + 3
    g.p(ell(Wd / 2, (C + mid) / 2, Wd / 2 - m.hw - 3, (C - mid) / 2))
    g.p(ell(Wd / 2, (mid + B) / 2, Wd / 2 - m.hw, (mid - B) / 2))


@glyph('9', 50)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    yb = B + 0.62 * (C - B)
    # 6 rotated by 180 degrees
    sub = G()
    GLY['6'][0](m, Wd, sub)
    for st in sub.st:
        g.p([(Wd - x, B + C - y) for x, y in st])


# ------------------------------------------------------------ lowercase
def bowl(m, Wd, g, x0=None):
    l, r = m.hw, Wd - m.hw
    g.p(ell(Wd / 2, (m.B + m.X) / 2, (r - l) / 2, (m.X - m.B) / 2))


@glyph('a', 48, 'X')
def _(m, Wd, g):
    l, r, B, X = m.hw, Wd - m.hw, m.B, m.X
    ym = m.bar(B + 0.52 * (X - B))
    g.p(ell((l + r) / 2, (B + ym) / 2 - 0.5, (r - l) / 2, (ym - B) / 2))
    top = arc((l + r) / 2, (X + ym) / 2, (r - l) / 2, (X - ym) / 2, 165, 0)
    g.p(top + [(r, B)])


@glyph('b', 50)
def _(m, Wd, g):
    g.s((m.hw, m.C), (m.hw, m.B))
    bowl(m, Wd, g)


@glyph('c', 46, 'X')
def _(m, Wd, g):
    g.p(arc(Wd / 2, (m.B + m.X) / 2, Wd / 2 - m.hw, (m.X - m.B) / 2, 42, 318))


@glyph('d', 50)
def _(m, Wd, g):
    g.s((Wd - m.hw, m.C), (Wd - m.hw, m.B))
    bowl(m, Wd, g)


@glyph('e', 50, 'X')
def _(m, Wd, g):
    l, r, B, X = m.hw, Wd - m.hw, m.B, m.X
    ym = m.bar((B + X) / 2)
    g.p([(l, ym), (r, ym)] + arc(Wd / 2, (B + X) / 2, (r - l) / 2, (X - B) / 2, 0, 322)[1:])


@glyph('f', 34)
def _(m, Wd, g):
    l, r, B, X, C = m.hw, Wd - m.hw, m.B, m.X, m.C
    rh = 15
    xs = l + 2
    yx = m.bar(X)
    g.p([(xs, B), (xs, C - rh)] + arc(xs + rh, C - rh, rh, rh, 180, 68)[1:])
    g.s((l, yx), (xs + 22, yx))


@glyph('g', 50, 'X', 'D')
def _(m, Wd, g):
    l, r, B, X, Dc = m.hw, Wd - m.hw, m.B, m.X, m.Dc
    bowl(m, Wd, g)
    ry = 11
    yd = Dc + ry
    g.p([(r, X), (r, yd)] + arc((l + r) / 2, yd, (r - l) / 2, ry, 0, -150)[1:])


def arch(m, g, l, r, ra, X, B):
    g.p(arc((l + r) / 2, X - ra, (r - l) / 2, ra, 180, 0) + [(r, B)])


@glyph('h', 48)
def _(m, Wd, g):
    l, r = m.hw, Wd - m.hw
    g.s((l, m.B), (l, m.C))
    ra = min((r - l) / 2, 22)
    g.p(arc((l + r) / 2, m.X - ra, (r - l) / 2, ra, 180, 0) + [(r, m.B)])


@glyph('i', ('w', 1), 'C')
def _(m, Wd, g):
    g.s((Wd / 2, m.B), (Wd / 2, m.X))
    g.dot(Wd / 2, 100 - m.hw, m.hw * 1.05)


@glyph('j', 26, 'C', 'D')
def _(m, Wd, g):
    r = Wd - m.hw
    ry = 11
    yd = m.Dc + ry
    g.p([(r, m.X), (r, yd)] + arc(r - 12, yd, 12, ry, 0, -140)[1:])
    g.dot(r, 100 - m.hw, m.hw * 1.05)


@glyph('k', 46)
def _(m, Wd, g):
    l, r, B, X = m.hw, Wd - m.hw, m.B, m.X
    yj = B + 0.36 * (X - B)
    g.s((l, B), (l, m.C))
    g.s((r, X), (l + 3, yj))
    g.s((l + 0.30 * (r - l), yj + 0.30 * (X - yj)), (r, B))


@glyph('l', ('w', 1))
def _(m, Wd, g):
    g.s((Wd / 2, m.B), (Wd / 2, m.C))


@glyph('m', 76, 'X')
def _(m, Wd, g):
    l, r = m.hw, Wd - m.hw
    mid = Wd / 2
    ra = min((mid - l) / 2, 18)
    g.s((l, m.B), (l, m.X))
    g.p(arc((l + mid) / 2, m.X - ra, (mid - l) / 2, ra, 180, 0) + [(mid, m.B)])
    g.p(arc((mid + r) / 2, m.X - ra, (r - mid) / 2, ra, 180, 0) + [(r, m.B)])


@glyph('n', 48, 'X')
def _(m, Wd, g):
    l, r = m.hw, Wd - m.hw
    g.s((l, m.B), (l, m.X))
    ra = min((r - l) / 2, 22)
    g.p(arc((l + r) / 2, m.X - ra, (r - l) / 2, ra, 180, 0) + [(r, m.B)])


@glyph('o', 52, 'X')
def _(m, Wd, g):
    bowl(m, Wd, g)


@glyph('p', 50, 'X', 'D')
def _(m, Wd, g):
    g.s((m.hw, m.X), (m.hw, m.Dc))
    bowl(m, Wd, g)


@glyph('q', 50, 'X', 'D')
def _(m, Wd, g):
    g.s((Wd - m.hw, m.X), (Wd - m.hw, m.Dc))
    bowl(m, Wd, g)


@glyph('r', 34, 'X')
def _(m, Wd, g):
    l, r = m.hw, Wd - m.hw
    g.s((l, m.B), (l, m.X))
    ra = 18
    g.p(arc(l + (r - l), m.X - ra, (r - l), ra, 180, 52))


@glyph('s', 44, 'X')
def _(m, Wd, g):
    s_shape(m, Wd, g, m.X, m.B, (m.B + m.X) / 2 + 0.5)


@glyph('t', 34)
def _(m, Wd, g):
    l, r, B, X = m.hw, Wd - m.hw, m.B, m.X
    xs = l + 7
    rt = 11
    yx = m.bar(X)
    g.p([(xs, 87), (xs, B + rt)] + arc(xs + rt, B + rt, rt, rt, 180, 292)[1:])
    g.s((l, yx), (r, yx))


@glyph('u', 48, 'X')
def _(m, Wd, g):
    l, r = m.hw, Wd - m.hw
    ra = min((r - l) / 2, 22)
    g.p([(l, m.X), (l, m.B + ra)] + arc((l + r) / 2, m.B + ra, (r - l) / 2, ra, 180, 360)[1:])
    g.s((r, m.X), (r, m.B))


@glyph('v', 52, 'X')
def _(m, Wd, g):
    g.p([(m.hw, m.X), (Wd / 2, m.B), (Wd - m.hw, m.X)])


@glyph('w', 76, 'X')
def _(m, Wd, g):
    g.p([(m.hw, m.X), (Wd * 0.27, m.B), (Wd / 2, m.X - 6), (Wd * 0.73, m.B), (Wd - m.hw, m.X)])


@glyph('x', 50, 'X')
def _(m, Wd, g):
    g.s((m.hw, m.X), (Wd - m.hw, m.B)); g.s((m.hw, m.B), (Wd - m.hw, m.X))


@glyph('y', 52, 'X', 'D')
def _(m, Wd, g):
    l, r, X, B, Dc = m.hw, Wd - m.hw, m.X, m.B, m.Dc
    cx = Wd / 2
    ext = (r - cx) * (B - Dc) / (X - B)
    g.s((l, X), (cx, B))
    g.s((r, X), (cx, B), (cx - ext, Dc))


@glyph('z', 46, 'X')
def _(m, Wd, g):
    g.p([(m.hw, m.X), (Wd - m.hw, m.X), (m.hw, m.B), (Wd - m.hw, m.B)])


# ------------------------------------------------------------ punctuation
@glyph('.', ('w', 1.25))
def _(m, Wd, g):
    g.dot(Wd / 2, m.hw * 1.25, m.hw * 1.25)


@glyph(',', ('w', 1.25), 'C', 'D')
def _(m, Wd, g):
    r = m.hw * 1.25
    g.dot(Wd / 2, r, r)
    g.s((Wd / 2, r), (Wd / 2 - 4, m.Dc + 4))


@glyph(':', ('w', 1.25), 'X')
def _(m, Wd, g):
    r = m.hw * 1.25
    g.dot(Wd / 2, r, r)
    g.dot(Wd / 2, m.XH - r, r)


@glyph(';', ('w', 1.25), 'X', 'D')
def _(m, Wd, g):
    r = m.hw * 1.25
    g.dot(Wd / 2, m.XH - r, r)
    g.dot(Wd / 2, r, r)
    g.s((Wd / 2, r), (Wd / 2 - 4, m.Dc + 4))


@glyph('!', ('w', 1.25))
def _(m, Wd, g):
    r = m.hw * 1.25
    g.s((Wd / 2, m.C), (Wd / 2, m.B + 34))
    g.dot(Wd / 2, r, r)


@glyph('?', 44)
def _(m, Wd, g):
    r_ = m.hw * 1.25
    rx = Wd / 2 - m.hw
    cy = m.C - 20
    a = arc(Wd / 2, cy, rx, 20, 165, -55)
    g.p(a + [(Wd / 2, m.B + 34)])
    g.dot(Wd / 2, r_, r_)


@glyph("'", ('w', 1))
def _(m, Wd, g):
    g.s((Wd / 2, m.C), (Wd / 2, m.C - 28))


@glyph('"', 28)
def _(m, Wd, g):
    g.s((m.hw, m.C), (m.hw, m.C - 28)); g.s((Wd - m.hw, m.C), (Wd - m.hw, m.C - 28))


@glyph('-', 30, 'X')
def _(m, Wd, g):
    y = m.bar(m.B + 0.50 * (m.X - m.B))
    g.s((0, y), (Wd, y))


@glyph('/', 38, 'C', 'D')
def _(m, Wd, g):
    g.s((m.hw, m.Dc + 4), (Wd - m.hw, m.C))


@glyph('(', 22, 'C', 'D')
def _(m, Wd, g):
    rx = 20
    g.p(arc(m.hw + rx, (m.C + m.Dc) / 2, rx, (m.C - m.Dc) / 2, 122, 238))


@glyph(')', 22, 'C', 'D')
def _(m, Wd, g):
    rx = 20
    g.p(arc(Wd - m.hw - rx, (m.C + m.Dc) / 2, rx, (m.C - m.Dc) / 2, 58, -58))


@glyph('+', 50, 'X')
def _(m, Wd, g):
    y = m.bar(m.B + 0.50 * (m.X - m.B) + 2)
    g.s((m.hw, y), (Wd - m.hw, y))
    g.s((Wd / 2, y - (Wd - m.w) / 2), (Wd / 2, y + (Wd - m.w) / 2))


@glyph('=', 50, 'X')
def _(m, Wd, g):
    y1 = m.bar(m.B + 0.30 * (m.X - m.B) + 2)
    y2 = m.bar(m.B + 0.72 * (m.X - m.B) + 2)
    g.s((m.hw, y1), (Wd - m.hw, y1)); g.s((m.hw, y2), (Wd - m.hw, y2))


@glyph('&', 64)
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    cx, cy, rx, ry = Wd * 0.40, C - 17, 15.0, 17.0
    top = arc(cx, cy, rx, ry, 235, -45)
    g.p(top + [(l + 8, B + 22)])
    bx, by, brx, bry = Wd * 0.40, B + 19, Wd * 0.40 - m.hw, 19.0
    g.p(arc(bx, by, brx, bry, 150, 330) + [(r, B + 24)])
    g.s((top[0][0], top[0][1]), (r - 2, B))


@glyph('@', 92, 'C', 'D')
def _(m, Wd, g):
    cx, cy = Wd / 2, (m.C + m.Dc) / 2
    rx, ry = Wd / 2 - m.hw, (m.C - m.Dc) / 2
    g.p(arc(cx, cy, rx, ry, 0, 312))
    ic = cx - 3
    g.p(ell(ic, cy, 12, 13))
    g.p([(ic + 12, cy + 13), (ic + 12, cy - 12)] + arc(ic + 12 + 6, cy - 12, 6, 6, 180, 360)[1:] + [(cx + rx, cy)])


@glyph('#', 62, 'C')
def _(m, Wd, g):
    l, r, B, C = m.hw, Wd - m.hw, m.B, m.C
    y1, y2 = m.bar(B + 0.33 * (C - B)), m.bar(B + 0.67 * (C - B))
    g.s((l, y1), (r, y1)); g.s((l, y2), (r, y2))
    g.s((Wd * 0.38, B), (Wd * 0.46, C)); g.s((Wd * 0.62, B), (Wd * 0.70, C))


# ------------------------------------------------------------ rendering
def build(m, ch):
    f, w0, top, bot = GLY[ch]
    Wd = m.wscale(w0)
    wpx = max(1, round(Wd * m.u))
    Wd = wpx / m.u
    g = G()
    f(m, Wd, g)
    return g, Wd, wpx, top, bot


def render_glyph(m, ch, pad=3):
    """returns (coverage float array rows x cols (pixels), wpx, rows_above_baseline_of_row0)"""
    g, Wd, wpx, top, bot = build(m, ch)
    asc_rows = m.cap_rows
    desc_rows = m.desc_rows
    rows = asc_rows + desc_rows
    cw, chh = (wpx + 2 * pad) * Q, int(rows * Q * m.ar)
    sc = Q * m.u
    img = Image.new('L', (cw, chh), 0)
    d = ImageDraw.Draw(img)

    def C(p):
        return ((p[0]) * sc + pad * Q, (100 - p[1]) * sc)
    hw = m.hw * sc
    for st in g.st:
        pts = [C(p) for p in st]
        closed = len(st) > 2 and abs(st[0][0] - st[-1][0]) < 1e-6 and abs(st[0][1] - st[-1][1]) < 1e-6
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy)
            if L < 1e-6:
                continue
            nx, ny = -dy / L * hw, dx / L * hw
            d.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], fill=255)
        interior = range(len(pts)) if closed else range(1, len(pts) - 1)
        for i in interior:
            x, y = pts[i]
            d.ellipse([x - hw, y - hw, x + hw, y + hw], fill=255)
    for (x, y, r) in g.dots:
        px, py = C((x, y))
        d.ellipse([px - r * sc, py - r * sc, px + r * sc, py + r * sc], fill=255)
    a = np.asarray(img) > 127
    # clip to glyph extent (outer): top and bottom
    ytop = 100.0 if top == 'C' else m.XH
    ybot = 0.0 if bot == 'B' else m.DOUT
    rt = int(round((100 - ytop) * sc))
    rb = int(round((100 - ybot) * sc))
    a[:rt] = False
    a[rb:] = False
    return a, wpx, Wd, g


def reduce_cov(a, m):
    rows = a.shape[0] // (Q * m.ar if m.ar == 1 else Q * int(m.ar))
    ry = Q * int(m.ar)
    h, w = a.shape
    return a.reshape(h // ry, ry, w // Q, Q).mean(axis=(1, 3))


def quant(cov, m):
    if m.planes == 1:
        return (cov >= 0.5).astype(np.uint8)
    return np.clip(np.floor(cov * 4 + 0.001), 0, 3).astype(np.uint8)   # 4 levels


def profiles(a, m, wpx, pad=3):
    """left/right ink edge per design row y=0..100 (design units from the ink bbox), None if empty"""
    sc = Q * m.u
    L, R = [], []
    for y in range(0, 101):
        r = int(round((100 - y) * sc - 0.5))
        r = min(max(r, 0), a.shape[0] - 1)
        xs = np.nonzero(a[r])[0]
        if len(xs) == 0:
            L.append(None); R.append(None)
        else:
            L.append((xs[0] - pad * Q) / sc)
            R.append((xs[-1] + 1 - pad * Q) / sc)
    return L, R


class Face:
    pass


def make_face(m, chars):
    face = Face()
    face.m = m
    face.g = {}
    DMAX = 40.0
    for ch in chars:
        a, wpx, Wd, g = render_glyph(m, ch)
        L, R = profiles(a, m, wpx)
        cov = reduce_cov(a, m)
        face.g[ch] = dict(a=a, wpx=wpx, Wd=Wd, L=L, R=R, cov=cov)
    return face


def spacing(face, m):
    """side bearings from optical area, then integer advances"""
    S0 = m.s0
    for ch, e in face.g.items():
        if ch.islower() and ch not in 'bdhklt':
            rows = range(0, int(m.XH) + 1)
        else:
            rows = range(0, 101)
        if ch in ".,:;!'\"-+=":
            e['lsb'] = e['rsb'] = S0 * (0.9 if ch in ".,:;!'\"" else 0.8)
            continue
        dl, dr = [], []
        for y in rows:
            l, r = e['L'][y], e['R'][y]
            dl.append(min(l, 30.0) if l is not None else 30.0)
            dr.append(min(e['Wd'] - r, 30.0) if r is not None else 30.0)
        # only rows where glyph has ink at all contribute fully; empty rows count as 30 (capped)
        al, ar_ = float(np.mean(dl)), float(np.mean(dr))
        e['lsb'] = max(0.75 * S0, S0 - 0.22 * al)
        e['rsb'] = max(0.75 * S0, S0 - 0.22 * ar_)
    # digits tabular
    wmax = max(face.g[c]['Wd'] for c in '0123456789')
    for c in '0123456789':
        e = face.g[c]
        e['lsb'] = S0 + (wmax - e['Wd']) / 2
        e['rsb'] = S0 + (wmax - e['Wd']) / 2
    for ch, e in face.g.items():
        e['adv_f'] = e['lsb'] + e['Wd'] + e['rsb']
        e['lsb_px'] = int(round(e['lsb'] * m.u))
        e['adv'] = max(int(round(e['adv_f'] * m.u)), e['lsb_px'] + e['wpx'] + 1)
    face.space = int(round(0.32 * 100 * m.u))


def kerning(face, m, minpx=2):
    """pair kerning from side profiles (design units). returns dict (a,b) -> px"""
    S0 = m.s0
    target = 2 * S0 * 1.0
    chars = [c for c in face.g if c != ' ']
    kern = {}
    GMAX = 2.2 * target
    for ca in chars:
        ea = face.g[ca]
        for cb in chars:
            eb = face.g[cb]
            LET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
            if not ((ca in LET and (cb in LET or cb in '.,:;\'"-?!)')) or (ca in '.,\'"(' and cb in LET)):
                continue
            if ca.islower() and cb.islower():
                rows = range(0, int(m.XH) + 1)
            elif ca.islower() or cb.islower():
                rows = range(0, 101)
            else:
                rows = range(0, 101)
            gaps, near = [], 1e9
            for y in rows:
                ra, lb = ea['R'][y], eb['L'][y]
                if ra is None or lb is None:
                    continue
                xa = ea['lsb_px'] / m.u + ra if ra is not None else None
                xb = ea['adv'] / m.u + eb['lsb_px'] / m.u + lb if lb is not None else None
                gp = xb - xa
                near = min(near, gp)
                gaps.append(min(gp, GMAX))
            if near > 1e8 or len(gaps) < 6:
                continue
            mean = float(np.mean(gaps))
            # extra: if ends are vertical stems nothing to do
            k = (target - mean) * 0.65 if mean > 1.4 * target else 0.0
            # never close beyond a minimum clearance at the nearest point
            mingap = 1.6 / m.u
            k = max(k, -(near - mingap))
            kp = int(round(k * m.u))
            # kerning only pulls letters together; small positive corrections ignored
            if kp <= -minpx:
                kern[(ca, cb)] = kp
    return kern


def pack_face(face, m, kern, fname):
    chars = list(range(FIRST, FIRST + NCH))
    glyph_tab, data = [], bytearray()
    ent = []
    for c in chars:
        ch = chr(c)
        if ch == ' ':
            ent.append((0, face.space, 0, 0, 0, 0, 0))
            continue
        if ch not in face.g:
            ent.append((0, face.space, 0, 0, 0, 0, 0))
            continue
        e = face.g[ch]
        q = quant(e['cov'], m)
        # tight bbox
        cols = np.nonzero(q.any(axis=0))[0]
        rws = np.nonzero(q.any(axis=1))[0]
        if len(cols) == 0:
            ent.append((0, e['adv'], 0, 0, 0, 0, 0))
            continue
        c0, c1, r0, r1 = cols[0], cols[-1] + 1, rws[0], rws[-1] + 1
        sub = q[r0:r1, c0:c1]
        pad = 3
        xoff = e['lsb_px'] + int(c0) - pad
        yoff = m.cap_rows - int(r0)            # rows above baseline of the first stored row
        wpx, h = c1 - c0, r1 - r0
        stride = (wpx + 15) // 16 * 2
        planes = []
        for pl in range(m.planes):
            bits = ((sub >> pl) & 1).astype(np.uint8)
            padded = np.zeros((h, stride * 8), np.uint8)
            padded[:, :wpx] = bits
            planes.append(np.packbits(padded, axis=1).tobytes())
        ent.append((len(data), e['adv'], xoff, yoff, wpx, h, stride // 2))
        for pl in planes:
            data += pl
    kl = sorted(((ord(a), ord(b), k) for (a, b), k in kern.items()))
    hdr_len = 16
    gt_len = NCH * 8
    kt_off = hdr_len + gt_len
    d_off = kt_off + 4 * len(kl)
    out = bytearray()
    out += b'FNT1' + struct.pack('>BBBB', FIRST, NCH, m.planes, m.cap_rows)
    out += struct.pack('>BBBB', m.xh_rows, m.cap_rows, m.desc_rows, m.cap_rows + m.desc_rows + 2)
    out += struct.pack('>HH', len(kl), kt_off)
    for (off, adv, xoff, yoff, w, h, wpr) in ent:
        out += struct.pack('>HBbbBBB', (d_off + off) if h else 0, adv, xoff, yoff, w, h, wpr)
    for a, b, k in kl:
        out += struct.pack('>BBbB', a, b, k, 0)
    out += data
    assert len(out) < 65536
    with open(fname, 'wb') as fh:
        fh.write(out)
    return len(out), len(kl)


# ------------------------------------------------------------ reader and specimen
def load(fname):
    b = open(fname, 'rb').read()
    assert b[:4] == b'FNT1'
    first, n, planes, cap = b[4:8]
    xh, asc, desc, lh = b[8:12]
    nk, ko = struct.unpack('>HH', b[12:16])
    gl = {}
    for i in range(n):
        off, adv, xoff, yoff, w, h, wpr = struct.unpack('>HBbbBBB', b[16 + 8 * i:24 + 8 * i])
        bmp = None
        if h:
            stride = wpr * 2
            bmp = []
            for pl in range(planes):
                o = off + pl * stride * h
                rows = np.frombuffer(b[o:o + stride * h], np.uint8).reshape(h, stride)
                bmp.append(np.unpackbits(rows, axis=1)[:, :w])
            val = sum(bmp[p].astype(np.uint8) << p for p in range(planes))
            bmp = val
        gl[chr(first + i)] = (adv, xoff, yoff, w, h, bmp)
    kern = {}
    for j in range(nk):
        a, c, k, _ = struct.unpack('>BBbB', b[ko + 4 * j:ko + 4 * j + 4])
        kern[(chr(a), chr(c))] = k
    return dict(first=first, n=n, planes=planes, cap=cap, xh=xh, asc=asc, desc=desc, lh=lh, g=gl, kern=kern)


def layout(font, text, tracking=0):
    """returns list of (char, penx)"""
    x, out, prev = 0, [], None
    for ch in text:
        if prev is not None:
            x += font['kern'].get((prev, ch), 0)
        out.append((ch, x))
        x += font['g'].get(ch, (font['g'][' '][0],))[0] + tracking
        prev = ch
    return out, x


def text_width(font, text):
    return layout(font, text)[1]


def blit(canvas, font, text, x0, base, maxlevel):
    out, w = layout(font, text)
    for ch, px in out:
        e = font['g'].get(ch)
        if not e or e[5] is None:
            continue
        adv, xoff, yoff, wd, h, bmp = e
        ys, xs = base - yoff, x0 + px + xoff
        sub = canvas[ys:ys + h, xs:xs + wd]
        np.maximum(sub, bmp[:sub.shape[0], :sub.shape[1]], out=sub)
    return w


def specimen(text_font, bold_font):
    PAPER = np.array([244, 236, 214], float)
    INK = np.array([44, 14, 78], float)
    HW, HH = 640, 270
    cv = np.zeros((HH, HW), np.uint8)
    y = 26
    lh = 25

    def line(t, x=16, yy=None, f=text_font):
        nonlocal y
        yy = y if yy is None else yy
        blit(cv, f, t, x, yy, 3)
        y += lh

    line('Latent is an AI demogroup')
    # leader dots to a right-aligned value
    lab, val = 'harness', 'Claude Code'
    xv = 640 - 16 - text_width(text_font, val)
    blit(cv, text_font, lab, 16, y, 3)
    xd = 16 + text_width(text_font, lab) + 6
    dw = text_width(text_font, '.')
    while xd + dw < xv - 6:
        blit(cv, text_font, '.', xd, y, 3)
        xd += dw + 3
    blit(cv, text_font, val, xv, y, 3)
    y += lh
    line('Shrinkler by Blueberry')
    line('The quick brown fox jumps over')
    line('the lazy dog. Sphinx of black quartz,')
    line('0123456789  ABCDEFGHIJKLMNOP')
    line('QRSTUVWXYZ  abcdefghijklm')
    line('nopqrstuvwxyz  & + = @ #')
    line('. , : ; ! ? \' " - / ( )  AVATAR To Ty Wa Ye')
    line('Greetings: "Hello, world!" (loading...)')
    # bold sample, lowres pixels doubled horizontally
    bt = np.zeros((70, 320), np.uint8)
    blit(bt, bold_font, 'OFFSET', 10, 52, 1)
    bt2 = np.repeat(bt, 2, axis=1)
    base = np.zeros((HH + 74, HW), np.uint8)
    base[:HH] = cv
    base[HH + 2:HH + 72, :] = bt2 * 3
    img = np.zeros(base.shape + (3,), float)
    lv = base[..., None] / 3.0
    img = PAPER * (1 - lv) + INK * lv
    im = Image.fromarray(img.astype(np.uint8))
    # 2:1 pixel aspect: stretch rows x2, then everything x2 for viewing
    im = im.resize((im.width * 2, im.height * 4), Image.NEAREST)
    return im


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(CHK, exist_ok=True)
    chars = sorted(GLY)
    tface = make_face(TEXT, chars)
    spacing(tface, TEXT)
    tk = kerning(tface, TEXT)
    n1, k1 = pack_face(tface, TEXT, tk, os.path.join(DATA, 'font_text.bin'))
    bface = make_face(BOLD, chars)
    spacing(bface, BOLD)
    bk = kerning(bface, BOLD, minpx=3)
    n2, k2 = pack_face(bface, BOLD, bk, os.path.join(DATA, 'font_bold.bin'))
    print('font_text.bin %d bytes, %d kern pairs; font_bold.bin %d bytes, %d kern pairs' % (n1, k1, n2, k2))
    tf = load(os.path.join(DATA, 'font_text.bin'))
    bf = load(os.path.join(DATA, 'font_bold.bin'))
    specimen(tf, bf).save(os.path.join(CHK, 'font_specimen.png'))
    # glyph sheet for review
    sheet = np.zeros((90, 640), np.uint8)
    x = 4
    for i, ch in enumerate(map(chr, range(33, 127))):
        e = tf['g'].get(ch)
        if not e or e[5] is None:
            continue
        r_ = i // 48
        xx_ = 4 + (i % 48) * 13
        h = e[4]
        yb = 18 + r_ * 22
        sub = sheet[yb - e[2]:yb - e[2] + h, xx_:xx_ + e[3]]
        np.maximum(sub, e[5][:sub.shape[0], :sub.shape[1]], out=sub)
    print('text advances:', {c: tf['g'][c][0] for c in 'HOnoiAVT.'})


if __name__ == '__main__':
    main()
