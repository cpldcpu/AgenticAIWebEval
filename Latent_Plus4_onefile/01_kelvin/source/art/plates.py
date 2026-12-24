"""KELVIN's plates: pictures whose brightness follows a light or a flow. One name per call: python plates.py cast|shaft|sun|ice|mould
-> ../gen/<name>_bm.bin (bitmap), <name>_da.bin (class per cell, pairs, curves, hues), <name>_or.bin (order in which the cells appear)
and a preview in ../../check/art/"""
import os
import sys
import warnings
import numpy as np
from scipy import ndimage as nd
from scipy.ndimage import map_coordinates as mc
from ted import *

warnings.simplefilter('ignore')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT, PRE = os.path.join(HERE, '..', 'gen'), os.path.join(HERE, '..', '..', 'check', 'art')
yy, xx = np.mgrid[:H, :W].astype(float)


def put(name, data):
    open(os.path.join(OUT, name + '.bin'), 'wb').write(np.asarray(data).astype(np.uint8).tobytes())


def write(name, cur, hue, order, mat=None, dark=None, rows=ROWS, grade=lambda v: v, **kw):
    """hue(material, brightest, mean, place) -> hue numbers; material 0/1 per colour, place = blurred brightness of the cell"""
    bits, pairs, c, kind = plate(cur, mat=mat, dark=dark, **kw)
    li = lq(np.clip(grade(resample(c, rows)), 0, 1)).T                    # rows x centres
    place = nd.gaussian_filter(cur.max(2), 5).reshape(CH, 8, CW, 8).mean((1, 3)).ravel()
    major = (cells(mat).mean(1) > .5).astype(int) if mat is not None else np.zeros(960, int)
    h = []
    for s in (0, 1):
        m = np.where(kind == 1, s, major)
        q = pairs[:, s]
        h.append(np.where(q == 0, 0, hue(m, c.max(1)[q], c.mean(1)[q], place)))
    calm = tidy(bits, pairs, li, h)
    one = ~bits.any(1)                                                     # a cell without a pattern: any class with this first colour will do
    pairs[one, 1], h[1][one] = pairs[one, 0], h[0][one]
    cls = sorted(set(map(tuple, pairs)))
    idx = {p: i for i, p in enumerate(cls)}
    cl = np.array([idx[tuple(p)] for p in pairs])
    pr = np.zeros((2, 256), int)
    for i, p in enumerate(cls):
        pr[:, i] = p
    hu = h[0] | h[1] << 4
    put(name + '_bm', np.packbits(bits.reshape(-1, 8, 8), axis=2))
    o = np.clip(np.round((order - order.min()) / np.ptp(order) * 50), 0, 50) * 4 + 1        # when the cell appears: 1..201
    put(name + '_da', np.concatenate([cl, hu, o, pr.ravel(), li.ravel()]))
    open(os.path.join(OUT, name + '_n.inc'), 'w').write(f'{name}_cls = {len(cls)}\n')
    print(f'{name}: {len(cls)} classes, {calm} calm cells, follows the movement to {follow(cur, bits, pairs, c):.2f}')
    ims = []
    for r in np.linspace(0, rows, 6, endpoint=False).astype(int):
        l = li[r]
        ims.append(show(bits, l[pairs[:, 1]] * 16 + h[1], l[pairs[:, 0]] * 16 + h[0]))
    os.makedirs(PRE, exist_ok=True)
    save(np.vstack([np.hstack(ims[:2]), np.hstack(ims[2:4]), np.hstack(ims[4:])]), os.path.join(PRE, name + '.png'), 2)
    return bits, pairs, li, h


def lit(z, occ, k=.6, el=.5, gamma=1.9, gain=1.25, n=16):
    """a relief under a light that walks around it"""
    nm = normals(z, k)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        l = np.array([math.cos(a), math.sin(a), el])
        out.append(np.clip(np.clip(nm @ (l / np.linalg.norm(l)), 0, 1) * occ, 0, 1) ** gamma * gain)
    return np.clip(np.stack(out, 2), 0, 1)


