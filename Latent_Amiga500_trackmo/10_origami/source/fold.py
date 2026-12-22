# Prototype 1: the sheet folds into the crane, with its shadow on the table. -> data/fold.pkl: pictures of named edges and palettes
import numpy as np, os, sys, pickle, vec
from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H = 320, 200
d = np.load('data/crane.npz'); XS, FACES, NAMES = d['X'], [t for f in d['faces'] for t in ([tuple(map(int, f[:3]))] if f[3] < 0 else [tuple(map(int, f[:3])), (int(f[0]), int(f[2]), int(f[3]))])], [str(n) for n in d['names']]
LIGHT = np.array([-.75, -.62, 1.]); LIGHT /= np.linalg.norm(LIGHT)
FR = 768; BACK = vec.grad([(0, (2.2, 3.6, 5.6)), (.55, (4, 6.6, 8)), (1, (6, 9, 9.6))], 200); JIT = np.random.default_rng(1).normal(0, 2e-5, (len(NAMES), 3))
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def step(f):                                               # the picture's place in the folding
    keys = [(0, 0), (56, 0), (176, 90), (296, 180), (384, 240), (440, 280), (560, 350), (768, 350)]
    return np.interp(f, *zip(*keys))
def setup(f):
    if f >= 1000: return back_to_sheet(f - 1000)
    s = step(f); i = min(int(s), len(XS) - 2); X = XS[i] + (XS[i + 1] - XS[i]) * (s - i)
    X = X + JIT; X[:, 2] -= X[:, 2].min() - .012
    a = np.radians(-128 + 48 * ease(f / 360) + 66 * ease((f - 380) / 380)); el = np.radians(50 - 26 * ease(f / 320)); dist = 5.0 - 1.45 * ease((f - 300) / 220)
    eye = np.array([np.cos(a) * np.cos(el), np.sin(a) * np.cos(el), np.sin(el)]) * dist; at = np.array([0, 0, .95 * ease((f - 120) / 160) - .50 * ease((f - 330) / 140)])
    z = at - eye; z /= np.linalg.norm(z); x = np.cross(z, (0, 0, 1)); x /= np.linalg.norm(x); y = np.cross(z, x)
    return X, eye, np.array([x, y, z]), s
def back_to_sheet(f):                                      # the crane unfolds, and the eye comes down until the paper is all there is
    s = float(np.interp(f, (0, 26, 62, 82, 104, 150, 200, 288), (350, 350, 280, 240, 180, 90, 0, 0))); i = min(int(s), len(XS) - 2); X = XS[i] + (XS[i + 1] - XS[i]) * (s - i) + JIT; X[:, 2] -= X[:, 2].min() - .012
    a = np.radians(-60 - 75 * ease(f / 230)); el = np.radians(24 + 65.5 * ease((f - 60) / 170)); dist = 4.2 + 1.0 * ease(f / 150) - 4.1 * ease((f - 196) / 90)
    eye = np.array([np.cos(a) * np.cos(el), np.sin(a) * np.cos(el), np.sin(el)]) * dist; z = np.array([0, 0, .5 * (1 - ease((f - 60) / 130))]) - eye; z /= np.linalg.norm(z); x = np.cross(z, (0, 0, 1)); x /= np.linalg.norm(x)
    return X, eye, np.array([x, np.cross(z, x), z]), 400 if s > 181 else 0
def shade(X):                                              # brightness of every face as seen, and which side
    out = []
    for f in FACES:
        n = np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]]); out.append(n / np.linalg.norm(n))
    out = np.array(out)
    for a, b in HALVES: out[a] = out[b] = (out[a] + out[b]) / np.linalg.norm(out[a] + out[b])
    return out
HALVES = [(i, i + 1) for i in range(len(FACES) - 1) if FACES[i][0] == FACES[i + 1][0] and FACES[i][2] == FACES[i + 1][1]]
INSIDE = [i for i, f in enumerate(FACES) if any(NAMES[v] in 'AC' for v in f) or any(NAMES[v][0] in 'PQR' and NAMES[v][-1] == '1' for v in f)]   # beyond a reverse fold
def frame(f):
    X, eye, R, s = setup(f); cam = (X - eye) @ R.T; n = shade(X); c0 = np.array([X[list(q)].mean(0) for q in FACES])
    back = ((eye - c0) * n).sum(1) < 0                     # the outside is below the flat sheet
    back = ~back; back[INSIDE] |= s > 181
    lit = np.abs(n @ LIGHT) * .0 + (n * np.sign(((eye - c0) * n).sum(1))[:, None]) @ LIGHT; lum = .42 + .58 * np.clip(lit, 0, 1) + .12 * np.clip(-lit, 0, 1)
    sh = X - LIGHT * (X[:, 2:] / LIGHT[2]); scam = (sh - eye) @ R.T; focal = 330; cx, cy = W / 2, H / 2 + 4
    return f, cam, back, lum, vec.project(scam, focal, cx, cy)
