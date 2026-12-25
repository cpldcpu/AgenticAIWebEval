"""Points: Saturn. Every point runs on a circle, seen in perspective; the points of a circle are alike and evenly spaced, so after the way from one
to the next the picture of a circle repeats. Tables: circle, point, step -> address and bit in the bitmap; hidden places have no bit."""
import os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); G = D + '/../../gen/'; CX, CY = 160, 100
TILT, ROLL, DIST, R = np.radians(24), np.radians(-17), 420., 50.
RINGS = [(r, 0., 64, 8, v) for r, v in ((66, 94), (73, 83), (80, 74), (90, 66), (97, 59), (104, 54), (111, 50))]              # radius, height, points, steps, speed / 256 steps a frame
BALL = [(R * np.cos(q), R * np.sin(q), max(4, round(np.cos(q) * 34)), 8, 128) for q in np.radians(np.linspace(-80, 80, 14))]
STEP = RINGS + BALL; NB = len(RINGS)
def rot(p):
    x, y, z = p; c, s = np.cos(TILT), np.sin(TILT); y, z = y * c - z * s, y * s + z * c; c, s = np.cos(ROLL), np.sin(ROLL); return np.array([x * c - y * s, x * s + y * c, z])
def ring(k):
    r, h, n, s, v = STEP[k]; t = 2 * np.pi * np.arange(n * s) / (n * s); p = rot((r * np.cos(t), np.full(n * s, h), r * np.sin(t)))                                    # z: towards us
    f = DIST / (DIST - p[2]); x, y = CX + p[0] * f, CY - p[1] * f
    if k < NB:                                                               # behind the ball?
        eye = np.array([0, 0, DIST])[:, None]; d = p - eye; L = np.sqrt((d ** 2).sum(0)); d /= L; b = (eye * d).sum(0); q = b * b - (DIST ** 2 - R * R); hid = (q > 0) & (-b - np.sqrt(np.maximum(q, 0)) < L - 1)
    else: nrm = p / R; hid = (nrm * (np.array([0, 0, DIST])[:, None] - p)).sum(0) < 4
    return x, y, ~hid, p
def place(x, y):                                                             # a point is two dots wide, within one byte
    xi, yi = np.minimum(np.floor(x + .5).astype(int), np.floor(x + .5).astype(int) // 8 * 8 + 6), np.floor(y + .5).astype(int); return (yi >> 3) * 320 + (xi & ~7) + (yi & 7), 192 >> (xi & 7), xi, yi
if __name__ == '__main__':
    al, ah, am, st, base = [], [], [], [], 0; NR = len(STEP); col = np.zeros((2, 25, 40), int)
    for k, (r, h, n, s, v) in enumerate(STEP):                              # for each step the list of all its points
        x, y, vis, p = ring(k); a, m, xi, yi = place(x, y); assert a.min() >= 0 and a.max() < 8000; o = np.arange(n * s).reshape(n, s).T.ravel(); al += list(a[o] & 255); ah += list(0x40 + (a[o] >> 8)); am += list(np.where(vis, m, 0)[o]); st.append(base); base += n * s
        for X, Y, V in zip(xi, yi, vis):
            if V: col[int(k >= NB), Y >> 3, X >> 3] = 1
    for n, b in (('L', al), ('H', ah), ('M', am)): np.array(b, np.uint8).tofile(f'{G}points_{n}.bin')
    lum, hue = np.zeros(1024, int), np.zeros(1024, int)                    # colours: gold with light from the left, the rings blue to violet
    for r in range(25):
        for c in range(40):
            if col[1, r, c]: u, w = (c * 8 + 4 - CX) / R, (CY - r * 8 - 4) / R; l = max(0, min(1, .62 - .45 * u + .3 * w)); q = (round(3 + 4 * l), 8 if l < .75 else 7)
            elif col[0, r, c]: d = np.hypot(c * 8 + 4 - CX, (r * 8 + 4 - CY) * 2); q = (6 if c < 20 else 5, 14 if d < 170 else 6)
            else: q = (0, 0)
            lum[r * 40 + c] = q[0]; hue[r * 40 + c] = q[1] << 4             # high half: the points; low half (ground): black
    hue[1023] = 1                                                           # not zero, or the end of the piece would be trimmed
    np.concatenate([lum, hue]).astype(np.uint8).tofile(G + 'points_col.bin'); by = lambda n, v: f'{n}: .byte ' + ','.join(map(str, v))
    ad = [b + n * i for b, (r, h, n, s, v) in zip(st, STEP) for i in range(s)]                                                  # 8 steps for each circle
    code = ['; made by gen.py', f'NR = {NR}', f'NB = {NB}', by('num', [n - 1 for r, h, n, s, v in STEP]), by('spd', [v for r, h, n, s, v in STEP]), by('lim', [200 - (63 * n + 300) // 57 for r, h, n, s, v in STEP]), 'll: .byte ' + ','.join(f'<(TL+{a})' for a in ad), 'lh: .byte ' + ','.join(f'>(TL+{a})' for a in ad)]
    assert len(ad) < 256; code += [f'TSIZE = {base}']; open(G + 'points_code.inc', 'w').write('\n'.join(code) + '\n')
    vis = sum(int((np.array(am[b:b + n]) > 0).sum()) for b, (r, h, n, s, v) in zip(st, STEP)); print('points', sum(q[2] for q in STEP), 'visible', vis, 'table entries', base, 'moves a frame', sum(q[2] * q[4] / 256 for q in STEP))
