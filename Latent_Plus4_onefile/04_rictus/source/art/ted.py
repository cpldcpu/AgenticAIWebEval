"""Shared helpers for KELVIN's pictures: the TED's colours, blue noise, and the relief converter.

The relief trick: a hires cell of 8 x 8 pixels has two free colours. The bitmap decides once and for all which pixels
belong to the first and which to the second; after that only the two colours of each cell change. So the converter groups
the pixels not by colour but by how they answer to light: pixels of a cell that get bright and dark together share a colour.
"""
import math
import numpy as np
from PIL import Image
from scipy import ndimage as nd

W, H, CW, CH = 320, 192, 40, 24
_Y = [2.00, 2.42, 2.60, 2.70, 2.90, 3.35, 3.75, 4.10, 4.80]
_PH = [0, 0, 103, 283, 53, 240, 347, 167, 130, 148, 195, 83, 265, 323, 3, 213]


def rgb(c):
    """TED colour number (hue in bits 0-3, luminance in bits 4-6) -> RGB, the palette of our capture tool"""
    h, l = c & 15, (c >> 4) & 7
    y = (_Y[l + 1 if h else 0] - 2.0) * (0.956 - 0.033) / 2.8 + 0.033
    u = v = 0.0
    if h > 1:
        u, v = 0.19 * math.cos(math.radians(_PH[h])), 0.19 * math.sin(math.radians(_PH[h]))
    return [min(255, max(0, round(255 * k))) for k in (y + v / 0.877, y - u * 0.114 / (0.492 * 0.587) - v * 0.299 / (0.877 * 0.587), y + u / 0.492)]


PAL = np.array([rgb(i) for i in range(128)], np.uint8)
LUM = np.array([(_Y[l + 1] - 2.0) / 2.8 for l in range(8)])          # brightness of the eight luminances as shown, 0..1


def bluenoise(n=64, seed=1):
    """a tileable n x n threshold map in 0..1, by repeated filtering and ranking"""
    r = np.random.default_rng(seed).random((n, n))
    for _ in range(24):
        r = r - nd.gaussian_filter(r, 1.6, mode='wrap')
        r = (np.argsort(np.argsort(r.ravel())) / (n * n - 1)).reshape(n, n)
    return r


BN = bluenoise()


