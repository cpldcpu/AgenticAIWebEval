#!/usr/bin/env python3
"""OFFSET mechanism ring generator.

Draws a printing press procedurally at 4x (1280x704), reduces to 1 bit at 320x176,
26 frames per cycle, writes data/mech_ring.bin (delta run-length stream, see
proto/mech_format.md), checks a Python decoder round trip, and writes preview PNGs.

Usage: python mech.py [--nowrite]

Periodicity: every part is a function of t = f/26 that is periodic in t with period 1
(gears advance 16 teeth, rollers whole turns, sheets one sheet pitch, platen one stroke).
Frame 26 is rendered by the same code with t = 1 and must equal frame 0.

Stream format (all big endian):
  header 16 + 4*26 bytes: 'MRNG', u16 nframes, u16 width, u16 height, u16 bytes/row,
         u32 total size, then u32 offset of each frame (from file start).
  frame: records until 7040 bytes are produced. Record byte: bits 7-6 type, 5-0 n
         (n = 0: next byte m, n = 64 + m, so runs are 1..319 bytes).
         0 copy n bytes from the previous frame (frame 0: previous = all zero)
         1 literal: n bytes follow
         2 fill n bytes with $00
         3 fill n bytes with $FF
"""
import math, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw

W, H, S, NF = 320, 176, 4, 26
LW = 5                      # line width at 4x (1.25 px)
THR = 0.5                   # coverage threshold on reduction
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, '..', 'data'))
CHK = os.path.normpath(os.path.join(HERE, '..', '..', 'check', 'offline'))
TAU = 2 * math.pi
HATCH_P, HATCH_W = 12, 4    # hatch period/width at 4x

y1, x1 = np.mgrid[0:H, 0:W]
HATCH = ((x1 + y1) % 3) == 0           # 1 px diagonal lines, 3 px pitch, defined on the 1x grid
HATCH2 = ((x1 - y1) % 3) == 0


def up(m):
    return np.repeat(np.repeat(m, S, 0), S, 1)


def red(m):
    return m.reshape(H, S, W, S).mean(axis=(1, 3)) >= THR


def q(v):
    return round(v * S * 64) / 64.0


def P(pts):
    return [(q(x), q(y)) for x, y in pts]


class Part:
    def __init__(self):
        self.F = Image.new('L', (W * S, H * S), 0)
        self.K = Image.new('L', (W * S, H * S), 0)
        self.G = Image.new('L', (W * S, H * S), 0)
        self.dF, self.dK, self.dG = ImageDraw.Draw(self.F), ImageDraw.Draw(self.K), ImageDraw.Draw(self.G)

    def poly(self, pts, fill=True, outline=True, shade=True, w=LW):
        pts = P(pts)
        if fill:
            self.dF.polygon(pts, fill=255)
        if shade:
            self.dG.polygon(pts, fill=255)
        if outline:
            self.dK.line(pts + [pts[0]], fill=255, width=w, joint='curve')

    def circle(self, c, r, fill=True, outline=True, shade=True, w=LW):
        x, y = c
        bb = [q(x - r), q(y - r), q(x + r), q(y + r)]
        if fill:
            self.dF.ellipse(bb, fill=255)
        if shade:
            self.dG.ellipse(bb, fill=255)
        if outline:
            self.dK.ellipse(bb, outline=255, width=w)

    def line(self, pts, w=LW):
        self.dK.line(P(pts), fill=255, width=w, joint='curve')

    def dot(self, c, r):
        x, y = c
        self.dK.ellipse([q(x - r), q(y - r), q(x + r), q(y + r)], fill=255)


class Canvas:
    def __init__(self):
        self.ink = np.zeros((H * S, W * S), bool)
        self.count = 0

    def commit(self, p, shade=2.0, dark=False):
        F = np.asarray(p.F) > 127
        K = np.asarray(p.K) > 127
        G = np.asarray(p.G) > 127
        self.ink[F] = False
        d = int(shade * S)
        if shade > 0 and G.any():
            if dark:
                band = red(G & ~np.roll(np.roll(G, -2 * d, 0), -2 * d, 1))
                self.ink |= up(band & (HATCH | HATCH2))
            else:
                band = red(G & ~np.roll(np.roll(G, -d, 0), -d, 1))
                self.ink |= up(band & HATCH)
        self.ink |= K
        self.count += 1


