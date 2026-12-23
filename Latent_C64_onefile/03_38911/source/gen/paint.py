"""Painting tools: a 16-colour canvas in multicolour pixels (2:1), light from the left, shades by ordered dither."""
import numpy as np
PAL = np.array([[0, 0, 0], [255, 255, 255], [150, 55, 55], [120, 200, 205], [150, 65, 160], [90, 170, 75], [55, 50, 160], [235, 235, 125], [155, 95, 40], [95, 70, 0], [200, 115, 110], [85, 85, 85], [125, 125, 125], [160, 230, 145], [120, 110, 220], [175, 175, 175]], np.uint8)
B4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16
# from light to dark
R = dict(yellow=(1, 7, 10, 8, 9), sand=(7, 15, 10, 8, 9), red=(7, 10, 2, 9, 0), green=(7, 13, 5, 11, 0), leaf=(13, 5, 5, 11, 0), blue=(1, 3, 14, 6, 0), white=(1, 1, 15, 12, 11), stone=(1, 15, 12, 11, 0), wood=(10, 8, 9, 9, 0),
         slate=(15, 12, 11, 6, 0), pink=(1, 7, 10, 4, 6), brick=(10, 10, 2, 9, 0), sky=(1, 3, 14, 6, 0), gold=(1, 7, 8, 9, 0), water=(1, 3, 14, 6, 6), mint=(1, 13, 3, 5, 11))


class Canvas:
    def __init__(s, w, h): s.w, s.h = w, h; s.a = np.zeros((h, w), np.uint8); s.yy, s.xx = np.mgrid[0:h, 0:w]
    def put(s, m, v):                                        # mask, colour or array
        m = m & (s.xx >= 0); s.a[m] = v if np.isscalar(v) else v[m]
    def shade(s, ramp, v):                                   # v: 0 light .. 4 dark, dithered
        r = np.array(R[ramp] if isinstance(ramp, str) else ramp); t = B4[s.yy % 4, s.xx % 4]; k = np.clip(np.floor(np.broadcast_to(v, s.a.shape) + t), 0, len(r) - 1).astype(int); return r[k]
    def rect(s, x, y, w, h, c): s.a[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = c
    def box(s, x, y, w, h): return (s.xx >= x) & (s.xx < x + w) & (s.yy >= y) & (s.yy < y + h)
    def poly(s, pts):                                        # convex or not: even-odd rule
        m = np.zeros(s.a.shape, bool); X = s.xx + .5; Y = s.yy + .5; n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            if y0 == y1: continue
            m ^= ((Y >= min(y0, y1)) & (Y < max(y0, y1)) & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0)))
        return m
    def disc(s, cx, cy, rx, ry=None): return ((s.xx + .5 - cx) / rx) ** 2 + ((s.yy + .5 - cy) / (ry or rx * 2)) ** 2 <= 1
    def line(s, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for t in np.linspace(0, 1, n * 2): x, y = int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)); s.a[y, x] = c if 0 <= x < s.w and 0 <= y < s.h else s.a[y, x]
    def save(s, path, z=2):
        from PIL import Image
        im = Image.fromarray(PAL[s.a]); im.resize((s.w * 2 * z, s.h * z), 0).save(path)
