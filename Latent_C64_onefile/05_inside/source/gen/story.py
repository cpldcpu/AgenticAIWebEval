"""The walk: rooms, light, texts, and a script of steps that is walked through once here so that no step goes into a wall."""
import math
import numpy as np
import song
from world import MAPS, JUMP, RELENT, LOOP
S = 26                                                       # normal pace: 26/256 of a square per step, 25 steps per second
# ---- a corner: from 2 squares before it to 2 squares behind it, the eyes a little ahead of the feet
def corner(R=1.5, E=2.0):
    pts = [(-E, 0.)] + [((1 - f) ** 2 * -R, f * f * R) for f in np.linspace(0, 1, 80)] + [(0., E)]; pts = np.array(pts); L = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; n = int(round(L[-1] * 256 / S))
    P = np.round(np.array([[np.interp(k * L[-1] / n, L, pts[:, i]) for i in (0, 1)] for k in range(n + 1)]) * 256).astype(int)
    e = lambda f: f * f * (3 - 2 * f); A = np.array([round(256 * e(min(1, k / n / .92))) for k in range(n + 1)]); return np.diff(P[:, 0]), np.diff(P[:, 1]), np.diff(A)
CAL, CAC, CAA = corner(); CN = len(CAL); TN = 24
TA = np.diff([round(256 * (k / TN) ** 2 * (3 - 2 * k / TN)) for k in range(TN + 1)])
# ---- light: middle and light colour of the walls, ceiling from the top, floor from the bottom: (colour, blocks of 8 lines)
def ramp(L):
    Y = [c for c, n in L for _ in range(n)]; assert len(Y) == 13, len(Y); return Y
def pal(mid, light, ceil, floor):
    Y = ramp(ceil) + ramp(floor)[::-1]; X = [0] * 26
    for i in range(26): X[i] = Y[i + 1] if i < 25 and Y[i + 1] != Y[i] else Y[i - 1] if i and Y[i - 1] != Y[i] else Y[i]   # one line of the next colour before, one of the old after the change
    assert light < 8; return X + Y + [mid, light]
PALS = [pal(14, 3, [(3, 1), (14, 2), (4, 2), (6, 8)], [(15, 1), (12, 2), (11, 10)]),                     # 0 cold stone
        pal(8, 7, [(10, 1), (8, 1), (2, 3), (9, 8)], [(7, 1), (10, 1), (8, 2), (9, 9)]),                 # 1 portraits
        pal(5, 7, [(15, 1), (12, 2), (11, 10)], [(7, 1), (13, 1), (5, 3), (11, 8)]),                      # 2 books
        pal(10, 7, [(14, 1), (4, 3), (6, 9)], [(7, 1), (10, 2), (4, 3), (6, 7)]),                        # 3 violet
        pal(12, 7, [(15, 1), (12, 2), (11, 10)], [(10, 1), (8, 1), (2, 3), (9, 8)]),            # 4 corridor
        pal(12, 1, [(14, 1), (4, 2), (6, 10)], [(12, 1), (11, 3), (6, 9)]),                      # 5 night corridor
        pal(5, 7, [(14, 1), (6, 12)], [(10, 1), (8, 2), (9, 10)])]                                         # 6 the way out
CHAIN = {0: [0], 1: [1, 3, 3, 6, 0], 2: [2, 9, 0], 3: [3, 3, 6, 6, 0], 4: [4, 6, 0], 5: [5, 2, 6, 0], 6: [6, 0], 7: [7, 7, 2, 2, 0], 8: [8, 9, 0], 9: [9, 0], 10: [10, 8, 2, 9, 0], 11: [11, 0], 12: [12, 11, 0], 13: [13, 5, 11, 0], 14: [14, 14, 6, 0], 15: [15, 12, 11, 0]}
DIM = [CHAIN[c][math.ceil(k * (len(CHAIN[c]) - 1) / 7)] for k in range(8) for c in range(16)]
# ---- scenes: map, textures (stone portrait books paper door mirror outside), palettes by quarter, x, y, heading
SCENES = [(0, (0, 1, 2), (0, 1, 3, 2), 2.5, 6.5, 0), (1, (3, 1, 4), (1, 3, 4, 4), 2.5, 4.0, 0), (1, (3, 5, 255), (5, 5, 5, 5), 6.5, 15.0, 0), (1, (3, 4, 6), (6, 6, 6, 6), 1.5, 9.5, 0)]
TEXTS = []
class Walk:
    def __init__(s): s.b = []; s.steps = 0; s.J = JUMP.copy(); s.log = []
    def text(s, t=None):
        if t is None: s.b += [7, 255]; return
        assert len(t) <= 24, t; t = t.center(24)
        if t not in TEXTS: TEXTS.append(t)
        s.b += [7, TEXTS.index(t)]; s.log.append((s.steps, t.strip()))
    def door(s, i, v): s.b += [8, i, v]; s.J[i] = v
    def light(s, on): s.b += [9, 0 if on else 7]
    def scene(s, i): s.b += [10, i]; s.m, _, _, x, y, q = SCENES[i]; s.x = int(x * 256); s.y = int(y * 256); s.q = q; s.J = JUMP.copy(); s.log.append((s.steps, f'scene {i}'))
    def figure(s, on): s.b += [11, on]
    def move(s, al, ac):
        dx, dy = [(al, ac), (-ac, al), (-al, -ac), (ac, -al)][s.q]; X = s.x + dx
        if X >> 8 != s.x >> 8:
            p = (s.y >> 8) * 16 + (X >> 8 & 15); v = int(MAPS[s.m][p])
            if v >= 0x80 and (v < 0xC0) == (dx > 0): p = p + int(s.J[v & 0x7F]) & 255; X = (p & 15) * 256 + (X & 255); s.y = (p >> 4) * 256 + (s.y & 255)
        s.x = X; s.y += dy; v = int(MAPS[s.m][(s.y >> 8) * 16 + (s.x >> 8)]); s.steps += 1
        assert v == 0 or v >= 0x80, f'step {s.steps}: in the wall at {s.x / 256:.2f} {s.y / 256:.2f}'
    def go(s, d, pace=S):
        """d squares straight on"""
        D = round(d * 256); n = max(1, round(D / pace)); a = D // n; r = D - a * n
        for k, sp in ((r, a + 1), (n - r, a)):
            while k: q = min(k, 255); s.b += [1, q, sp]; k -= q; [s.move(sp, 0) for _ in range(q)]
    def corner(s, d='r'):
        s.b += [2 if d == 'r' else 3]; g = 1 if d == 'r' else -1
        for a, c in zip(CAL, CAC): s.move(int(a), g * int(c))
        s.q = s.q + g & 3
    def turn(s, d='r', n=1):
        for _ in range(n): s.b += [4 if d == 'r' else 5]; s.q = s.q + (1 if d == 'r' else -1) & 3; s.steps += TN
    def wait(s, sec): n = round(sec * 25); s.b += [6, n]; s.steps += n; assert n < 256
    def play(s, name): s.b += [12, 255 if name is None else song.SEC[name]]
    def stop(s): s.b += [13]
    def tempo(s, n): s.b += [14, n]
    def loud(s, v): s.b += [15, v]
