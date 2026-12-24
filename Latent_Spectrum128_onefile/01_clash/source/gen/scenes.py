"""All scenes of CLASH. A scene is a function of the beat since it began and gives the picture that should be seen: 0 black, 1 red, 2 cyan, 3 white,
4 dark blue. Beats have 24 frames, bars four beats."""
import numpy as np
from stage import *
from figures import Shape, rot, Camera, screen
from text import caption, words

R, C = RED, CYAN


def pair(t, r, c, ra, ca, order='CR', extra=()):
    """both figures: poses, hands as (near, far); order: who is drawn first"""
    r.pose(t) if r else None; c.pose(t) if c else None; back_, front = [], []
    if r:
        n, f = ra(t); back_ += [(R.arm(f, R.sign, True), 1)] if f is not None else []; front += [(R.arm(n, R.sign), 1)]
    if c:
        n, f = ca(t); back_ += [(C.arm(f, C.sign, True), 2)] if f is not None else []; front += [(C.arm(n, C.sign), 2)]
    body = {'C': [(C.body(), 2)] if c else [], 'R': [(R.body(), 1)] if r else []}
    return reduce(back_ + body[order[0]] + body[order[1]] + front + [q for q in extra])


# --- red alone: 8 beats, then again
red_solo = Dancer(R, Feet(72, 86, (.5, 1, 104, .5, 5), (2, 0, 78, .5, 5), (2.4, 1, 88, .5, 4), (4.5, 1, 70, .6, 14, 34), (5.6, 1, 86, .6, 6), (6.4, 0, 72, .5, 5)),
                  x=Track((0, 79), (.6, 90), (1.6, 90), (2.4, 84), (3.9, 84), (4.5, 86), (5, 86), (5.8, 79)), k=Track((0, 1), (1.7, 1), (2.6, -1, .9), (5.8, -1), (7.4, 1, 1.4)),
                  lean=Track((0, .03), (.6, -.14), (1.6, -.14), (2.4, .0), (3.9, .0), (4.5, .34), (5, .34), (5.8, 0), (7.4, .03)), nod=Track((0, -.05), (.6, -.25), (1.6, -.25), (2.4, .05), (3.9, .05), (4.5, -.3), (5, -.3), (5.8, .1), (7.4, -.05)),
                  dip=Track((0, 0), (.6, 5), (1.6, 5), (2.4, 0), (3.9, 0), (4.5, 5), (5, 5), (5.8, 0)), flare=Track((0, 0), (1.7, 0), (2.2, .10), (3, .02), (5.8, 0), (6.6, .13), (7.6, 0)), breath=Track((0, 0)))
def red_hands(t):
    return (hands(t, (0, at(R, .06, -.27)), (.6, at(R, .12, .28), .6), (2.4, at(R, .02, .30), .8), (3.9, at(R, .02, .30)), (4.5, at(R, .24, .10), .6), (5, at(R, .24, .10)), (5.8, at(R, .06, -.12), .8), (6.8, at(R, .02, .29), .8), (7.8, at(R, .06, -.27), .8)),
            hands(t, (0, at(R, -.03, -.26)), (.6, at(R, -.17, -.20), .6), (2.4, at(R, -.10, -.21), .8), (3.9, at(R, -.10, -.21)), (4.5, at(R, -.24, .06), .6), (5, at(R, -.24, .06)), (5.8, at(R, -.10, -.21), .8), (7.8, at(R, -.03, -.26), .8)))
def red_alone(t): return pair(t % 8, red_solo, None, red_hands, None)

