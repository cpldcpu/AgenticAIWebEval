"""The town: 640 x 168 multicolour pixels, four screens wide, late afternoon, light from the left."""
import numpy as np
from paint import Canvas, R, B4
W, H = 640, 168; GROUND = 142
rng = np.random.default_rng(1982)
c = Canvas(W, H); X, Y = c.xx, c.yy


def sky():
    v = np.interp(Y, [0, 30, 62, 95, 125], [2.3, 1.75, 1.2, .55, 0]); c.put(Y >= 0, c.shade((1, 3, 14, 6), v))
    c.put((Y > 88) & (Y < 130), c.shade((3, 1, 7, 7), np.interp(Y, [88, 104, 130], [.2, 1.1, 2])))
    for cx, cy, s in ((40, 22, 1.0), (128, 40, .7), (215, 16, .9), (300, 34, .65), (372, 14, 1.0), (455, 30, .8), (540, 12, 1.1), (610, 36, .6)):
        m = np.zeros((H, W), bool); d = np.zeros((H, W))
        for dx, dy, r in ((-15, 3, 6), (-7, 0, 8), (1, -4, 10), (10, -1, 8), (17, 3, 6), (0, 4, 12)):
            q = c.disc(cx + dx * s, cy + dy * s, r * s, r * s * 1.25); m |= q
        m &= Y < cy + 7 * s; c.put(m, c.shade((1, 1, 15, 14), np.interp(Y, [cy - 9 * s, cy + 1, cy + 8 * s], [0, .8, 2.4])))


def hills():
    h1 = 104 + 9 * np.sin(X / 47. + 1) + 4 * np.sin(X / 19.); c.put(Y > h1, c.shade((3, 14, 14, 6), np.clip((Y - h1) / 16, 0, 1.4) + .2))
    h2 = 116 + 7 * np.sin(X / 38. + 3) + 3 * np.sin(X / 13. + 1); c.put(Y > h2, c.shade((13, 5, 5, 11), np.clip((Y - h2) / 12, 0, 1.6) + .1))


def ground():
    c.put(Y >= GROUND - 2, 11)
    c.put(Y >= GROUND, c.shade((15, 12, 11, 0), .75 + (Y - GROUND) / 26.))
    row = (Y - GROUND) // 4; sh = (row % 2) * 4
    c.put((Y >= GROUND + 5) & (((Y - GROUND) % 4 == 0) | (((X + sh) % 8 == 0))), 11)
    c.put((Y >= GROUND + 4) & (Y < GROUND + 5), 0); c.put((Y >= GROUND) & (Y < GROUND + 4), c.shade((1, 15, 12, 11), .9 + (Y - GROUND) / 6.)); c.put((Y >= GROUND) & (Y < GROUND + 4) & (X % 13 == 0), 11)


