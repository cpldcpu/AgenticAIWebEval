# The crane flies over a land that pops up out of a book: houses, towers and trees unfold ahead of it
import numpy as np, vec, fold; from kit import *
W, H, FOCAL, CX, CY, FR, HZ = 320, 200, 250, 157, 92, 576, 40
SHADOW, WHITE, FRONT, SIDE, GREEN, RED, DARK = range(1, 8)
SUN = np.array([-.55, -.75, 1.0]); rng = np.random.default_rng(12); PITCH = (CY - HZ) / FOCAL
def way(u): return np.array([u, 2.2 * np.sin(u * .11) + 1.0 * np.sin(u * .047), 0])
def house(w, d, h, r):                                     # a gable along x
    P = np.array([(-w, -d, 0), (w, -d, 0), (w, d, 0), (-w, d, 0), (-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h), (-w, 0, h + r), (w, 0, h + r)], float)
    return P, [((3, 0, 4, 8, 7), FRONT), ((0, 1, 5, 4), FRONT), ((2, 3, 7, 6), SIDE), ((4, 5, 9, 8), WHITE), ((6, 7, 8, 9), SIDE)]
def tower(w, d, h, r):
    P = np.array([(-w, -d, 0), (w, -d, 0), (w, d, 0), (-w, d, 0), (-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h)], float); F = [((3, 0, 4, 7), FRONT), ((0, 1, 5, 4), WHITE), ((2, 3, 7, 6), SIDE)]
    if r: return np.r_[P, [(0, 0, h + r)]], F + [((7, 4, 8), RED), ((4, 5, 8), RED), ((6, 7, 8), DARK)]
    return P, F + [((4, 5, 6, 7), WHITE)]
def tree(w, d, h, r): return np.array([(-w, 0, 0), (0, -w, 0), (w, 0, 0), (0, w, 0), (0, 0, h)], float), [((0, 1, 4), GREEN), ((1, 2, 4), GREEN), ((3, 0, 4), SHADOW), ((2, 3, 4), SHADOW)]
B = []
for i in range(40):
    for side in (-1, 1):
        x = 5 + i * 3.7 + side * .9 + rng.uniform(-.3, .3); y = way(x)[1] + side * (2.5 + rng.uniform(0, .6)); k = rng.random()
        S = house(rng.uniform(.9, 1.2), rng.uniform(.75, .95), rng.uniform(.8, 1.2), .7) if k < .45 else tower(.62, .62, rng.uniform(1.6, 2.5), 1.0 if k < .62 else 0) if k < .75 else tree(.6, 0, rng.uniform(1.5, 1.9), 0)
        B.append((x, y, side, *S))
        if rng.random() < .55: S = tree(.65, 0, rng.uniform(1.6, 2.2), 0) if rng.random() < .55 else tower(.8, .8, rng.uniform(2, 3), 1.2 if rng.random() < .5 else 0); B.append((x + rng.uniform(1, 2), y + side * rng.uniform(2.8, 3.6), side, *S))
NEAR = .3
J = np.random.default_rng(3).normal(0, 1e-4, (len(B), 1, 3)); J[..., 2] = abs(J[..., 2]) + 1e-4                 # whole bodies move by a hair: walls stay flat
def scene(f):
    u = f * .14; p = way(u); h = 3.4 + .35 * np.sin(u * .1); e = np.array([p[0], p[1] * .8, h]); t = way(u + 7); z = np.array([t[0] - e[0], t[1] * .9 - e[1], 0]); z /= np.linalg.norm(z); R = look(e, e + z - (0, 0, PITCH)); F = []
    def add(name, P, c, bias=0): F.append((name, (P - e) @ R.T, c, bias))
    for k, (bx, by, side, P0, faces) in enumerate(B):
        if not u - 1.5 < bx < u + 17: continue
        phi = np.pi / 2 * ease((u + 16.5 - bx - (by % 1) * 2) / 6)
        if phi < .02: continue
        X = np.c_[P0[:, 0] + bx, P0[:, 1] + by - side * np.cos(phi) * P0[:, 2], np.sin(phi) * P0[:, 2]] + J[k]; m = X.mean(0); m[2] = 0; Y = m + (X - m) * (.96, .96, 1)
        S = Y - SUN * (Y[:, 2:] / SUN[2]); o = hull(S[:, :2]); add([('s', k, j) for j in o], np.c_[S[o][:, :2], np.zeros(len(o))], SHADOW, -1e-6)
        for q, c in faces:
            P = X[list(q)]; n = np.cross(P[1] - P[0], P[2] - P[0])
            if (P[0] - e) @ n >= 0: continue
            add([(k, j) for j in q], P, c)
        if len(P0) == 10 and phi > 1.2 and bx - u < 9:     # a door in the gable
            w = X[4] - X[0]; a, b = X[3] + w * .03, X[0] + w * .03; add([('w', k, j) for j in range(4)], np.array([a + (b - a) * .36, a + (b - a) * .64, a + (b - a) * .64 + w * .7, a + (b - a) * .36 + w * .7]), SIDE, 4e-4)
    g = f * .15; i = 338 + 34 * np.sin(g); j = int(i); C = fold.XS[j] + (fold.XS[j + 1] - fold.XS[j]) * (i - j) + fold.JIT; C = C - (0, 0, C[:, 2].mean())
    c0, c1 = way(u + 3.7), way(u + 4.7); d = c1 - c0; a = np.arctan2(d[1], d[0]) + .55 * np.sin(u * .24); r = -.45 * np.sin(u * .24 + .6)
    Rr = np.array([(1, 0, 0), (0, np.cos(r), -np.sin(r)), (0, np.sin(r), np.cos(r))]); Rz = np.array([(np.cos(a), -np.sin(a), 0), (np.sin(a), np.cos(a), 0), (0, 0, 1)])
    C = C @ Rr.T @ Rz.T * 1.15 + (c0[0], c0[1] * .85 + .8 * np.sin(u * .2), h - .85 + .10 * np.sin(g + 2.5) + .25 * np.sin(u * .33))
    n = normals(C, fold.FACES); m = np.array([C[list(q)].mean(0) for q in fold.FACES]); n *= np.sign(((e - m) * n).sum(1))[:, None]; l = n @ (np.array([-.4, .3, 1.]) / 1.1)
    for t_, q in enumerate(fold.FACES): add([('c', v) for v in q], C[list(q)], RED if l[t_] > .42 else DARK)
    page(F, f, FR, FOCAL, W, H, CX, CY, WHITE, 15); return F
COL = {SHADOW: (0, 0, 0), WHITE: PAGE, FRONT: (15, 12.4, 8.4), SIDE: (10, 6.8, 6), GREEN: (6.4, 11, 4.4), RED: (14.8, 2.4, 2.6), DARK: (8.6, 1, 2)}
def movie(pool): return vec.bake(scene, range(FR), W, H, FOCAL, CX, CY, .3, COL, pool, 'city')[0]
def stream(m):
    back = vec.grad([(0, (6, 9.6, 14)), (1, (14.4, 14.4, 13))], HZ) + vec.grad([(0, (13.6, 14, 10.4)), (.3, (10, 12.8, 7.6)), (1, (5.4, 9, 5.2))], 200 - HZ)
    return vec.movie(m, 2, back, [[v * .5 for v in c] for c in back])