# --- cyan answers: 8 beats, then again; she stands and watches
red_still = Dancer(R, Feet(72, 86), x=Track((0, 79)), nod=Track((0, -.05)), breath=Track((0, 0)))
cyan_solo = Dancer(C, Feet(186, 172, (.5, 1, 160, .5, 9), (1.1, 1, 172, .4, 9), (1.6, 0, 198, .5, 6), (3, 0, 186, .5, 5), (4.4, 1, 176, .5, 5), (5, 1, 164, .35, 10), (5.5, 1, 176, .35, 10), (6, 1, 164, .35, 10), (6.9, 1, 172, .6, 5)),
                   x=Track((0, 179), (.5, 176), (1.6, 184), (3, 179), (7, 179)), k=Track((0, -1), (3, -1), (4.2, 0, 1), (6, 0), (7.2, -1, 1)), lean=Track((0, .03), (.6, .10), (1.1, .03), (1.8, -.12), (2.6, -.12), (3.2, .03)),
                   nod=Track((0, .05), (.6, .2), (1.1, .05), (1.8, -.2), (2.6, -.2), (3.2, .05)), dip=Track((0, 0), (.5, 3), (1.1, 0), (1.8, 6), (2.6, 6), (3.2, 0), (4.5, 2), (6, 2), (7, 0)), breath=Track((0, 0)))
def cyan_hands(t):
    return (hands(t, (0, at(C, .05, -.27)), (1.8, at(C, .26, .02), .7), (2.6, at(C, .26, .02)), (4, at(C, .16, -.17), 1), (6, at(C, .16, -.17)), (7.4, at(C, .05, -.27), 1)),
            hands(t, (0, at(C, -.03, -.27)), (1.8, at(C, -.20, .16), .7), (2.6, at(C, -.20, .16)), (4, at(C, -.16, -.17), 1), (6, at(C, -.16, -.17)), (7.4, at(C, -.03, -.27), 1)))
def still_hands(t): return at(R, .06, -.27)(), at(R, -.03, -.26)()
def cyan_answers(t): return pair(t % 8, red_still, cyan_solo, still_hands, cyan_hands)

# --- the touch: 16 beats
MEET = v(126, 66)
red_touch = Dancer(R, Feet(72, 86, (1, 1, 98, .8), (2, 0, 86, .8), (3, 1, 106, .8), (10.4, 1, 88, .5, 9), (11, 0, 70, .5, 8), (11.8, 1, 84, .6)), x=Track((0, 79), (1, 86), (2, 92), (3.2, 97), (6, 98), (8, 101), (10, 101), (10.7, 82), (12, 77)),
                   lean=Track((0, .03), (6, .04), (8, .10), (10, .10), (10.6, -.14), (12, -.02)), nod=Track((0, -.05), (6, 0), (8, .05), (10, .05), (10.6, -.1), (12.4, .32)), breath=Track((0, 0)))
cyan_touch = Dancer(C, Feet(186, 172, (1.5, 1, 160, .8), (2.5, 0, 174, .8), (3.5, 1, 150, .8), (10.4, 1, 170, .5, 9), (11, 0, 188, .5, 8), (11.8, 1, 174, .6)), k=Track((0, -1)), x=Track((0, 179), (1.5, 170), (2.5, 163), (3.7, 160), (6, 159), (8, 156), (10, 156), (10.7, 174), (12, 181)),
                    lean=Track((0, .03), (6, .04), (8, .09), (10, .09), (10.6, -.14), (12, -.02)), nod=Track((0, .05), (6, .08), (8, .12), (10, .12), (10.6, 0), (12.4, .34)), breath=Track((0, 0)))
def touch(t):
    rh = lambda t: (hands(t, (0, at(R, .06, -.27)), (6, at(R, .20, -.10), 2), (8, lambda: MEET + v(3, 0), 2), (10, lambda: MEET + v(3, 0)), (10.6, at(R, .14, -.02), .6), (12.4, at(R, .17, .02), 1.4)), at(R, -.03, -.26)())
    ch = lambda t: (hands(t, (0, at(C, .05, -.27)), (6, at(C, .20, -.08), 2), (8, lambda: MEET - v(3, 0), 2), (10, lambda: MEET - v(3, 0)), (10.6, at(C, .13, -.02), .6), (12.4, at(C, .16, .02), 1.4)), at(C, -.03, -.27)())
    img = pair(t, red_touch, cyan_touch, rh, ch)
    if t >= 10:                                         # what was in the shared cells keeps the other's colour for a while
        for f, col, h in ((R, 2, rh(t)[0]), (C, 1, ch(t)[0])):
            y, x = np.mgrid[0:192, 0:256]; near = (x - h[0] - f.k * 2) ** 2 + (y - h[1]) ** 2 < 11 ** 2
            if (t < 14.5 or int(t * 4) % 2) and t < 15.5: img[near & (img == 3 - col)] = col
    return img

