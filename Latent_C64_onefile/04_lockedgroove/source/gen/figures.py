"""The little people, drawn as limbs (capsules) at any angle and rasterised to 21 x 21 dots.

Local axes: y points away from the middle of the record (up for the figure), x along the groove.
"""
import math
import numpy as np

SS = 8                                          # supersampling
N = 21


def ease(a, b, t):
    if isinstance(a, tuple):
        return tuple(ease(p, q, t) for p, q in zip(a, b))
    return a + (b - a) * t


# joints of the jump, squatting and in the air; the way back is the same way
DOWN = dict(head=(0, 4.0), neck=(0, 1.3), hip=(0, -4.6), kneeL=(-4.4, -5.0), kneeR=(4.4, -5.0), footL=(-3.0, -10), footR=(3.0, -10),
            elbL=(-4.8, -1.6), elbR=(4.8, -1.6), handL=(-6.4, -5.0), handR=(6.4, -5.0))
MID = dict(head=(0, 6.2), neck=(0, 3.4), hip=(0, -3.0), kneeL=(-2.4, -6.0), kneeR=(2.4, -6.0), footL=(-3.2, -10), footR=(3.2, -10),
           elbL=(-5.4, 3.0), elbR=(5.4, 3.0), handL=(-8.2, 4.0), handR=(8.2, 4.0))
UP = dict(head=(0, 7.6), neck=(0, 4.8), hip=(0, -1.2), kneeL=(-3.6, -3.6), kneeR=(3.6, -3.6), footL=(-6.6, -7.0), footR=(6.6, -7.0),
          elbL=(-4.4, 7.0), elbR=(4.4, 7.0), handL=(-7.0, 10.4), handR=(7.0, 10.4))


def jump(p, steps=10):
    """pose p of 0 (down, on the beat) .. steps (up)"""
    t = p / steps
    t = math.sin(t * math.pi / 2)               # leaves the ground fast, hangs in the air
    return {k: ease(DOWN[k], MID[k], t * 2) if t < .5 else ease(MID[k], UP[k], t * 2 - 1) for k in DOWN}


def run(p, steps=10):
    """one step of a runner: after `steps` poses left and right have changed places, which a silhouette does not show"""
    out = {}
    a = p / steps * math.pi
    bob = 1.0 * math.sin(2 * a + .6)
    lean = 1.8
    hip = (-.6, -2.2 + bob * .6)
    neck = (hip[0] + lean, 4.2 + bob * .6)
    out.update(hip=hip, neck=neck, head=(neck[0] + 1.0, neck[1] + 3.0))
    for side, ph in (("L", a), ("R", a + math.pi)):
        th = .15 + .95 * math.cos(ph)           # thigh, forward positive
        bend = .35 + 1.25 * max(0, math.sin(ph + math.pi)) ** .8        # the knee folds while the leg swings forward
        k = (hip[0] + 4.4 * math.sin(th), hip[1] - 4.4 * math.cos(th))
        f = (k[0] + 4.8 * math.sin(th - bend), k[1] - 4.8 * math.cos(th - bend))
        out["knee" + side], out["foot" + side] = k, f
        ar = -.95 * math.cos(ph)
        e = (neck[0] + 3.3 * math.sin(ar - .1), neck[1] - .8 - 3.3 * math.cos(ar - .1))
        h = (e[0] + 3.2 * math.sin(ar + 1.35), e[1] - 3.2 * math.cos(ar + 1.35))
        out["elb" + side], out["hand" + side] = e, h
    return out


LIMBS = [("neck", "hip", 1.75, 1.45), ("hip", "kneeL", 1.35, 1.15), ("kneeL", "footL", 1.15, .95), ("hip", "kneeR", 1.35, 1.15), ("kneeR", "footR", 1.15, .95),
         ("neck", "elbL", 1.0, .9), ("elbL", "handL", .9, .85), ("neck", "elbR", 1.0, .9), ("elbR", "handR", .9, .85)]


def raster(j, angle, level=.5):
    """angle: clockwise from "up on the screen", in degrees. Returns a 21 x 21 bool array"""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    g = (np.arange(N * SS) + .5) / SS - N / 2
    X, Y = np.meshgrid(g, -g)                   # screen x right, y up
    x, y = X * c - Y * s, X * s + Y * c         # into the figure's axes
    m = (x - j["head"][0]) ** 2 + (y - j["head"][1]) ** 2 < 2.55 ** 2
    for a, b, wa, wb in LIMBS:
        (ax, ay), (bx, by) = j[a], j[b]
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        w = wa + (wb - wa) * t
        m |= (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2 < w * w
    return m.reshape(N, SS, N, SS).mean((1, 3)) > level
