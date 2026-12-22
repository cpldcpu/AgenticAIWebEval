# A ring of eight paper pyramids, joined at their edges, that turns inside out for ever
import numpy as np, vec, fold; from kit import *
from scipy.optimize import fsolve
W, H, FOCAL, CX, CY, FR, NEAR = 320, 200, 345, 157, 100, 672, .05
N = 8; AL = 2 * np.pi / N; A = .98; D = A / 2 ** .5; LIGHT = fold.LIGHT
def pose(ph):                                              # hinges lie in planes through the axis, in turn at two radii and heights
    p1 = np.arctan2(-np.cos(ph) * np.cos(AL), np.sin(ph)); u0 = np.array([np.cos(ph), 0, np.sin(ph)]); u1 = np.array([np.cos(p1) * np.cos(AL), np.cos(p1) * np.sin(AL), np.sin(p1)])
    c = np.cross(u0, u1); c /= np.linalg.norm(c); c *= D * np.sign(c[1])       # from hinge to hinge
    r1 = c[1] / np.sin(AL); r0 = r1 * np.cos(AL) - c[0]; z = c[2]; V = []
    for i in range(N):
        t = i * AL; p, r, h = (ph, r0, -z / 2) if i % 2 == 0 else (p1, r1, z / 2); e = np.array([np.cos(t), np.sin(t), 0]); m = e * r + (0, 0, h); u = e * np.cos(p) + np.array([0, 0, np.sin(p)]); V += [m + u * A / 2, m - u * A / 2]
    return np.array(V)
T = [(i, f, k) for i in range(N) for k, f in enumerate([(2 * i, 2 * i + 1, (2 * i + 2) % 16), (2 * i, 2 * i + 1, (2 * i + 3) % 16), (2 * i, (2 * i + 2) % 16, (2 * i + 3) % 16), (2 * i + 1, (2 * i + 2) % 16, (2 * i + 3) % 16)])]
Q = [f for _, f, _ in T]; KIND = np.array([(i + (k > 1)) % 2 for i, _, k in T]); JIT = np.random.default_rng(2).normal(0, 2e-5, (16, 3))
class Ring:
    def __init__(self):
        sh = Shades((0, 1)); self.p = []
        for f in range(FR):
            V, e, R = place(f); P = (V - e) @ R.T; n = normals(V, Q); m = np.array([V[list(q)].mean(0) for q in Q]); n *= np.sign(((e - m) * n).sum(1))[:, None]; l = n @ LIGHT
            self.p.append(sh(KIND, .42 + .58 * np.clip(l, 0, 1) + .1 * np.clip(-l, 0, 1), np.array([area(P, q) for q in Q])))
    def __call__(self, f):
        V, e, R = place(f); idx, pal = self.p[f]; F = [([('v', v) for v in q], (V[list(q)] - e) @ R.T, 2 + int(KIND[i]) * 3 + int(idx[i]), 0) for i, q in enumerate(Q)]
        S = V - LIGHT * (V[:, 2:] / LIGHT[2])
        for q in Q: s = vec.project((S[list(q)] - e) @ R.T, FOCAL, CX, CY); F.append(([('s', v) for v in q], s, 1))
        page(F, f, FR, FOCAL, W, H, CX, CY, 7, 18)
        c = {2 + i: tint((14.6, 2.2, 2.6), v * 1.06) for i, v in enumerate(pal[0])}; c.update({5 + i: tint(PAGE, v) for i, v in enumerate(pal[1])})
        if f < 20 or f >= FR - 20: c[7] = PAGE
        return F, c
def place(f):
    V = pose(f * .0262 + .7) + JIT; a = f * .0052; c, s = np.cos(a), np.sin(a); V = V @ np.array([(c, s, 0), (-s, c, 0), (0, 0, 1)]); tilt = .35 * np.sin(f * .011); c, s = np.cos(tilt), np.sin(tilt); V = V @ np.array([(1, 0, 0), (0, c, s), (0, -s, c)]); V[:, 2] += 1.35
    e = np.array([0, -4.1, 5.0]); return V, e, look(e, (.15, .05, 1.0))
COL = {}
def movie(pool): return vec.bake(Ring(), range(FR), W, H, FOCAL, CX, CY, NEAR, COL, pool, 'ring')[0]
BACK = vec.grad([(0, (5, 3.2, 6)), (.5, (8, 5.6, 8)), (1, (11.4, 8.8, 9))], 200)
def stream(m): return vec.movie(m, 1, BACK, [[v * .45 for v in c] for c in BACK], slow=((0, 20), (652, 672)))
