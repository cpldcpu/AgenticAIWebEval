"""Frieze, portrait, bust: pictures, reordered colour maps, tables by place -> gen/NAME_mem.bin, gen/NAME_c.inc.  roll_gen.py [NAME ...]"""
import os, sys, numpy as np
from PIL import Image, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../art'); G = D + '/../gen/'
import cells
from fli import lab
from ted import PAL
P = lab(PAL); N = 152; W0, W1 = 16, 144                                     # lines of the window; the picture's dots
BLUE = [0, 13, 14, 6, 14, 6, 6, 13, 13, 13, 6, 14, 6, 13, 14, 6]            # the reflection: only blues, darker


def seam(im):                                                               # the drum's join: the ledge between the bands once more, in place of the cut ones at the edges
    a = np.asarray(im); return Image.fromarray(np.concatenate([a[18:1013], a[338:367]]))


def art(n):
    im = Image.open(f'{D}/../art/{n}_gpt.webp').convert('RGB'); w, h = im.size; a = np.zeros((160, 160, 3)); W = W1 - W0; g = lambda i, k: ImageEnhance.Color(i).enhance(k)
    if n == 'frieze':
        a[:, W0:W1] = np.asarray(seam(g(im, 1.3)).resize((W, 160), Image.LANCZOS)); t = np.linspace(0, 1, W)[None, :, None] ** 1.5                  # a ledge ends it, a ledge begins it
        a[:, W0:W1] = np.clip(a[:, W0:W1] * (np.array([1.08, 1., .86]) * (1 - t) + np.array([.72, .74, 1.12]) * t), 0, 255)                                           # warm light from the left, the night from the right
        e = np.minimum(1, np.minimum(np.arange(W) + 1, W - np.arange(W)) / 10)[None, :, None]; a[:, W0:W1] *= e; return np.where(a.max(2, keepdims=True) < 20, 0, a)
    q = np.asarray(im).astype(float); m = q.max(2) > 34; ys, xs = np.nonzero(m); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); w, h = im.size
    if n == 'portrait': H = 156; w2 = min(W, round(H * w / h * .5 * 2 * .96)); y = 2
    else: H = 88; w2 = min(W, round(H * w / h * .96)); y = 0
    x = (160 - w2) // 2; a[y:y + H, x:x + w2] = np.asarray(g(im, 1.2).resize((w2, H), Image.LANCZOS)); return np.where(a.max(2, keepdims=True) < 24, 0, a)


def full(bm, H):                                                            # one pair of colours for a whole row of 8 lines
    px = np.unpackbits(bm.reshape(20, 40, 8), axis=2).reshape(20, 40, 8, 4, 2) @ [2, 1]; F = []; ok = np.array([c for c in range(128) if c & 15] + [0])
    for r in range(20):
        l, h = np.zeros(40, np.uint8), np.zeros(40, np.uint8)
        for c in range(40):
            t = []
            for code in (1, 2):
                q = []
                for k in (0, 1): L, U = H[2 * r + k][0][c], H[2 * r + k][1][c]; col = ((L & 7) << 4 | U >> 4) if code == 1 else (L & 0x70 | U & 15); q += [P[col]] * int((px[r, c, k * 4:k * 4 + 4] == code).sum())
                t.append(ok[((P[ok] - np.mean(q, 0)) ** 2).sum(1).argmin()] if q else 0)
            l[c] = t[0] >> 4 | t[1] & 0x70; h[c] = (t[0] & 15) << 4 | t[1] & 15
        F.append((l, h))
    return F


def mat(rows):                                                             # 25 rows -> 2 KB
    m = np.zeros(2048, np.uint8)
    for k, r in enumerate(rows):
        if r is not None: m[k * 40:k * 40 + 40] = r[0]; m[1024 + k * 40:1064 + k * 40] = r[1]
    return m


def dim(p):
    l, h = p[0].astype(int), p[1].astype(int); d = lambda v: np.maximum(v - 1, 0); B = np.array(BLUE); return (d(l & 7) | d(l >> 4 & 7) << 4).astype(np.uint8), (B[h >> 4] << 4 | B[h & 15]).astype(np.uint8)


