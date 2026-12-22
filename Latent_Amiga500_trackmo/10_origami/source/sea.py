# A paper boat, the crane and a whale, all mirrored in the water. Drawn down to the waterline only; the Copper shows it again upside down.
# The eye is exactly at the height of the water, so the mirror picture is right for every distance.
import numpy as np, vec, fold; from kit import *
W, H, FOCAL, CX, CY, FR, NEAR = 320, 124, 250, 157, 124, 960, .3
HILL, WHITE, SHADE, BLUE, NAVY, RED, DARK = range(1, 8); LIGHT = np.array([.55, -.6, .75]); LIGHT /= np.linalg.norm(LIGHT)
R = np.array([(1, 0, 0), (0, 0, -1), (0, 1, 0)], float)    # looking along +y, x to the right, z up
def add(F, name, P, c, bias=0): F.append((name, P @ R.T, c, bias))
def boat(F, t):
    x = 2.3 - t * .0042; a = .35 + .10 * np.sin(t * .021); roll = .10 * np.sin(t * .05); z = .02 * np.sin(t * .04) - .05
    P = np.array([(-1.25, 0, .62), (1.25, 0, .62), (-.55, -.38, 0), (.55, -.38, 0), (-.55, .38, 0), (.55, .38, 0), (-.42, 0, .30), (.42, 0, .30), (0, 0, 1.25), (-.62, -.24, .42), (.62, -.24, .42), (-.62, .24, .42), (.62, .24, .42)], float)
    T = [(0, 2, 9), (2, 3, 10), (2, 10, 9), (3, 1, 10), (0, 4, 11), (4, 5, 12), (4, 12, 11), (5, 1, 12), (6, 7, 8)]
    c, s = np.cos(roll), np.sin(roll); P = P @ np.array([(1, 0, 0), (0, c, s), (0, -s, c)]); c, s = np.cos(a), np.sin(a); P = P @ np.array([(c, s, 0), (-s, c, 0), (0, 0, 1)]) + (x, 6.2, z)
    n = normals(P, T); m = np.array([P[list(q)].mean(0) for q in T]); n *= np.sign(-(m * n).sum(1))[:, None]; l = n @ LIGHT
    for i, q in enumerate(T): add(F, [('b', v) for v in q], P[list(q)], (WHITE if l[i] > -.2 else SHADE) if i == 8 else SHADE)
# the whale swims along a line in space; its body bends the way the line does
S = [(0, .03, .03, .03), (.35, .40, .30, .30), (.9, .62, .46, .50), (1.6, .66, .50, .52), (2.3, .50, .40, .38), (3.0, .28, .26, .22), (3.6, .12, .14, .12), (4.0, .06, .06, .06)]   # behind the nose: half width, up, down
def line(s, k):
    if k == 0: return np.array([-6 + s, 9.4 - .10 * s, -1.05 + 1.22 * np.exp(-((s - 6.3) / 1.7) ** 2)])          # a back in the distance
    return np.array([6.5 - s * .92, 7.0 - .12 * s + .0 * s, -1.5 + 3.05 * np.exp(-((s - 6.6) / 2.35) ** 2)])     # the leap
def r_w(w): return w * 1.02
def whale(F, s, k, size):
    ring = []
    for d, w, up, dn in S:
        d, w, up, dn = d * size, w * size, up * size, dn * size
        p = line(s - d, k); t = line(s - d + .05, k) - line(s - d - .05, k); t /= np.linalg.norm(t); y = np.cross((0, 0, 1), t); y /= np.linalg.norm(y); z = np.cross(t, y); ring.append((p + z * up, p + y * w + z * dn * -.1, p - z * dn, p - y * w - z * dn * .1, t, y, z, p))
    P = np.array([r[:4] for r in ring]).reshape(-1, 3); T = []
    for i in range(len(S) - 1):
        for j in range(4): a, b, c, d = i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j; T += [((a, b, c), j), ((a, c, d), j)]
    tail, y, t, z = ring[-1][7], ring[-1][5], ring[-1][4], ring[-1][6]; flap = np.sin(s * 2.2) * .25; n0 = len(P)
    fluke = [tail + t * .35 * size, tail - t * .55 * size + y * .95 * size + z * flap, tail - t * .22 * size, tail - t * .55 * size - y * .95 * size + z * flap]
    r = ring[2]; fin = []
    for g in (1, -1): b = r[7] + r[5] * g * .55 * size - r[6] * .15 * size; fin += [b + r[4] * .25 * size, b - r[4] * .25 * size, b + r[5] * g * .75 * size - r[4] * .55 * size - r[6] * .45 * size]
    P = np.r_[P, fluke, fin]; T += [((n0, n0 + 1, n0 + 2), 9), ((n0, n0 + 2, n0 + 3), 9), ((n0 + 4, n0 + 5, n0 + 6), 9), ((n0 + 7, n0 + 8, n0 + 9), 9)]
    if P[:, 2].max() < 0: return
    r = ring[1]; e = r[7] - r[5] * r_w(S[1][1] * size) - r[6] * .02; n1 = len(P); P = np.r_[P, [e + r[4] * .10 * size, e + r[6] * .09 * size, e - r[4] * .10 * size, e - r[6] * .09 * size]]; T += [((n1, n1 + 1, n1 + 2, n1 + 3), 8)]
    P = P + np.random.default_rng(5).normal(0, 2e-5, P.shape); f = [q for q, _ in T]; n = normals(P, f); m = np.array([P[list(q)].mean(0) for q in f]); n *= np.sign(-(m * n).sum(1))[:, None]; l = n @ LIGHT
    for i, (q, j) in enumerate(T):
        if P[list(q), 2].max() < 0: continue
        belly = j in (1, 2); add(F, [('w', v) for v in q], P[list(q)], NAVY, .02) if j == 8 else add(F, [('w', v) for v in q], P[list(q)], (WHITE if l[i] > -.35 else SHADE) if belly else BLUE if l[i] > .30 else NAVY)
