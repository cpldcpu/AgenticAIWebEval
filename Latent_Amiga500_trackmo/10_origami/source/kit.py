# What the scenes share: camera, page turns, shadows, and shades that follow the light
import numpy as np
PAGE = (15, 15, 14.2)
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def look(eye, at, roll=0):
    z = np.asarray(at, float) - eye; z /= np.linalg.norm(z); x = np.cross(z, (0, 0, 1)); x /= np.linalg.norm(x); y = np.cross(z, x)
    c, s = np.cos(roll), np.sin(roll); return np.array([x * c + y * s, y * c - x * s, z])
def cut(d, A, B):                                          # where a line of heights d crosses 0, on the segment A-B
    t = d[0] / (d[0] - d[1]); return A + (B - A) * t
def page(F, t, total, focal, W, H, cx, cy, white, n=30, first=True, last=True):
    """the page of the book that opens a scene and closes it: turns on the left edge of the screen, right through the camera"""
    if first and t < n: a = ease((t + 1) / n) * np.radians(118)
    elif last and t >= total - n: a = (1 - ease((t - (total - n) + 1) / n)) * np.radians(118)
    else: return
    x0 = -cx / focal - .03; ww = W / focal + .10; y0, y1 = -cy / focal - .4, (H - cy) / focal + .4; z = 1.0
    x1, z1 = x0 + ww * np.cos(a), z - ww * np.sin(a) * .62
    F.append((['pa', 'pb', 'pc', 'pd'], np.array([(x0, y0, z), (x1, y0, z1), (x1, y1, z1), (x0, y1, z)]), white, 60.))
def hull(p):
    o = sorted(range(len(p)), key=lambda i: tuple(p[i])); r = []
    for s in (o, o[::-1]):
        h = []
        for i in s:
            while len(h) > 1 and np.cross(p[h[-1]] - p[h[-2]], p[i] - p[h[-2]]) <= 0: h.pop()
            h.append(i)
        r += h[:-1]
    return r
def normals(P, faces):
    n = np.array([np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) for f in faces]); return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
class Shades:
    """k shades for each kind of paper, chosen from what is seen; a face keeps its colour number while it can"""
    def __init__(self, groups, k=3): self.c = {g: None for g in groups}; self.k = k
    def __call__(self, kind, lum, area):
        idx = np.zeros(len(kind), int)
        for g in self.c:
            w = np.nonzero(kind == g)[0]
            if not len(w):
                if self.c[g] is None: self.c[g] = np.linspace(.5, 1, self.k)
                continue
            v, ar = lum[w], area[w] + 1e-5; c = self.c[g]
            if c is None: c = np.quantile(v, np.linspace(.05, .95, self.k)) + np.linspace(-.02, .02, self.k)
            c = c.copy()
            for _ in range(5):
                l = abs(v[:, None] - c).argmin(1)
                for j in range(self.k):
                    if (l == j).any(): c[j] = (v[l == j] * ar[l == j]).sum() / ar[l == j].sum()
            idx[w] = abs(v[:, None] - c).argmin(1); self.c[g] = c
        return idx, {g: c.copy() for g, c in self.c.items()}
def tint(c, v): return [min(x * v, 15) for x in c]
def area(P, f): q = P[list(f)]; q = q[:, :2] / np.maximum(q[:, 2:], .01); return abs(sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q))))