def bn(h, w):
    return np.tile(BN, (h // 64 + 1, w // 64 + 1))[:h, :w]


def normals(z, k=1.0):
    gy, gx = np.gradient(z * k)
    n = np.dstack([-gx, -gy, np.ones_like(z)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def cells(a):
    """H x W (x ...) -> cells x 64 (x ...)"""
    h, w = a.shape[0] // 8, a.shape[1] // 8
    a = a.reshape(h, 8, w, 8, *a.shape[2:]).swapaxes(1, 2)
    return a.reshape(h * w, 64, *a.shape[4:])


def kmeans(x, k, seed=2, rounds=40):
    rng = np.random.default_rng(seed)
    x = x[rng.choice(len(x), min(len(x), 20000), replace=False)]
    c = [x[0]]
    for _ in range(k - 1):                                            # spread the start values
        d = np.min([((x - q) ** 2).sum(1) for q in c], axis=0)
        c.append(x[rng.choice(len(x), p=d / d.sum())])
    c = np.array(c)
    for _ in range(rounds):
        a = ((x[:, None] - c[None]) ** 2).sum(2).argmin(1)
        c = np.array([x[a == i].mean(0) if (a == i).any() else c[i] for i in range(k)])
    return c


def fit(curves, k=16, groups=None, spread=0.25):
    """curves: H x W x lights, the brightness of each pixel under each light. -> bits (cells x 64), pairs (cells x 2), centres
    groups: two label images may force which pixels belong together (1 = first colour, 0 = second, -1 = free)"""
    n = curves.shape[2]
    x = cells(curves)
    c = kmeans(curves.reshape(-1, n), k)
    c = c[np.argsort(c.mean(1))]
    noise = cells(bn(*curves.shape[:2]))
    ia, ib = np.triu_indices(k)
    best = np.full(len(x), 1e9)
    bits, pairs = np.zeros((len(x), 64), bool), np.zeros((len(x), 2), int)
    for a, b in zip(ia, ib):
        d = c[b] - c[a]
        t = np.clip(((x - c[a]) @ d) / max(1e-9, d @ d), 0, 1) if a != b else np.zeros(x.shape[:2])
        e = ((x - c[a] - t[..., None] * d) ** 2).sum(2) + spread * t * (1 - t) * (d @ d)
        e = e.sum(1)
        m = e < best
        best[m], pairs[m] = e[m], (a, b)
        bits[m] = t[m] > noise[m] * 0.98 + 0.01
    return bits, pairs, c


def show(bits, fg, bg, w=CW):
    """bits: cells x 64, fg and bg: colour numbers per cell -> RGB picture"""
    col = np.where(bits, fg[:, None], bg[:, None])
    h = len(bits) // w
    img = col.reshape(h, w, 8, 8).swapaxes(1, 2).reshape(h * 8, w * 8)
    return PAL[img]


def save(img, path, zoom=2):
    im = Image.fromarray(img)
    im.resize((im.width * zoom, im.height * zoom), Image.NEAREST).save(path)


# ---------------------------------------------------------------- plates: pictures whose brightness is a function of light or time
RAMP = np.array([0x00, 0x02, 0x12, 0x22, 0x32, 0x38, 0x48, 0x58, 0x69, 0x79, 0x77, 0x71])     # black, red, orange, yellow, white
ROWS = 32                                                              # steps of a curve


def lq(v):
    """brightness 0..1 -> luminance number 0..7"""
    v = np.asarray(v, float)
    return np.abs(LUM[None] - np.clip(v, 0, 1).reshape(-1, 1)).argmin(1).reshape(v.shape)


def plate(cur, k=32, maxc=250, spread=.25, seed=2, mat=None, dark=None, keep=.3):
    """cur: H x W x N curves of all pixels. -> bits, pairs (cells x 2, colour of the 0 and the 1 pixels), centres (k x N).
    mat: label picture; in cells with both materials the bitmap is the material, each has one colour.
    dark: mask of pixels that are always black; cells with some of them have black as their first colour. Centre 0 is black."""
    n = cur.shape[2]
    x = cells(cur).astype(np.float32)
    ok = cur.reshape(-1, n) if dark is None else cur[~dark]
    c = kmeans(ok, k - 1, seed=seed, rounds=25).astype(np.float32)
    c = np.vstack([np.zeros((1, n), np.float32), c[np.argsort(c.mean(1))]])
    noise = cells(bn(*cur.shape[:2]))
    G, X2, XC = c @ c.T, (x ** 2).sum(2), np.einsum('pqn,kn->pqk', x, c)

    def blend(a, b, lo=0.):
        dd = G[a, a] + G[b, b] - 2 * G[a, b]
        if dd < 1e-9:
            return X2 - 2 * XC[..., a] + G[a, a], np.zeros(x.shape[:2])
        p = XC[..., b] - XC[..., a] - G[a, b] + G[a, a]
        t = np.clip(p / dd, lo, 1)
        t = np.where(t < .5, np.clip((t - .09) / .82, lo, 1), np.clip((t - .09) / .82, 0, 1))      # no lonely dots
        return X2 - 2 * XC[..., a] + G[a, a] - 2 * t * p + t * t * dd + spread * t * (1 - t) * dd, t
    ia, ib = np.triu_indices(k)
    kind = np.zeros(len(x), int)
    if mat is not None:
        cm = cells(mat).sum(1)
        kind[(cm >= 2) & (cm <= 62)] = 1
    if dark is not None:
        cd = cells(dark).sum(1)
        kind[cd >= 2] = 2
        kind[cd == 64] = 3
    pairs, bits = np.zeros((len(x), 2), int), np.zeros((len(x), 64), bool)
    fr = kind == 0
    room = maxc
    for q in np.nonzero(kind == 1)[0]:
        m = cells(mat)[q]
        e = X2[q][:, None] - 2 * XC[q] + np.diag(G)[None]
        pairs[q] = e[~m].sum(0).argmin(), e[m].sum(0).argmin()
        bits[q] = m
    if (kind == 2).any():
        E = []
        d = cells(dark)
        for b in range(1, k):
            e, t = blend(0, b, keep)
            E.append(np.where(d, 0, e).sum(1))
        w = np.argmin(E, 0) + 1
        for b in range(1, k):
            m = (w == b) & (kind == 2)
            pairs[m] = 0, b
            bits[m] = (blend(0, b, keep)[1][m] > noise[m] * .98 + .01) & ~d[m]
    # edge cells first; similar pairs that are rare give way to what is there
    room -= len(np.unique(pairs[~fr], axis=0)) if (~fr).any() else 0
    E = np.stack([blend(a, b)[0].sum(1)[fr] for a, b in zip(ia, ib)])
    use = np.arange(len(ia))
    while True:
        w = use[E[use].argmin(0)]
        u, cnt = np.unique(w, return_counts=True)
        if len(u) <= room:
            break
        use = u[np.argsort(-cnt)][:len(u) - max(1, (len(u) - room) // 3)]
    fi = np.nonzero(fr)[0]
    for i in u:
        m = fi[w == i]
        pairs[m] = ia[i], ib[i]
        bits[m] = blend(ia[i], ib[i])[1][m] > noise[m] * .98 + .01
    return bits, pairs, c, kind


def tidy(bits, pairs, li, hues):
    """cells whose two colours look the same nearly all the time need no pattern: easier to pack, and calmer"""
    a, b = li[:, pairs[:, 0]].astype(int), li[:, pairs[:, 1]].astype(int)
    same = (np.abs(a - b).mean(0) < .13) & (hues[0] == hues[1])
    bits[same] = False
    return same.sum()


def resample(c, rows=ROWS):
    n = c.shape[1]
    a = np.arange(rows) * n / rows
    i, f = np.floor(a).astype(int), a % 1
    return c[:, i % n] * (1 - f) + c[:, (i + 1) % n] * f


def follow(cur, bits, pairs, c):
    """how much of the movement of the ideal picture is in the converted one: correlation of the changes over time"""
    n = cur.shape[2]
    y = np.where(bits[..., None], c[pairs[:, 1]][:, None], c[pairs[:, 0]][:, None])
    y = y.reshape(CH, CW, 8, 8, -1).swapaxes(1, 2).reshape(H, W, -1)
    s = lambda q: np.stack([nd.gaussian_filter(q[..., i] - q.mean(2), 1.) for i in range(n)], 2)
    x, y = s(cur), s(y)
    return (x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum())
