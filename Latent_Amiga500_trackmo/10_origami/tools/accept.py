# The finished scenes against the true pictures: pixels whose colour is not even within 4 pixels of where it belongs. tools/accept.py scene [scene ...]
import sys, os, pickle, warnings; warnings.filterwarnings('ignore')
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/../source'); sys.path.insert(0, '.')
import numpy as np, vec
from multiprocessing import Pool
def one(a):
    name, i, e, p, perm, job = a
    if name in ('fold', 'unfold'): import fold; F, flat, (W, H, FO, CX, CY, NE) = *fold.faces(job), (fold.W, fold.H, 330, fold.W / 2, fold.H / 2 + 4, .05)
    else:
        m = __import__(name); global RING; RING = globals().get('RING') or (m.Ring() if name == 'ring' else None); F = RING(i) if name == 'ring' else m.scene(i); F = F[0] if isinstance(F, tuple) else F; flat = [x for x in F if len(x) == 3]; F = [x for x in F if len(x) == 4]; W, H, FO, CX, CY, NE = m.W, m.H, m.FOCAL, m.CX, m.CY, getattr(m, 'NEAR', .05)
    t = vec.picture(F, W, H, FO, CX, CY, 0, NE, flat, perm, True); q = {n: (min(int(round(v[0])), W - 1), int(round(v[1]))) for n, v in p.items()}
    g = vec.fill([(*q[a], *q[b], x) for (a, b), x in e.items()], W, H + 1)
    if perm is None and name not in ('fold', 'unfold'):    # the numbering is not stored: match the colours by area
        m = np.zeros(8, int)
        for c in range(8): w = t == c; m[c] = np.bincount(g[w], minlength=8).argmax() if w.any() else c
        t = m[t]
    return i, int((~(vec.around(t, 4) >> g & 1).astype(bool))[1:, 4:-4].sum())
if __name__ == '__main__':
    with Pool(12) as pool:
        for n in sys.argv[1:]:
            r = pickle.load(open(f'data/{n}.scene', 'rb')); perm = None
            if isinstance(r, tuple): r, perm = r; perm = np.array(perm)
            jobs = [None] * len(r)
            if n in ('fold', 'unfold'): import fold; fr = [fold.frame(f) for f in (range(1000, 1288) if n == 'unfold' else range(fold.FR))]; jobs = list(zip(fr, fold.colours(fr)))
            o = pool.map(one, [(n, i, x[0], x[1], perm, j) for i, (x, j) in enumerate(zip(r, jobs))], 8); b = sorted((-k, i) for i, k in o if k)
            print(n, len(r), 'pictures, with stray pixels:', len(b), [(i, -k) for k, i in b[:12]], flush=True)