# --- the close-up: 24 beats, one dot is four dots wide
def big_hand(tip, k, spread=0.):
    """a hand that points at tip, in dots of the enlarged picture (64 x 48)"""
    s = Shape(); z = 4; q = lambda x, y: (tip + v(-k * x, y)) * z
    s.bone(q(1.6, 0), q(9, .3), 1.5 * z, 1.8 * z, 2).bone(q(9, .3), q(17, 2), 1.8 * z, 2.6 * z, 4)
    for i, (dx, dy) in enumerate(((9.5, 3.4), (10.5, 6.2), (12, 8.6))): s.bone(q(17, 3 + i * 2), q(dx + 1, dy), 1.9 * z, 1.7 * z, 1.5).bone(q(dx + 1, dy), q(dx + 5, dy + 1.4), 1.7 * z, 1.4 * z, 1)
    s.bone(q(17, 2), q(19, 7), 4 * z, 4 * z, 5).bone(q(17, 6), q(24, 6), 5 * z, 4.2 * z, 5).bone(q(24, 6), q(50, 9), 4 * z, 5 * z, 5)
    s.bone(q(18, 0), q(11.5, -3.2 - spread), 2 * z, 1.5 * z, 4)
    return s.mask
def closeup(t):
    tr = Track((0, v(4, 20)), (3, v(25, 21), 3), (8, v(25, 21)), (12, v(29, 21), 2), (13, v(36, 21), 1), (20, v(36, 21)), (21.5, v(43, 21), 1.5))(t); tc = Track((0, v(90, 22)), (6, v(90, 22)), (10, v(43, 22), 4), (12, v(38, 22), 2), (13, v(29, 22), 1), (20, v(29, 22)), (21.5, v(22, 22), 1.5))(t)
    camera(); img = reduce([(big_hand(np.round(tr), 1), 1), (big_hand(np.round(tc), -1), 2)]); reduce.count = None; img = img[2::4, 2::4]             # one dot of the small picture
    # the colours of the small picture's cells, by the rule of the machine
    who = int(t * 1) % 2 if t >= 13 else None
    for y in range(6):
        for x in range(8):
            c = img[y * 8:y * 8 + 8, x * 8:x * 8 + 8]; n1, n2 = (c == 1).sum(), (c == 2).sum()
            if n1 and n2: c[c > 0] = (1 + who if who is not None else 1 if n1 >= n2 else 2)
    big = img.repeat(4, 0).repeat(4, 1); line = np.zeros_like(big, bool); line[::32] = True; line[:, ::32] = True; grid = np.clip((t - 3) * 40, 0, 32)
    big[line] = 0; big[176:] = 0
    if t >= 3:
        for y in range(22):                             # the lines are blue in cells of the screen that hold nothing else
            for x in range(int(grid)):
                if not big[y * 8:y * 8 + 8, x * 8:x * 8 + 8].any(): big[y * 8:y * 8 + 8, x * 8:x * 8 + 8][line[y * 8:y * 8 + 8, x * 8:x * 8 + 8]] = 4
    for a, b, s in ((.5, 4, '8 BY 8 DOTS ARE ONE CELL.'), (4, 8, 'A CELL HAS TWO COLOURS.'), (8, 13, 'BLACK IS ONE OF THEM.'), (13, 20, 'SO ONE OF US CHANGES.'), (20, 24, 'WE DANCE ANYWAY.')):
        if a <= t < b: caption(big, s)
    return big


