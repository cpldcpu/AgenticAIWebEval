"""The scenes of light. Each scene gives for every frame how bright it is in 16 columns and 150 lines; for every line the best pattern of columns is chosen:
one stretch of the lit picture, or the lit picture with one stretch of the dark one. Four lines in turn have different thresholds, so half-light is a mixture
of lines from both pictures."""
import numpy as np
TOP, LINES, COLS = 8, 150, 16; LAMP = (96, 36); HORIZON = 104; TURN = 216; CHUNK = 108
KINDS = [(0, 0, 0)] + [(1, i, j) for i in range(15) for j in range(i + 2, 17)] + [(2, i, j) for i in range(2, 13) for j in range(i + 2, 15)]      # 1: lit from i to j, 2: lit except from i to j
PATTERN = np.array([[(k == 1 and i <= c < j) or (k == 2 and not i <= c < j) for c in range(COLS)] for k, i, j in KINDS])
ORDER = np.array([.12, .62, .37, .87]); Yl = np.arange(TOP, TOP + LINES); X = np.arange(COLS) * 16 + 8.; y = Yl[:, None] + .5; x = X[None, :]
TH = ORDER[Yl % 4][:, None]; SKY = (Yl < HORIZON)[:, None]
FIELD = 210.; RISE = (HORIZON - LAMP[1]) / FIELD


def codes(b):
    """150 x 16 brightness -> 150 pattern numbers"""
    d = b - TH; w = np.where(d > 0, 1, -1) * (np.minimum(abs(d), .5) + .05); s = w @ PATTERN.T.astype(float) - (np.arange(len(KINDS)) > 0) * .02; return s.argmax(1).astype(np.uint8)
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def beam(phi, t, width=1., power=1., glare_=1.):
    """the lamp turns. phi: 0 to the right, pi/2 towards the viewer, pi to the left"""
    u = (x - LAMP[0]) / FIELD; v = (HORIZON - y) / FIELD; d = np.array([np.cos(phi), 0, -np.sin(phi)]); lamp = np.array([0, RISE, 1.])
    ray = np.stack(np.broadcast_arrays(u, v, np.ones((1, 1))), -1); ray = ray / np.linalg.norm(ray, axis=-1, keepdims=True); best = np.zeros((LINES, COLS))
    for q in np.linspace(.02, 6, 200):                    # along the beam: how close does it come to the line of sight?
        p = lamp + d * q
        if p[2] < .03: break
        away = np.linalg.norm(np.cross(ray, p), axis=-1); w = (.012 + q * .115) * width
        best = np.maximum(best, np.clip(1.6 - 1.25 * (away / w) ** 2, 0, 1.4) / (1 + q * .22))
    glare = max(0, np.sin(phi)) ** 14 * glare_; r = np.hypot(u * FIELD, (v - RISE) * FIELD * .9)
    if glare > .002: best = np.maximum(best, np.clip(1.5 - r / (8 + 460 * glare), 0, 1.4))
    depth = np.where(SKY, 1, .30 / np.maximum(-v, .004)); px, pz = u * depth, depth - 1; da = np.abs((np.arctan2(-pz, px) - phi + np.pi) % (2 * np.pi) - np.pi)
    wob = .06 * np.sin(Yl * 1.9 + t * 7) + .05 * np.sin(Yl * .83 - t * 4); patch = np.clip(1.25 - ((da + wob[:, None]) / (.30 * width)) ** 2, 0, 1.2) / (1 + np.hypot(px, pz) * .25)
    return np.where(~SKY & (y > HORIZON + 2), np.maximum(best, patch), best) * power
def angle(f): return np.pi / 2 + 2 * np.pi * (f - 144) / TURN      # it looks at the viewer in frame 144, the first beat of the third bar
def halo(size, power): r = np.hypot(x - LAMP[0], (y - LAMP[1]) * .95); return np.clip(1.45 - r / max(size, 1e-3), 0, 1.4) * power if size > .5 else np.zeros((LINES, COLS))
def swell(t, height):
    """waves that come from the horizon; t from 0 to 1 is one period"""
    d = 60. / np.maximum(y - HORIZON, 1.5); w = np.sin(d * 2.3 + x * .021 + 2 * np.pi * t) + .55 * np.sin(d * 1.1 - x * .043 + 4 * np.pi * t); return np.where(SKY | (y < HORIZON + 3), 0, np.clip(w * .8 - 1.25 + height, 0, 1) * np.clip((y - HORIZON) / 14, .3, 1))
def level(t, amp=1.):
    """a surface with waves on it, in lines: 0 is empty, 1 is full"""
    return 164 - 176 * smooth(t) + amp * (9 * np.sin(x * .031 + t * 9) + 5 * np.sin(x * .055 - t * 14))
def noise(seed, n=64):
    rs = np.random.RandomState(seed); a = rs.uniform(0, 1, n); return lambda q: np.interp(np.asarray(q) % n, np.arange(n + 1), np.append(a, a[0]))