def build(n):
    a = art(n); g, GH, gc = cells.convert(a, n, 2.5); MEM = np.zeros(0xC000, np.uint8); used = np.zeros(0xC000, bool); INC = []
    def put(name, b, at=None, page=True):
        b = np.asarray(b).astype(int).ravel() & 255; k = len(b); p = (at - 0x2000) if at else next(p for p in range(0, len(MEM) - k, 256 if page else 1) if not used[p:p + k].any())
        assert not used[p:p + k].any(), name; MEM[p:p + k] = b; used[p:p + k] = 1; INC.append(f'{name} = ${p + 0x2000:04X}')
    pad = lambda l: (l + [None] * 25)[:25]; M = lambda name, at, rows: put(name, mat(pad(rows)), at)
    put('BM', g, 0x2000); put('BL', np.zeros(320), 0x2000 + 24 * 320); p = np.arange(256); lo = lambda r: r * 40 & 255; hi = lambda r: r * 40 >> 8; e = np.arange(64); i = np.arange(256)
    def td(d, top):
        d = np.where(p < 160, d, 0x80)
        for t in top: d[t] = 0
        return d
    def tabs(c, rw, sb): put(f'T{c}_L', lo(rw)); put(f'T{c}_H', hi(rw)); put(f'T{c}_S', sb)
    row = np.where(p < 160, p >> 3, 24)
    if n == 'frieze':                                                       # the drum: places 0-238, a second time round from 160 on; 254, 255: nothing
        for h, u in ((0, 'U'), (1, 'L')): M('GA_' + u, 0x4000 + h * 2048, [GH[2 * (k % 20) + h] for k in range(25)]); M('GB_' + u, 0x5000 + h * 2048, [GH[2 * ((k + 10) % 20) + h] for k in range(25)])
        tabs('D', np.where(p < 240, (p % 160) >> 3, 24), p & 7); da, db = p >> 2, np.maximum(p - 80, 0) >> 2
        for d in (da, db): d[p >= 240] = 0x80; d[254] = 0
        put('DD_A', da); put('DD_B', db); t = np.arange(N); put('ASIN', np.round(40 + 80 / np.pi * np.arcsin((t - (N - 1) / 2) / (N / 2))), page=False)
        v = np.round(.8 * 256 + 1.0 * 256 * np.sin(2 * np.pi * i / 256)).astype(int); put('VEL', v & 255, page=False); put('VELH', v >> 8, page=False); names = (('E_F', 4 * e + 3), ('E_B', 4 * e + 83))
    elif n == 'portrait':
        for h, u in ((0, 'U'), (1, 'L')): M('RF_' + u, 0x4000 + h * 2048, GH[h::2]); M('RR_' + u, 0x5000 + h * 2048, GH[39 - h::-2])
        RF = full(g, GH); M('RF_F', 0x6000, RF); M('RR_F', 0x6800, RF[::-1]); M('GLINT', 0x7000, [(np.full(40, 0x75, np.uint8), np.full(40, 0x77, np.uint8))] * 25)
        F, S = 260., .97; ys = np.arange(N) - (N - 1) / 2; T = []                                    # 64 angles of the first quarter turn: a place in the picture, 254 above the card, 255 below
        for k in range(64): a_ = (k + .5) * np.pi / 128; den = F * np.cos(a_) - ys * np.sin(a_); q = np.where(den > 1e-6, ys * F / np.maximum(den, 1e-6), 1e9) / S; w = np.floor(80 + q); T.append(np.where(w < 0, 254, np.where(w > 159, 255, w)))
        put('CARD', T); c = int(INC[-1].split('$')[1], 16) + N * np.arange(64); put('C_LO', c & 255, page=False); put('C_HI', c >> 8, page=False)
        tabs('C', row, p & 7); put('DC_F', td(p >> 2, (254, 160))); put('DC_R', td(39 - (p >> 2), (255, 161))); put('DC_FF', td(p >> 3 << 1, (254, 160))); put('DC_RF', td((19 - (p >> 3)) * 2, (255, 161)))
        f = lambda x: x * x * x * (x * (6 * x - 15) + 10); x = i / 256; an = np.where(x < .2, 0, np.where(x < .5, f((x - .2) / .3), np.where(x < .7, 1, 1 + f((x - .7) / .3)))) * 128; put('ANGLE', np.round(an).astype(int) & 255, page=False)
        names = (('E_F', 4 * e + 3), ('E_R', 156 - 4 * e), ('E_FF', 4 * e + 7), ('E_RF', 152 - 4 * e))
    else:
        for h, u in ((0, 'U'), (1, 'L')): M('GW_' + u, 0x4000 + h * 2048, [GH[2 * k + h] for k in range(11)] + [dim(GH[2 * (21 - k) + 1 - h]) for k in range(11, 22)])
        fr = np.where(p < 88, p >> 3, np.maximum(175 - p, 0) >> 3); fs = np.where(p < 88, p & 7, (175 - p) & 7); fr = np.where(p >= 176, 24, fr); tabs('W', fr, fs); d = p >> 2; d[p >= 176] = 0x80; d[254] = 0; put('DD_A', d)
        w = np.arange(71, 88); st = np.floor(87.9 * 256 / w).astype(int); put('W_LO', st & 255, page=False); put('W_HI', st >> 8, page=False); q = lambda f, n: np.sin(np.arange(n) * 2 * np.pi * f / n)
        put('DEP', np.concatenate([np.minimum(88 + np.arange(96) * 1.1, 175)]), page=False); put('WAVE', np.round(2 + 2 * q(16, 512) * (.7 + .3 * q(4, 512)))[:352], page=False); put('SWAY', 0x18 + np.round(3.5 + 2.7 * q(8, 512)).astype(int)[:352], page=False)
        put('BOB', np.round(8 + 8 * q(1, 256)), page=False); names = (('E_F', 4 * e + 3),)
    for m, v in names: put(m, np.clip(v, 0, 255), page=False)
    top = int(np.nonzero(used)[0].max()) + 1; open(f'{G}{n}_mem.bin', 'wb').write(MEM[:top].tobytes()); open(f'{G}{n}_c.inc', 'w').write('\n'.join(INC + [f'GC = {gc}']) + '\n'); print(f'{n}: tables up to ${0x2000 + top:04X}')


if __name__ == '__main__':
    for n in sys.argv[1:] or ['frieze', 'portrait', 'bust']: build(n)
