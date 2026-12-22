# The logo and the credits: 16-colour pictures of creased paper. A colour number is a direction of the surface, so new colours are new light.
# -> data/still0..3.bin: number of palettes, palettes (every second field), 200 lines of four interleaved planes
import numpy as np, os, sys, fold, vec
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
os.chdir(os.path.dirname(os.path.abspath(__file__))); W, H, K = 320, 200, 4; rng = np.random.default_rng(4); BAR = 96
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
yy, xx = np.mgrid[0:H * K, 0:W * K] / K
def creases(cx, cy, scale, turn, depth):                   # the crane's own crease pattern left in the sheet: every panel lies a little differently
    c, s = np.cos(turn), np.sin(turn); u = ((xx - cx) * c + (yy - cy) * s) / scale; v = (-(xx - cx) * s + (yy - cy) * c) / scale; n = np.zeros((*xx.shape, 2)); P = np.load('data/crane.npz'); r = np.random.default_rng(11); V = np.array(list(__import__('crane').V.values()))
    lab = np.zeros(xx.shape, int)
    for i, f in enumerate(P['faces']):
        q = V[[k for k in f if k >= 0]]; ins = np.zeros(xx.shape, bool); a = q[-1]
        for b in q: f_ = (a[1] > v) != (b[1] > v); ins ^= f_ & (u < a[0] + (v - a[1]) * (b[0] - a[0]) / (b[1] - a[1] if b[1] != a[1] else 1)); a = b
        n[ins] = r.normal(0, depth, 2); lab[ins] = i + 1
    edge = nd.maximum_filter(lab, 5) != nd.minimum_filter(lab, 5); return n, edge
def letters():                                             # LATENT as folded strips: polygons with a ridge along the middle
    im = Image.new('L', (W * K, H * K)); d = ImageDraw.Draw(im); T = 17; x = 17; top, bot = 58, 142; g = lambda *p: d.polygon([(a * K, b * K) for a, b in p], fill=255)
    for ch, w in zip('LATENT', (38, 50, 44, 38, 48, 44)):
        l, r, m = x, x + w, x + w / 2
        if ch == 'L': g((l, top), (l + T, top), (l + T, bot), (l, bot)); g((l, bot - T), (r, bot - T), (r - 8, bot), (l, bot))
        if ch == 'A': g((m - 9, top), (m + 9, top), (r + 1, bot), (r - T, bot), (m, top + 30), (l + T, bot), (l - 1, bot)); g((l + 11, bot - 30), (r - 11, bot - 30), (r - 7, bot - 16), (l + 7, bot - 16))
        if ch == 'T': g((l + 6, top), (r, top), (r - 6, top + T), (l, top + T)); g((m - T / 2, top), (m + T / 2, top), (m + T / 2, bot), (m - T / 2, bot))
        if ch == 'E': g((l, top), (l + T, top), (l + T, bot), (l, bot)); g((l, top), (r, top), (r - 7, top + T), (l, top + T)); g((l, 92), (r - 6, 92), (r - 12, 92 + T - 2), (l, 92 + T - 2)); g((l, bot - T), (r, bot - T), (r - 7, bot), (l, bot))
        if ch == 'N': g((l, top), (l + T - 1, top), (l + T - 1, bot), (l, bot)); g((r - T + 1, top), (r, top), (r, bot), (r - T + 1, bot)); g((l, top), (l + T + 1, top), (r, bot), (r - T - 1, bot))
        x += w + 5
    return np.array(im) > 128
def noise(s): z = nd.gaussian_filter(rng.normal(size=xx.shape), s); return z / z.std()
def down(a): return a.reshape(H, K, W, K, *a.shape[2:]).mean((1, 3))
def assign(cost):                                          # the nearest entry for every pixel, the error handed on to the neighbours
    return cost
def spread(vec_, table, mask):
    """error diffusion in the space of surface directions; mask: which entries a pixel may use"""
    e = np.zeros((H + 1, W + 2, vec_.shape[2])); out = np.zeros((H, W), int)
    for y in range(H):
        for x in (range(W) if y % 2 == 0 else range(W - 1, -1, -1)):
            v = vec_[y, x] + np.clip(e[y, x + 1], -.35, .35) * .85; c = ((table - v) ** 2).sum(1) + 99 * (~mask[y, x]); k = int(c.argmin()); out[y, x] = k; r = v - table[k]; d = 1 if y % 2 == 0 else -1
            e[y, x + 1 + d] += r * 7 / 16; e[y + 1, x + 1 - d] += r * 3 / 16; e[y + 1, x + 1] += r * 5 / 16; e[y + 1, x + 1 + d] += r / 16
    return out