def tell():
    w = Walk()
    def side(k, say={}):
        """one side of the pillar: 42 steps on average, as long as a bar"""
        if k in say: w.text(say[k])
        d, n = ((1.0, 11), (.5, 6), (1.0, 10), (.5, 5))[k]; D = int(d * 256); a = D // n; r = D - a * n
        if r: w.b += [1, r, a + 1]; [w.move(a + 1, 0) for _ in range(r)]
        w.b += [1, n - r, a]; [w.move(a, 0) for _ in range(n - r)]; w.corner('l')
    def lap(say={}): [side(k, say) for k in range(4)]
    w.scene(0); w.wait(.6); w.play('title'); w.text('INSIDE'); w.wait(84 / 25); w.text(); w.light(1); w.wait(27 / 25); w.go(1.5)
    n = w.steps; w.play('ring'); lap({0: 'WALK AROUND THE PILLAR.', 2: None}); print('one lap:', w.steps - n, 'steps, four bars:', 4 * 12 * 7 / 2)
    lap({0: 'FOUR TURNS. BACK AGAIN?', 2: 'NO.', 3: None}); lap({0: 'ONE PILLAR.', 1: None, 2: 'HOW MANY ROOMS?'}); lap({0: None, 1: 'FOUR.', 3: None})
    side(0, {0: 'THIS IS THE FIRST AGAIN.'}); side(1); w.text(); w.light(0); w.go(.8); w.play(None); w.wait(.6)
    w.scene(1); w.play('there'); w.light(1); w.text('A SHORT CORRIDOR.'); w.wait(.6); w.go(3); w.go(5.5); w.text(); w.go(1.5); w.turn('r', 2); w.text('AND BACK.'); w.wait(.5)
    w.play('climb'); w.go(2.5 + 6); w.text(); w.go(8.5); w.door(69, RELENT); w.text('IT WAS SHORTER BEFORE.'); w.go(5.5); w.text(); w.go(3); w.text('MUCH SHORTER.'); w.go(3); w.play('home'); w.go(1.2); w.light(0); w.go(.8); w.text(); w.wait(1)
    w.scene(2); w.figure(1); w.play('follow'); w.light(1); w.wait(1); w.text('SOMEBODY IS HERE.'); w.go(4, 20); w.text('YOU FOLLOW.'); w.go(6); w.tempo(5); w.text('FASTER.'); w.go(9, 40); w.stop(); w.text('YOU STOP.'); w.go(.5, 16); w.wait(2.4); w.text(); w.play('alone'); w.wait(.6)
    w.text('DO NOT TURN AROUND.'); w.wait(2.2); w.text(); w.turn('r', 2); w.wait(.6); w.play('you'); w.wait(.6); w.text('IT IS YOU.'); w.wait(5); w.light(0); w.text(); w.wait(1.2); w.play(None)
    w.figure(0); w.scene(3); w.play('light'); w.light(1); w.wait(1.2); w.go(4, 22); w.text('A LIGHT.'); w.go(4, 28); w.text(); w.go(3.9, 34); w.play('outside'); w.text('OUTSIDE.'); w.wait(5); w.light(0); w.text(); w.loud(0); w.wait(2.4)
    w.play(None); w.scene(0); w.loud(15); w.play('title'); w.text('LATENT 2026'); w.wait(84 / 25); w.text('NOW YOU.  PORT 2.'); w.light(1); w.wait(84 / 25); w.play('ring'); w.b += [0]; return w
