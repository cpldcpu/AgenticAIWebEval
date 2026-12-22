"""The Rainbow test picture and its expected pixels (M1 prototype), shared by the generator and verify.py.

640x400 hires, 16 colours a line. Colours 0-3 are the same on every line; colours 4-13 are a ramp
that differs on every line (baked into the copper blocks); colours 14 and 15 are animated by the
68000 every frame (value = sky table at (line + 3 * phase) & 63).
Pan: top line t of the 224-line window as a function of the phase: a triangle 0..176..0, 1 line a frame.
"""
import math
import numpy as np

W, H, WIN = 640, 400, 224
CONST = [0xFED, 0xF37, 0x3AB, 0xFC3]            # colours 0-3: paper, pink, teal, yellow
PAN_MAX = H - WIN                               # 176


def _q(v):
    # 3..15: LatentCap's RGB output maps nibbles 0, 1 and 2 all to 0, so the test colours avoid them
    return max(3, min(15, int(round(v))))


def baked(y):
    """Colours 4..13 of line y (RGB4 words)."""
    u = y / 400.0
    ar = 7.5 + 7.5 * math.sin(2 * math.pi * u)
    ag = 7.5 + 7.5 * math.sin(2 * math.pi * (u + 1 / 3))
    ab = 3 + ((y * 5) % 13)
    br = 7.5 + 7.5 * math.sin(2 * math.pi * (2 * u + 0.5))
    bg = 7.5 + 7.5 * math.sin(2 * math.pi * (3 * u + 0.1))
    bb = 15 - ((y * 3) % 13)
    out = []
    for k in range(10):
        f = k / 9.0
        out.append((_q(ar + (br - ar) * f) << 8) | (_q(ag + (bg - ag) * f) << 4) | _q(ab + (bb - ab) * f))
    return out


def sky():
    s14, s15 = [], []
    for i in range(64):
        a = 2 * math.pi * i / 64
        r, g, b = 7.5 + 7.5 * math.sin(a), 7.5 + 7.5 * math.sin(a + 2.1), 7.5 + 7.5 * math.sin(a + 4.2)
        s14.append((_q(r) << 8) | (_q(g) << 4) | _q(b))
        s15.append(((18 - _q(r)) << 8) | (_q(b) << 4) | (18 - _q(g)))
    return s14, s15


S14, S15 = sky()


def palette(y, ph):
    """The 16 colours (RGB4 words) line y shows at animation phase ph."""
    i = (y + 3 * ph) & 63
    return CONST + baked(y) + [S14[i], S15[i]]


def top(ph):
    p = ph % (2 * PAN_MAX)
    return p if p <= PAN_MAX else 2 * PAN_MAX - p


def index_image():
    """400x640 colour indices of the picture."""
    y, x = np.mgrid[0:H, 0:W]
    idx = ((x // 40) + y) & 15
    idx = np.where(x < 8, 14 + (x & 1), idx)
    idx = np.where(x >= 632, 4 + (x & 3), idx)
    idx = np.where((x >= 8) & (x < 16), 1 + (x & 1), idx)
    return idx.astype(np.uint8)


def expected(t, ph, idx=None):
    """224x640x3 RGB4 values of the window with top line t at phase ph."""
    if idx is None:
        idx = index_image()
    out = np.zeros((WIN, W, 3), np.uint8)
    for n in range(WIN):
        pal = np.array([[(c >> 8) & 15, (c >> 4) & 15, c & 15] for c in palette(t + n, ph)], np.uint8)
        out[n] = pal[idx[t + n]]
    return out