# ---------------------------------------------------------------- helpers
def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def rot(c, r, a):
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def gear_poly(c, N, th, m=3.0):
    pr = N * m / 2
    tip, root = pr + 2.2, pr - 2.6
    ar, at = 2.7 / root, 1.2 / tip
    pts = []
    for i in range(N):
        a = th + TAU * i / N
        pts += [rot(c, root, a - ar), rot(c, tip, a - at), rot(c, tip, a + at), rot(c, root, a + ar)]
        pts.append(rot(c, root, a + TAU / N / 2))
    return pts, root


def gear(cv, c, N, th, spokes, hub=4.0, extra=None, shade=4.0):
    p = Part()
    pts, root = gear_poly(c, N, th)
    p.poly(pts)
    rim = root - 3.6
    p.circle(c, rim, fill=False, shade=False)
    for i in range(spokes):
        a = th + TAU * i / spokes
        hw = 1.9
        n = (-math.sin(a), math.cos(a))
        a0, a1 = rot(c, hub, a), rot(c, rim, a)
        sp = [(a0[0] + n[0] * hw, a0[1] + n[1] * hw), (a1[0] + n[0] * hw, a1[1] + n[1] * hw),
              (a1[0] - n[0] * hw, a1[1] - n[1] * hw), (a0[0] - n[0] * hw, a0[1] - n[1] * hw)]
        p.poly(sp, shade=True)
    if extra:
        extra(p)
    p.circle(c, hub, shade=True)
    p.circle(c, 1.4, fill=True, outline=True, shade=False, w=3)
    cv.commit(p, shade=shade)


def mesh(thA, cA, Na, cB, Nb):
    phi = math.atan2(cB[1] - cA[1], cB[0] - cA[0])
    return phi + math.pi + math.pi / Nb - (thA - phi) * Na / Nb


def pulley(cv, c, r, ang, spokes):
    p = Part()
    p.circle(c, r)
    p.circle(c, r - 1.8, fill=False, shade=False)
    hub = max(2.6, r * 0.28)
    for i in range(spokes):
        a = ang + TAU * i / spokes
        p.line([rot(c, hub, a), rot(c, r - 1.8, a)], w=LW + 2 if r > 12 else LW)
    p.circle(c, hub, shade=True)
    p.line([rot(c, hub, ang + 0.4), rot(c, hub * 0.4, ang + 0.4)], w=3)
    cv.commit(p, shade=1.5)


def loop_len(R1, R2, d):
    b = math.acos((R1 - R2) / d)
    return (TAU - 2 * b) * R1 + 2 * b * R2 + 2 * math.sqrt(d * d - (R1 - R2) ** 2)


def belt_path(c1, R1, c2, R2, n=60):
    d = math.hypot(c2[0] - c1[0], c2[1] - c1[1])
    phi = math.atan2(c2[1] - c1[1], c2[0] - c1[0])
    b = math.acos((R1 - R2) / d)
    pts = [rot(c1, R1, phi + b + (TAU - 2 * b) * i / n) for i in range(n + 1)]
    pts += [rot(c2, R2, phi - b + 2 * b * i / n) for i in range(n + 1)]
    return pts