# --- the couple: a hold, and steps together. c is the middle between them
def couple(keys, start, **more):
    """keys: (beat, middle, which foot of hers)"""
    c0 = start; rf = [c0 - 26, c0 - 10]; cf = [c0 + 10, c0 + 26]; r, c = [], []
    for t, m, foot, *a in keys:
        d = 1 if m > start else -1; air = a[0] if a else .8
        r.append((t, foot, m - 17 + 9 * d, air, 4)); c.append((t, 1 - foot, m + 17 + 9 * d, air, 4)); start = m
    return Feet(*rf, *r), Feet(*cf, *c)
def walk(c0, keys):
    fr, fc = couple(keys, c0); mid = Track((0, c0), *[(k[0] + .15, k[1], .9) for k in keys]); return fr, fc, mid


def hold_r(t): return C.back(.86, 13), at(R, .22, .02)()
def hold_c(t): return R.back(.58, 9), at(C, .20, -.02)()
STEPS = [(1, 84, 1, .9), (3, 100, 0, .9), (4, 113, 1, .7), (5, 126, 0, .7), (6.6, 142, 1, .9), (11, 128, 0, .9), (12, 114, 1, .7), (13, 100, 0, .7), (14.6, 84, 1, .9), (15.6, 72, 0, .8)]
fr, fc, mid = walk(72, STEPS)
fr.steps = sorted([s for s in fr.steps if s[0] < 8] + [(8.4, 0, 160, .7, 20, 40), (9.4, 0, 116, .7, 8)] + [s for s in fr.steps if s[0] > 10])
red_walk = Dancer(R, fr, x=lambda t: mid(t) - 17, lean=Track((0, .05), (6.6, .05), (8.4, -.06), (9, -.06), (9.6, .05)), nod=Track((0, .02), (8.4, -.2), (9, -.2), (9.6, .02)), breath=Track((0, 0)), dip=Track((0, 1), (3, 2), (6.8, 1)))
cyan_walk = Dancer(C, fc, k=Track((0, -1)), x=lambda t: mid(t) + 17, lean=Track((0, .07), (6.6, .07), (8.4, .14), (9, .14), (9.6, .07)), nod=Track((0, .14)), breath=Track((0, 0)), dip=Track((0, 1), (3, 3), (6.8, 2)))
def dance(t): return pair(t % 16, red_walk, cyan_walk, hold_r, hold_c)

# --- they part: 16 beats, at beat 8 the picture changes to a wide shot
red_part = Dancer(R, Feet(46, 62, (1.4, 0, 34, .8), (2.2, 1, 50, .8), (6.4, 0, 52, .7), (7, 1, 38, .6)), x=Track((0, 55), (2, 42), (6, 42), (7, 45)), k=Track((0, 1), (5.4, 1), (6.8, -1)), lean=Track((0, .05), (2, -.03), (6.8, .06)), nod=Track((0, .02), (3.6, .30), (5.4, .30), (6.8, .32)), breath=Track((0, 0)))
cyan_part = Dancer(C, Feet(82, 98, (1.4, 1, 124, .9), (2.2, 0, 108, .8), (3.4, 1, 150, .9), (4.2, 0, 138, .8), (6.4, 1, 134, .7), (7, 0, 150, .6)), x=Track((0, 89), (2.2, 116), (4.2, 144), (6, 144), (7, 142)), k=Track((0, -1), (5.4, -1), (6.8, 1)), lean=Track((0, .07), (2, -.02), (6.8, .07)), nod=Track((0, .14), (4.6, .3), (6.8, .34)), breath=Track((0, 0)))
far_r = Dancer(R, Feet(-46, -58), k=Track((0, -1)), x=Track((0, -52)), lean=Track((0, .06)), nod=Track((0, .32)), breath=Track((0, 0))); far_c = Dancer(C, Feet(300, 314), k=Track((0, 1)), x=Track((0, 306)), lean=Track((0, .07)), nod=Track((0, .34)), breath=Track((0, 0)))
def part(t):
    if t < 8:
        rh = lambda t: (hands(t, (0, lambda: C.back(.86, 13)), (1.6, at(R, .16, -.05), 1), (3, at(R, .06, -.27), 1)), at(R, -.03, -.26)() if t > 2 else at(R, .10, -.15)())
        ch = lambda t: (hands(t, (0, lambda: R.back(.58, 9)), (1.6, at(C, .2, -.05), 1), (3, at(C, .05, -.27), 1)), at(C, -.03, -.27)() if t > 2 else at(C, .10, -.15)())
        return pair(t, red_part, cyan_part, rh, ch)
    camera(128, 32, .5); img = pair(t, far_r, far_c, lambda t: (at(R, .05, -.27)(), None), lambda t: (at(C, .05, -.27)(), None)); camera()
    if t >= 10: caption(img, 'OR WE STAY APART.')
    return img