def crane(F, f):
    away = 3.2 * ease((f - 585) / 75) - 3.2 * ease((f - 850) / 70)      # it does not wait for the whale
    if away > 1.7: return
    a = f * .0115 + 2.2; g = f * .085; x, y = 2.9 * np.sin(a), 7.5 + 1.3 * np.cos(a); hd = np.arctan2(-1.3 * np.sin(a), 2.9 * np.cos(a)); r = -.30
    i = 338 + 34 * np.sin(g); j = int(i); C = fold.XS[j] + (fold.XS[j + 1] - fold.XS[j]) * (i - j) + fold.JIT * 12; C = C - (0, 0, C[:, 2].mean())
    Rr = np.array([(1, 0, 0), (0, np.cos(r), -np.sin(r)), (0, np.sin(r), np.cos(r))]); Rz = np.array([(np.cos(hd), -np.sin(hd), 0), (np.sin(hd), np.cos(hd), 0), (0, 0, 1)])
    C = C @ Rr.T @ Rz.T * .92 + (x, y, 1.95 + away + .12 * np.sin(g + 2.5)); n = normals(C, fold.FACES); m = np.array([C[list(q)].mean(0) for q in fold.FACES]); n *= np.sign(-(m * n).sum(1))[:, None]; l = n @ LIGHT
    for t, q in enumerate(fold.FACES): add(F, [('c', v) for v in q], C[list(q)], RED if l[t] > .15 else DARK)
def scene(f):
    F = []; q = [(-63.11, -2), (-46, 9), (-37, 5), (-26, 13), (-15, 4), (-9, 7), (2.57, -2)]                                          # far hills, and the low sun behind them
    for k, (dx, sc) in enumerate(((-6, 1.0), (52, .8))):
        P = np.array([(x * sc + dx, 60 + k, z * sc - .02) for x, z in q]); add(F, [('h', k, i) for i in range(len(q))], P, HILL, -1e-3)
    a = np.arange(12) * np.pi / 6 + .1; P = np.c_[39 + 7.5 * np.cos(a), a * 0 + 90, 9 + 7.5 * np.sin(a)]; add(F, [('sun', i) for i in range(12)], P, WHITE, -2e-3)
    boat(F, f)
    if 150 < f < 480: whale(F, (f - 150) * .042, 0, .8)
    if 520 < f < 900: whale(F, (f - 520) * .037, 1, 1.0)
    crane(F, f); page(F, f, FR, FOCAL, W, 200, CX, CY, WHITE, 20); return F
COL = {HILL: (7, 5, 9.4), WHITE: PAGE, SHADE: (10.6, 10.6, 12.4), BLUE: (5, 8.4, 13), NAVY: (2.2, 4, 8.6), RED: (14.8, 2.4, 2.6), DARK: (8.6, 1, 2)}
SKY = [(0, (4, 5, 10.4)), (.45, (9, 7, 11)), (.8, (14.6, 9.6, 9)), (1, (15, 12.6, 9.4))]
PREVIEW = vec.grad(SKY, H)
def movie(pool):
    global PERM; r, PERM = vec.bake(scene, range(FR), W, H, FOCAL, CX, CY, NEAR, COL, pool, 'sea', keep=1); return r, PERM
def stream(m):
    r, perm = m; sky = vec.grad(SKY, H); low = [[a * b + c for a, b, c in zip(sky[max(2 * H - 2 - y, 0)], (.52, .62, .74), (0, .6, 1.4))] for y in range(H, 200)]
    return vec.movie(r, 1, sky + low, None, H, vec.pal16({perm[i]: [a * b + c for a, b, c in zip(v, (.55, .62, .74), (0, .6, 1.4))] for i, v in COL.items()}), slow=((0, 22), (938, 960)))
