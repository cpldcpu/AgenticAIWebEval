"""Key poses and what lies between them. Times are in beats of the music (24 frames)."""
import numpy as np
from figures import Figure, camera, reduce, v, mix, GROUND

RED, CYAN = Figure(138, True), Figure(152, False)


def smooth(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def bump(x): x = np.clip(x, 0, 1); return np.sin(np.pi * x) ** 2


MOVE = .75


class Track:
    """values at times: Track((0, 5), (2, 8)) rests at 5 and moves to 8 in the last MOVE beats before beat 2; a third number is another duration.
    Dancers of a tango move fast and then stand still. The still moments also cost no memory."""
    def __init__(self, *keys): self.keys = keys
    def __call__(self, t):
        k = self.keys
        if t <= k[0][0]: return np.asarray(k[0][1], float)
        for (t0, a, *_), (t1, b, *m) in zip(k, k[1:]):
            if t < t1: s = max(t0, t1 - (m[0] if m else MOVE)); return mix(np.asarray(a, float), np.asarray(b, float), smooth((t - s) / (t1 - s)))
        return np.asarray(k[-1][1], float)


class Feet:
    """steps: (beat at which the foot lands, foot 0 or 1, x[, how long it is in the air, how high it is lifted, height at which it stays])"""
    def __init__(self, a, b, *steps): self.start, self.steps = ((a, 0.), (b, 0.)), sorted(steps)
    def __call__(self, t):
        out = []
        for i in range(2):
            x, up = self.start[i]
            for land, foot, to, *r in self.steps:
                if foot != i: continue
                air = min(r[0] if r else .65, .9 if len(r) > 1 else .65); high = r[1] if len(r) > 1 else 6; stay = r[2] if len(r) > 2 else 0.; f = (t - land + air) / air
                if f >= 1: x, up = to, stay
                elif f > 0: s = smooth(f); x, up = mix(x, to, s), mix(up, stay, s) + high * np.sin(np.pi * f) * (1 - .4 * f); break
                else: break
            out.append((x, up))
        return out


class Dancer:
    def __init__(self, fig, feet, **tracks): self.fig, self.feet, self.tracks = fig, feet, tracks
    def pose(self, t):
        T = self.tracks; g = lambda n, d=0.: float(T[n](t)) if n in T else d; f1, f2 = self.feet(t)
        breath = g('breath', 0.) * .5 * np.sin(t * np.pi / 2)
        vx = 0 if 'x' not in T else float(T['x'](t) - T['x'](t - .25)) / self.fig.h * 7       # cloth and hair stay behind the movement
        x = g('x', (f1[0] + f2[0]) / 2)
        p = dict(x=x, k=g('k', 1.), lean=g('lean', .03), nod=g('nod'), curl=g('curl', .1), tilt=g('tilt'), dip=g('dip') + breath, f1=f1, f2=f2, swing=g('swing') - 1.0 * np.clip(vx, -1.4, 1.4), hair=g('hair') + .6 * np.clip(vx, -1.4, 1.4), hem=x * .12, flare=g('flare'))
        return self.fig.pose(p)


def hands(t, *keys):
    """a hand that goes from place to place: (beat of arrival, function without arguments that gives the place[, how long it moves])"""
    pos = keys[0][1]()
    for (t0, a, *_), (t1, b, *m) in zip(keys, keys[1:]):
        s = max(t0, t1 - min(m[0] if m else MOVE, 1.) if not m or m[0] < 1.9 else t1 - m[0])
        if t >= t1: pos = b()
        elif t > s: return mix(a(), b(), smooth((t - s) / (t1 - s)))
        else: return a()
    return pos
def rest(f, front=.03): return lambda: f.hip + v(f.k * f.h * front, f.h * .09)
def at(f, x, y): return lambda: f.at(x, y)
def back(f, h, inside): return lambda: f.back(h, inside)