# --- the pose of the embrace, both alone and together
HOLD_R = Dancer(R, Feet(97, 113), x=Track((0, 114)), lean=Track((0, .17)), nod=Track((0, .22)), curl=Track((0, .22)), breath=Track((0, 0)), dip=Track((0, 2)))
HOLD_C = Dancer(C, Feet(152, 143), k=Track((0, -1)), x=Track((0, 146)), lean=Track((0, .11)), nod=Track((0, .22)), curl=Track((0, .2)), breath=Track((0, 0)), dip=Track((0, 2)))
def sway(t, a=1.): return a * np.sin(t * np.pi / 4)
def embrace(t, who='both', amount=0., open_=99.):
    s = sway(t) * amount; T = lambda a, b: Track((0, a), (open_, a), (open_ + 2, b, 1.5)); o = float(T(0, 1)(t)); w = sway(t - .6) * amount
    r = Dancer(R, Feet(97, 113, (open_ + 1, 0, 104, .8), (open_ + 1.8, 1, 120, .7)), x=lambda t: T(114, 113)(t) + 4 * s, lean=T(.17, .05), nod=T(.22, .02), curl=T(.22, .1), dip=T(2, 1), swing=lambda t: .3 * w, hair=lambda t: .5 * w, breath=Track((0, 0)))
    c = Dancer(C, Feet(152, 143, (open_ + 1, 0, 140, .8), (open_ + 1.8, 1, 156, .7)), k=Track((0, -1)), x=lambda t: T(146, 147)(t) + 4 * s, lean=T(.11, .07), nod=T(.22, .14), curl=T(.2, .1), dip=T(2, 1), swing=lambda t: .3 * w, breath=Track((0, 0)))
    r.pose(t); c.pose(t); st = 3 * sway(t - 1) * amount; L = []
    n1, n2 = mix(C.back(.40, 8) + v(0, -st), C.back(.86, 13), o), mix(R.back(.74, 11) + v(0, st), R.back(.58, 9), o)
    if who == 'both' and o > 0: L += [(R.arm(mix(at(R, .04, -.1)(), at(R, .22, .02)(), o), 1, True), 1), (C.arm(mix(at(C, .04, -.1)(), at(C, .20, -.02)(), o), -1, True), 2)]
    if who != 'red': L += [(C.body(), 2)]
    if who != 'cyan': L += [(R.body(), 1), (R.arm(n1, 1), 1)]
    if who != 'red': L += [(C.arm(n2, -1), 2)]
    return reduce(L)