def belt(cv, c1, r1, c2, r2, t, M, nticks):
    R1, R2 = r1 + 1.3, r2 + 1.3
    pts = belt_path(c1, R1, c2, R2)
    pts.append(pts[0])
    pts = np.array(pts)
    seg = np.hypot(*(pts[1:] - pts[:-1]).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1]
    tang = np.gradient(pts, axis=0)
    tang /= np.maximum(np.hypot(*tang.T), 1e-9)[:, None]
    nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    p = Part()
    p.line([tuple(v) for v in pts + nrm * 1.2])
    p.line([tuple(v) for v in pts - nrm * 1.2])
    sp = L / nticks
    for i in range(nticks):
        s = (i * sp + t * M) % L
        k = min(max(np.searchsorted(cum, s) - 1, 0), len(seg) - 1)
        u = (s - cum[k]) / max(seg[k], 1e-9)
        pt = pts[k] * (1 - u) + pts[k + 1] * u
        nn = nrm[k]
        p.line([tuple(pt - nn * 1.2), tuple(pt + nn * 1.2)], w=3)
    cv.commit(p, shade=0)


def solve_belt(c1, r1, r2, phi, M, k, dtarget):
    """centre of pulley 2 such that the loop is a whole number of tick spacings (M/k)."""
    R1, R2 = r1 + 1.3, r2 + 1.3
    sp = M / k
    n = round(loop_len(R1, R2, dtarget) / sp)
    lo, hi = abs(R1 - R2) + 1.0, 600.0
    for _ in range(80):
        d = (lo + hi) / 2
        if loop_len(R1, R2, d) < n * sp:
            lo = d
        else:
            hi = d
    return (c1[0] + d * math.cos(phi), c1[1] + d * math.sin(phi)), n


def roller(cv, c, r, ang, marks=6, shade=1.5):
    p = Part()
    p.circle(c, r)
    p.circle(c, r - 2.2, fill=False, shade=False)
    if r > 6:
        for i in range(marks):
            a = ang + TAU * i / marks
            p.line([rot(c, r - 2.2, a), rot(c, r - 4.6, a)], w=3)
    p.circle(c, 1.5, fill=True, shade=False)
    p.line([rot(c, 1.5, ang), rot(c, r - 2.2, ang)], w=3)
    cv.commit(p, shade=shade)


def rect(p, x0, y0, x1, y1, **kw):
    p.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], **kw)


def bolt(p, c, r=1.6):
    p.circle(c, r, fill=True, shade=False, w=3)
    p.line([(c[0] - r * .6, c[1] + r * .6), (c[0] + r * .6, c[1] - r * .6)], w=3)


# ---------------------------------------------------------------- scene
SHEET_P = 2 * TAU * 8                      # sheet pitch = two turns of 8 px rollers
# gear train, module 3 (pitch radius 1.5 N), 16 teeth advance per cycle
TRAIN = [((16, 32), 8, 4, 3.2), ((46, 32), 12, 3, 4.0), ((88, 32), 16, 4, 4.5),
         ((130, 32), 12, 3, 4.0), ((172, 32), 16, 4, 5.0)]
GD = TRAIN[-1][0]; ND = TRAIN[-1][1]
PIN_R = 17.0
ROD_L = 46.0
BED_Y = 106.0


def sheet_phase(f):
    """0..1 intermittent advance of the sheets, at rest around the strike (f = 0)."""
    return ease((f - 4.0) / 17.0)