def kmeans(p, k, r=3):
    g = np.random.default_rng(r); c = p[g.choice(len(p), k, False)]
    for _ in range(25): l = ((p[:, None] - c) ** 2).sum(-1).argmin(1); c = np.array([p[l == i].mean(0) if (l == i).any() else c[i] for i in range(k)])
    return c
def planes(a): return b''.join(np.packbits(((a[y] >> p) & 1).astype(np.uint8)).tobytes() for y in range(H) for p in range(4))
def word(c): c = [int(min(max(v, 0), 15) + .5) for v in c]; return c[0] << 8 | c[1] << 4 | c[2]
def save(i, a, pals, show):
    b = len(pals).to_bytes(2, 'big') + b''.join(int(w).to_bytes(2, 'big') for p in pals for w in p) + planes(a); open(f'data/still{i}.raw', 'wb').write(b)
    P = np.array([[(w >> s & 15) * 17 for s in (8, 4, 0)] for w in pals[show]], np.uint8); return P[a]
REDP, WHITEP = np.array((14.6, 2.3, 2.7)), np.array((15, 14.8, 13.8))
def light(n, l): return np.array([-a * l[0] - b * l[1] + l[2] for a, b in n]) / np.sqrt(1 + (n ** 2).sum(1))
def logo(bars=6):
    m = letters(); dist = nd.distance_transform_edt(m) / K; gy, gx = np.gradient(nd.gaussian_filter(dist, 2.2) * K); s = np.hypot(gx, gy) + 1e-6
    nl = np.dstack([-gx / s, -gy / s]) * np.clip(s / .75, 0, 1)[..., None] * .62; nb, edge = creases(160, 100, 142, .32, .16); nb += np.dstack([noise(9), noise(9)]) * .02; nb = nd.gaussian_filter(nb, (3, 3, 0))
    sh = nd.gaussian_filter(np.roll(m, (9 * K // 2, 7 * K // 2), (0, 1)).astype(float), 5) * ~m; M = down(m.astype(float)) > .5; N = np.where(m[..., None], nl, nb); N = down(N * 1.0); S = down(sh)
    white = kmeans(N[M], 8); red = kmeans(N[~M & (S < .1)], 6); v = np.dstack([N, np.where(M, 0, S) * 1.0]); v += rng.normal(0, .02, v.shape)
    t = np.zeros((16, 3)); t[1:9, :2] = white; t[9:15, :2] = red; t[15] = (*red.mean(0), .85); mask = np.zeros((H, W, 16), bool); mask[M, 1:9] = True; mask[~M, 9:16] = True; a = spread(v, t, mask)
    pals = []; n = bars * BAR // 2
    for k in range(n):
        f = k / n; up = ease(k / 60 - .1); th = -2.3 + f * 7.2; l = np.array([np.cos(th) * .85, -.35 - .35 * np.sin(th * .7), .62]); lw = np.clip(light(t[1:9, :2] * (.15 + .85 * up), l), 0, 1.2); lr = np.clip(light(t[9:15, :2], l) / .62, .3, 1.35)
        flat = REDP * .93; p = [0]; c = [np.clip(WHITEP * (.34 + .78 * x), 0, 15) for x in lw]; p += [word(flat + (x - flat) * up) for x in c]; q = [np.clip(REDP * (.35 + .62 * x), 0, 15) for x in lr]; p += [word(flat + (x - flat) * up) for x in q]; p.append(word(flat * (1 - .62 * up)))
        out = ease((k - n + 22) / 20); p = [0] + [word(np.array([(w >> s & 15) for s in (8, 4, 0)]) * (1 - out) + np.array((15, 15, 14)) * out) for w in p[1:]]; pals.append(p)
    return save(0, a, pals, n // 3)
def pattern(d, cx, cy, R, w):                              # the crane's crease pattern as a drawing: mountain folds red, valley folds blue
    import crane; V = {k: (cx + p[0] * R * .7071 - p[1] * R * .7071, cy + p[0] * R * .7071 + p[1] * R * .7071) for k, p in crane.V.items()}
    for (a, b), c in {tuple(sorted(k)): c for k, c in crane.C.items()}.items():
        if c[0]: d.line([V[a], V[b]], fill=2 if c[0] > 0 else 3, width=w)
    q = [V[k] for k in 'ABCD']; d.line(q + [q[0]], fill=1, width=w + 2)
def page(i, head, lines, bars, last=False):
    nb, edge = creases(214, 96, 190, .12 + i * .5, .10); nb = nd.gaussian_filter(nb, (2, 2, 0)); N = down(nb); k_ = 3; f1 = ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf', 19 * k_); f2 = ImageFont.truetype('C:/Windows/Fonts/georgia.ttf', 12 * k_ + 1)
    lay = {}
    for c in (1, 2, 3):
        im = Image.new('L', (W * k_, H * k_)); d = ImageDraw.Draw(im)
        class D:                                           # one colour of the drawing at a time
            def line(s, p, fill, width): d.line(p, fill=255 if fill == c else 0, width=width) if fill == c else None
        pattern(D(), 62 * k_, 100 * k_, 46 * k_, k_)
        if c == 2: d.text((126 * k_, 26 * k_), head, fill=255, font=f1)
        if c == 1:
            for j, t in enumerate(lines): d.text((126 * k_, (56 + j * 16.4) * k_), t, fill=255, font=f2)
        lay[c] = np.array(im).reshape(H, k_, W, k_).mean((1, 3)) / 255
    t = np.zeros((16, 2)); t[1:10] = kmeans(N.reshape(-1, 2), 9); v = N + rng.normal(0, .012, N.shape); mask = np.zeros((H, W, 16), bool); mask[..., 1:10] = True; a = spread(v, t, mask)
    INK = {1: (2.4, 2.2, 3.4), 2: (13.6, 1.8, 2.2), 3: (2.6, 5, 11)}; half = {1: 11, 2: 13, 3: 15}
    for c in (3, 2, 1): a[lay[c] > .22] = half[c]; a[lay[c] > .60] = half[c] - 1
    pals = []; n = bars * BAR // 2
    for k in range(n):
        th = .4 + i + k / n * 3.6; l = np.array([np.cos(th) * .8, np.sin(th) * .5, .62]); x = np.clip(light(t[1:10], l) / .62, .5, 1.25); cols = [np.array((L, L, L - 1)) for L in [round(15 * (.40 + .57 * v_)) for v_ in x]]
        pw = np.array((14.4, 14, 12.4))
        for c in (1, 2, 3): cols += [np.array(INK[c]), (np.array(INK[c]) + pw) / 2]
        inn = ease(k / 18); out = ease((k - n + 18) / 16) if not last else 0; g = 1 - inn if k < 40 else out; p = [0] + [word(np.clip(c, 0, 15) * (1 - g) + np.array((15, 15, 14)) * g) for c in cols]
        if last: dk = 1 - ease((k - n + 74) / 60); p = [0] + [word(np.array([(w >> s & 15) for s in (8, 4, 0)]) * dk) for w in p[1:]]
        pals.append(p)
    return save(i, a, pals, 60)
if __name__ == '__main__':
    from multiprocessing import Pool
    J = [(1, 'Origami', ['by Latent', '', 'Code, folding, music', 'Claude Opus 5.6', '', 'Harness', 'Claude Code'], 3), (2, 'Thanks', ['Build: amiga-debug', 'by Bartman / Abyss', 'Tests: LatentCap, vAmiga', 'by Dirk W. Hoffmann', 'Packing after', 'Yann Collet'], 3), (3, 'Greetings', ['to all who fold paper', 'and to all who still', 'fit things on one disk', '', '', 'December 2026'], 3, True)]
    with Pool(4) as p: r = [p.apply_async(logo)] + [p.apply_async(page, j) for j in J]; ims = [x.get() for x in r]
    sys.path.insert(0, '../../tools'); from lzmain import encode
    for i in range(4): b = open(f'data/still{i}.raw', 'rb').read(); z = encode(b); z += bytes(len(z) % 2); open(f'data/still{i}.bin', 'wb').write(z); print('still', i, len(b), '->', len(z))
    Image.fromarray(np.vstack([np.hstack(ims[:2]), np.hstack(ims[2:])])).resize((1280, 800), 0).save('../check/stills.png')
