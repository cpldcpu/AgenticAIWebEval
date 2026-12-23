"""The profiles: 168 half-widths (multicolour pixels, 0 to 55) per shape, drawn as smooth curves through a few points."""
import numpy as np
from scipy.interpolate import PchipInterpolator
H = 168
WMAX = 55
EMPTY = -16                                                  # lines without a shape lie so far below zero that no wave lifts them


def curve(*pts):
    y, w = zip(*pts)
    return np.clip(PchipInterpolator(y, w)(np.arange(H)), 0, 80)


def flat_top(p, y0):                       # nothing above y0
    p = p.copy(); p[:y0] = EMPTY; return p


S = {}
S['none'] = np.full(H, float(EMPTY))
S['lump'] = flat_top(curve((0, 0), (103, 0), (106, 14), (112, 25), (122, 33), (136, 37), (150, 36), (160, 33), (167, 31)), 104)
S['dome'] = flat_top(curve((0, 0), (84, 0), (87, 12), (94, 20), (108, 26), (130, 29), (155, 31), (167, 33)), 85)
S['cone'] = flat_top(curve((0, 0), (32, 0), (35, 9), (42, 13), (80, 16), (130, 20), (155, 25), (167, 31)), 33)
S['splat'] = flat_top(curve((0, 0), (132, 0), (134, 18), (140, 34), (150, 44), (160, 48), (167, 47)), 133)
S['cyl'] = flat_top(curve((0, 0), (52, 22), (56, 23), (100, 22), (150, 22), (160, 24), (167, 28)), 52)
S['bowl'] = flat_top(curve((0, 0), (72, 53), (76, 54), (90, 51), (112, 42), (132, 28), (146, 17), (154, 15), (160, 20), (167, 24)), 72)
S['vase'] = flat_top(curve((0, 0), (14, 22), (18, 23), (28, 17), (40, 14), (54, 18), (76, 35), (96, 42), (116, 37), (140, 22), (156, 16), (162, 19), (167, 21)), 14)
S['bottle'] = flat_top(curve((0, 0), (6, 9), (11, 10), (16, 7), (60, 7), (76, 10), (96, 30), (120, 38), (146, 36), (160, 31), (167, 28)), 6)
S['goblet'] = flat_top(curve((0, 0), (22, 36), (40, 37), (62, 32), (80, 19), (90, 7), (96, 5), (110, 9), (118, 5), (140, 6), (154, 14), (162, 27), (167, 31)), 22)
S['amphora'] = flat_top(curve((0, 0), (4, 19), (9, 20), (15, 13), (34, 11), (46, 14), (60, 33), (74, 41), (92, 39), (120, 26), (146, 12), (156, 9), (162, 15), (167, 18)), 4)
S['gourd'] = flat_top(curve((0, 0), (18, 9), (22, 10), (30, 8), (44, 20), (58, 25), (72, 20), (82, 14), (92, 20), (112, 41), (130, 45), (150, 37), (162, 26), (167, 24)), 18)
S['lathe'] = flat_top(curve((0, 0), (10, 12), (18, 18), (26, 11), (34, 9), (42, 22), (50, 27), (58, 22), (66, 9), (74, 8), (84, 26), (96, 33), (108, 26), (117, 9), (124, 9), (136, 28), (150, 38), (160, 36), (167, 30)), 10)
S['bell'] = flat_top(curve((0, 0), (20, 6), (26, 12), (34, 20), (60, 26), (100, 30), (130, 36), (150, 46), (160, 53), (167, 54)), 20)
S['spin'] = flat_top(curve((0, 0), (24, 8), (34, 24), (52, 38), (72, 30), (88, 15), (104, 30), (122, 44), (140, 36), (156, 14), (163, 13), (167, 16)), 24)
S['small'] = flat_top(curve((0, 0), (112, 10), (114, 11), (120, 8), (125, 7), (134, 13), (144, 17), (152, 15), (161, 9), (165, 10), (167, 11)), 112)


# two faces in profile; the width is the gap between the middle and the face
def face(lip=0.0, jaw=0.0, brow=0.0, off=11.5):
    """lip: how far the lips are pushed out; jaw: how far the mouth is open (0..1); brow: raised forehead.
    Brow, base of the nose and chin divide the face into thirds."""
    j = jaw * 9; d = jaw * 6.5
    p = curve((0, 53), (4, 48), (10, 44), (18, 40.5), (27, 38), (35, 36.6 - brow), (40, 36 - brow), (45, 37.2), (49, 38.6), (54, 36.8), (61, 32.6), (68, 28.8), (74, 25.8), (77, 24.9), (80, 25.4),
              (82.5, 28.2), (84.5, 32.4), (88, 32.8), (91, 31.8 - lip * .5), (94, 29.6 - lip), (96.5, 29.2 - lip), (98.5, 30.4 - lip), (100, 33.0 - lip * .7 + d),
              (100.8 + j * .8, 33.2 - lip * .7 + d), (102.2 + j, 31 - lip), (105 + j, 30 - lip), (108 + j, 31 - lip), (111.5 + j, 34), (116 + j * .9, 33.2), (121 + j * .8, 32), (126 + j * .7, 32.4),
              (130 + j * .6, 34.6), (134 + j * .5, 40), (138 + j * .4, 47), (144, 51.5), (152, 53), (160, 55), (167, 60))
    return np.clip(p - off, EMPTY, WMAX)


S['mute'] = face()
S['small_mouth'] = face(0, .4)
S['open'] = face(0, 1, 1)
S['round'] = face(3, .5, .5)
S['mmm'] = face(1.2, 0)
S['near'] = face(2.5, 0, 0, 20)
S['kiss'] = face(3.5, 0, 0, 26.6)
from scipy.ndimage import gaussian_filter1d
S['calm'] = gaussian_filter1d(np.concatenate([np.minimum(face()[:140], 40)]), 9, mode='nearest')   # the same vase without the details
S['calm'] = np.concatenate([S['calm'], face()[140:]]); S['calm'][126:154] = gaussian_filter1d(S['calm'], 7)[126:154]
NAMES = list(S)
P = {k: np.rint(np.clip(v, EMPTY, WMAX)).astype(int) for k, v in S.items()}

if __name__ == '__main__':
    from PIL import Image
    W = 96; cols = 7; rows = -(-len(NAMES) // cols)
    im = np.zeros((rows * (H + 12), cols * (2 * W + 12)), np.uint8) + 60
    for n, k in enumerate(NAMES):
        x0, y0 = (n % cols) * (2 * W + 12), (n // cols) * (H + 12)
        for y in range(H):
            im[y0 + y, x0:x0 + 2 * W] = 0
            w = max(0, P[k][y]) * 2; im[y0 + y, x0 + W - min(w, W):x0 + W + min(w, W)] = 255
    Image.fromarray(im).save('/tmp/shapes.png')
