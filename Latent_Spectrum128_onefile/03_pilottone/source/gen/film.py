"""Everything that the line engine shows. On every line it chooses the red or the cyan screen (or the blue and the yellow one).
Films, 192 lines, 32 bytes per picture: 16 pieces from top to bottom (lines, + 128 for the second colour), one change of a column of cells (column, mask,
first line, lines), four lines to write, bit pattern which of them are set, left and right edge for them.
Records for the parts that fill the whole television picture, 16 bytes per picture: 11 registers of the AY, position of the stripes, lines of the border,
one column of a text (column + 128 for screen 7, number of the pattern, first row of cells)."""
import math, os, sys, numpy as np
import engine as Q, scenes as S, cube
here = os.path.dirname(os.path.abspath(__file__)); SRC = here + '/../src/'
smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., t)))
lerp = lambda a, b, t: a + (b - a) * t
BAR = 96; STRIPE = 16
def cuts(col): c = np.bitwise_xor.accumulate(np.concatenate([np.zeros(1, int), col])); return [y for y in range(len(col)) if col[y]]
# where the live scenes begin: outline and stripes of the cylinder and of the cube, seen from the front
_c = S.cylinder(0); _s = np.bitwise_xor.accumulate(_c.S, 0); CYL = dict(xl=int(np.nonzero(_s[64])[0][0]), xr=int(np.nonzero(_s[64])[0][-1]) + 1, yt=int(np.nonzero(_s[:, 128])[0][0]) + 32, yb=int(np.nonzero(_s[:, 128])[0][-1]) + 33)
_l = _c.any()[:, 128]; CYL['cut'] = [CYL['yt']] + [y + 32 for y in range(1, 128) if _l[y] and _l[y - 1] and _l[y] != _l[y - 1]] + [CYL['yb']]; assert _l[CYL['yt'] - 32] == 2      # begins with red
_q = cube.picture(0, 0); SQ = dict(xl=_q[4] + 64, xr=_q[5] + 64, yt=_q[2][0][8] + 32, yb=_q[3][1][8] + 32); SQ['cut'] = [SQ['yt']] + [int(y) + 32 for y in np.nonzero(_q[0][:, 64])[0]] + [SQ['yb']]
CYLMASK = np.zeros((192, 256), bool); CYLMASK[32:160] = _s[:, :256] > 0
SQMASK = np.zeros((192, 256), bool); SQMASK[32:160, 64:192] = np.bitwise_xor.accumulate(_q[1], 0)[:, :128] > 0


