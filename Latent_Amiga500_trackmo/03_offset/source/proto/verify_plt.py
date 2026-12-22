"""verify_plt.py: capture = simulation for the plate engine parts.
python verify_plt.py <inspect prefix> <mk|run|prf> f1 f2 ... [--save]
Each frame needs offset PNG + dumps from `capture.mjs <dir> inspect f1,f2,...`; the parameters come from the 'PLT!' block."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import pltsim as S


def expected(kind, rec):
    if kind == 'mk':
        return S.expected_mk(rec)
    if kind == 'run':
        return S.expected_run(rec)
    if kind == 'gui':
        return S.expected_gui(rec)
    return S.expected_prf(rec)


def check(prefix, kind, frame, save=False):
    w = S.read_pdbg(prefix, frame)
    recs = S.records(w)
    a = S.load_capture(prefix, frame)
    best = None
    for t, rec in sorted(recs.items()):
        if t == 0 or t > w[3] + 3 or t < w[3] - 3:
            continue
        try:
            e = expected(kind, rec)
        except KeyError:
            continue
        if e is None:
            continue
        xr = range(20, 46) if kind == 'mk' else range(50, 74)
        r = S.best_align(a, e, xr, range(30, 44))
        if best is None or r[0] < best[0]:
            best = (r[0], r[1], r[2], t, rec, e)
    if best is None:
        print(f'frame {frame}: no record of this part'); return 1
    m, x0, y0, t, rec, e = best
    bad = S.diff(a, e, x0, y0)
    n = int(bad.sum())
    print(f'frame {frame}: sf {w[3]} compared t {t} (offset x0={x0} y0={y0}): {n} of {bad.size} pixels differ, {len(np.nonzero(bad.any(axis=1))[0])} lines')
    if n:
        ys, xs = np.nonzero(bad)
        print('   first:', list(zip(xs[:8], ys[:8])), 'rows', ys.min(), ys.max(), 'cols', xs.min(), xs.max())
    if save:
        H, W = e.shape[:2]
        out = np.zeros((H, W, 3), np.uint8)
        cap = a[y0:y0 + 2 * H:2, x0:x0 + 2 * W:2] // 2
        out[:, :cap.shape[1]] = cap
        out[bad] = (255, 0, 0)
        Image.fromarray(out).resize((W * 2, H * 2), Image.NEAREST).save(f'{prefix}_diff{frame:05d}.png')
    return n


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    total = sum(check(args[0], args[1], int(f), '--save' in sys.argv) for f in args[2:])
    print('TOTAL differing pixels:', total)
    sys.exit(1 if total else 0)
