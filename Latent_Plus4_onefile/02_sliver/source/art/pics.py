"""The pictures behind the solids: title, rings, the group's logo. 128 x 160 pixels of two bits, twice as wide as high.
Stored like the character sets: three bands of 64 lines, column by column; the font lives in the unused lines of the third band."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'gen'); sys.path.insert(0, HERE)
import font
SS = 8                                                                    # drawn eight times finer
G = {                                                                      # letters: polygons on a grid of 10 lines; strokes 2.7
 'S': (7.2, [[(1.6, 0), (7.2, 0), (6.4, 2.5), (2.9, 2.5), (2.9, 3.8), (7.2, 3.8), (7.2, 8.4), (5.6, 10), (0, 10), (.8, 7.5), (4.3, 7.5), (4.3, 6.3), (0, 6.3), (0, 1.6)]]),
 'L': (6.4, [[(0, 0), (2.9, 0), (2.9, 7.4), (6.4, 7.4), (5.6, 10), (0, 10)]]),
 'I': (2.9, [[(0, 0), (2.9, 0), (2.9, 10), (0, 10)]]),
 'V': (8.4, [[(0, 0), (3, 0), (4.2, 5.6), (5.4, 0), (8.4, 0), (5.7, 10), (2.7, 10)]]),
 'E': (6.6, [[(0, 0), (6.6, 0), (5.8, 2.5), (2.9, 2.5), (2.9, 3.8), (5.8, 3.8), (5.4, 6.1), (2.9, 6.1), (2.9, 7.5), (6.6, 7.5), (5.8, 10), (0, 10)]]),
 'R': (7.2, [[(0, 0), (5.6, 0), (7.2, 1.6), (7.2, 5), (6, 6.2), (7.4, 10), (4.4, 10), (3.3, 6.7), (2.9, 6.7), (2.9, 10), (0, 10)], [(2.9, 2.4), (4.4, 2.4), (4.4, 4.5), (2.9, 4.5)]]),
 'A': (8, [[(2.4, 0), (5.6, 0), (8, 10), (5, 10), (4.7, 8.2), (3.3, 8.2), (3, 10), (0, 10)], [(4, 3), (4.5, 6.1), (3.5, 6.1)]]),
 'T': (7, [[(0, 0), (7, 0), (6.2, 2.6), (4.9, 2.6), (4.9, 10), (2.1, 10), (2.1, 2.6), (0, 2.6)]]),
 'N': (7.8, [[(0, 0), (2.8, 0), (5.1, 5), (5.1, 0), (7.8, 0), (7.8, 10), (5, 10), (2.7, 5), (2.7, 10), (0, 10)]])}


def word(text, y0, h, x0, x1, gap=.9, slant=0.):
    """coverage 160 x 128, and the fine mask (square pixels: 256 x 160)"""
    im = Image.new('L', (256 * SS, 160 * SS)); d = ImageDraw.Draw(im); w = sum(G[c][0] for c in text) + gap * (len(text) - 1)
    sx = (x1 - x0) * 2 / (w + slant * 10); x = 0.
    for c in text:
        for k, poly in enumerate(G[c][1]):
            d.polygon([((x0 * 2 + (x + px + slant * (10 - py)) * sx) * SS, (y0 + py * h / 10) * SS) for px, py in poly], fill=0 if k else 255)
        x += G[c][0] + gap
    return np.asarray(im) > 127


def down(m): return m.reshape(160, SS, 128, 2 * SS).mean((1, 3))


def save(name, p):
    p = p.astype(int); p[32:40, :4] = 0; p[96:104, :4] = 0                # this character also fills the columns beside the picture
    b = np.zeros((3, 32, 64), np.uint8)
    by = (p.reshape(160, 32, 4) * [64, 16, 4, 1]).sum(2)
    for y in range(160): b[y // 64, :, y % 64] = by[y]
    f = np.frombuffer(bytes(font.data()), np.uint8).reshape(-1, 8)
    for n, g in enumerate(f): c = (n >> 2) * 8 + 4 + (n & 3); b[2].reshape(-1)[c * 8:c * 8 + 8] = g
    open(os.path.join(OUT, name + '.bin'), 'wb').write(b.tobytes())
    pal = np.array([[0, 0, 0], [70, 90, 160], [130, 160, 230], [230, 240, 255]], np.uint8)
    Image.fromarray(pal[p]).resize((512, 320), 0).save(os.path.join(OUT, name + '.png'))


yy, xx = np.mgrid[0:160 * SS, 0:256 * SS] / SS
if __name__ == '__main__':
    # the title, cut through
    m = word('SLIVER', 54, 52, 6, 120)
    line = yy - 80 + (xx - 128) * .17                                      # below the cut everything has slipped to the right
    low = np.roll(m, 5 * SS, 1); t = np.where(line < -1.6, m, np.where(line > 1.6, low, False))
    save('title', down(t) > .5)
    # rings for the glass
    r = np.hypot(xx - 128, yy - 80); a = np.arctan2(yy - 80, xx - 128)
    rings = (r < 78) & (((r / 13) % 1) > .5) & (r > 6)
    save('rings', down(rings) > .5)
    # the logo: bevelled letters, light from the upper left
    m = word('LATENT', 50, 60, 5, 123, gap=1.1); d = ndi.distance_transform_edt(m) / SS
    gy, gx = np.gradient(ndi.gaussian_filter(np.minimum(d, 5.), SS * .7)); l = np.where(d < 5., (gx + gy) * SS, 0)
    bn = np.random.default_rng(3).random((160, 128)); bn = bn - ndi.gaussian_filter(bn, 1.2, mode='wrap'); bn = bn.ravel().argsort().argsort().reshape(160, 128) / 20480
    shade = 1.75 + l * 1.25 + .55 * (80 - yy) / 30 * (d >= 5.)
    cov = down(m); s = down(np.where(m, shade, 0)) / np.maximum(cov, 1e-6)
    save('logo', np.where(cov > .5, np.clip(np.floor(s + .5 + (bn - .5) * .8), 1, 3), 0))