def centre(x, y, sx=1., noise=0.):
    """cells ordered by their distance from a point"""
    r = np.hypot((np.arange(960) % 40 - x) * sx, np.arange(960) // 40 - y)
    return r / r.max() + np.random.default_rng(7).random(960) * noise


def cast():
    import logo
    from PIL import Image
    _, _, let, _ = logo.build()
    let = np.asarray(Image.fromarray(let).resize((W, H), Image.LANCZOS)).astype(float) / 255 > .5
    dd = nd.distance_transform_edt(let)
    z = nd.gaussian_filter(np.where(let, 4 + 9 * np.sqrt(np.clip(dd, 0, 7) / 7), 0), .7)
    cur = lit(z, 1.12, k=.7, el=.42) * let[..., None]
    write('cast', cur, lambda m, hi, mean, pl: np.full(960, 9), centre(0, 12, .6), dark=~let)


def shaft():
    from PIL import Image
    n = 32
    im = Image.open(os.path.join(HERE, 'shaft.png'))
    w, h = im.size
    vx, vy, s = w * .4975, h * .517, w / W * .86                         # the vanishing point goes to the middle of the screen
    a = np.asarray(im.transform((W * 2, H * 2), Image.AFFINE, (s / 2, 0, vx - W / 2 * s, 0, s / 2, vy - H / 2 * s), Image.BICUBIC)).astype(float) / 255
    a = a.reshape(H, 2, W, 2).mean((1, 3))
    x, y = xx + .5 - W / 2, yy + .5 - H / 2
    r = np.maximum(np.maximum(abs(x), abs(y)), (abs(x) + abs(y)) * .72) + 2.
    way = np.log(r / 4.) / np.log(30.)                                    # 0 far away .. 1 near
    gy, gx = np.gradient(nd.gaussian_filter(a, .6))
    rad = (gx * x + gy * y) / (np.hypot(x, y) + 1)
    det = np.clip(.5 + (a - nd.gaussian_filter(a, 14)) * 2.6, 0, 1)
    cur = np.zeros((H, W, n))
    for i in range(n):
        v = np.zeros((H, W))
        for q in range(-1, 3):                                            # two balls of fire on the way at any time
            p = (i / n + q) / 2 * 1.35 - .15
            d = way - p
            v += np.exp(-(d / np.where(d > 0, .13, .20)) ** 2) * (.75 + .35 * np.clip(p, 0, 1)) * (1 + np.clip(rad * 14 * np.tanh(d * 9), -.8, 1.1))
        cur[..., i] = (.10 + .55 * np.exp(-r / 17) + v * .95) * (det * 1.15 + .02) + np.exp(-(r / 9.) ** 2) * .9
    cur = np.clip(cur, 0, 1)

    def hue(m, hi, mean, pl):
        v = .35 * pl + .65 * hi
        return np.where(hi < .10, 0, np.where(v < .42, 2, np.where(v < .80, 8, 9)))
    write('shaft', cur, hue, centre(20, 12, .6))


def lic(noise, ux, uy, ln, n):
    """a flow drawn by smearing noise along it; the window moves with time, so the streaks run along the flow"""
    out, wt = np.zeros((H, W, n)), np.zeros(n)
    for sg in (1, -1):
        px, py = xx.copy(), yy.copy()
        for i in range(ln):
            v = mc(noise, [py, px], order=1, mode='wrap')
            for q in range(n):
                w = (1 + np.cos(np.pi * i / ln)) * (1 + np.cos(2 * np.pi * (sg * i / (ln * 1.2) - q / n))) / 4
                out[..., q] += v * w
                wt[q] += w
            a, b = mc(ux, [py, px], order=1, mode='nearest'), mc(uy, [py, px], order=1, mode='nearest')
            px += sg * a
            py += sg * b
    out /= wt
    return out / out.std()


def sun():
    n = 16
    rng = np.random.default_rng(4)
    R = 230.
    cx, cy = 150., H + R - 74
    r = np.hypot(xx - cx, yy - cy)
    h = r - R
    poles = [(-.40, 2.2), (-.02, -2.6), (.12, 1.), (.42, -1.6), (-.62, -.7), (.62, 1.0)]      # spots with magnetic north and south
    fx, fy = .0045 * (xx - cx) / r, .0045 * (yy - cy) / r
    for a, q in poles:
        dx, dy = xx - cx - (R - 7) * np.sin(a), yy - cy + (R - 7) * np.cos(a)
        d2 = dx * dx + dy * dy + 30
        fx, fy = fx + q * dx / d2, fy + q * dy / d2
    fm = np.hypot(fx, fy) + 1e-9
    n1 = nd.gaussian_filter(rng.standard_normal((H, W)), 1.7, mode='wrap')
    g = nd.gaussian_filter(rng.standard_normal((H, W)), 14, mode='wrap')
    gy, gx = np.gradient(g)
    gm = np.hypot(gx, gy) + 1e-9
    A, B = lic(n1, fx / fm, fy / fm, 34, n), lic(n1, gy / gm, -gx / gm, 22, n)
    s = np.clip(fm / .045, 0, 1) ** .9
    out = np.exp(-np.clip(h, 0, None) / 75)
    arch = np.clip((.02 + .36 * s * out)[..., None] + (.34 * s * out + .04 * out)[..., None] * A, 0, 1)
    limb = np.sqrt(np.clip(1 - (r / R) ** 2, 0, 1))
    disc = (.50 + .52 * limb)[..., None] + B * (.10 + .03 * limb[..., None])
    e = np.clip(-h / 2.5 + .5, 0, 1)[..., None]
    cur = np.clip(disc * e + arch * (1 - e) + (.5 * np.exp(-np.abs(h) / 3.))[..., None] * (1 - e), 0, 1)
    m = nd.gaussian_filter(cur.mean(2), 7).reshape(CH, 8, CW, 8).mean((1, 3)).ravel()

    def hue(_, hi, mean, pl):
        v = .5 * m + .5 * mean
        return np.where(hi < .17, 0, np.where(v < .30, 2, np.where(v < .60, 8, np.where(v < .93, 9, 1))))
    write('sun', cur, hue, -centre(19, 40, .6))


def crystal(beta, gamma, n=241, steps=2600):
    """a snow crystal by Clifford Reiter's cellular automaton (2005) on a grid of hexagons"""
    s, m = np.full((n, n), beta), n // 2
    s[m, m] = 1
    j, i = np.mgrid[:n, :n]
    rad = np.hypot((i - m) + (j - m) * .5, (j - m) * np.sqrt(3) / 2)
    six = ((0, 1), (0, -1), (1, 0), (-1, 0), (1, -1), (-1, 1))
    age = np.full((n, n), np.inf)
    for t in range(steps):
        ice = s >= 1
        age[ice & np.isinf(age)] = t
        rec = ice.copy()
        for q in six:
            rec |= np.roll(ice, q, (0, 1))
        u, v = np.where(rec, 0, s), np.where(rec, s + gamma, 0)
        s = u + .5 * (sum(np.roll(u, q, (0, 1)) for q in six) / 6 - u) + v
        s[rad > m - 3] = beta
        if rad[s >= 1].max() > m - 12:
            break
    return s, age, t


def title():
    """KELVIN in letters of ice, below the small crystal"""
    from PIL import Image, ImageDraw
    S, h, w, T = 4, 34, 20, 7
    im = Image.new('L', (W * S, H * S))
    d = ImageDraw.Draw(im)
    x, y, x0 = 178, 152, 178

    def poly(*p):
        d.polygon([((x + a) * S, (y + b) * S) for a, b in p], fill=255)

    def bar(a, b, c, e):
        poly((a + 1, b), (c - 1, b), (c, b + 1), (c, e - 1), (c - 1, e), (a + 1, e), (a, e - 1), (a, b + 1))
    bar(0, 0, T, h); poly((T, h / 2 - 2), (w - 7, 0), (w + 2, 0), (T + 5, h / 2), (w + 2, h), (w - 7, h), (T, h / 2 + 3))
    x += 26
    bar(0, 0, T, h); bar(0, 0, w - 1, 6); bar(0, h / 2 - 3, w - 4, h / 2 + 3); bar(0, h - 6, w - 1, h)
    x += 24
    bar(0, 0, T, h); bar(0, h - 6, w - 2, h)
    x += 20
    poly((0, 0), (T + 1, 0), (12, h - 11), (17, 0), (24, 0), (15, h), (9, h))
    x += 28
    bar(0, 0, T, h)
    x += 12
    bar(0, 0, T, h); bar(w - T + 2, 0, w + 2, h); poly((1, 0), (T + 1, 0), (w + 1, h), (w - T + 1, h))
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(float) / 255, x0


def ice():
    solid, mass, born = np.zeros((H, W)), np.zeros((H, W)), np.full((H, W), 9.)
    for beta, gamma, cx, cy, sc, rot, t0 in ((.4, .0005, 112, 96, 1.02, np.pi / 6, 0.), (.55, 0, 262, 52, .50, .35, .35)):
        s, age, t = crystal(beta, gamma)
        m = s.shape[0] // 2
        x, y = (xx - cx) / sc, (yy - cy) / sc
        j = (-x * np.sin(rot) + y * np.cos(rot)) / (np.sqrt(3) / 2)
        i = x * np.cos(rot) + y * np.sin(rot) - j * .5
        f = lambda q, cv=0., o=1: mc(q, [j + m, i + m], order=o, cval=cv)
        a = f((s >= 1).astype(float))
        born = np.where(a > .4, np.minimum(born, t0 + f(np.where(np.isinf(age), t, age) / t, 1.)), born)
        solid, mass = np.maximum(solid, a), np.maximum(mass, f(np.where(s >= 1, np.clip(s, 0, 3), 0)))
    t, x0 = title()
    solid, born = np.maximum(solid, t), np.where(t > .4, .62 + .43 * (xx - x0) / 140, born)
    d = nd.distance_transform_edt(solid > .4)
    z = nd.gaussian_filter(np.sqrt(np.clip(d, 0, 4)) * 2.6 + nd.gaussian_filter(mass, .7) * 1.4, .5)
    cur = np.clip(lit(z, 1., k=.8, el=.45, gamma=1.4, gain=1.35) + .10, 0, 1) * np.clip(solid * 1.5 - .2, 0, 1)[..., None]
    o = np.nanmin(np.where(cells(solid) > .4, cells(born), np.nan), 1)
    write('ice', cur, lambda m, hi, mean, pl: np.full(960, 13), np.where(np.isnan(o), np.nanmax(o), o), dark=solid <= .4)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    globals()[sys.argv[1]]()