# ---- the films, each as a function that gives the brightness of frame f
def flood(f): return np.clip((y - level(f / 107)) / 9 + .5, 0, 1.2) if 0 < f < 107 else np.full((LINES, COLS), 1.2 * (f > 0))
def spark(f):                                            # 72 frames: the lamp catches; then 24 frames of lightning, then dark, then light
    if f < 72: n = [.0, .5, .0, .0, .7, .2, .0, .6, .9, .5, .8, 1.][min(f // 5, 11)]; return halo(6 + 26 * smooth(f / 60) * (1 + .06 * np.sin(f * .9)), n) if n else np.zeros((LINES, COLS))
    if f < 96:
        k = f - 72; p = 1.4 if k < 4 else .25 if k < 7 else 1.3 * (1 - (k - 7) / 17) ** 1.2; edge = np.random.RandomState(4).uniform(0, .35, (LINES, 1)); return p * np.where(SKY, 1.0 - edge * .3, .75 - edge) + (.2 if k < 4 else 0)
    return np.full((LINES, COLS), 1.2 * (f > 96))
def begin(f): return beam(angle(f), f / TURN * 2 * np.pi, power=smooth((f - 4) / 60), glare_=1) + halo(30, 1. - smooth(f / 50)) * (f < 50)
def turn(f): return beam(angle(f), f / TURN * 2 * np.pi)
def search(f):                                           # the lamp slows down, finds the ship, comes back a little and opens
    a0 = angle(70); a = a0 + .24 * np.sin(np.clip(f / 34, 0, 1) * np.pi * 1.08) if f < 34 else a0 + .24 * np.sin(np.pi * 1.08) + .05 * smooth((f - 36) / 40); g = smooth((f - 36) / 71); b = beam(a, f / 36 * np.pi, width=1 + .9 * g)
    e = 1.5 - np.hypot((x - 192) / 92, (y - 82) / 84) - (1 - g) * 1.6; return np.maximum(b, np.where(x > 120, np.clip(e * 1.3, 0, 1.3), 0)) if f >= 36 else b
def storm(f):
    rs = np.random.RandomState(f // 2); t = f / TURN; w = angle(f) + .05 * np.sin(2 * np.pi * t * 9) + .03 * np.sin(2 * np.pi * t * 23); b = beam(w, t * 2 * np.pi, width=.9, power=.72 + .28 * rs.uniform()); return np.maximum(b, swell(t * 6 % 1, .75))
def fog(f):
    t = f / 108; a = 2 * np.pi * t + np.pi / 2 + 2 * np.pi / 3; s = np.arctan2(LAMP[1] - y, x - LAMP[0]); r = np.hypot(x - LAMP[0], y - LAMP[1]); lobe = .5 + .5 * np.cos(np.where(x > LAMP[0], 0, np.pi) - a) * np.clip(abs(x - LAMP[0]) / 60, 0, 1)
    n1, n2 = noise(3), noise(9); band = .55 * n1(y * .22 + 64 * t) + .45 * n2(y * .5 - 64 * t + x * .02); return (1.25 * np.exp(-r / 70) * (.55 + .6 * lobe) + .42 * np.exp(-r / 220) * lobe) * (.45 + .9 * band)
def both(f):
    t = f / 108 * 2 * np.pi; return np.clip(.48 + .30 * np.sin(x * .026 + y * .035 - t) + .24 * np.sin(x * .045 - y * .02 + 2 * t) + .16 * np.sin(y * .09 + t), 0, 1.2)
def glimmer(f): return swell(f / 36 % 1, .42 if f < 36 else .85)                                                                                       # calm, then rough
def dawn(f):
    t = .10 + .90 * f / 323; t = t if f > 2 else 0; w = 4 * np.sin(x * .03 + f * .05) + 3 * np.sin(x * .052 - f * .034); up = (HORIZON - y + w) / 100; sky = 1.6 * smooth(t * 1.75) - up * 1.25 - .15 * (t < .02); sea = 1.55 * smooth(t * 1.6 - .12) - (y - HORIZON + w * .6) / 60; b = np.where(SKY, sky, sea)
    e = np.hypot((x - 192) / 84, (y - 78) / 66); size = 1.25 * (1 - smooth((t - .62) / .34)); b = np.where(e < size + .03 * np.sin(y * .7 + f * .1), b - 1.7 * smooth((size - e) * 5 + .4), b); return np.clip(b, 0, 1.2) if t < .985 else np.full((LINES, COLS), 1.2)
FILMS = {'flood': (flood, 0), 'spark': (spark, 0), 'begin1': (begin, 0), 'begin2': (begin, 108), 'turn1': (turn, 0), 'turn2': (turn, 108), 'search': (search, 0), 'storm1': (storm, 0), 'storm2': (storm, 108), 'fog': (fog, 0), 'both': (both, 0), 'glimmer': (glimmer, 0),
         'dawn1': (dawn, 0), 'dawn2': (dawn, 108), 'dawn3': (dawn, 216)}
SIZE = {'spark': 98, 'glimmer': 72}


def one(a): n, f = a; return codes(np.broadcast_to(FILMS[n][0](FILMS[n][1] + f), (LINES, COLS)))
def films():
    from multiprocessing import Pool
    jobs = [(n, f) for n in FILMS for f in range(SIZE.get(n, CHUNK))]
    with Pool() as p: got = p.map(one, jobs, 24)
    o = {}
    for (n, f), c in zip(jobs, got): o.setdefault(n, []).append(c)
    return {n: np.array(c, np.uint8) for n, c in o.items()}
def look(code, dark, light):
    """how a frame looks: the whole picture without the band of text"""
    img = dark.copy(); m = PATTERN[code].repeat(16, 1); img[TOP:TOP + LINES][m] = light[TOP:TOP + LINES][m]; return img


if __name__ == '__main__':
    import sys; from PIL import Image; from paint import screens
    pal = np.array([[(i >> 1 & 1), (i >> 2 & 1), i & 1] for i in range(8)]); pal = np.vstack([pal * 215, pal * 255]).astype(np.uint8); (_, A), (_, L) = screens(); F = films(); np.savez('/tmp/zx/films.npz', **F); rows = []
    for n, c in F.items(): rows.append(np.hstack([pal[look(c[i], A, L)][:160] for i in np.linspace(0, len(c) - 1, 7).astype(int)]))
    s = np.vstack(rows); Image.fromarray(s).save('/tmp/zx/films.png'); print(len(KINDS), 'patterns')
