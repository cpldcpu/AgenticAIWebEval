"""Exact model of the engine: the same steps and roundings as the Z80 program. A picture is 256 x 128 dots. C: where cyan begins and ends in a
column, S: where the object begins and ends; adding up the dots with XOR from top to bottom gives the picture."""
import numpy as np
H = 128; D = 320; MAXN = 32
SIN = [round(127 * np.sin(i * np.pi / 128)) for i in range(256)]
INV = [0, 65535] + [65536 // d for d in range(2, 256)]
POP = np.array([bin(i).count('1') for i in range(256)])
LOG = lambda v: min(255, round(32 * np.log2(v))) if v > 0 else 0
LG = [LOG(v) for v in range(256)]; EXPH = [min(255, round(2 ** ((s + 256) / 32) / 256)) for s in range(256)]
def slope(dy, dx):
    """dy * 256 / dx; the lower part with logarithms"""
    q = LG[dy] + LG[INV[dx] & 255]; return dy * (INV[dx] >> 8) + (EXPH[q - 256] if q > 255 else 0)
def s8(v): v &= 255; return v - 256 if v > 127 else v
def rec(K, D=D): return [min(255, round(K / (D + s8(z)))) for z in range(256)]
def mr(x, r): q = (abs(x) * r + 128) >> 8; return q if x >= 0 else -q
def smul(a, b): return a * b
neg = lambda v: tuple(-c for c in v); add = lambda *vs: tuple(map(sum, zip(*vs)))
def proj(p, R, cx=128, cy=64): x, y, z = [s8((v + 128) >> 8) for v in p]; r = R[z & 255]; return mr(x, r) + cx, mr(y, r) + cy
def axes(a, b):
    sa, ca, sb, cb = SIN[a & 255], SIN[a + 64 & 255], SIN[b & 255], SIN[b + 64 & 255]
    return (127 * ca, sa * sb, -sa * cb), (0, 127 * cb, 127 * sb), (127 * sa, -ca * sb, ca * cb)
def offs(n): return [((2 * k + 1) * abs(n) >> 4) * (1 if n >= 0 else -1) for k in range(8)]


class Pic:
    def __init__(s): s.C = np.zeros((H, 257), int); s.S = np.zeros((H, 257), int); s.lo = [255] * 33; s.hi = [0] * 33
    def seg(s, p, q, shape=False):
        if p[0] > q[0]: p, q = q, p
        buf = s.S if shape else s.C; dx = q[0] - p[0]
        if not dx: return
        dy = abs(q[1] - p[1]); m = slope(dy, dx); m = m if q[1] >= p[1] else -m
        Y = p[1] * 256 + 128; x = p[0]; left = dx
        while left:
            c = x >> 3; ya = Y >> 8; n = min(left, 8 - (x & 7)); d = ((Y + 8 * m) >> 8) - ya
            if n == 8 and abs(d) <= MAXN:
                for k, o in enumerate(offs(d)): buf[(ya + o) & 127, x + k] ^= 1
                Y += 8 * m
            else:
                for k in range(n): buf[(Y >> 8) & 127, x + k] ^= 1; Y += m
            if shape: yb = Y >> 8; s.lo[c] = min(s.lo[c], ya, yb); s.hi[c] = max(s.hi[c], ya, yb)
            x += n; left -= n
    def poly(s, pts, shape=False):
        for p, q in zip(pts, pts[1:] + pts[:1]): s.seg(p, q, shape)
    def strip(s, ys, x0=0, shape=False):
        """a line through ys, one value every 8 dots"""
        buf = s.S if shape else s.C
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            c = i + x0
            for k, o in enumerate(offs(b - a)): buf[(a + o) & 127, c * 8 + k] ^= 1
            if shape: s.lo[c] = min(s.lo[c], a, b); s.hi[c] = max(s.hi[c], a, b)
    def any(s, ink=5, paper=2):
        """cells for any shape -> colours of the dots"""
        c = np.bitwise_xor.accumulate(s.C, 0)[:, :256]; f = np.bitwise_xor.accumulate(s.S, 0)[:, :256]; out = np.zeros((H, 256), int); s.edge = s.inner = 0
        pk = lambda r: int(''.join(map(str, r)), 2)
        for col in range(32):
            if s.lo[col] == 255: continue
            for r in range(s.lo[col] >> 3, min(16, (s.hi[col] >> 3) + 1)):
                Y, X = slice(r * 8, r * 8 + 8), slice(col * 8, col * 8 + 8)
                if s.S[Y, X].any() or 0 < f[Y, X].sum() < 64:
                    s.edge += 1; q = 2 * sum(POP[pk(c[r * 8 + l, X])] for l in (3, 4)) > sum(POP[pk(f[r * 8 + l, X])] for l in (3, 4)); out[Y, X] = f[Y, X] * (ink if q else paper)
                elif f[r * 8, col * 8]: s.inner += 1; out[Y, X] = np.where(c[Y, X], ink, paper)
        return out
    def convex(s, up, lo, ink=5, paper=2):
        """the faster rule for shapes without dents: per column the highest and lowest line of the upper and of the lower side"""
        c = np.bitwise_xor.accumulate(s.C, 0)[:, :256]; f = np.bitwise_xor.accumulate(s.S, 0)[:, :256]; out = np.zeros((H, 256), int); pk = lambda r: int(''.join(map(str, r)), 2)
        for col in range(2, len(up)):
            r0, r1 = (up[col][0] - 2) >> 3, min(16, (lo[col][1] + 7) >> 3); i0, i1 = (up[col][1] + 7) >> 3, lo[col][0] >> 3
            if i1 <= i0: i0 = i1 = r1
            for r in range(r0, r1):
                Y, X = slice(r * 8, r * 8 + 8), slice(col * 8, col * 8 + 8)
                if i0 <= r < i1: out[Y, X] = np.where(c[Y, X], ink, paper)
                else: q = 2 * sum(POP[pk(c[r * 8 + l, X])] for l in (3, 4)) > sum(POP[pk(f[r * 8 + l, X])] for l in (3, 4)); out[Y, X] = f[Y, X] * (ink if q else paper)
        return out
    def full(s, ink=5, paper=2): return np.where(np.bitwise_xor.accumulate(s.C, 0)[:, :256], ink, paper)