# --- the turn under his arm: 16 beats, begins and ends in the hold at c = 72 + 40
HAND = Track((0, v(118, 52)), (1.6, v(118, 16)), (12, v(118, 16)), (13.4, v(118, 52)))
red_spin = Dancer(R, Feet(86, 102, (1.4, 0, 84, .8), (2.4, 1, 96, .6), (4, 0, 88, .5, 3), (6, 1, 94, .5, 3), (8, 0, 86, .5, 3), (10, 1, 98, .6), (13.2, 0, 86, .7), (14, 1, 102, .7)), x=Track((0, 95), (2, 90), (12, 90), (14, 95)),
                  k=Track((0, 1), (2, 1), (3, -1), (4, 1), (5, -1), (6, 1), (8, 1), (8.8, -1), (9.6, 1), (10.4, -1), (11.2, 1)), flare=Track((0, 0), (2, .02), (3, .15), (5.6, .17), (6.6, .03), (8, .03), (8.8, .15), (10.6, .17), (11.8, .0)),
                  lean=Track((0, .05), (2, 0), (6.4, -.08), (8, -.08), (8.6, 0), (11.4, -.06), (12.4, -.06), (14, .05)), nod=Track((0, .02), (2, -.05), (6.4, -.2), (8, -.2), (8.6, 0), (11.4, -.2), (12.4, -.2), (14, .02)), breath=Track((0, 0)))
cyan_spin = Dancer(C, Feet(122, 138, (1.6, 1, 150, .8), (2.4, 0, 136, .7), (13, 0, 122, .7), (14, 1, 138, .7)), k=Track((0, -1)), x=Track((0, 129), (2, 143), (12, 143), (14, 129)), lean=Track((0, .07), (2, -.02), (6.4, .06), (8, .06), (9, -.02), (12, .0), (14, .07)), nod=Track((0, .14), (2, .0), (12, .0), (14, .14)), breath=Track((0, 0)))
def spin(t):
    H = lambda: HAND(t)
    rh = lambda t: (hands(t, (0, lambda: C.back(.86, 13)), (1.6, H, 1), (12.4, H), (14, lambda: C.back(.86, 13), 1)), hands(t, (0, at(R, .22, .02)), (2, at(R, -.11, -.20), 1), (6.4, at(R, -.22, .04), .6), (8, at(R, -.22, .04)), (8.6, at(R, -.11, -.20), .6), (12, at(R, -.22, .04), .8), (14, at(R, .22, .02), 1.2)))
    ch = lambda t: (hands(t, (0, lambda: R.back(.58, 9)), (1.6, lambda: H() + v(3, 1), 1), (12.4, lambda: H() + v(3, 1)), (14, lambda: R.back(.58, 9), 1)), hands(t, (0, at(C, .20, -.02)), (2, at(C, -.13, -.20), 1), (12, at(C, -.13, -.20)), (14, at(C, .20, -.02), 1.2)))
    return pair(t, red_spin, cyan_spin, rh, ch)

# --- quick feet: 8 beats, then again
def kicks(t):
    t = t % 8
    fr = Feet(86, 102, (1, 1, 140, .6, 16, 30), (1.8, 1, 102, .6, 6), (2.8, 0, 58, .6, 10, 30), (3.6, 0, 86, .6, 6), (4.4, 1, 116, .35, 4), (4.8, 0, 100, .35, 4), (5.2, 1, 102, .35, 4), (5.6, 0, 86, .35, 4), (6.4, 1, 142, .5, 20, 44), (7.4, 1, 102, .7, 6))
    fc = Feet(122, 138, (1.6, 0, 100, .5, 8, 6), (2.4, 0, 122, .5, 4), (4.6, 1, 148, .35, 4), (5, 0, 134, .35, 4), (5.4, 1, 138, .35, 4), (5.8, 0, 122, .35, 4))
    m = Track((0, 112), (4, 112), (4.6, 122), (5, 122), (5.7, 112)); lean = Track((0, .05), (2.2, .05), (2.8, .16), (3.2, .16), (3.8, .05), (6, .05), (6.4, -.10), (6.8, -.10), (7.5, .05))
    r = Dancer(R, fr, x=lambda t: m(t) - 17, lean=lean, nod=Track((0, .02), (6, .02), (6.4, -.25), (6.8, -.25), (7.5, .02)), breath=Track((0, 0)), dip=Track((0, 1), (4, 1), (4.5, 4), (5.6, 4), (6.4, 1)))
    c = Dancer(C, fc, k=Track((0, -1)), x=lambda t: m(t) + 17, lean=Track((0, .07), (6, .07), (6.4, .16), (6.8, .16), (7.5, .07)), nod=Track((0, .14)), breath=Track((0, 0)), dip=Track((0, 1), (4, 1), (4.5, 5), (5.6, 5), (6.4, 3), (7.5, 1)))
    return pair(t, r, c, hold_r, hold_c)