def render(f):
    t = f / NF
    cv = Canvas()
    sp = sheet_phase(f)
    # ---- static frame ------------------------------------------------
    p = Part()
    rect(p, 0, 166, 320, 176)
    for x in (10, 60, 110, 160, 210, 260, 310):
        bolt(p, (x, 171))
    cv.commit(p, shade=2)
    p = Part()
    rect(p, 0, 70, 6, 166)
    rect(p, 314, 70, 320, 166)
    for c in ((3, 80), (317, 80), (3, 150), (317, 150)):
        bolt(p, c)
    cv.commit(p, shade=2)
    p = Part()
    rect(p, 128, BED_Y + 1, 216, BED_Y + 13)
    rect(p, 136, BED_Y + 13, 148, 166)
    rect(p, 196, BED_Y + 13, 208, 166)
    for x in (134, 210):
        bolt(p, (x, BED_Y + 7))
    cv.commit(p, shade=2.5)
    p = Part()
    rect(p, 141, 62, 148, BED_Y + 1)
    rect(p, 196, 62, 203, BED_Y + 1)
    rect(p, 139, 58, 150, 63)
    rect(p, 194, 58, 205, 63)
    cv.commit(p, shade=1.5)
    p = Part()
    p.poly([(214, 50), (316, 50), (316, 56), (306, 66), (224, 66), (214, 56)])
    p.line([(220, 56), (310, 56)], w=3)
    cv.commit(p, shade=2, dark=True)
    p = Part()
    rect(p, 6, BED_Y + 1, 128, BED_Y + 4)
    rect(p, 216, BED_Y + 1, 314, BED_Y + 4)
    cv.commit(p, shade=0)
    # ---- gripper chain (behind) ------------------------------------
    p = Part()
    p.line([(6, 85), (314, 85)]); p.line([(6, 88.5), (314, 88.5)])
    cp = SHEET_P / 10
    for i in range(-1, 33):
        x = (i + sp) * cp
        if 6 < x < 314:
            p.line([(x, 85), (x, 88.5)], w=3)
    cv.commit(p, shade=0)
    # ---- belts and pulleys (lower left) ----------------------------
    c1, R1 = (36, 138), 22.0
    r1 = R1 - 1.3
    M = TAU * R1
    r2 = R1 / 2 - 1.3
    c2, n2 = solve_belt(c1, r1, r2, 0.05, M, 15, 66)
    c3, n3 = solve_belt(c2, r2, r2, -1.45, M, 15, 38)
    belt(cv, c1, r1, c2, r2, t, M, n2)
    belt(cv, c2, r2, c3, r2, t, M, n3)
    pulley(cv, c1, r1, TAU * t, 6)
    pulley(cv, c2, r2, TAU * 2 * t, 3)
    pulley(cv, c3, r2, TAU * 2 * t, 4)
    # ---- right belt drive -----------------------------------------
    d1, D1 = (254, 144), 16.0
    M2 = TAU * D1
    rr1, rr2 = D1 - 1.3, D1 / 2 - 1.3
    d2, m2 = solve_belt(d1, rr1, rr2, -0.35, M2, 12, 50)
    belt(cv, d1, rr1, d2, rr2, t, M2, m2)
    pulley(cv, d1, rr1, TAU * t, 5)
    pulley(cv, d2, rr2, TAU * 2 * t, 3)
    # ---- cam and knock-out pin -------------------------------------
    cc = (172, 146)
    ang = TAU * t + 0.6
    E = (cc[0] + 4 * math.cos(ang), cc[1] + 4 * math.sin(ang))
    ytop = E[1] - 12
    p = Part()
    rect(p, 169.5, ytop - 9, 174.5, ytop + 1)
    p.line([(166, ytop), (178, ytop)], w=LW)
    cv.commit(p, shade=1)
    p = Part()
    p.circle(E, 12)
    p.circle(E, 5.5, fill=False, shade=False)
    p.circle(cc, 2.2, fill=True, shade=False)
    p.line([cc, E], w=3)
    cv.commit(p, shade=2)
    # ---- gear train ------------------------------------------------
    def chain(t_):
        th = [TAU * (16.0 / TRAIN[0][1]) * t_]
        for k in range(1, len(TRAIN)):
            th.append(mesh(th[-1], TRAIN[k - 1][0], TRAIN[k - 1][1], TRAIN[k][0], TRAIN[k][1]))
        return th
    th, th0 = chain(t), chain(0.0)
    pa = th[-1] + math.pi / 2 - th0[-1]    # crank pin angle, straight down at f = 0

    def cw(p):
        a = pa + math.pi
        pts = [rot(GD, 7, a - 0.7), rot(GD, 17, a - 0.7), rot(GD, 17, a + 0.7), rot(GD, 7, a + 0.7)]
        p.poly(pts, shade=True)
    for k, (c_, N_, sp_, hub_) in enumerate(TRAIN):
        gear(cv, c_, N_, th[k], sp_, hub=hub_, extra=cw if k == len(TRAIN) - 1 else None)
    pin = rot(GD, PIN_R, pa)
    yc = pin[1] + math.sqrt(ROD_L ** 2 - (pin[0] - GD[0]) ** 2)
    cross = (GD[0], yc)
    p = Part()
    a = math.atan2(cross[1] - pin[1], cross[0] - pin[0])
    n = (-math.sin(a), math.cos(a))
    hw0, hw1 = 3.0, 2.0
    p.poly([(pin[0] + n[0] * hw0, pin[1] + n[1] * hw0), (cross[0] + n[0] * hw1, cross[1] + n[1] * hw1),
            (cross[0] - n[0] * hw1, cross[1] - n[1] * hw1), (pin[0] - n[0] * hw0, pin[1] - n[1] * hw0)])
    p.circle(pin, 3.4)
    p.circle(pin, 1.2, fill=True, shade=False, w=3)
    cv.commit(p, shade=1.5)
    p = Part()
    rect(p, 150, yc - 3, 194, yc + 9)
    rect(p, 164, yc - 8, 180, yc - 3)
    p.line([(150, yc + 4), (194, yc + 4)], w=3)
    p.circle(cross, 2.8)
    p.circle(cross, 1.0, fill=True, shade=False, w=3)
    cv.commit(p, shade=2)
    # ---- sheets ----------------------------------------------------
    for i in range(-5, 7):
        cx = 172 + (i + sp) * SHEET_P
        if cx + 50 < 0 or cx - 42 > 320:
            continue
        p = Part()
        x0, x1, yb, yt, sk = cx - 42, cx + 42, BED_Y, BED_Y - 7, 7
        p.poly([(x0, yb), (x1, yb), (x1 + sk, yt), (x0 + sk, yt)], shade=False)
        p.line([(x0 + 10, yb - 2.6), (x0 + 60, yb - 2.6)], w=3)
        cv.commit(p, shade=0)
    p = Part()
    open_ = max(0.0, math.sin(math.pi * min(1.0, max(0.0, (f - 20.0) / 5.0))))
    for i in range(-5, 7):
        xe = 172 + (i + sp) * SHEET_P + 42
        if xe < 0 or xe - 12 > 320:
            continue
        rect(p, xe - 8, BED_Y - 6.5, xe, BED_Y - 2, shade=False)
        p.line([(xe - 4, BED_Y - 6.5), (xe - 4, 88)], w=3)
        a = -open_ * 0.8
        tip = (xe - 4 + 6 * math.cos(a), BED_Y - 8.0 + 6 * math.sin(a))
        p.line([(xe - 4, BED_Y - 6.5), tip], w=LW)
        p.dot(tip, 1.6)
    cv.commit(p, shade=0)
    # ---- slider crank (left): crank wheel, rod, slider ---------------
    cx_, cy_ = 22, 76
    p = Part()
    rect(p, 40, 70, 84, 73.5)
    rect(p, 40, 82.5, 84, 86)
    cv.commit(p, shade=1)
    ca = TAU * t + 1.0
    pn = rot((cx_, cy_), 7.5, ca)
    sx = pn[0] + math.sqrt(30.0 ** 2 - (pn[1] - cy_ - 2) ** 2)
    p = Part()
    p.circle((cx_, cy_), 11)
    p.circle((cx_, cy_), 2.4, fill=True, shade=False)
    p.line([(cx_, cy_), pn], w=LW)
    p.circle(pn, 2.2, fill=True, shade=False)
    cv.commit(p, shade=2.5)
    p = Part()
    p.line([pn, (sx, cy_ + 2)], w=LW)
    p.circle(pn, 2.2)
    cv.commit(p, shade=0)
    p = Part()
    rect(p, sx - 3, 74, sx + 9, 82)
    p.line([(sx, 78), (sx + 6, 78)], w=3)
    cv.commit(p, shade=2)
    # ---- feed rollers ----------------------------------------------
    rr = sp * SHEET_P / 8.0
    for x in (50, 282):
        roller(cv, (x, BED_Y - 3.6 - 8), 8, -rr, 5)
        roller(cv, (x, BED_Y + 8 - 0.0), 8, rr, 5)
    # ---- ink roller train ------------------------------------------
    R = []
    c = (238, 28); r = 14
    R.append((c, r, 1))
    c = rot(c, r + 7, -0.61); R.append((c, 7, -2))
    c = rot(c, 21, 0.61); R.append((c, 14, 1))
    c = rot(c, 21, -0.61); R.append((c, 7, -2))
    for (cc_, rad, turns) in R:
        roller(cv, cc_, rad, TAU * turns * t + 0.3, 6 if rad > 10 else 4)
    roller(cv, (265, 52), 11, -TAU * t, 5)
    piv = (300, 40)
    d_c = rot(piv, 24, math.pi - 0.15 + 0.14 * math.sin(TAU * t))
    arm = Part()
    arm.line([piv, d_c], w=LW + 2)
    arm.circle(piv, 3.2)
    cv.commit(arm, shade=0)
    roller(cv, d_c, 6, TAU * 2 * t, 3)
    return cv.ink, cv.count


