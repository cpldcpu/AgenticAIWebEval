"""The light. For each world 28 steps; a step gives each kind of face (material, steepness) five numbers: c0, amp, amb, thr, hues.
value = max(0, c0 + amp * cos(face + view - sun) / 128); luminance = LV[amb + value]; hue: the lit one if value > thr"""
import math, numpy as np
from ted import LUM
from scenes import *
# time (0 noon ... 1 night), sun colour, sky light, height of the sun, its direction, windows
KEYS = [(0.0, (1.25, 1.12, 0.92), (0.3, 0.38, 0.55), 50, -50, 0),
        (0.35, (1.2, 0.95, 0.62), (0.26, 0.32, 0.52), 28, -70, 0),
        (0.5, (1.15, 0.52, 0.2), (0.22, 0.2, 0.42), 12, -84, 0.25),
        (0.62, (0.45, 0.16, 0.16), (0.13, 0.14, 0.36), 3, -92, 1),
        (0.75, (0.04, 0.05, 0.1), (0.055, 0.08, 0.24), 30, 40, 1),
        (1.0, (0.1, 0.13, 0.24), (0.045, 0.07, 0.2), 45, 40, 1)]
A0 = {1: (0.95, 0.97, 1.0), 2: (0.85, 0.52, 0.16), 3: (0.75, 0.13, 0.1), 4: (0.52, 0.5, 0.5), 5: (0.42, 0.22, 0.08), 6: (0.1, 0.5, 0.16), 7: (0.741, 0.7566, 0.78), 11: (0.55, 0.45, 0.36), 12: (0.18, 0.32, 0.8), 8: (0.0, 0.0, 0.0)}
# hue in the sun and in the shade: snow, ochre, red, stone, wood, fir, snow on the ground, path, water
DAY = {1: (1, 13), 2: (7, 9), 3: (2, 2), 4: (8, 9), 5: (9, 9), 6: (5, 5), 7: (1, 13), 11: (8, 9), 12: (13, 6)}
GOLD = {1: (8, 14), 2: (7, 9), 3: (2, 2), 4: (9, 11), 5: (9, 9), 6: (10, 12), 7: (8, 14), 11: (9, 9), 12: (3, 6)}
DUSK = {1: (11, 13), 2: (8, 9), 3: (2, 2), 4: (8, 4), 5: (9, 9), 6: (12, 12), 7: (4, 14), 11: (4, 4), 12: (14, 14)}
NIGHT = {1: (13, 13), 2: (9, 9), 3: (2, 2), 4: (4, 4), 5: (9, 9), 6: (12, 12), 7: (14, 14), 11: (14, 14), 12: (6, 6)}
W3 = np.array([.3, .59, .11])
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def level(y): return int(abs(LUM - min(1, max(0, y)) ** .62).argmin())
SC = 150.; COS = np.round(np.cos(np.arange(256) * 2 * math.pi / 256) * 127).astype(int); SQ = np.array([(x * x) // 512 for x in range(256)]); LV = np.array([level(v / SC) for v in range(256)])
ALB = dict(A0)
ALB.update({LEAF: (.3, .6, .2), GRASS: (.4, .6, .25), TIP: (.95, .97, 1.), POND: (.3, .5, .9), CONC: (.42, .46, .56), BRICK: (.60, .30, .22), ASPH: (.26, .27, .34), PLAST: (.80, .76, .62), DARK: (.24, .24, .30), KEYS_: (.85, .85, .85), LETTER: (.95, .75, .30), LSIDE: (.62, .20, .14), FLOOR: (.30, .24, .55), TOPS: (.50, .50, .55)})
ALB = {k: np.array(v, float) for k, v in ALB.items()}
HU = {LETTER: [(7, 9)] * 3 + [(8, 9)], LSIDE: [(2, 2)] * 4, FLOOR: [(6, 6)] * 3 + [(14, 14)], CONC: [(1, 13), (8, 14), (4, 14), (13, 6)], BRICK: [(2, 2), (8, 2), (2, 2), (2, 2)], ASPH: [(1, 1), (9, 14), (4, 14), (14, 14)], TOPS: [(1, 13), (8, 14), (11, 4), (4, 4)],
      PLAST: [(1, 9), (8, 9), (8, 9), (9, 9)], DARK: [(1, 6), (9, 6), (4, 6), (6, 6)], KEYS_: [(1, 1), (8, 11), (11, 13), (13, 13)]}
LAMP = {CONC: 11, BRICK: 8, ASPH: 4, TOPS: 11, LETTER: 7, LSIDE: 8, FLOOR: 4}   # hue in the light of the lantern, where it is not that of the golden hour
# the forest: hue and brightness by season: winter, spring, summer, autumn
SEAS = {LEAF: [((13, 6), (.62, .70, .85)), ((11, 4), (.85, .50, .60)), ((5, 12), (.16, .52, .14)), ((8, 2), (.80, .38, .10))], GRASS: [((1, 13), (.80, .82, .86)), ((15, 5), (.40, .72, .25)), ((10, 5), (.34, .56, .14)), ((7, 9), (.58, .42, .14))],
        TIP: [((1, 13), (.95, .97, 1.)), ((15, 5), (.4, .75, .3)), ((5, 5), (.25, .60, .2)), ((10, 12), (.3, .5, .2))], POND: [((3, 13), (.65, .85, .95)), ((13, 6), (.35, .55, .95)), ((14, 6), (.25, .45, .9)), ((6, 6), (.25, .32, .7))]}
def steps(w):
    S = lambda t, lamp=0., dim=1., **k: dict(t=t, lamp=lamp, dim=dim, **k); lampup = [S(1., b) for b in (.3, .55, .8, 1.)]; out_ = [S(1., 0., q) for q in (.6, .35, .12, 0.)]
    if w == 1: return [S(i / 19.) for i in range(20)] + lampup + out_
    if w == 2: return [S(.10 + .90 * i / 18.) for i in range(19)] + [S(.1, flash=1)] + lampup + out_
    if w == 3: return [S(1., i=i) for i in range(20)] + [S(1., b, i=20 + j) for j, b in enumerate((.3, .55, .8, 1.))] + [S(1., 0., q, i=24 + j) for j, q in enumerate((.6, .35, .12, 0.))]
    if w == 4: se = [0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 0]; return [S(.08 + .22 * (i % 4 == 3) * 0 + .02 * abs(i - 8), s=se[i], j=i) for i in range(16)] + [S(t, s=0) for t in (.42, .58, .72, 1.)] + [S(1., b, s=0) for b in (.3, .55, .8, 1.)] + [S(1., 0., q, s=0) for q in (.6, .35, .12, 0.)]
    if w == 5: return [S(.30 + .70 * i / 19.) for i in range(20)] + lampup + out_
    if w == 6: return [S(1.) for i in range(28)]
    return [S(1., 0., 0.)] + [S(1., b, tx=0) for b in (.12, .25, .40, .60, .80, 1.)] + [S(1., 1., tx=q) for q in (1, 2, 3, 4)] + [S(1., 1., 0., tx=0)] * 9 + [S(1., 1., tx=0, flat=1)] + [S(1., 1., tx=q) for q in (1, 3, 4)] + [S(1., 1., 0.)] * 4
def emis(w, m, st, win):
    """hue, luminance"""
    d = st['dim']; i = st.get('i', 0)
    if d == 0: return 0, 0
    if m >= TEX: return TEXCOL[m - TEX] & 15, TEXCOL[m - TEX] >> 4 if d == 1 else max(0, (TEXCOL[m - TEX] >> 4) - int(4 * (1 - d) + .99))
    if m == TEXT: return (13, [0, 2, 4, 5, 6][st.get('tx', 0)]) if st.get('tx', 0) else (0, 0)
    if m == LED: return 2, 4 if (int(st['t'] * 19) % 3) else 2
    if m in (WA, WB, WC, NEON):
        r = np.random.default_rng(7)
        if m == NEON: h = [(11, 5), (3, 5), (2, 4), (7, 6)][(i // 2) % 4]; return h if d > .2 else (h[0], 1)
        on = [(WA, 0b11101111001111110111), (WB, 0b01111100111011111101), (WC, 0b10110111111101101111)]; b = dict(on)[m] >> (i % 20) & 1
        return ((7, 6) if m != WB else (8, 5)) if b and d > .2 else (6, 1)
    if st.get('flash'): return 7, 7
    return (8, 1) if d < .2 else (6, 1) if win < .15 else (7, 4) if win < .6 else (7, 6)
def phase(t): return 0 if t < .28 else 1 if t < .54 else 2 if t < .70 else 3
def kinds(s):
    k = {}; K = [k.setdefault((int(s.MAT[c]), round(float(s.NOR[c][1]), 1)), len(k)) for c in range(s.NC)]; assert len(k) <= 12, len(k); return list(k), K
TEXCOL = []
def table(w, s):
    TEXCOL[:] = getattr(s, 'texcol', []); ks, K = kinds(s); T = []
    for st in steps(w):
        t, lamp, dim = st['t'], st['lamp'], st['dim']; i = max(j for j in range(len(KEYS) - 1) if KEYS[j][0] <= t + 1e-9); a, b = KEYS[i], KEYS[i + 1]; f = min(1, (t - a[0]) / (b[0] - a[0])); sun, sky = np.array(mix(a[1], b[1], f)), np.array(mix(a[2], b[2], f)); h = math.radians(a[3] + (b[3] - a[3]) * f); az = a[4] + (b[4] - a[4]) * f; win = a[5] + (b[5] - a[5]) * f
        if lamp: sun = sun * (1 - lamp) + np.array((1., .72, .36)) * lamp; h = h * (1 - lamp) + .42 * lamp
        if w in (0, 7): az = -58.; h = .30; sun = np.array((1.25, 1., .6)) * lamp + 1e-3
        if w == 2 and not lamp and t < .5: sun = sun * .8                                          # a grey day
        if w == 3 and not lamp: sky = sky * 1.35
        out = [int(round(az * 256 / 360)) & 255]; g = dim * (.60 if t < .28 else .80 if t < .7 or lamp else 1.25); p = phase(t)
        for m, ny in ks:
            if m == 0 or dim == 0: out.append((0, 0, 0, 255, 0)); continue
            if m in EMIT: hu, lv = emis(w, m, st, win); out.append((0, 0, int(np.where(LV == lv)[0][0]), 255, hu * 17)); continue
            alb = ALB[m]; hp = HU[m] if m in HU else [q[m] for q in (DAY, GOLD, DUSK, NIGHT)] if m in DAY else None
            if m in SEAS:
                q = [((st['s'], 1.),)][0][0][0]; (hl, hs), alb = SEAS[m][q]; alb = np.array(alb); hl2 = hl
                if p == 3 or (p == 2): hl, hs = {LEAF: (13, 6), GRASS: (14, 14), TIP: (13, 13), POND: (6, 6)}[m] if p == 3 else {LEAF: (11, 13), GRASS: (4, 14), TIP: (11, 13), POND: (14, 14)}[m]
                if p == 1: hl, hs = {LEAF: (8, 13), GRASS: (8, 14), TIP: (8, 14), POND: (3, 13)}[m]
                hg = {LEAF: 8, GRASS: 9, TIP: 8, POND: 3}[m]
            else: hl, hs = hp[p]; hg = LAMP.get(m, hp[1][0])
            if st.get('flat'): out.append((0, 0, int(np.where(LV == FLAT[m] >> 4)[0][0]), 255, (FLAT[m] & 15) * 17)); continue
            if st.get('flash'): out.append((0, 0, min(255, int(float(alb @ W3) * 150 + 45)), 255, 1 * 17 if m not in (RED, WATER) else {RED: 2, WATER: 3}[m] * 17)); continue
            r = math.sqrt(max(0, 1 - ny * ny)); s0 = float((alb * sun) @ W3) * g * SC; am = float((alb * sky * (.75 + .25 * ny)) @ W3) * g * SC; th = .55 * float(sky @ W3) / float(sun @ W3) * s0
            c0 = int(round(s0 * ny * math.sin(h))); out.append((c0, min(127, int(round(s0 * r * math.cos(h)))), int(round(am)), int(min(255, max(0, th))), (hg if lamp else hl) * 16 + hs)); assert 0 <= c0 and c0 + out[-1][1] < 256
        T.append(out)
    assert len(T) == 28; return T, K
def mul(a, c): s = abs(c); p = int(SQ[a + s]) - int(SQ[abs(a - s)]); return -p if c < 0 else p
def dirs(s): return np.round(np.arctan2(s.NOR[:, 0], s.NOR[:, 2]) * 256 / (2 * math.pi)).astype(int) & 255
def classcols(s, TK, view, step, orbit, rot=1):
    """what the program computes for each class as stored"""
    LT, K = TK; m = view > 24; az = (LT[step][0] + orbit) & 255; o = np.zeros(s.NC, int); va = (view * 256 // 48) & 255 if rot else 0; NT = dirs(s)
    for c in range(1, s.NC):
        c0, amp, amb, thr, hu = LT[step][1 + K[c]]; v = max(0, c0 + mul(amp, int(COS[((-NT[c] if m else NT[c]) + va - az) & 255]))); o[c] = int(LV[min(255, amb + v)]) * 16 + (hu >> 4 if v > thr else hu & 15)
    o[(o & 15) == 0] = 0; return o
