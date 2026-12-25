"""The last picture: the group's name over calm water at dawn, credits in the sky; drawn by this program -> a 200 x 160 picture for fli.py"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from fli import WL, reflect, convert
S = 8                                                                      # drawn on 320 x 140, eight times finer
G = {'L': (6.4, [[(0, 0), (2.9, 0), (2.9, 7.4), (6.4, 7.4), (5.6, 10), (0, 10)]]), 'E': (6.6, [[(0, 0), (6.6, 0), (5.8, 2.5), (2.9, 2.5), (2.9, 3.8), (5.8, 3.8), (5.4, 6.1), (2.9, 6.1), (2.9, 7.5), (6.6, 7.5), (5.8, 10), (0, 10)]]),
     'A': (8, [[(2.4, 0), (5.6, 0), (8, 10), (5, 10), (4.7, 8.2), (3.3, 8.2), (3, 10), (0, 10)], [(4, 3), (4.5, 6.1), (3.5, 6.1)]]), 'T': (7, [[(0, 0), (7, 0), (6.2, 2.6), (4.9, 2.6), (4.9, 10), (2.1, 10), (2.1, 2.6), (0, 2.6)]]),
     'N': (7.8, [[(0, 0), (2.8, 0), (5.1, 5), (5.1, 0), (7.8, 0), (7.8, 10), (5, 10), (2.7, 5), (2.7, 10), (0, 10)]])}
F = {'A': '010101111101101', 'B': '110101110101110', 'C': '011100100100011', 'D': '110101101101110', 'E': '111100110100111', 'F': '111100110100100', 'G': '011100101101011', 'H': '101101111101101', 'I': '111010010010111', 'J': '001001001101010',
     'K': '101101110101101', 'L': '100100100100111', 'M': '101111111101101', 'N': '110101101101101', 'O': '010101101101010', 'P': '110101110100100', 'Q': '010101101110011', 'R': '110101110101101', 'S': '011100010001110', 'T': '111010010010010',
     'U': '101101101101111', 'V': '101101101101010', 'W': '101101111111101', 'X': '101101010101101', 'Y': '101101010010010', 'Z': '111001010100111', ' ': '0' * 15, ':': '000010000010000', ',': '000000000010100', '.': '000000000000010', '5': '111100110001110', '6': '011100110101010', '2': '110001010100111', '0': '010101101101010', '+': '000010111010000', '4': '101101111001001', '/': '001001010100100'}


def letters(text, x0, x1, y0, h, gap=.9):
    im = Image.new('L', (320 * S, WL * S)); d = ImageDraw.Draw(im); w = sum(G[c][0] for c in text) + gap * (len(text) - 1); k = (x1 - x0) / w; x = 0
    for c in text:
        for i, p in enumerate(G[c][1]): d.polygon([((x0 + (x + a) * k) * S, (y0 + b * h / 10) * S) for a, b in p], fill=0 if i else 255)
        x += G[c][0] + gap
    return np.asarray(im) > 127


def ramp(v, stops): xs = [s[0] for s in stops]; return np.stack([np.interp(v, xs, [s[1][i] for s in stops]) for i in range(3)], -1)


def small(a, y, text, col):
    x = (160 - len(text) * 4 + 1) // 2
    for c in text:
        for i, b in enumerate(F[c]):
            if b == '1': a[y + i // 3, x + i % 3] = col
        x += 4


def picture():
    yy, xx = (np.mgrid[0:WL * S, 0:320 * S] + .5) / S
    a = ramp(yy / WL, [(0, (6, 8, 40)), (.3, (24, 22, 96)), (.55, (104, 34, 130)), (.8, (214, 74, 110)), (1, (255, 176, 92))])
    r = np.hypot(xx - 160, (yy - WL) * 1.0); a = np.where((r < 62)[..., None], ramp(yy / WL, [(.5, (255, 246, 190)), (1, (255, 190, 90))]), a)
    for y in range(100, WL, 9): a[(np.abs(yy - y) < (y - 92) * .045) & (r < 64)] = (150, 44, 112)                                 # the sun in slices
    m = letters('LATENT', 22, 298, 58, 62); d = ndi.distance_transform_edt(m) / S; z = ndi.gaussian_filter(np.minimum(d, 5.5), S * .6); gy, gx = np.gradient(z); l = (gx * .6 + gy) * S
    sh = ndi.shift(m.astype(float), (4 * S, 3 * S), order=0) > .5; a = np.where((sh & ~m)[..., None], a * .28, a)
    face = ramp((yy - 58) / 62, [(0, (150, 255, 236)), (.46, (28, 150, 170)), (.5, (12, 60, 110)), (.56, (96, 40, 150)), (1, (240, 150, 220))]); edge = np.clip(.55 + l * .8, 0, 1)
    rim = ramp(edge, [(0, (20, 14, 60)), (.5, (70, 90, 170)), (1, (255, 255, 235))]); a = np.where(m[..., None], np.where((d < 4.6)[..., None], rim, face), a)
    a = a.reshape(WL, S, 160, 2 * S, 3).mean((1, 3)); o = np.zeros((200, 160, 3)); o[:WL] = a
    return o


def credits(o):
    """after the reflection, so that the water does not show scraps of them"""
    for i, (t, c) in enumerate((('RIPTIDE', (255, 255, 255)), ('CODE, MAPS, MUSIC: CLAUDE OPUS 5.6', (170, 214, 255)), ('DRAGON: GPT IMAGE', (170, 214, 255)), ('EXOMIZER, CC65, PLUS4EMU: THANK YOU', (170, 214, 255)))): small(o, 12 + i * 10 + (i > 0) * 2, t, c)
    return o


def whole(): return credits(reflect(picture()))


if __name__ == '__main__': convert(whole(), 'logo', 1.5, 52)
