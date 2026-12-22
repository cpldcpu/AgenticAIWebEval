# preview of a scene as the blitter will fill it: tools/sheet.py city 0,50,100,... [columns]
import sys, os, numpy as np; from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/../source'); sys.path.insert(0, '.'); import vec
m = __import__(sys.argv[1]); fr = [int(x) for x in sys.argv[2].split(',')]; ims = []; back = getattr(m, 'PREVIEW', [(5, 8, 9)] * 200); H = m.H
from functools import partial
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(8) as p: R = p.map(partial(vec.work, getattr(m, 'scene', None) or m.Ring(), m.W, m.H, m.FOCAL, m.CX, m.CY, getattr(m, 'NEAR', .05), None), fr, 1)
    for e, p, far, pr, c in R:
        q = {k: (min(round(v[0]), m.W - 1), round(v[1])) for k, v in p.items()}; a = vec.fill([(*q[k[0]], *q[k[1]], x) for k, x in e.items()], m.W, H)
        C = {**m.COL, **(c or {})}; P = np.array([(0, 0, 0)] + [C.get(i, (0, 0, 0)) for i in range(1, 8)]) * 17; im = P[a]; b = np.array(back[:H]) * 17; im = np.where((a == 0)[..., None], b[:, None], im); print(len(e), round(float(far), 1), end='; ')
        ims.append(im.clip(0, 255).astype(np.uint8))
    c = int(sys.argv[3]) if len(sys.argv) > 3 else 4; ims += [ims[0] * 0] * (-len(ims) % c); Image.fromarray(np.vstack([np.hstack(ims[i:i + c]) for i in range(0, len(ims), c)])).save('../check/sheet.png')