def colours(fr):                                           # three shades of each side; a face keeps its colour number while it can
    prev = {}; out = []; cen = {0: None, 1: None}
    for f, cam, back, lum, sh in fr:
        idx = np.zeros(len(FACES), int); pal = {}
        for side in (0, 1):
            w = np.nonzero(back == side)[0]; k = 3
            if not len(w): pal[side] = cen[side] if cen[side] is not None else np.array([.4, .7, 1.]); continue
            v = lum[w]; ar = np.array([poly_area(cam[list(FACES[i])]) for i in w]) + 1e-4
            c = cen[side].copy() if cen[side] is not None else np.quantile(v, [.05, .5, .95]) + np.array([-.02, 0, .02])
            for _ in range(6):
                l = abs(v[:, None] - c).argmin(1)
                for j in range(k):
                    if (l == j).any(): c[j] = (v[l == j] * ar[l == j]).sum() / ar[l == j].sum()
            l = abs(v[:, None] - c).argmin(1); idx[w] = 2 + side * 3 + l; cen[side] = c; pal[side] = c
        out.append((idx, pal))
    return out
def poly_area(P): q = P[:, :2] / P[:, 2:]; return abs(sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q))))
def faces(a):
    (f, cam, back, lum, sh), (idx, pal) = a
    F = [([NAMES[v] for v in q], cam[list(q)], int(idx[i]), 0) for i, q in enumerate(FACES)]
    flat = [([('s', NAMES[v]) for v in q], sh[list(q)], 1) for q in FACES]; import kit; kit.page(F, f % 1000, 288 if f >= 1000 else FR, 330, W, H, W / 2, H / 2 + 4, 4, 18, first=f >= 1000, last=f < 1000)
    t = vec.picture(F, W, H, 330, W / 2, H / 2 + 4, 0, .05, flat, None, True); w = (t >= 2) & (t <= 4)     # the white inside, seen only through a closed slit: a dark crease
    if w.any() and not np.logical_and.reduce([w[y:H - 2 + y, x:W - 2 + x] for y in range(3) for x in range(3)]).any(): F = [(n, P, 5 if 2 <= c <= 4 else c, b) for n, P, c, b in F]
    return F, flat
def one(a):
    F, flat = faces(a); best = see = None; cam = a[0][1]
    for k in range(24):                                    # a corner exactly on an edge: another hair's breadth
        j = np.random.default_rng(k).normal(0, 3e-5 * (k > 5), cam.shape)
        pic, _ = vec.picture([(n, P + j[list(FACES[i])] if i < len(FACES) else P, c, b) for i, (n, P, c, b) in enumerate(F)], W, H + 4, 330, W / 2, H / 2 + 4, 0, .05, flat)
        e, p = vec.tidy(pic, W, H + 4, vec.JOIN[k % 6]); e, bad, _ = vec.close(e, p); e, p = vec.cut(e, p, H)
        if see is None: see = vec.around(vec.picture(F, W, H, 330, W / 2, H / 2 + 4, 0, .05, flat, None, True))
        q = {n: (min(int(round(v[0])), W - 1), int(round(v[1]))) for n, v in p.items()}; far = vec.stray(see, vec.fill([(*q[a], *q[b], x) for (a, b), x in e.items()], W, H + 1))
        if best is None or far < best[0]: best = far, bad, e, p
        if far < 4: break
    far, bad, e, p = best
    return e, p, a[1][1], bad, far
WHITE, REDC = (15, 14.4, 13.2), (14.6, 2.2, 2.6)
def movie(pool, frames=range(FR)):
    fr = [frame(f) for f in frames]; res = pool.map(one, list(zip(fr, colours(fr))), 8)
    for r in res[-32:] if frames[0] == 0 else res[:32]: r[2][0] = np.array([*r[2][0][:2], 1.])          # the page at the end is white
    c = lambda t, v: [min(x * v, 15) for x in t]
    out = [(e, p, vec.pal16({1: (0, 0, 0), **{2 + i: (c(WHITE, v) if v < 1 or i < 2 else (15, 15, 14.2)) for i, v in enumerate(pal[0])}, **{5 + i: c(REDC, v * 1.06) for i, v in enumerate(pal[1])}})) for e, p, pal, *_ in res]
    print('fold: with stray pixels', sorted([(r[4], i) for i, r in enumerate(res) if r[4] > 5])[::-1][:10], 'edges max', max(len(r[0]) for r in res)); return out
def stream(m, slow=((748, 768),)): return vec.movie(m, 1, BACK, [[v * .45 for v in c] for c in BACK], slow=slow)
