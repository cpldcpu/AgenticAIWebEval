# pixels of the filled pictures that do not belong there: tools/stray.py scene step [picture to draw]
import sys, os, warnings; warnings.filterwarnings('ignore')
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/../source'); sys.path.insert(0, '.')
import numpy as np, vec, functools
from multiprocessing import Pool
from PIL import Image
if __name__ == '__main__':
    m = __import__(sys.argv[1]); fr = range(0, m.FR, int(sys.argv[2])); w = functools.partial(vec.work, m.scene, m.W, m.H, m.FOCAL, m.CX, m.CY, getattr(m, 'NEAR', .05), None)
    if len(sys.argv) > 3:
        o = []
        for f in map(int, sys.argv[3].split(',')):
            e, p, far, _, _ = w(f); F = m.scene(f); F = F[0] if isinstance(F, tuple) else F
            t = vec.picture([x for x in F if len(x) == 4], m.W, m.H, m.FOCAL, m.CX, m.CY, 0, getattr(m, 'NEAR', .05), [x for x in F if len(x) == 3], None, True)
            q = {n: (min(int(round(v[0])), m.W - 1), int(round(v[1]))) for n, v in p.items()}; g = vec.fill([(*q[a], *q[b], x) for (a, b), x in e.items()], m.W, m.H + 1); b = ~(vec.around(t) >> g & 1).astype(bool)
            c = np.array([(20, 20, 40), (90, 60, 150), (235, 235, 215), (150, 150, 175), (70, 120, 210), (30, 60, 130), (230, 40, 40), (120, 10, 30)], np.uint8); d = c[g]; d[b] = (0, 255, 0); o.append(np.concatenate([c[t], d], 1)); print(f, far, np.argwhere(b[1:, 2:-2])[:12].tolist())
        Image.fromarray(np.concatenate(o)).resize((m.W * 4, m.H * 2 * len(o) + 2), 0).save('../check/stray.png')
    else:
        with Pool(4) as pool: r = pool.map(w, fr, 2)
        n = [x[2] for x in r]; print(sys.argv[1], 'zero', n.count(0), 'of', len(n), 'worst', sorted(zip(n, fr))[::-1][:10], 'histogram', np.histogram(n, [0, 1, 3, 6, 10, 20, 50, 1e6])[0])