def window(x, y, w=8, h=15, frame=1, flowers=False, lit=False, shutters=None, arch=False):
    if shutters is not None:
        for sx in (x - 4, x + w + 1): c.rect(sx, y, 3, h, shutters); c.a[y + 1:y + h - 1:2, sx:sx + 2] = {5: 13, 2: 10, 6: 14, 9: 8, 14: 3, 11: 12}.get(shutters, 12); c.a[y:y + h, sx + 2] = 0
    c.rect(x - 1, y - 1, w + 2, h + 2, 0 if not arch else c.a[max(0, y - 3), x]); c.rect(x, y, w, h, frame)
    g = c.box(x + 1, y + 1, w - 2, h - 2); d = (X - x) * .9 + (Y - y) * .45
    c.put(g, c.shade((7, 7, 8, 9), .4 + (Y - y) / h) if lit else c.shade((3, 14, 6, 6), np.clip(d / 6.5, 0, 2.2)))
    c.rect(x + w // 2 - (w % 2 == 0) * 0, y, 1, h, frame); c.rect(x, y + h // 3, w, 1, frame)
    c.rect(x - 1, y + h, w + 2, 1, 15); c.rect(x - 1, y + h + 1, w + 2, 1, 11)
    if flowers:
        c.rect(x - 1, y + h - 2, w + 2, 3, 5); c.rect(x - 1, y + h + 1, w + 2, 2, 9)
        for i in range(-1, w + 1): c.a[y + h - 3 + rng.integers(0, 3), x + i] = rng.choice(flowers if isinstance(flowers, tuple) else (2, 10, 7, 1))


def door(x, y, w=9, h=26, col='wood', glass=False):
    c.rect(x - 1, y - 1, w + 2, h + 1, 0); m = c.box(x, y, w, h); c.put(m, c.shade(col, 1.2 + (X - x) / w * 1.1)); c.rect(x + w // 2, y + 1, 1, h - 1, 0); c.rect(x + w - 2, y + h // 2, 1, 2, 7)
    for k in (y + h // 2 + 3,): c.rect(x + 1, k, w // 2 - 1, h // 2 - 5, R[col][3]); c.rect(x + w // 2 + 2, k, w // 2 - 2, h // 2 - 5, R[col][3])
    if glass: c.put(c.box(x + 1, y + 2, w // 2 - 1, h // 2 - 3) | c.box(x + w // 2 + 1, y + 2, w // 2 - 1, h // 2 - 3), c.shade((3, 14, 6), (Y - y) / 9.))
    c.rect(x - 1, y + h, w + 2, 1, 15)


def wall(x, y, w, h, ramp, base=.9):
    m = c.box(x, y, w, h); c.put(m, c.shade(ramp, base + .9 * ((X - x) / w) ** 2 + .25 * (Y < y + 5))); c.rect(x + w - 1, y, 1, h, R[ramp][3] if isinstance(ramp, str) else 0); return m


def roof(x, y, w, h, ramp='red', kind='tile', inset=6, over=2):                       # the eaves are at line y + h
    p = c.poly([(x - over + inset, y), (x + w + over - inset, y), (x + w + over, y + h), (x - over, y + h)]); v = .9 + (X - x) / w * .9
    c.put(p, c.shade(ramp, v)); row = (Y - y) // 4
    if kind == 'tile': c.put(p & ((Y - y) % 4 == 3), R[ramp][3]); c.put(p & ((Y - y) % 4 != 3) & ((X + (row % 2) * 2) % 4 == 0), R[ramp][2] if ramp != 'slate' else 11)
    else: c.put(p & ((X - x) % 5 == 0), R[ramp][3])
    c.rect(x - over + inset, y - 1, w + 2 * over - 2 * inset, 1, R[ramp][0]); c.rect(x - over, y + h, w + 2 * over, 2, 0); c.rect(x - over, y + h, w + 2 * over, 1, R[ramp][3]); return p


def gable(x, y, w, h, ramp, trim=1, step=False):                                      # a gable that faces the street
    if step:
        n = 5
        for i in range(n): k = int((w / 2 - 3) * (1 - (i + 1) / n)); yy = y + h * i // n; wall(x + k, yy, w - 2 * k, y + h - yy, ramp); c.rect(x + k, yy, w - 2 * k, 1, trim); c.rect(x + k, yy + 1, w - 2 * k, 1, R[ramp][3])
        return
    p = c.poly([(x + w / 2, y), (x + w, y + h), (x, y + h)]); c.put(p, c.shade(ramp, .9 + .9 * ((X - x) / w) ** 2))
    for k in (0, 1): c.line(x + w / 2, y + k, x - 2, y + h + k, trim if k == 0 else 0); c.line(x + w / 2, y + k, x + w + 1, y + h + k, trim if k == 0 else 0)


def chimney(x, y, h, ramp='brick'): wall(x, y, 6, h, ramp); c.rect(x - 1, y - 2, 8, 2, 11); c.rect(x - 1, y - 2, 8, 1, 12); c.a[y + 2:y + h:3, x:x + 6] = R[ramp][3]


def timber(x, y, w, h, bays, col=9, floors=1):
    fh = h // floors
    for f in range(floors + 1): c.rect(x, y + f * fh - (f == floors) * 2, w, 2, col)
    for i in range(bays + 1): bx = x + i * (w - 2) // bays; c.rect(bx, y, 2, h, col)
    for f in range(floors):
        for i in range(bays):
            bx = x + i * (w - 2) // bays; bw = (w - 2) // bays
            if i in (0, bays - 1): a = (bx + 1, y + f * fh + fh - 2, bx + bw, y + f * fh + 2) if i == 0 else (bx + 1, y + f * fh + 2, bx + bw, y + f * fh + fh - 2); c.line(*a, col); c.line(a[0] + 1, a[1], a[2] + 1, a[3], col)


def awning(x, y, w, cols=(1, 2)):
    for i in range(w):
        k = cols[(i // 4) % 2]; d = 0 if k == 1 else 0; c.a[y:y + 9, x + i] = k; c.a[y + 7:y + 9, x + i] = {1: 15, 2: 9, 5: 11, 14: 6, 7: 8}.get(k, 11)
        if (i % 4) in (1, 2): c.a[y + 9, x + i] = {1: 15, 2: 9, 5: 11, 14: 6, 7: 8}.get(k, 11)
    c.rect(x, y - 1, w, 1, 0); c.put(c.box(x, y + 10, w, 3) & ((X + Y) % 2 == 0), 0)


F35 = dict(B='110101110101110', R='110101110101101', E='111100110100111', A='010101111101101', D='110101101101110', O='010101101101010', K='101110100110101', S='011100010001110', T='111010010010010', L='100100100100111', H='101101111101101', I='111010010010111', C='011100100100011', F='111100110100100', N='110101101101101', M='101111111101101', P='110101110100100', U='101101101101111', G='011100101101011', V='101101101101010', W='101101111111101', Y='101101010010010')


def sign(x, y, text, fg=7, bg=9, edge=8):
    w = len(text) * 4 + 3; c.rect(x, y, w, 9, bg); c.rect(x, y, w, 1, edge); c.rect(x, y + 8, w, 1, 0)
    for i, ch in enumerate(text):
        for k, b in enumerate(F35.get(ch, '0' * 15)):
            if b == '1': c.a[y + 2 + k // 3, x + 2 + i * 4 + k % 3] = fg


def tree(x, y, r, h, ramp='leaf', autumn=False):
    c.rect(x - 1, y, 3, h, 9); c.rect(x - 1, y, 1, h, 8); c.rect(x + 1, y, 1, h, 0); bl = [(rng.uniform(-.75, .75), rng.uniform(-.8, .6), rng.uniform(.35, .55)) for _ in range(13)] + [(0, -.2, .8)]
    v = np.full((H, W), 9.)
    for dx, dy, q in sorted(bl, key=lambda b: b[1], reverse=True):
        cx, cy = x + dx * r, y - r * 1.1 + dy * r * 1.6; m = c.disc(cx, cy, q * r, q * r * 1.7); d = ((X - cx) * .8 + (Y - cy) * .5) / (q * r) + 1.0; v = np.where(m, np.clip(d, 0, 3), v)
    m = v < 9; n = rng.random((H, W)) * .5 - .25; c.put(m, c.shade(ramp, v + n)); return m


def lamp(x, y, h=44):
    c.rect(x, y - h, 1, h, 0); c.rect(x + 1, y - h, 1, h, 11); c.rect(x - 1, y - 5, 4, 5, 0); c.rect(x - 1, y - h - 9, 4, 8, 0); c.rect(x, y - h - 8, 2, 6, 7); c.rect(x - 2, y - h - 10, 6, 1, 0); c.rect(x, y - h - 12, 2, 2, 0); c.rect(x - 3, y - h + 3, 8, 1, 0)


def bush(x, y, w, h, fl=None):
    m = np.zeros((H, W), bool)
    for i in range(0, w, 4): m |= c.disc(x + i, y - h * .4, 5, h * (.55 + .15 * np.sin(i)))
    m &= Y < y; c.put(m, c.shade('leaf', np.clip((Y - y + h) / h * 2.4, 0, 3) + (rng.random((H, W)) - .5) * .7))
    if fl: q = m & (rng.random((H, W)) < .07); c.put(q, rng.choice(fl, size=(H, W)))


G = GROUND
# ---------------------------------------------------------------- the houses, from left to right
def cottage(x):
    wall(x, 92, 62, G - 92, 'white', .7); c.rect(x, G - 9, 62, 9, 12); c.put(c.box(x, G - 9, 62, 9) & (((Y % 4) == 0) | ((X + (Y // 4 % 2) * 3) % 7 == 0)), 11)
    roof(x, 62, 62, 30, 'brick', inset=11, over=4); chimney(x + 42, 48, 18)
    window(x + 7, 101, 10, 18, 1, True, shutters=5); window(x + 44, 101, 10, 18, 1, True, shutters=5); door(x + 25, 107, 11, 34, 'green'); c.rect(x + 22, 103, 17, 3, 9); c.rect(x + 22, 103, 17, 1, 8)
    bush(x - 14, G, 14, 17, (10, 7, 1)); bush(x + 64, G, 12, 13, (2, 10))
def fence(x, w):
    for i in range(0, w, 4): c.rect(x + i, G - 15, 2, 15, 1); c.a[G - 15:G, x + i + 1] = 15; c.a[G - 16, x + i] = 1
    c.rect(x, G - 12, w, 1, 15); c.rect(x, G - 5, w, 1, 15)
def bakery(x):
    w = 74; wall(x, 58, w, G - 58, 'yellow', .75); roof(x, 34, w, 24, 'red', inset=9, over=3); chimney(x + 11, 22, 16)
    for k in (18, 48): wall(x + k - 1, 38, 12, 14, 'yellow', .6); gable(x + k - 3, 30, 16, 9, 'yellow'); window(x + k + 1, 41, 8, 10, 1)
    c.rect(x, 58, w, 3, 1); c.rect(x, 61, w, 1, 8)
    for k in (8, 31, 55): window(x + k, 68, 11, 19, 1, (2, 10, 1))
    c.rect(x, 93, w, 2, 15); c.rect(x, 95, w, 1, 8)
    sign(x + 21, 97, 'BREAD', 7, 9, 8); awning(x + 4, 108, 42); c.rect(x + 5, 119, 40, 23, 0); c.put(c.box(x + 6, 120, 38, 16), c.shade((7, 7, 8, 9), .3 + (Y - 120) / 11.)); c.rect(x + 5, 136, 40, 6, 9); c.rect(x + 5, 136, 40, 1, 8)
    for i, yy in ((8, 131), (13, 130), (18, 131), (26, 131), (32, 130), (38, 131)): c.put(c.disc(x + i, yy + 2, 3, 3.4), c.shade((7, 8, 9), (Y - yy) / 3.)); 
    c.rect(x + 7, 127, 36, 1, 9)
    for i in range(10, 42, 5): c.rect(x + i, 122, 2, 5, 8); c.a[122, x + i] = 7
    door(x + 53, 112, 13, 30, 'wood', True)
def fachwerk(x, w=64, ramp='white', beams=9, top=26):
    wall(x, 60, w, G - 60, ramp, .55); gable(x, top, w, 34, ramp); timber(x, 60, w, 54, 4, beams, 2)
    for k, yy in ((w // 2 - 1, top + 10),): c.rect(k + x, yy, 2, 26, beams)
    c.rect(x + 10, top + 24, w - 20, 2, beams); c.rect(x, 58, w, 2, beams)
    window(x + w // 2 - 9, top + 14, 7, 9, 1); window(x + w // 2 + 3, top + 14, 7, 9, 1)
    for i in range(4):
        for f in range(2):
            bx = x + i * (w - 2) // 4 + 5
            if i in (1, 2): window(bx, 65 + f * 27, 8, 15, 1, (2, 10) if f else (7, 1))
    c.rect(x - 1, 114, w + 2, 2, 9); c.put(c.box(x, 116, w, 26), c.shade('stone', 1.2 + ((X - x) / w))); c.put(c.box(x, 116, w, 26) & ((((Y - 116) % 6) == 0) | ((X + ((Y - 116) // 6 % 2) * 5) % 11 == 0)), 11)
def books(x):
    fachwerk(x); sign(x + 5, 117, 'BOOKS', 7, 5, 13); c.rect(x + 5, 127, 27, 14, 0); c.put(c.box(x + 6, 128, 25, 12), 9)
    for i in range(6, 31): c.a[129 + rng.integers(0, 2):134, x + i] = rng.choice([2, 5, 14, 8, 7, 4, 3]); c.a[135 + rng.integers(0, 2):140, x + i] = rng.choice([2, 5, 14, 8, 7, 10, 6])
    c.rect(x + 6, 134, 25, 1, 8); door(x + 44, 116, 11, 26, 'red')
def tall(x, w=46, ramp='brick', step=True, sh=None):
    wall(x, 44, w, G - 44, ramp, .8); gable(x, 16, w, 28, ramp, 1, step)
    if ramp == 'brick': c.put(c.box(x, 44, w, G - 44) & (((Y % 4) == 0)), 9); c.put(c.box(x, 44, w, G - 44) & ((X + (Y // 4 % 2) * 3) % 6 == 0) & (Y % 4 != 0), 2)
    window(x + w // 2 - 4, 26, 8, 12, 1)
    for f, yy in enumerate((50, 78)):
        for k in (6, w // 2 - 4, w - 14): window(x + k, yy, 8, 17, 1, (7, 10, 1) if f else False, shutters=None)
    c.rect(x, 103, w, 2, 15); c.rect(x, 105, w, 1, 9)
def cafe(x, w=70):
    wall(x, 66, w, G - 66, 'mint', .8); roof(x, 44, w, 22, 'slate', inset=5, over=3); c.rect(x, 66, w, 2, 1)
    for k in (7, 29, 51): window(x + k, 73, 11, 18, 1, True)
    c.rect(x, 97, w, 2, 1); sign(x + 24, 99, 'CAFE', 1, 6, 14); awning(x + 3, 109, w - 6, (1, 14)); c.rect(x + 6, 120, w - 28, 22, 0); c.put(c.box(x + 7, 121, w - 30, 20), c.shade((7, 7, 8, 9), .5 + (Y - 121) / 10.))
    for i in range(12, w - 24, 9): c.rect(x + i, 121, 1, 20, 9)
    door(x + w - 18, 116, 12, 26, 'blue', True)
    for k in (8, 28): c.rect(x + k, G - 9, 12, 1, 1); c.rect(x + k + 5, G - 8, 2, 9, 11); c.rect(x + k - 3, G - 6, 1, 8, 9); c.rect(x + k + 14, G - 6, 1, 8, 9)
def tower(x):
    wall(x, 40, 30, G - 40, 'sand', .8); c.put(c.box(x, 40, 30, G - 40) & ((((Y - 40) % 8) == 0) | ((X - x + ((Y - 40) // 8 % 2) * 5) % 10 == 0)), 8)
    p = c.poly([(x + 15, -26), (x + 32, 40), (x - 2, 40)]); c.put(p, c.shade((13, 5, 11, 6), .3 + (X - x) / 30. * 2.2)); c.put(p & (Y % 5 == 4), 11); c.rect(x - 2, 40, 34, 2, 1); c.rect(x - 2, 42, 34, 1, 9)
    c.put(c.disc(x + 15, 58, 9.5, 17), 9); c.put(c.disc(x + 15, 58, 8.2, 14.8), 1); c.put(c.disc(x + 15, 58, 8.2, 14.8) & ~c.disc(x + 14.4, 57, 7.6, 14), 15)
    for a in range(0, 360, 30): c.a[int(round(58 - 12.2 * np.cos(np.radians(a)))), int(round(x + 14.6 + 6.4 * np.sin(np.radians(a))))] = 0
    c.line(x + 15, 58, x + 15, 49, 0); c.line(x + 15, 58, x + 18, 64, 0)
    for k in (6, 17): c.put(c.disc(x + k + 3.5, 84, 3.5, 7) | c.box(x + k, 84, 7, 15), 0); c.a[86:98:3, x + k:x + k + 7] = 9
def nave(x, w=74):
    wall(x, 84, w, G - 84, 'sand', .9); roof(x, 56, w, 28, 'slate', inset=2, over=2)
    for k in range(7, w - 8, 17): c.put(c.disc(x + k + 4.5, 98, 4.5, 8) | c.box(x + k, 98, 9, 26), 9); q = c.disc(x + k + 4.5, 98, 3.5, 6.4) | c.box(x + k + 1, 98, 7, 25); c.put(q, np.array([2, 14, 7, 5, 4, 3])[((X // 2) * 3 + (Y // 4) * 5) % 6]); c.put(q & ((Y % 8 == 0) | ((X - x - k) == 4)), 0)
def river(x, w):
    top = G - 2; c.put(c.box(x, top, w, H - top), c.shade('water', .9 + (Y - top) / 15.)); return top
def bridge(x, w):
    y0 = 118; n = 3; c.rect(x, y0, w, G - y0 + 2, 0); m = c.box(x, y0, w, H - y0)
    top = y0 + 6 * ((X - x - w / 2) / (w / 2)) ** 2 - 4; body = m & (Y >= top); c.put(body, c.shade('sand', 1.0 + .5 * (Y - y0) / 25.)); c.put(body & ((((Y - y0) % 7) == 0) | ((X + ((Y - y0) // 7 % 2) * 4) % 9 == 0)), 8); c.put((Y >= top - 1) & (Y < top + 1) & (X >= x) & (X < x + w), 1); c.put((Y >= top + 1) & (Y < top + 2) & (X >= x) & (X < x + w), 9)
    aw = w / n
    for i in range(n):
        cx = x + aw * (i + .5); a = (c.disc(cx, 156, aw * .40, 27)) & m; e = (c.disc(cx, 156, aw * .40 + 2, 30)) & m & ~a; c.put(e, c.shade('stone', 1. + (X - cx) / aw)); c.put(a, c.shade((14, 6, 6, 0), .4 + (156 - Y) / 14.)); c.put(a & (Y > 144), c.shade('water', 1.0 + (Y - 144) / 13. + .5 * ((X + Y) % 7 == 0)))
    c.put(m & (Y >= 158), c.shade('water', .9 + (Y - 158) / 7.)); rip = m & (Y >= 146) & (np.sin(X * .9 + Y * 2.4) + np.sin(X * .31 - Y) > 1.45); c.put(rip & ((Y >= 158) | (c.a == 14) | (c.a == 3)), 1)
def pavilion(x, w=92):
    fl = G - 12; c.put(c.box(x, fl, w, 12), c.shade('stone', 1. + (X - x) / w)); c.rect(x, fl, w, 1, 1); c.put(c.box(x, fl + 1, w, 11) & ((X - x) % 11 == 0), 11); c.rect(x - 3, G - 4, w + 6, 4, 12); c.rect(x - 3, G - 4, w + 6, 1, 15)
    c.put(c.box(x + 5, 80, w - 10, fl - 80), c.shade((14, 6, 6, 0), .6 + (Y - 80) / 34.))
    for i in range(5): px = x + 3 + i * (w - 8) // 4; c.rect(px, 76, 3, fl - 76, 1); c.rect(px + 2, 76, 1, fl - 76, 12)
    c.put(c.box(x + 5, fl - 11, w - 10, 1) | (c.box(x + 5, fl - 11, w - 10, 11) & ((X - x) % 4 == 0)), 1)
    p = c.poly([(x + w / 2, 44), (x + w + 5, 74), (x - 5, 74)]); seg = ((X - x - w / 2) / np.maximum(1, (Y - 40)) * 4.2 + 50).astype(int); c.put(p, np.where(seg % 2 == 0, c.shade((10, 2, 9, 9), .4 + (X - x) / w * 1.3), c.shade((1, 15, 12, 11), .3 + (X - x) / w * 1.2)))
    c.rect(x - 5, 74, w + 10, 4, 7); c.rect(x - 5, 77, w + 10, 1, 8)
    for i in range(-4, w + 5, 4): c.a[78:80, x + i] = 7
    c.rect(x + w // 2 - 1, 36, 2, 8, 9); c.put(c.disc(x + w / 2, 35, 2.4, 4), 7)
def bunting(x0, y0, x1, y1, sag=9):
    n = int(abs(x1 - x0))
    for i in range(n + 1):
        t = i / n; yy = int(round(y0 + (y1 - y0) * t + sag * 4 * t * (1 - t))); xx = x0 + i; c.a[yy, xx] = 0
        if i % 7 in (2, 3, 4): k = (2, 7, 5, 14, 10, 1)[(i // 7) % 6]; c.a[yy + 1:yy + (7 if i % 7 == 3 else 4), xx] = k


def build():
    sky(); hills(); ground()
    tree(14, 124, 17, 20); tree(100, 122, 13, 22); cottage(32); fence(0, 24); fence(104, 14)
    bakery(122); books(200); tall(268, 46, 'brick'); cafe(318); lamp(196, G + 2)
    sign(272, 107, 'TOYS', 1, 6, 14); c.rect(272, 117, 22, 20, 0); c.put(c.box(273, 118, 20, 18), c.shade((3, 14, 6), (Y - 118) / 9.)); door(298, 116, 11, 26, 'green', True)
    for dx, k in ((275, 2), (281, 7), (287, 5)): c.put(c.disc(dx + 1, 131, 2.6, 4.4), k); c.a[128, dx] = 1
    c.put(c.poly([(283, 119), (287, 124), (283, 129), (279, 124)]), 10); c.rect(272, 137, 22, 5, 9)
    tall(390, 40, 'blue', False); door(405, 113, 11, 29, 'red', True); c.rect(403, 109, 15, 2, 1); window(394, 112, 7, 17, 1, (2, 7)); window(420, 112, 7, 17, 1, (2, 7))
    bridge(432, 84); lamp(434, 114, 34); lamp(512, 114, 34)
    nave(556, 84); tower(528); tree(520, 124, 13, 20)
    pavilion(540); tree(637, 122, 15, 22)
    bunting(516, 62, 548, 72, 6)
    return c


def cells(a):
    """Every 4 x 8 cell gets black and three free colours. Returns the picture as it can be shown, bit patterns and colours."""
    from paint import PAL
    P = PAL.astype(float); D = ((P[:, None] - P[None]) ** 2 * [.3, .59, .11]).sum(2); h, w = a.shape; out = a.copy(); bits = np.zeros((h // 8, w // 4, 8), int); cols = np.zeros((h // 8, w // 4, 3), int); changed = 0
    for r in range(h // 8):
        for q in range(w // 4):
            z = a[r * 8:r * 8 + 8, q * 4:q * 4 + 4]; n = np.bincount(z.ravel(), minlength=16); use = [k for k in range(1, 16) if n[k]]
            if len(use) > 3:                                 # the three that cause the least error
                from itertools import combinations
                use = list(min(combinations(use, 3), key=lambda t: sum(n[k] * min(D[k][j] for j in (0, *t)) for k in range(16) if n[k])))
            use = sorted(use); use += [use[-1] if use else 0] * (3 - len(use)); full = [0, *use]; m = np.array([int(np.argmin([D[k][j] for j in full])) for k in range(16)]); i = m[z]
            i[z == 0] = 0; out[r * 8:r * 8 + 8, q * 4:q * 4 + 4] = np.array(full)[i]; changed += int((out[r * 8:r * 8 + 8, q * 4:q * 4 + 4] != z).sum())
            bits[r, q] = (i * [64, 16, 4, 1]).sum(1); cols[r, q] = use
    return out, bits, cols, changed


if __name__ == '__main__':
    import os; HERE_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../build'); os.makedirs(HERE_, exist_ok=True)
    build(); c.a, bits, cols, ch = cells(c.a); c.save(HERE_ + '/town.png', 2)
    t = {tuple(b) for r in bits for b in r}; k = {tuple(b) for r in cols for b in r}; print('pixels changed', ch, 'of', c.a.size, '| tiles', len(t), '| colour sets', len(k), '| cells', bits.shape[0] * bits.shape[1])
    from PIL import Image
    im = Image.open(HERE_ + '/town.png'); s = Image.new('RGB', (1280, 336 * 2 + 8)); s.paste(im.crop((0, 0, 1280, 336)), (0, 0)); s.paste(im.crop((1280, 0, 2560, 336)), (0, 344)); s.save(HERE_ + '/town2.png')
