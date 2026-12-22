# The Miura fold: one pull opens and closes the whole sheet
import numpy as np, vec; from kit import *
W, H, FOCAL, CX, CY, FR, NEAR = 320, 200, 300, 157, 100, 240, .05
M, N, A, B, G = 8, 6, .62, .62, np.radians(62); LIGHT = np.array([-.55, -.45, 1.]); LIGHT /= np.linalg.norm(LIGHT)
def sheet(th):                                             # th: 0 flat .. 90 degrees closed
    h = A * np.sin(th) * np.sin(G); s = B * np.cos(th) * np.tan(G) / np.sqrt(1 + np.cos(th) ** 2 * np.tan(G) ** 2); l = A * np.sqrt(1 - np.sin(th) ** 2 * np.sin(G) ** 2); v = B / np.sqrt(1 + np.cos(th) ** 2 * np.tan(G) ** 2)
    P = np.array([[(s * i, l * j + (v if i & 1 else 0), h if j & 1 else 0) for j in range(N + 1)] for i in range(M + 1)]); return P - [P[..., 0].mean(), P[..., 1].mean(), 0]
def place(f):
    th = np.radians(80 - 66 * ease(f / 70) + 58 * ease((f - 92) / 40) - 52 * ease((f - 140) / 36) + 62 * ease((f - 196) / 40)); P = sheet(th)
    a = .5 + f * .0085; e = np.array([np.sin(a) * 4.6, -np.cos(a) * 4.6, 4.5 + .5 * np.sin(f * .02)]); return P + (0, 0, .25), e, look(e, (0, 0, .1), .12 * np.sin(f * .03))
def scene(f):
    P, e, R = place(f); F = []; c = {}; k = np.array([np.cross(P[i + 1, j] - P[i, j], P[i, j + 1] - P[i, j]) for i in (0, 1) for j in (0, 1)]); k /= np.linalg.norm(k, axis=1)[:, None]
    for i in range(M):
        for j in range(N):
            o = (i & 1) * 2 + (j & 1); q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; V = np.array([P[x] for x in q]); n = k[o]; under = (e - V[0]) @ n < 0; l = max((n if not under else -n) @ LIGHT, 0); w = 6 + (o & 1) if under else 2 + o
            F.append(([('m', *x) for x in q], (V - e) @ R.T, w, 0)); c[w] = tint((15, 3, 3.4) if under else (6.6, 13, 14.4), .52 + .52 * l)
    edge = [(i, 0) for i in range(M + 1)] + [(M, j) for j in range(1, N + 1)] + [(i, N) for i in range(M - 1, -1, -1)] + [(0, j) for j in range(N - 1, 0, -1)]
    V = np.array([P[x] for x in edge]); S = V - LIGHT * (V[:, 2:] / LIGHT[2]); F.append(([('s', *x) for x in edge], vec.project((S - e) @ R.T, FOCAL, CX, CY), 1))
    for w in range(2, 8): c.setdefault(w, (12, 12, 12))
    if f < 15 or f >= FR - 15: c[7] = PAGE; F = [x if len(x) == 3 or x[2] != 7 else (x[0], x[1], 6, 0) for x in F]
    page(F, f, FR, FOCAL, W, H, CX, CY, 7, 14); return F, c
COL = {}; BACK = vec.grad([(0, (13, 10.6, 6)), (.5, (14, 12, 8)), (1, (15, 13.6, 10.4))], 200)
def movie(pool): return vec.bake(scene, range(FR), W, H, FOCAL, CX, CY, NEAR, COL, pool, 'miura')[0]
def stream(m): return vec.movie(m, 2, BACK, [[v * .55 for v in c] for c in BACK])
