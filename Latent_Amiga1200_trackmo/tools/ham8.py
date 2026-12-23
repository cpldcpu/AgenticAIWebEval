"""HAM8: 64 colours of 24 bits, or one channel of the pixel to the left changed (its upper six bits). encode(h x w x 3, 0..255) -> palette, codes, picture"""
import numpy as np, numba as nb
WEIGHT = np.array([.6, 1., .45])
def colours(a, n=64, turns=30, seed=1):                    # k-means; pixels after an edge count more, because only the palette reaches them in one step
    q = a.reshape(-1, 3).astype(float); d = np.abs(np.diff(a.astype(float), axis=1, prepend=a[:, :1])).sum(2).ravel(); r = np.random.default_rng(seed); p = (1 + d) / (1 + d).sum(); s = q[r.choice(len(q), 20000, p=p)]; c = s[r.choice(len(s), n, False)]
    for _ in range(turns):
        l = (((s[:, None] - c) ** 2) * WEIGHT).sum(2).argmin(1)
        for j in range(n): c[j] = s[l == j].mean(0) if (l == j).any() else s[r.integers(len(s))]
    c = np.round(c).clip(0, 255); return c[np.argsort(c.sum(1))]
@nb.njit(cache=True)
def _encode(a, pal, dither):
    h, w, _ = a.shape; e = a.copy(); o = np.zeros((h, w), np.uint8); out = np.zeros((h, w, 3)); W = (.6, 1., .45); ch = (2, 0, 1)          # codes 1, 2, 3 change blue, red, green
    for y in range(h):
        cur = pal[0].copy()                                # a line starts from colour 0
        for x in range(w):
            best = 1e18; code = 0; v = e[y, x]
            for j in range(64):
                d = 0.
                for k in range(3): d += (v[k] - pal[j, k]) ** 2 * W[k]
                if d < best: best = d; code = j << 2
            for m in range(3):
                c = ch[m]; low = int(cur[c]) & 3; t = min(63, max(0, int(round((v[c] - low) / 4)))); d = (v[c] - (t * 4 + low)) ** 2 * W[c]
                for k in range(3):
                    if k != c: d += (v[k] - cur[k]) ** 2 * W[k]
                if d < best: best = d; code = t << 2 | m + 1
            if code & 3: c = ch[(code & 3) - 1]; cur[c] = (code & 252) + (int(cur[c]) & 3)
            else: cur[:] = pal[code >> 2]
            o[y, x] = code; out[y, x] = cur
            for k in range(3):
                q = min(24., max(-24., v[k] - cur[k])) * dither
                if x + 1 < w: e[y, x + 1, k] += q * 7 / 16
                if y + 1 < h:
                    e[y + 1, x, k] += q * 5 / 16
                    if x + 1 < w: e[y + 1, x + 1, k] += q / 16
                    if x: e[y + 1, x - 1, k] += q * 3 / 16
    return o, out
def encode(a, pal=None, dither=.9): pal = colours(a) if pal is None else pal; o, out = _encode(np.asarray(a, float), np.asarray(pal, float), dither); return pal, o, out
def words(c, low): c = c.astype(int); c = c & 15 if low else c >> 4; return c[:, 0] << 8 | c[:, 1] << 4 | c[:, 2]
def palette(pal): return np.concatenate([words(pal, 0), words(pal, 1)]).astype('>u2').tobytes()         # upper halves of all colours, then the lower ones (BPLCON3 LOCT)
def planar(o, planes=8): return b''.join(np.packbits(o >> p & 1, axis=1).tobytes() for p in range(planes))    # plane after plane