# --- the dip: 16 beats. She leans back over his arm, one leg goes up
def dip(t):
    fr = Feet(86, 102, (1, 0, 104, .7), (2, 1, 118, .7), (4.6, 1, 168, .9, 14, 52), (10.8, 1, 122, .9, 6), (12.4, 0, 94, .8), (13.2, 1, 108, .8)); fc = Feet(122, 138, (1.4, 1, 172, .9), (2.4, 0, 126, .7), (11.6, 1, 156, .9), (12.8, 0, 132, .8))
    r = Dancer(R, fr, x=Track((0, 95), (2, 102), (4.6, 98), (9, 98), (11.2, 103)), lean=Track((0, .05), (2, .02), (4.8, -1.02, 2.4), (9, -1.02), (11.2, .02)), nod=Track((0, .02), (2, 0), (5, -.55), (9, -.55), (11.2, 0)), curl=Track((0, .1), (2, .1), (5, -.25), (9, -.25), (11.2, .1)), dip=Track((0, 1), (2, 1), (4.8, 22, 2.4), (9, 22), (11.2, 1)), hair=Track((0, 0), (5, 0)), breath=Track((0, 0)))
    c = Dancer(C, fc, k=Track((0, -1)), x=Track((0, 129), (2.4, 136), (4.8, 138, 2.4), (9, 138), (11.6, 140), (13, 141)), lean=Track((0, .07), (2, .07), (4.8, .46, 2.4), (9, .46), (11.2, .05)), nod=Track((0, .14), (2, .14), (4.8, .40, 2.4), (9, .40), (11.2, .12)), dip=Track((0, 1), (2, 2), (4.8, 15, 2.4), (9, 15), (11.4, 1)), breath=Track((0, 0)))
    rh = lambda t: (hands(t, (0, lambda: C.back(.86, 13)), (5, lambda: C.back(.80, 20), 2), (9, lambda: C.back(.80, 20)), (11.2, lambda: C.back(.86, 13), 2)), hands(t, (0, at(R, .22, .02)), (2.4, at(R, .1, .1)), (5.4, lambda: R.shoulder + v(-14, 34), 2.4), (9, lambda: R.shoulder + v(-14, 34)), (11.2, at(R, .10, -.20), 2)))
    ch = lambda t: (hands(t, (0, lambda: R.back(.58, 9)), (5, lambda: R.back(.62, 7), 2), (9, lambda: R.back(.62, 7)), (11.2, lambda: R.back(.58, 9), 2)), hands(t, (0, at(C, .20, -.02)), (5, lambda: R.hip + v(10, 8), 2), (9, lambda: R.hip + v(10, 8)), (11.2, at(C, .1, -.2), 2)))
    return pair(t, r, c, rh, ch, 'CR')

