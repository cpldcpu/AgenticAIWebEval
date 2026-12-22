# The title: strips of paper fold out into the letters of ORIGAMI
import numpy as np, vec; from kit import *
FR, W, H, FOCAL, CX, CY = 144, 320, 200, 330, 157, 104
SHADOW, WHITE, W2, W3, RED, R2, R3 = range(1, 8); LIGHT = np.array([-.6, -.5, 1.]); LIGHT /= np.linalg.norm(LIGHT)
T = .2                                                     # width of a strip
L = {'O': [((0, 0), (0, 1)), ((0, 1), (.6, 1)), ((.6, 1), (.6, 0)), ((.6, 0), (0, 0))], 'R': [((0, 0), (0, 1)), ((0, 1), (.55, 1)), ((.55, 1), (.55, .5)), ((.55, .5), (0, .5)), ((.12, .5), (.6, 0))], 'I': [((0, 0), (0, 1))],
     'G': [((.6, 1), (0, 1)), ((0, 1), (0, 0)), ((0, 0), (.6, 0)), ((.6, 0), (.6, .45)), ((.6, .45), (.3, .45))], 'A': [((0, 0), (.35, 1)), ((.35, 1), (.7, 0)), ((.16, .36), (.54, .36))], 'M': [((0, 0), (0, 1)), ((0, 1), (.4, .4)), ((.4, .4), (.8, 1)), ((.8, 1), (.8, 0))]}
WIDE = {'O': .6, 'R': .6, 'I': 0, 'G': .6, 'A': .7, 'M': .8}
S = []; x = 0
for n, ch in enumerate('ORIGAMI'):
    for k, (a, b) in enumerate(L[ch]): S.append((n, k, np.array(a) + (x, 0), np.array(b) + (x, 0)))
    x += WIDE[ch] + T + .16
MID = (x - T - .16) / 2
def strips(f):
    for i, (n, k, a, b) in enumerate(S):
        t = ease((f - 14 - n * 7 - k * 9) / 15)
        if t <= 0: continue
        d = b - a; l = np.hypot(*d); d = d / l; m = np.array([-d[1], d[0]]) * T / 2; a = a - d * T / 2; l += T; th = np.pi * (1 - t); z = .004 * (k + 1)
        e = np.array([d[0] * np.cos(th), d[1] * np.cos(th), np.sin(th)]) * l * (1 if t < 1 else 1)
        c = lambda p, up: np.array([p[0] - MID, p[1] - .5, z]) + up
        yield i, n, k, np.array([c(a + m, 0), c(a - m, 0), c(a - m, e), c(a + m, e)]), t
def scene(f):
    s = f / FR; eye = np.array([-.9 + 1.5 * s, -3.6 - .3 * s, 5.4 - .7 * s]) * 1.27; R = look(eye, (0, .05, 0)); F = []
    for i, n, k, P, t in strips(f):
        g = np.cross(P[1] - P[0], P[2] - P[0]); g /= np.linalg.norm(g); up = g[2] > 0; l = abs(g @ LIGHT); red = n % 2 == 0
        c = (RED if l > .8 else R2 if l > .55 else R3) if red else (WHITE if l > .8 else W2 if l > .55 else W3)
        F.append(([(i, j) for j in range(4)], (P - eye) @ R.T, c, 0))
        if P[:, 2].max() > .03 or 1:
            Q = P - LIGHT * (P[:, 2:] / LIGHT[2]) * (1 if t < 1 else 6); Q[:, 2] = 0; q = (Q - eye) @ R.T; F.append(([('s', i, j) for j in range(4)], q, SHADOW, -.02))
    page(F, f, FR, FOCAL, W, H, CX, CY, WHITE, 16, first=False, last=False); return F
COL = {SHADOW: (0, 0, 0), WHITE: PAGE, W2: tint(PAGE, .82), W3: tint(PAGE, .62), RED: (15, 2.4, 2.8), R2: (12, 1.4, 2), R3: (8.4, .6, 1.4)}
def movie(pool): return vec.bake(scene, range(FR), W, H, FOCAL, CX, CY, .05, COL, pool, 'title')[0]
def stream(m):
    import fold; back = fold.BACK; return vec.movie(m, 2, back, [[v * .45 for v in c] for c in back])
