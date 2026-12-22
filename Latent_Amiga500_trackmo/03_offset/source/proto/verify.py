"""Compares LatentCap frames of the Rainbow test with the expected pixels (M1).
Usage: python verify.py <inspect prefix> f1 f2 ... [--save]
Each frame needs its PNG (offset_fNNNNN.png) and dump from `capture.mjs <dir> inspect`.
The picture's phase and top line come from the debug block (+-1 phase tried: a capture can show the frame before).
The capture is 716 wide, lines doubled; the picture window is found by searching a small range of offsets.
LatentCap maps RGB4 nibbles to 8 bits as MAP below (0, 1, 2 all give 0: the model avoids them)."""
import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
from PIL import Image
import rb_model as M, dbgread

def use_art():
    """Compare against the real poster (data/art_rb_planes.bin + art_rb_pal.bin) instead of the synthetic test picture."""
    import os
    D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
    d = np.fromfile(os.path.join(D, 'art_rb_planes.bin'), np.uint8)
    idx = sum(np.unpackbits(d[p * 32000:(p + 1) * 32000].reshape(400, 80), axis=1).astype(np.uint8) << p for p in range(4))
    pal = np.fromfile(os.path.join(D, 'art_rb_pal.bin'), '>u2').reshape(-1, 16)
    M.index_image = lambda: idx.astype(np.uint8)
    M.palette = lambda y, ph: [int(c) for c in pal[y]]


MAP = np.array([0, 0, 0, 28, 43, 56, 72, 89, 106, 123, 141, 159, 178, 197, 216, 236], np.int16)
TOL = 6


def best_align(a, e):
    best = None
    ev = MAP[e]
    for y0 in range(30, 42):
        rows = a[y0:y0 + 448:2].astype(np.int16)
        if rows.shape[0] < 224:
            continue
        for x0 in range(56, 70):
            seg = rows[:224, x0:x0 + 640]
            if seg.shape[1] < 640:
                continue
            m = (np.abs(seg[::5, ::3] - ev[::5, ::3]).max(axis=2) > TOL).mean()
            if best is None or m < best[0]:
                best = (m, y0, x0)
    return best


def check(prefix, frame, save=False):
    r = dbgread.read(prefix, frame)
    a = np.array(Image.open(f'{prefix}_f{frame:05d}.png').convert('RGB'))
    idx = M.index_image()
    cands = [(r['top'], r['phase'])]
    if r['part'] == 2:
        cands = [(M.top(p), p) for p in (r['phase'], r['phase'] - 1, r['phase'] + 1)]
    res = None
    for t, ph in cands:
        e = M.expected(t, ph, idx)
        m, y0, x0 = best_align(a, e)
        if res is None or m < res[0]:
            res = (m, t, ph, y0, x0, e)
    m, t, ph, y0, x0, e = res
    ev = MAP[e]
    rows = a[y0:y0 + 448].astype(np.int16)
    bad = np.zeros((224, 640), bool)
    for k in (0, 1):                      # both rows of each doubled line
        seg = rows[k::2][:224, x0:x0 + 640]
        bad |= np.abs(seg - ev).max(axis=2) > TOL
    nbad = int(bad.sum())
    lines = np.nonzero(bad.any(axis=1))[0]
    print(f'frame {frame}: dbg part {r["part"]} top {r["top"]} phase {r["phase"]}; compared top {t} phase {ph} '
          f'(offset x0={x0} y0={y0}): {nbad} of {224 * 640} pixels differ, {len(lines)} of 224 lines')
    if len(lines):
        for ln in lines[:6]:
            xs = np.nonzero(bad[ln])[0]
            print(f'   line {ln}: {len(xs)} px, x {xs[0]}..{xs[-1]}')
        cols = np.nonzero(bad.any(axis=0))[0]
        print('   columns with a difference (first 20):', list(cols[:20]), '... last:', list(cols[-6:]))
    if save:
        out = np.zeros((224, 640, 3), np.uint8)
        out[bad] = (255, 0, 0)
        out[~bad] = (a[y0:y0 + 448:2][:224, x0:x0 + 640][~bad] // 3)
        Image.fromarray(out).save(f'{prefix}_diff{frame:05d}.png')
    return nbad


if __name__ == '__main__':
    if '--art' in sys.argv: use_art()
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    total = sum(check(args[0], int(f), '--save' in sys.argv) for f in args[1:])
    print('TOTAL differing pixels:', total)
    sys.exit(1 if total else 0)