# --- the end: they step apart and keep each other's hand. Each has one cell of the other's colour
def end(t):
    fr = Feet(112, 126, (1.6, 0, 81, .9), (2.6, 1, 98, .8)); fc = Feet(150, 174, (1.6, 1, 172, .9), (2.6, 0, 156, .8))
    r = Dancer(R, fr, x=Track((0, 121), (2.6, 91, 2)), lean=Track((0, .02), (2.6, -.02)), nod=Track((0, 0), (2.6, -.10)), breath=Track((0, 0)))
    c = Dancer(C, fc, k=Track((0, -1)), x=Track((0, 159), (2.6, 162, 2)), lean=Track((0, .05), (2.6, -.02)), nod=Track((0, .12), (2.6, .10)), breath=Track((0, 0)))
    M = v(127, 76); rh = lambda t: (hands(t, (0, lambda: C.back(.86, 13)), (2.6, lambda: M, 2.4)), hands(t, (0, at(R, .10, -.20)), (2.6, at(R, -.03, -.26), 1.5)))
    ch = lambda t: (hands(t, (0, lambda: R.back(.58, 9)), (2.6, lambda: M, 2.4)), hands(t, (0, at(C, .1, -.2)), (2.6, at(C, -.03, -.27), 1.5)))
    img = pair(t, r, c, rh, ch)
    if t >= 4: img[56:64, 88:96] = 2; img[56:64, 160:168] = 1
    for a, b, s in ((5, 12, 'WE KEPT ONE CELL.'), (12, 17, 'CLASH'), (17, 22, 'LATENT, DECEMBER 2026'), (22, 27, 'CODE, MUSIC AND FIGURES:'), (27, 32, 'CLAUDE OPUS 5.6'), (32, 37, 'COMMISSIONED BY AZURE'), (37, 99, 'THANK YOU FOR WATCHING.')):
        if a <= t < b: caption(img, s)
    return img


# --- the title: large letters that stand still. Red comes from the left, cyan from the right, then they fight about the cells
def letters():
    s = Shape(); w = 14
    P = lambda x, *p: s.poly([(x + a, 56 + b) for a, b in p])
    P(12, (8, 0), (40, 0), (40, w), (w + 4, w), (w, w + 4), (w, 80 - w - 4), (w + 4, 80 - w), (40, 80 - w), (40, 80), (8, 80), (0, 72), (0, 8))                                         # C
    P(60, (0, 0), (w, 0), (w, 80 - w), (38, 80 - w), (38, 80), (0, 80))                                                                                                               # L
    P(102, (17, 0), (33, 0), (50, 80), (35, 80), (31.5, 63), (18.5, 63), (15, 80), (0, 80)); inner = Shape().poly([(102 + a, 56 + b) for a, b in ((25, 18), (29.6, 50), (20.4, 50))]).mask  # A
    P(158, (8, 0), (38, 0), (38, w), (w + 2, w), (w, w + 2), (w, 31), (w + 2, 33), (32, 33), (40, 41), (40, 72), (32, 80), (0, 80), (0, 80 - w), (24, 80 - w), (26, 78 - w), (26, 49), (24, 47), (8, 47), (0, 39), (0, 8))  # S
    P(206, (0, 0), (w, 0), (w, 32), (26, 32), (26, 0), (40, 0), (40, 80), (26, 80), (26, 46), (w, 46), (w, 80), (0, 80))                                                              # H
    return reduce([(s.mask & ~inner, 1)])
LETTERS = letters()
def title(t):
    img = LETTERS.copy(); col = np.arange(32)[None, :].repeat(24, 0); row = np.arange(24)[:, None]; rnd = np.random.RandomState(5).randint(0, 1000, (24, 32))
    rag = (rnd[:, 0:1] % 3) - 1; a = np.interp(t, (0, 4), (0, 16)) + rag; b = np.interp(t, (0, 4), (32, 16)) + rag; who = np.where(col < a, 1, np.where(col >= b, 2, 0))
    if t >= 5:                                          # each half beat the border between them runs somewhere else
        n = int(t * 2); w = np.random.RandomState(n).randint(-7, 8, 24)[:, None] * min(1, (t - 5) / 3); w = np.round((w + np.roll(w, 1)) / 1.5); who = np.where(col < 16 + w, 1, 2)
    if t >= 13: who = np.where(col < 16, 1, 2) if t < 14 else np.where((rnd % 100) < (t - 14) * 60, 0, np.where(col < 16, 1, 2))
    img = img * who.repeat(8, 0).repeat(8, 1); img = img.astype(np.uint8)
    if 6 <= t < 13.5: caption(img, 'A DANCE FOR TWO COLOURS')
    return img


def moved(scene, dx):
    def f(t): camera(128 - dx); img = scene(t); camera(); return img
    return f