def reduce(ink):
    return red(ink)


def frames_1bit():
    out = []
    parts = 0
    for f in range(NF + 1):
        ink, parts = render(f)
        out.append(reduce(ink))
    assert (out[NF] == out[0]).all(), 'frame 26 != frame 0: %d px differ' % (out[NF] != out[0]).sum()
    return out[:NF], parts


# ---------------------------------------------------------------- codec
BPR = W // 8
NBYTES = BPR * H            # 7040 bytes per frame
MAXC = 319                  # longest run in one record


def pack(fr):
    return np.packbits(fr.astype(np.uint8), axis=1).reshape(-1)


def put(out, ty, n, data=b''):
    """record: byte (ty<<6 | n) for n 1..63, else (ty<<6) then byte n-64 (64..319)."""
    while n > 0:
        c = min(n, MAXC)
        if c < 64:
            out.append((ty << 6) | c)
        else:
            out.append(ty << 6)
            out.append(c - 64)
        if ty == 1:
            out.extend(data[:c])
            data = data[c:]
        n -= c


def emit_span(out, cur, a, j):
    while a < j:
        v = int(cur[a])
        if v in (0, 0xFF):
            b = a
            while b < j and cur[b] == v:
                b += 1
            if b - a >= 3:
                put(out, 2 if v == 0 else 3, b - a)
                a = b
                continue
        b = a
        while b < j:
            v = int(cur[b])
            if v in (0, 0xFF):
                e = b
                while e < j and cur[e] == v:
                    e += 1
                if e - b >= 3:
                    break
            b += 1
        if b == a:
            b = a + 1
        put(out, 1, b - a, bytes(cur[a:b].tolist()))
        a = b


