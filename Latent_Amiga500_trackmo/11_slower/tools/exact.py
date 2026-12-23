# captures against the calculated picture, pixel by pixel: exact.py x0 y0 picture...
import sys, os, re, glob, numpy as np
here = os.getcwd(); sys.path.insert(0, '11_slower/source'); import zoom; os.chdir(here)
from PIL import Image
z = np.load('11_slower/source/data/zoom.npz'); o, pal = z['o'], z['pal']; pl = zoom.plans(); R = zoom.R; col = [np.array(zoom.columns(k, pl)) for k in range(16)]; src = [None] + [zoom.pieces(m)[1] for m in range(1, 5)]
def frame(j, f):
    i, n = divmod(j, 5); m = 4 - n; k = min(15, round(320 * (R ** (1 - f / 32) - 1))); v = int(round(R ** (m + 1 - f / 32) * 65536)); at = (128 << 16) - ((v >> 2) * 50 << 3) + 32768
    rows = []; r = at >> 16; a = at & 65535
    for y in range(200): rows.append(r); a += v - 65536; r += 1 + (a >> 16); a &= 65535
    c = col[k]; c = c + 48 if m == 0 else src[m][c]
    return o[i][np.array(rows)][:, c]
x0, y0 = int(sys.argv[1]), int(sys.argv[2])
for p in sys.argv[3:]:
    a = np.asarray(Image.open(p).convert('RGB')).astype(int)[::2, ::2][y0:y0 + 200, x0:x0 + 320]; u = a.reshape(-1, 3)
    # colours of the emulator against ours: by the most frequent partner, so gamma does not matter
    key = (u[:, 0] << 16 | u[:, 1] << 8 | u[:, 2]).reshape(200, 320); names, a = np.unique(key, return_inverse=True); a = a.reshape(200, 320); best = None
    def wrong(j, f, step=1):
        g = frame(j, f)[::step, ::step].ravel(); h = a[::step, ::step].ravel(); t = np.zeros((len(names), 32), int); np.add.at(t, (h, g), 1); return len(g) - t.max(0).sum()
    js = range(45); q = min((wrong(j, f, 5), j, f) for j in js for f in range(0, 32, 4)); q = min((wrong(j, f, 3), j, f) for j in range(max(q[1] - 1, 0), min(q[1] + 2, 45)) for f in range(32)); q = min((wrong(j, f), j, f) for j, f in (divmod(max(q[1] * 32 + q[2] + d, 0), 32) for d in (-1, 0, 1)) if j < 45); print(os.path.basename(p), 'step %d.%02d' % q[1:], 'wrong pixels', wrong(*q[1:]), 'of 64000', len(names), 'colours', flush=True)
