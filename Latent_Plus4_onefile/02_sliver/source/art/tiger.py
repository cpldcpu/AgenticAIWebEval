"""The opening picture: 160 x 200 pixels with new colours on every second line. Four colours meet in each cell of 4 x 2 pixels:
two for the whole pair of lines, two of its own, all from the TED's 121. -> gen/tiger.bin: bitmap, four colour maps; gen/tiger_c.bin"""
import os
import numpy as np
from PIL import Image, ImageEnhance
from ted import PAL, bn
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'gen')


def lab(c):
    c = np.asarray(c, float) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / [.9505, 1, 1.089]
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


COL = np.array([0] + [l << 4 | h for l in range(8) for h in range(1, 16)]); P = lab(PAL[COL]); BLACK = 0


def pair(E, tries=14):
    """E: 40 cells x 8 pixels x 121: squared errors -> the two shared colours, the two of each cell, pixels"""
    share = np.minimum(E, 900).mean((0, 1)); near = E.argmin(2); cnt = np.bincount(near.ravel(), minlength=121)
    cand = [BLACK] + [c for c in np.argsort(-cnt) if c != BLACK][:tries]; own = np.argsort(np.minimum(E, 1500).sum(1) - 60 * np.stack([(near == k).sum(1) for k in range(121)], 1) * 8, 1)[:, :14]
    best = None; Eo = np.take_along_axis(E, own[:, None, :], 2); i, j = np.triu_indices(own.shape[1], 1); two = np.minimum(Eo[:, :, i], Eo[:, :, j])
    for a in range(len(cand)):
        for b in range(a + 1, len(cand)):
            base = np.minimum(E[:, :, cand[a]], E[:, :, cand[b]]); s = np.minimum(base[:, :, None], two).sum(1); k = s.argmin(1); e = s[np.arange(40), k].sum()
            if best is None or e < best[0]: best = (e, cand[a], cand[b], own[np.arange(40), i[k]], own[np.arange(40), j[k]])
    return best


def main():
    im = Image.open(os.path.join(HERE, 'tiger.png')).convert('RGB'); w, h = im.size; hh = round(w * 200 / 320); y0 = (h - hh) // 2
    im = im.crop((0, y0, w, y0 + hh)).resize((160, 200), Image.LANCZOS)
    L = lab(np.asarray(im)); dark = L[..., 0] < 7; L[dark] = 0
    L[..., 0] += np.where(dark, 0, (bn(200, 160) - .5) * 5); L[:4] = 0; L[196:] = 0
    bits = np.zeros((200, 160), int); cs = np.zeros((2, 100), np.uint8); m = np.zeros((4, 2048), np.uint8); err = 0; seen = np.zeros((200, 160, 3), np.uint8)
    for q in range(100):                                                   # pair q covers lines 2q and 2q+1
        ys = [2 * q, 2 * q + 1]; T = L[ys]; E = ((T[:, :, None] - P[None, None]) ** 2 * [1, .7, .7]).sum(3)
        E = E.reshape(2, 40, 4, 121).transpose(1, 0, 2, 3).reshape(40, 8, 121); e, a, b, u, v = pair(E); err += e
        k = max(q - 1, 0); cs[0, k % 4 * 25 + k // 4] = COL[a]; cs[1, k % 4 * 25 + k // 4] = COL[b]      # the program writes them for the next pair
        four = np.stack([np.full(40, a), u, v, np.full(40, b)], 1); px = np.take_along_axis(E, four[:, None, :], 2).argmin(2)
        used = [(px == k).any(1) for k in (1, 2)]
        for c in range(40):
            f, g = COL[four[c, 1]] if used[0][c] else 0, COL[four[c, 2]] if used[1][c] else 0
            m[(q - 1) % 4, q // 4 * 40 + c] = f >> 4 | g & 0x70
            m[(q - 1) % 4, 1024 + q // 4 * 40 + c] = (f & 15) << 4 | g & 15
        z = px.reshape(40, 2, 4).transpose(1, 0, 2).reshape(2, 160)
        for i, y in enumerate(ys): bits[y] = z[i]; seen[y] = PAL[COL[four[np.arange(160) // 4, z[i]]]]
    bm = np.zeros(8192, np.uint8); by = (bits.reshape(200, 40, 4) * [64, 16, 4, 1]).sum(2)
    for y in range(200): bm[y // 8 * 320 + np.arange(40) * 8 + y % 8] = by[y]
    open(os.path.join(OUT, 'tiger.bin'), 'wb').write(bm.tobytes() + m.tobytes()); open(os.path.join(OUT, 'tiger_c.bin'), 'wb').write(cs.tobytes())
    Image.fromarray(seen).resize((960, 600), 0).save(os.path.join(OUT, 'tiger.png'))
    print(f'tiger: error {(err / 32000) ** .5:.1f}, {len(np.unique(seen.reshape(-1, 3), axis=0))} colours on the screen')


if __name__ == '__main__': main()
