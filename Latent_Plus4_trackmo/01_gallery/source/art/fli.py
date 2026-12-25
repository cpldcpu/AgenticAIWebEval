"""The pictures over water: 160 x 200 pixels with new colours on every second line, 121 colours of the TED. In each cell of 4 x 2 pixels two colours
are free, two more are shared by the whole pair of lines. -> gen/<name>.bin: bitmap 8 KB, four colour maps 8 KB; gen/<name>_c.bin: shared colours"""
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from ted import PAL, bn
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'gen'); WL = 140          # line of the water


def lab(c):
    c = np.asarray(c, float) / 255; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / [.9505, 1, 1.089]
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


COL = np.array([0] + [l << 4 | h for l in range(8) for h in range(1, 16)]); P = lab(PAL[COL]); BLACK = 0


def pair(E, tries=14, out=None):
    """E: 40 cells x 8 pixels x 121: squared errors -> the two shared colours, the two of each cell"""
    near = E.argmin(2); cnt = np.bincount(near.ravel() if out is None else near[out], minlength=121)                                        # out: only these may choose the shared ones
    cand = [BLACK] + [c for c in np.argsort(-cnt) if c != BLACK][:tries]; own = np.argsort(np.minimum(E, 1500).sum(1) - 480 * np.stack([(near == k).sum(1) for k in range(121)], 1), 1)[:, :14]
    best = None; Eo = np.take_along_axis(E, own[:, None, :], 2); i, j = np.triu_indices(own.shape[1], 1); two = np.minimum(Eo[:, :, i], Eo[:, :, j])
    for a in range(len(cand)):
        for b in range(a + 1, len(cand)):
            base = np.minimum(E[:, :, cand[a]], E[:, :, cand[b]]); s = np.minimum(base[:, :, None], two).sum(1); k = s.argmin(1); e = s[np.arange(40), k].sum()
            if best is None or e < best[0]: best = (e, cand[a], cand[b], own[np.arange(40), i[k]], own[np.arange(40), j[k]])
    return best


def convert(rgb, name, noise=5., quiet=0, skin=None):
    """rgb: 200 x 160 x 3; the first lines (quiet) without dither: small letters"""
    L = lab(rgb); dark = L[..., 0] < 3; dark[:4] = dark[196:] = True; L[dark] = 0; L[..., 0] += np.where(dark, 0, (bn(200, 160) - .5) * noise * (np.arange(200) >= quiet)[:, None])
    bits = np.zeros((200, 160), int); cs = np.zeros((2, 100), np.uint8); m = np.zeros((4, 2048), np.uint8); err = 0; K = np.zeros((25, 40), np.uint8); seen = np.zeros((200, 160, 3), np.uint8)
    for q in range(100):
        E = ((L[[2 * q, 2 * q + 1]][:, :, None] - P[None, None]) ** 2 * [1, .7, .7]).sum(3).reshape(2, 40, 4, 121).transpose(1, 0, 2, 3).reshape(40, 8, 121)
        sk = None if skin is None else skin[2 * q:2 * q + 2].reshape(2, 40, 4).transpose(1, 0, 2).reshape(40, 8); e, a, b, u, v = pair(E, out=None if sk is None else ~sk); err += e; k = max(q - 1, 0); cs[0, k % 4 * 25 + k // 4] = COL[a]; cs[1, k % 4 * 25 + k // 4] = COL[b]          # written while the pair before is shown
        for c in range(1, 2):                                               # at the left edge the shared colours are still changing: only the cell's own
            o = np.argsort(E[c].sum(0))[:20]; i, j = np.triu_indices(20, 1); w = np.minimum(E[c][:, o[i]], E[c][:, o[j]]).sum(0).argmin(); u[c], v[c] = o[i[w]], o[j[w]]
        four = np.stack([np.full(40, a), u, v, np.full(40, b)], 1); F = np.take_along_axis(E, four[:, None, :], 2); F[:2, :, [0, 3]] = 1e9; px = F.argmin(2)
        if q in (0, 1, 98, 99): px[:] = 0                                    # the black edge is made of the shared black alone, or the flood colours bits of it
        px[0] = q > 1; four[0] = 0             # the TED reads the brightness of the first cell too early: hue 0 is black at any brightness
        used = [(px == k).any(1) for k in (1, 2)]
        for c in range(40):
            f, g = COL[four[c, 1]] if used[0][c] else 0, COL[four[c, 2]] if used[1][c] else 0
            m[(q - 1) % 4, q // 4 * 40 + c] = f >> 4 | g & 0x70; m[(q - 1) % 4, 1024 + q // 4 * 40 + c] = (f & 15) << 4 | g & 15
        if sk is not None:                                                  # which of the two colours belong to the skin: two bits a cell, one byte for the four maps
            for i in (0, 1): n = (px == i + 1).sum(1); K[q // 4] |= (((sk & (px == i + 1)).sum(1) * 2 > n) << (7 - i - 2 * ((q - 1) % 4))).astype(np.uint8)
        z = px.reshape(40, 2, 4).transpose(1, 0, 2).reshape(2, 160)
        for i in (0, 1): bits[2 * q + i] = z[i]; seen[2 * q + i] = PAL[COL[four[np.arange(160) // 4, z[i]]]]
    if skin is not None: K.tofile(os.path.join(OUT, name + '_skin.bin'))
    bm = np.zeros(8192, np.uint8); by = (bits.reshape(200, 40, 4) * [64, 16, 4, 1]).sum(2)
    for y in range(200): bm[y // 8 * 320 + np.arange(40) * 8 + y % 8] = by[y]
    open(os.path.join(OUT, name + '.bin'), 'wb').write(bm.tobytes() + m.tobytes()); open(os.path.join(OUT, name + '_c.bin'), 'wb').write(cs.tobytes())
    Image.fromarray(seen).resize((960, 600), 0).save(os.path.join(OUT, name + '.png')); print(f'{name}: error {(err / 32000) ** .5:.1f}, {len(np.unique(seen.reshape(-1, 3), axis=0))} colours on the screen')