def encode_frame(prev, cur, maxgap=2):
    n = len(cur)
    diff = cur != prev
    spans = []
    i = 0
    while i < n:
        if not diff[i]:
            i += 1
            continue
        j = i
        while True:
            while j < n and diff[j]:
                j += 1
            k = j
            while k < n and not diff[k]:
                k += 1
            if k < n and k - j <= maxgap:
                j = k
                continue
            break
        spans.append((i, j))
        i = j
    out = bytearray()
    pos = 0
    for s_, e in spans:
        put(out, 0, s_ - pos)
        emit_span(out, cur, s_, e)
        pos = e
    put(out, 0, n - pos)
    return bytes(out)


def decode_frame(prev, data, pos):
    cur = np.zeros(NBYTES, np.uint8)
    i = 0
    while i < NBYTES:
        h = data[pos]
        pos += 1
        ty, n = h >> 6, h & 63
        if n == 0:
            n = 64 + data[pos]
            pos += 1
        if ty == 0:
            cur[i:i + n] = prev[i:i + n]
        elif ty == 1:
            cur[i:i + n] = np.frombuffer(data[pos:pos + n], np.uint8)
            pos += n
        elif ty == 2:
            cur[i:i + n] = 0
        else:
            cur[i:i + n] = 0xFF
        i += n
    assert i == NBYTES
    return cur, pos