class Film:
    """keeps the bits of both screens and finds the changes that lead to the wanted rectangle, a few in each picture"""
    def __init__(s, bits, rect, phase=0): s.phase = phase; s.b = bits.copy(); s.r = list(rect); s.out = []; s.seen = []; s.n = 0
    def frame(s, colours, rect):
        xl, xr, yt, yb = s.r; X0, X1, Y0, Y1 = [int(round(v)) for v in rect]; f = s.n; s.n += 1
        runs = []
        for y in range(192):
            q = colours[y] if yt <= y < yb else (runs[-1][1] if runs else 0)
            if runs and runs[-1][1] == q: runs[-1][0] += 1
            else: runs.append([1, q])
        while len(runs) > 16: j = min(range(1, len(runs) - 1), key=lambda j: runs[j][0]); runs[j - 1][0] += runs[j][0] + runs[j + 1][0]; del runs[j:j + 2]
        while len(runs) < 16 or max(r[0] for r in runs) > 127:
            j = max(range(len(runs)), key=lambda j: runs[j][0]); a = runs[j][0] // 2; runs[j:j + 1] = [[a, runs[j][1]], [runs[j][0] - a, runs[j][1]]]
        assert len(runs) == 16 and sum(r[0] for r in runs) == 192
        line = np.repeat([r[1] for r in runs], [r[0] for r in runs]); s.seen.append((s.b.copy(), line))
        # changes that are seen from the next picture on. Lines first, then the edges reach over all lines
        lines, sets, lim = [], 0, 1 if abs(xr - xl) > 200 else 2
        for _ in range(lim):
            if yt < Y0: lines.append(yt); yt += 1
            elif yt > Y0: yt -= 1; sets |= 1 << len(lines); lines.append(yt)
            if yb > Y1: yb -= 1; lines.append(yb)
            elif yb < Y1: sets |= 1 << len(lines); lines.append(yb); yb += 1
        for k, y in enumerate(lines): s.b[y] = False; s.b[y, xl:xr] = bool(sets >> k & 1)
        old = (xl, xr); edge = [255, 0, 0, 0]
        if (f + s.phase + 1) % 48 >= 4 and len(lines) <= 2:                       # the music needs the time when new patterns begin
            if f % 2 == 0 and X0 != xl:
                if X0 > xl: c = xl // 8; g = min(X0, c * 8 + 8); m = 255 >> (g - c * 8) if g < c * 8 + 8 else 0
                else: c = (xl - 1) // 8; g = max(X0, c * 8); m = 255 >> (g - c * 8)
                xl = g; edge = [c, m, yt, yb - yt]
            elif f % 2 == 1 and X1 != xr:
                if X1 < xr: c = (xr - 1) // 8; g = max(X1, c * 8); m = 255 << (8 - (g - c * 8)) & 255
                else: c = xr // 8; g = min(X1, c * 8 + 8); m = 255 << (8 - (g - c * 8)) & 255
                xr = g; edge = [c, m, yt, yb - yt]
        if edge[0] < 255: s.b[yt:yb, edge[0] * 8:edge[0] * 8 + 8] = [edge[1] >> (7 - i) & 1 for i in range(8)]
        s.r = [xl, xr, yt, yb]; s.out.append(bytes([r[0] | r[1] << 7 for r in runs] + edge + (lines + [255] * 4)[:4] + [sets, old[0], old[1] & 255] + [0] * 5))


def index(cut, y):                                              # number of the stripe at a line, with fractions
    return float(np.interp(y, cut, range(len(cut))))
ROLL1 = 146                                                      # position of the stripes when the opening ends (384 - 92) / 2
def rolled(y, k, unit, mid=96.):                                 # a sheet bent with curvature k: position on it, in stripes
    a = min(.9995, max(-.9995, k * (y - mid))); return (math.asin(a) / k if k > 1e-6 else y - mid) / unit


def film1(n=3 * BAR, hold=24):
    """the band gets narrower and rolls up; ends as the cylinder"""
    f = Film(np.ones((192, 256), bool), (0, 256, 0, 192)); C = CYL['cut']; mid = (C[0] + C[-1]) / 2; R = (C[-1] - C[0]) / 2; m = n - hold; U1 = (len(C) - 1) / 2
    start = (ROLL1 + 96) / STRIPE; v = [.5 + .9 * smooth((t - 40) / 90) - 1.4 * smooth((t - m + 70) / 60) for t in range(n)]; s = np.cumsum(v) / STRIPE
    end = start + s[-1]; fix = (U1 - end + 1) % 2 - 1; s = s * (1 + fix / s[-1])
    for t in range(n):
        k = smooth((t - 96) / (m - 126)) ** 1.6 / R; h = min(96, 1 / k if k else 1e9); q = smooth((t - m + 40) / 36); w = lerp(128, 88, smooth(t / 90)); w = lerp(w, (CYL['xr'] - CYL['xl']) / 2, smooth((t - 110) / (m - 130))); off = 2 * round((start + s[t] - U1) / 2); c = []
        for y in range(192):
            u = start + s[t] + rolled(y + .5, k, STRIPE, lerp(96, mid, smooth((t - 96) / 80))); u = lerp(u, index(C, y + .5) + off, q); c.append(int(math.floor(u)) & 1)
        x = (CYL['xl'] + CYL['xr']) / 2; md = lerp(96, mid, smooth((t - 96) / 80)); f.frame(c, (max(0, lerp(128, x, q) - w), min(256, lerp(128, x, q) + w), max(0, md - h), min(192, md + h)) if t < m - 2 else (CYL['xl'], CYL['xr'], CYL['yt'], CYL['yb']))
    return f
