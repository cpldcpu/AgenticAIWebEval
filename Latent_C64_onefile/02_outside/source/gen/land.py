"""The landscape of the last part: 208 x 286 double pixels, x = -24..391, lines 14..299, cut into characters and sprites."""
import numpy as np
X0, Y0, W, H = -24, 14, 208, 286
SKY, FAR, NEAR, LAMP = 0, 1, 2, 3
WATER = 171                                                  # first line of the lake (character row 15)
rng = np.random.default_rng(64)
xs = X0 + 2 * np.arange(W)


def ridge(base, parts):
    y = np.full(W, float(base))
    for a, l, p in parts: y += a * np.sin(xs / l + p)
    return y


far = ridge(126, [(13, 61, .6), (7, 27, 2.0), (3, 11, 1.0), (1.5, 5.1, 0)]) - 16 * np.exp(-((xs - 250) / 34.) ** 2) - 7 * np.exp(-((xs - 70) / 26.) ** 2)
near = ridge(153, [(7, 83, 3.4), (4, 31, .3), (1.4, 9, 2)]) - 13 * np.exp(-((xs - 20) / 60.) ** 2) - 10 * np.exp(-((xs - 350) / 48.) ** 2) + 9 * np.exp(-((xs - 190) / 50.) ** 2)
far = np.where(xs < 30, np.maximum(far, near + 3), far)
trees = np.zeros(W)                                          # firs on the near ridge
for x in np.sort(rng.integers(0, W, 58)):
    h = rng.integers(4, 12)
    for d in range(-2, 3):
        if 0 <= x + d < W: trees[x + d] = max(trees[x + d], h - abs(d) * (h / 2.6))
near2 = near - trees


def picture():
    im = np.zeros((H, W), np.uint8)
    for i in range(H):
        y = Y0 + i
        if y < WATER:
            im[i][y >= far] = FAR; im[i][y >= near2] = NEAR
        elif y < 232:                                        # the lake: mirrored, squeezed, broken up by ripples
            d = y - WATER; shift = int(round(1.3 * np.sin(d * 1.9) + d * .05 * np.sin(d * .77)))
            my = WATER - 1 - d * 1.25
            f = np.roll(far, shift); n = np.roll(near2, shift)
            im[i][my >= f] = FAR; im[i][my >= n] = NEAR
            if d % 4 == 3 and d > 5:                          # a line of open water runs through the reflection
                gap = np.sin(xs / 9. + d * 2.1) + np.sin(xs / 23. - d) > .35; im[i][gap] = SKY
    return im


SHORE = 276                                                  # first line of the ground in front


def grass():                                                 # height of the grass above the shore, one value per double pixel
    g = np.zeros(W, int)
    for x in range(W):
        if rng.random() < .5: g[x] = rng.integers(1, 5 + 7 * (np.sin(xs[x] / 37. + 1) > .2))
    return g


# the other windows: cells that lie wholly on the near hill, (row, column, colour)
LAMPS = [(13, 2, 7), (14, 6, 3), (13, 10, 7), (12, 4, 1), (14, 13, 5), (13, 16, 7), (14, 20, 3), (14, 24, 7), (13, 29, 4), (14, 32, 7), (13, 34, 1), (12, 37, 3), (14, 37, 7), (12, 8, 4)]
HOME = (14, 27)                                              # our own window, far away in the end
MOON = (92, 24)                                              # x and first line of the moon


def full():                                                  # the whole picture and the colour RAM (0 = nothing lit)
    im = picture(); g = grass(); ram = np.zeros((25, 40), int)
    for i in range(H): im[i][Y0 + i >= SHORE - g] = NEAR
    x = lambda c: (c * 8 + 48) // 2
    for r, c, k in LAMPS + [(*HOME, 6)]:
        assert (im[51 + r * 8 - Y0:59 + r * 8 - Y0, x(c):x(c) + 4] == NEAR).all(), (r, c)
        im[51 + r * 8 + 1 - Y0:51 + r * 8 + 6 - Y0, x(c):x(c) + 4 - (r % 2 == 0)] = LAMP
        d = 15 + (14 - r) * 1; b = im[51 + d * 8 - Y0:59 + d * 8 - Y0, x(c):x(c) + 4]
        for yy in (1, 3, 6): b[yy][b[yy] == NEAR] = np.where((np.arange(4) + yy) % 4 < 3, LAMP, NEAR)[b[yy] == NEAR]
    # snow on the summit, lit from the left
    for xi in range(122, 149):
        top = int(np.ceil(far[xi])); d = 13 + int(7 * abs(np.sin(xi * 1.1))) - abs(xi - 137)
        for y in range(top, top + max(0, d)):
            if xs[xi] < 251 or (y + xi) % 2: im[y - Y0][xi] = LAMP
    for r in range(25):
        for c in range(40):
            cell = im[51 + r * 8 - Y0:59 + r * 8 - Y0, x(c):x(c) + 4]
            if r < 11 and (cell == LAMP).any(): ram[r, c] = 1
    # stars, and the moon on the water
    for _ in range(34):
        r, c = rng.integers(0, 6), rng.integers(0, 40); cell = im[51 + r * 8 - Y0:59 + r * 8 - Y0, x(c):x(c) + 4]
        if (cell == SKY).all(): k = rng.integers(0, 4); cell[(2, 5, 1, 6)[k], (1, 2, 3, 0)[k]] = LAMP; ram[r, c] = rng.choice([1, 1, 3, 7])
    c0 = (MOON[0] + 12 - 24) // 8
    for r in range(18, 25):
        for c in range(c0 - (r > 20) - (r > 22), c0 + 2 + (r > 21)):
            cell = im[51 + r * 8 - Y0:59 + r * 8 - Y0, x(c):x(c) + 4]
            if (cell == SKY).all():
                k = (r * 3 + c) % 3
                for yy, a, e in (((1, 0, 3), (5, 1, 4)), ((3, 1, 4), (6, 0, 2)), ((2, 0, 4), (7, 2, 4)))[k]: cell[yy, a:e] = LAMP
                ram[r, c] = 7 if r < 21 else 1
    return im, ram


if __name__ == '__main__':
    from PIL import Image
    im, ram = full(); pal = np.array([[60, 60, 140], [90, 90, 90], [0, 0, 0], [255, 255, 0]], np.uint8)
    Image.fromarray(pal[im]).resize((832, 572), 0).save('land_preview.png')
