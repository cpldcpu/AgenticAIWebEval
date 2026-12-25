"""The scenes that are calculated live, as models. p: number of the picture"""
from engine import *
half = lambda v, n: tuple(c >> n for c in v)
def ease(p, n): return min(255, p * 256 // n)

# ---- cylinder and ring: 12 points on each of two circles
TWELVE = [q + k * 64 for k in range(4) for q in (0, 21, 43)]; MIDDLE = [q + k * 64 for k in range(4) for q in (11, 32, 53)]
def wheel(a, b, spin, R, half_l, REC, closed, scale=255):
    """R: radius 0..126, half_l: function of the axis, spin: angle of the stripes"""
    U, V, W = axes(a, b); E = half_l(U); v8 = [s8((2 * c + 128) >> 8) for c in V]; w8 = [s8((2 * c + 128) >> 8) for c in W]
    rs = lambda t: ((abs(SIN[t & 255]) * R * 2 + 64) >> 7) * (1 if SIN[t & 255] >= 0 else -1)      # sine times radius
    def pt(t): c, s = rs(t + 64), rs(t); return tuple(v * c + w * s for v, w in zip(v8, w8))
    P = [pt(spin + t) for t in TWELVE]; rc = REC if scale == 255 else [r * scale >> 8 for r in REC]
    A = [proj(add(q, E), rc) for q in P]; B = [proj(add(q, neg(E)), rc) for q in P]; pic = Pic(); j = lambda i: (i + 1) % 12
    if not closed:
        pic.poly(A, True); pic.poly(B, True)
        for i in range(0, 12, 2): pic.poly([A[i], A[j(i)], B[j(i)], B[i]])
        return pic
    lim = -(R * 256 * 126 // 128) * R // D                                      # a side is seen if its normal's z is less than this
    see = [pt(spin + t)[2] < lim for t in MIDDLE]
    for i in range(12):
        if see[i] != see[i - 1]: pic.seg(A[i], B[i], True)
        if see[i] and not i & 1: pic.poly([A[i], A[j(i)], B[j(i)], B[i]])
    ez = E[2]; near, far = (A, B) if ez < 0 else (B, A); cap = abs(ez) > CAP * 256
    for i in range(12):
        n, f = (near[i], near[j(i)]), (far[i], far[j(i)])
        if see[i]: pic.seg(*f, True)
        if see[i] != cap: pic.seg(*n, True)
    if cap:
        M = proj(E if ez < 0 else neg(E), rc)
        for i in range(1, 12, 2): pic.poly([near[i], near[j(i)], M])
    return pic
CAP = 28
RCYL = rec(50000); RRING = rec(47000)
def grow(p, n, k=16): return min(255, 256 * (p + 1) // k, 256 * (n - 1 - p) // k)            # a scene comes out of a point and goes back into it
def cylinder(p): t = p * 171 >> 6; return wheel(mr(SIN[t >> 1 & 255], 90), mr(SIN[t & 255], 26), t, 54, lambda u: add(u, half(u, 1)), RCYL, True)
def ring(p, n=144): return wheel(p * 4, 20 + mr(SIN[p * 3 & 255], 60), p * 3, 92, lambda u: add(half(u, 2), half(u, 3)), RRING, False, grow(p, n))

# ---- ribbon: six lines, one point every 8 dots
def ribbon(p, n=256):
    pic = Pic(); L = []; wide = grow(p, n, 32)
    for i in range(29):
        mid = 64 + mr(SIN[i * 5 - p * 3 & 255], 43) + mr(SIN[i * 9 + p * 2 & 255], 14); w = mr(SIN[i * 7 + p * 4 & 255], mr(62, wide)); L.append([mid + mr(w, k) for k in (-256, -154, -51, 51, 154, 256)])
    for k in range(6): pic.strip([q[k] for q in L], 2, shape=k in (0, 5))
    up, lo = [None] * 2, [None] * 2
    for a, b in zip(L, L[1:]):
        t, v = (min(a[0], a[5]), max(a[0], a[5])), (min(b[0], b[5]), max(b[0], b[5])); up.append((min(t[0], v[0]), max(t[0], v[0]))); cross = (a[5] < a[0]) != (b[5] < b[0]); lo.append((0 if cross else min(t[1], v[1]), max(t[1], v[1])))
    pic.any = lambda: pic.convex(up, lo); return pic

# ---- tunnel: rings of 12 points, colours alternate
RT = [min(255, 4200 // (z + 14)) for z in range(256)]
PX = lambda t: mr(SIN[t * 4 // 3 & 255], 100) + mr(SIN[t * 4 & 255], 26); PY = lambda t: mr(SIN[t * 8 // 3 + 30 & 255], 60)
def mr2(d, r): q = (abs(d) * r * 2 + 128) >> 8; return q if d >= 0 else -q
def window(k, side):
    b = min(k, 6); w = np.zeros((16, 32), bool); c = (16 if b == 6 else 2 * b + 2) - side; w[6 - b:8 + b, 16 - c:16 + c] = 1; return w
def tunnel(p, n=192, rows=112):
    """seven rings with eight corners; one ring is 24 deep, a picture goes 4"""
    pic = Pic(); k = p // 6; x0, y0 = PX(p), PY(p)
    for i in range(7):
        r = RT[i * 24 + 23 - p % 6 * 4]; t = (k + i + 1) * 6; cx = 128 + mr2(PX(t) - x0, r); cy = 56 + mr2(PY(t) - y0, r); a = r * 181 >> 8
        pic.poly([(min(248, max(8, cx + x)), min(rows, max(0, cy + y))) for x, y in ((r, 0), (a, a), (0, r), (-a, a), (-r, 0), (-a, -a), (0, -r), (a, -a))])
    if k & 1: pic.strip([0] * 31, 1)
    pic.win = window(min(p, n - 1 - p), 1); return pic

# ---- hills of data: eight rows, from near to far, a point every 16 dots
rng = np.random.RandomState(11); HT = [int(v) for v in np.interp(np.arange(256), np.arange(0, 257, 13), rng.randint(0, 110, 20) * np.tile([1, .25], 10))]
ZR = [min(255, 2900 // (z + 26)) for z in range(256)]; ROWS = 8; GROUND = 112
HL = [LOG(v) for v in HT]; EXP = [min(127, round(2 ** ((s + 256) / 32) / 128)) for s in range(256)]
def hills(p, n=256, height=None):
    pic = Pic(); sh = p * 4; k = sh // 20; f = sh % 20; low = [GROUND] * 17; height = min(255, p * 8, (n - 1 - p) * 8) if height is None else height
    for i in range(ROWS):
        z = i * 20 + 19 - f; r = ZR[z]; g = mr(r, height); w = (z >> 2) + 5; lg = LOG(g); X = (k + i) * 53 + 128 - 8 * w; ys = []
        for j in range(17): q = HL[X & 255] + lg; ys.append(24 + r - (EXP[q - 256] if q > 255 else 0)); X += w
        low = [min(a, max(4, y)) for a, y in zip(low, ys)]
        if i == ROWS - 1 and (k + i) & 1: break                              # the sky is always blue: the last row only counts if yellow lies in front of it
        pic.strip(sum(([a, (a + b) >> 1] for a, b in zip(low, low[1:])), []) + [low[-1]])
    pic.k = k; pic.win = window(min(16, n - 1 - p), 0); return pic, low

# ---- cassette
def mrf(c, n): t = abs(c); q = (t >> 8) * abs(n) + ((t & 255) * abs(n) >> 8); return q if (c >= 0) == (n >= 0) else -q
RTAPE = rec(47000)
def tape(p, n=192):
    g = grow(p, n); REC = RTAPE if g == 255 else [r * g >> 8 for r in RTAPE]; a, b = mr(SIN[p * 3 & 255], 70), mr(SIN[p * 4 & 255], 34); U, V, W = axes(a, b); pic = Pic(); sc = lambda v, n: tuple(4 * mrf(c, n) for c in v)
    at = lambda x, y, z=-7: proj(add(sc(U, x), sc(V, y), sc(W, z)), REC)
    box = lambda x0, y0, x1, y1, z=-7: [at(x0, y0, z), at(x1, y0, z), at(x1, y1, z), at(x0, y1, z)]
    X, Y, Z = 96, 60, 10
    pic.poly(box(-X, -Y, X, Y, -Z), True)
    thr = 3000
    if abs(U[2]) > thr: s = 1 if U[2] < 0 else -1; pic.poly([at(s * X, -Y, -Z), at(s * X, Y, -Z), at(s * X, Y, Z), at(s * X, -Y, Z)], True)
    if abs(V[2]) > thr: s = 1 if V[2] < 0 else -1; pic.poly([at(-X, s * Y, -Z), at(X, s * Y, -Z), at(X, s * Y, Z), at(-X, s * Y, Z)], True)
    F = -Z
    pic.poly(box(-80, -48, 80, 26, F)); pic.poly(box(-80, -34, 80, -26, F)); pic.poly(box(-46, -14, 46, 14, F))
    pic.poly([at(-46, Y, F), at(-46, 34, F), at(46, 34, F), at(46, Y, F)])
    for cx in (-28, 28):
        sp = [mr(SIN[p * 4 + i * 64 & 255], 22) for i in range(2)]; cp = [mr(SIN[p * 4 + i * 64 + 64 & 255], 22) for i in range(2)]
        q = [proj(add(sc(U, cx), sc(U, x), sc(V, y), sc(W, F)), REC) for x, y in list(zip(sp, cp)) + [(-x, -y) for x, y in zip(sp, cp)]]; pic.poly(q)
    return pic

# ---- tower: a square bar that is twisted; one row of 16 bytes for each of 64 angles
def tower_rows(R=58):
    rows = []
    for t in range(64):
        a = (t - 32) * np.pi / 128; q = [(64 + R * np.cos(a + np.pi / 4 + k * np.pi / 2), np.sin(a + np.pi / 4 + k * np.pi / 2)) for k in range(4)]
        rows.append((round(min(q)[0]), round(min(q, key=lambda v: v[1])[0]), round(max(q)[0])))
    return rows
TR = tower_rows()
def tower_bits(t):
    """left half: 1 where the left face is, right half: 1 where the right face is. A face narrower than its first cell is widened: beside black there is no
    room for a second colour"""
    x0, x1, x2 = TR[t]; b = np.zeros(128, int); b[x0:max(x1, (x0 | 7) + 1)] = 1; b[64:] = 0; q = np.zeros(128, int); q[min(x1, (x2 - 1) & ~7):x2] = 1; b[64:] = q[64:]; return b
TB = [tower_bits(t) for t in range(64)]
def tower(p, n=256):
    """The angle of a line is a base plus a sine of the line; two lines share one"""
    h = min(96, 40 + p * 2, (n - 1 - p) * 4) & ~7; amp = min(127, p, (n - 1 - p) * 2) if p >= 24 else 0; out = np.zeros((192, 256), int); m = max(0, p - 24); turn = m * 3
    ang = lambda y: 4096 + 32 + turn + mr(SIN[(y & ~1) + p * 4 & 255], amp); y0, y1 = 96 - h, 96 + h
    for r in range(24):
        a = ang(r * 8 + 4); q = a >> 6; left, right = (5, 2) if (q + (r + 1 >> 1)) & 1 else (2, 5); lo, hi = 0, 128
        L = [y for y in range(r * 8, r * 8 + 8) if y0 <= y < y1]; T = {y: min(63, max(0, ang(y) - q * 64)) for y in range(r * 8, r * 8 + 8)}
        if not L: continue
        lo = max(TR[t][0] for t in T.values()) if len(L) == 8 else 128; hi = min(TR[t][2] for t in T.values()) if len(L) == 8 else 0
        for c in range(16):
            ink, pap = (left, right) if c < 8 else (right, left)
            if (c < 8 and c * 8 < lo) or (c >= 8 and c * 8 + 8 > hi): pap = 0
            for y in range(r * 8, r * 8 + 8): b = TB[T[y]][c * 8:c * 8 + 8] if y in L else np.zeros(8, int); out[y, 64 + c * 8:72 + c * 8] = np.where(b, ink, pap)
    return out