def film2(n=BAR - 14, hold=24):
    """the cylinder flattens into the square"""
    f = Film(CYLMASK, (CYL['xl'], CYL['xr'], CYL['yt'], CYL['yb']), 14); m = n - hold
    for t in range(n):
        q = smooth(t / (m - 6)); A = {k: lerp(CYL[k], SQ[k], q) for k in ('xl', 'xr', 'yt', 'yb')}; c = []
        for y in range(192): u = index(CYL['cut'], y + .5); v = index(SQ['cut'], y + .5); c.append(int(math.floor(lerp(u, v, q) + 1e-6)) & 1)
        f.frame(c, (A['xl'], A['xr'], A['yt'], A['yb']))
    return f
def film3(n=4 * BAR - 14, last=ROLL1):
    """back: the square grows, bends into a cylinder, unrolls and fills the picture"""
    f = Film(SQMASK, (SQ['xl'], SQ['xr'], SQ['yt'], SQ['yb']), 14); C = SQ['cut']; R = 50.; m = n - 20
    v = [1.3 * smooth((t - 40) / 80) - .8 * smooth((t - m + 60) / 50) for t in range(n)]; s = np.cumsum(v) / STRIPE; U = 2.5
    end = U + s[-1]; want = (0 + 96) / STRIPE; fix = (want - end + 1) % 2 - 1; s = s * (1 + fix / s[-1])
    for t in range(n):
        q = smooth((t - 10) / 70); k = (1 - smooth((t - 170) / (m - 190))) ** 1.6 / R; h = lerp((C[-1] - C[0]) / 2, min(96, 1 / k if k > 1e-6 else 1e9), q); w = lerp((SQ['xr'] - SQ['xl']) / 2, 84, smooth((t - 10) / 130)); w = lerp(w, 128, smooth((t - m + 100) / 90)); off = 2 * round(s[t] / 2); c = []
        for y in range(192): u = U + s[t] + rolled(y + .5, max(k, 1e-7), STRIPE); u = lerp(index(C, y + .5) + s[t], u, q); c.append(int(math.floor(u)) & 1)
        f.frame(c, (max(0, 128 - w), min(256, 128 + w), max(0, 96 - h), min(192, 96 + h)))
    return f


# irregular stripes like those of data: a one is twice as long as a zero
_r = np.random.RandomState(5); DATA = []
while len(DATA) < 256: DATA += [len(DATA) and 1 - DATA[-1]] * (16 if _r.randint(2) else 8)
DATA = DATA[:256]
if DATA[255] == DATA[0]: DATA[248:256] = [1 - DATA[0]] * 8
def film4(roll, n=BAR, hold=24):
    """the stripes of the data lie down and become the ground of the hills"""
    f = Film(np.ones((192, 256), bool), (0, 256, 0, 192)); m = n - hold; flat = np.bitwise_xor.accumulate(S.hills(0)[0].C[:, 128], 0); goal = [int(flat[y - 32]) if 32 <= y < 144 else 0 for y in range(192)]
    e0 = [y for y in range(1, 192) if DATA[(y + roll) & 255] != DATA[(y - 1 + roll) & 255]]; c0 = DATA[roll & 255]; e1 = [y for y in range(1, 192) if goal[y] != goal[y - 1]]
    if c0 != 0: e0 = [0] + e0                                                                                              # the sky is blue
    while len(e0) > len(e1): e1 = [e1[0], e1[0]] + e1 if len(e0) - len(e1) > 1 else [e1[0]] + e1
    for t in range(n):
        q = smooth(t / (m - 8)); e = sorted(round(lerp(a, b, q)) for a, b in zip(e0, e1[-len(e0):])); c = [sum(x <= y for x in e) & 1 for y in range(192)]; g = goal if t >= m else c
        f.frame(g, (0, 256, lerp(0, 32, smooth(t / (m - 10))), lerp(192, 144, smooth(t / (m - 10)))))
    return f
