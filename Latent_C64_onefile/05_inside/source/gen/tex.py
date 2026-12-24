"""Textures 32 x 32, darkness 0 (light) to 15 (black)."""
import os, sys
import numpy as np, cv2
R = np.random.default_rng
def fin(t): return np.asarray(t, float).clip(0, 15).round().astype(int)
def stone(seed=3):
    r = R(seed); t = np.zeros((32, 32))
    for j in range(4):
        for i in range(-1, 3):
            b = r.uniform(2.5, 7.5)
            for y in range(8):
                for x in range(16): t[j * 8 + y, (i * 16 + 8 * (j & 1) + x) % 32] = 14 if y == 7 or x == 15 else b + r.normal(0, .5) - (2.2 if y == 0 or x == 0 else -2 if y == 6 or x == 14 else 0)
    return fin(t)
def wood(r, lo=8.5):
    t = np.zeros((32, 32))
    for x in range(32): t[:, x] = lo + (4 if x % 8 == 7 else -1.4 if x % 8 == 0 else 0) + r.normal(0, .4)
    return t + r.normal(0, .3, (32, 32))
def face(k):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../04_nobody/source/gen'))
    from net6502 import forward, FACES
    return (forward(FACES[k])['out'] / 176.).astype(np.float32)
def portrait(k=7):
    """somebody who does not exist (made by the network of NOBODY) in a golden frame"""
    r = R(8); t = wood(r, 9.5); t[29] = 14; t[28] = 6; t[31] = 14; t[0] = 14
    f = cv2.resize(face(k)[1:47, 4:44], (20, 22), interpolation=cv2.INTER_AREA); f = np.clip((f - .12) / .78, 0, 1)
    t[2:27, 4:28] = 2.5; t[2, 4:28] = 0; t[2:27, 4] = 0; t[26, 4:28] = 7; t[2:27, 27] = 7; t[3:26, 5:27] = 14; t[4:26, 6:26] = 14 - 14 * f ** .9
    return fin(t)
def books(seed=5):
    r = R(seed); t = np.full((32, 32), 14.)
    for s in range(4):
        x = 1
        while x < 31:
            w = min(int(r.integers(2, 5)), 31 - x); h = int(r.integers(5, 7)); d = r.choice([1., 3, 5, 7, 9, 11])
            for i in range(w): t[s * 8 + 7 - h:s * 8 + 7, x + i] = d + (1.5 if i == w - 1 else -1.5 if i == 0 else 0)
            if h == 6 and w > 2: t[s * 8 + 3, x:x + w] = d - 3 if d > 4 else d + 5
            x += w
        t[s * 8 + 7] = 5; t[s * 8] = np.where(t[s * 8] == 14, 13, t[s * 8])
    t[:, 0] = 4; t[:, 31] = 9; return fin(t)
def paper():
    """striped wallpaper with little flowers over a wooden panel"""
    r = R(2); t = np.zeros((32, 32))
    for x in range(32): t[:, x] = 6.5 if x % 16 < 8 else 9
    for y, x in ((3, 3), (11, 11), (19, 3), (3, 19), (11, 27), (19, 19)):
        for dy, dx, d in ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 2), (2, 1, 11), (3, 1, 11), (2, 0, 9)): t[y + dy, (x + dx) % 32] = d
    t[24:] = wood(r, 7)[24:]; t[23] = 2; t[24] = 12; t[31] = 14; t[0] = 13; return fin(t)
def door():
    t = np.full((32, 32), 9.); t[:, :3] = 4; t[:, 29:] = 5; t[:2] = 4; t[:, 3] = 14; t[:, 28] = 14; t[2, 3:29] = 14
    for y0, y1 in ((5, 15), (18, 29)):
        for x0, x1 in ((6, 14), (18, 26)): t[y0:y1, x0:x1] = 11; t[y0, x0:x1] = 14; t[y0:y1, x0] = 14; t[y1 - 1, x0:x1] = 5; t[y0:y1, x1 - 1] = 5
    t[16:18, 24:26] = 0; t[31] = 14; return fin(t)
def mirror():
    """a mirror that shows nobody"""
    r = R(6); t = wood(r, 9.5); t[29] = 14; t[28] = 6; t[31] = 14; t[0] = 14; yy, xx = np.mgrid[0:32, 0:32]
    m = ((xx - 15.5) / 9.5) ** 2 + ((yy - 14) / 12.5) ** 2; t[m < 1] = 2; t[m < .74] = 11.5
    g = (m < .74); d = (xx + yy); t[g & (d % 32 > 24) & (d % 32 < 29)] = 7.5; t[g & (d % 32 == 30)] = 8.5; return fin(t)
def outside():
    """the landscape of OUTSIDE: sun, hills, a tree, a path"""
    yy, xx = np.mgrid[0:32, 0:32] + .5; t = 5.5 - 4 * (yy / 18.); s = np.hypot(xx - 22, yy - 10); t = np.where(s < 9, np.minimum(t, s * .28), t); t[s < 4] = 0
    h1 = 17 - 2.5 * np.sin(xx / 32 * 6.28 + .6); h2 = 21 + 1.8 * np.sin(xx / 32 * 6.28 + 3); t = np.where(yy > h1, 7.5, t); t = np.where((yy > h1) & (yy < h1 + 1), 5.5, t); t = np.where(yy > h2, 9.5 + (yy - h2) * .22, t)
    c = 17 + (yy - 21) * -.45; t = np.where((yy > h2) & (abs(xx - c) < .5 + (yy - 20) * .3), 3.2, t)
    t[12:24, 7:9] = 14; k = np.minimum(np.hypot(xx - 8, yy - 9) / 5.2, np.minimum(np.hypot(xx - 5, yy - 12) / 3.6, np.hypot(xx - 11, yy - 12) / 3.4)); t[k < 1] = 12.5; t[(k < .8) & ((xx * 3 + yy * 5).astype(int) % 7 < 2) & (yy < 12)] = 9.5
    return fin(t)
PICS = [stone, portrait, books, paper, door, mirror, outside]