def build_stream(frames):
    words = [pack(fr) for fr in frames]
    blobs = []
    prev = np.zeros(NBYTES, np.uint8)
    for w_ in words:
        blobs.append(encode_frame(prev, w_))
        prev = w_
    hdr_len = 16 + 4 * NF
    offs, pos = [], hdr_len
    for b in blobs:
        offs.append(pos)
        pos += len(b)
    hdr = b'MRNG' + struct.pack('>HHHHI', NF, W, H, BPR, pos) + struct.pack('>%dI' % NF, *offs)
    assert len(hdr) == hdr_len, len(hdr)
    return hdr + b''.join(blobs), blobs, words


def decode_stream(data):
    assert data[:4] == b'MRNG'
    nf, w, h, bpr, total = struct.unpack('>HHHHI', data[4:16])
    assert total == len(data)
    offs = struct.unpack('>%dI' % nf, data[16:16 + 4 * nf])
    prev = np.zeros(bpr * h, np.uint8)
    out = []
    for o in offs:
        prev, _ = decode_frame(prev, data, o)
        out.append(prev)
    return out


# ---------------------------------------------------------------- previews
CREAM = np.array([244, 236, 214], float)
INKS = {'y': np.array([252, 214, 40], float), 'p': np.array([255, 60, 140], float),
        't': np.array([0, 150, 150], float), 'k': np.array([38, 14, 58], float)}


def to_img(fr, scale=1):
    a = np.where(fr[..., None], INKS['k'], CREAM).astype(np.uint8)
    im = Image.fromarray(a)
    return im.resize((W * scale, H * scale), Image.NEAREST) if scale != 1 else im


def ghost(frames, phase, lag=1):
    img = np.tile(CREAM, (H, W, 1))
    for plane, c in ((3, 't'), (2, 'p'), (1, 'y')):
        m = frames[(phase - plane * lag) % NF][..., None]
        img = np.where(m, img * INKS[c] / 255.0, img)
    img = np.where(frames[phase % NF][..., None], INKS['k'], img)
    return Image.fromarray(img.astype(np.uint8))


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(CHK, exist_ok=True)
    frames, nparts = frames_1bit()
    print('frame 26 == frame 0: OK;  layers drawn per frame:', nparts)
    stream, blobs, words = build_stream(frames)
    for a, b in zip(decode_stream(stream), words):
        assert (a == b).all()
    print('round trip OK')
    sizes = [len(b) for b in blobs]
    print('total %d bytes, worst frame %d (frame %d), frame0 %d' % (len(stream), max(sizes), sizes.index(max(sizes)), sizes[0]))
    print('per frame:', sizes)
    if '--nowrite' not in sys.argv:
        with open(os.path.join(DATA, 'mech_ring.bin'), 'wb') as fh:
            fh.write(stream)
    cols = 6
    rows = (NF + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (W + 4), rows * (H + 4)), (120, 110, 100))
    for i, fr in enumerate(frames):
        sheet.paste(to_img(fr), ((i % cols) * (W + 4), (i // cols) * (H + 4)))
    sheet.save(os.path.join(CHK, 'mech_contact.png'))
    g = Image.new('RGB', (2 * 2 * W + 8, 2 * 2 * H + 8), (120, 110, 100))
    for i, p_ in enumerate([0, 6, 13, 19]):
        g.paste(ghost(frames, p_).resize((2 * W, 2 * H), Image.NEAREST), ((i % 2) * (2 * W + 8), (i // 2) * (2 * H + 8)))
    g.save(os.path.join(CHK, 'mech_ghost.png'))
    to_img(frames[0], 3).save(os.path.join(CHK, 'mech_f00_3x.png'))
    to_img(frames[9], 3).save(os.path.join(CHK, 'mech_f09_3x.png'))


if __name__ == '__main__':
    main()
