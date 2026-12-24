"""The movement of the prototype: hesitation, one step, the embrace, swaying. frame(t) -> 192 x 256 dots with 0, 1, 2."""
import numpy as np
from figures import Figure, reduce, v, mix, GROUND

RED, CYAN = Figure(+1, 138, True), Figure(-1, 152, False)


LOOP = 4.0; OM = 2 * np.pi / LOOP


def ease(t, a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def bump(t, a, b): x = np.clip((t - a) / (b - a), 0, 1); return np.sin(np.pi * x) ** 2


def state(t):
    look = ease(t, .4, 1.3); go = ease(t, 1.5, 3.0); go2 = ease(t, 1.9, 3.3); arms = ease(t, 2.0, 3.5); hold = ease(t, 3.0, 4.3); melt = ease(t, 3.6, 5.0)
    sway = np.sin((t - 4.6) * OM) * ease(t, 4.6, 6.2); breath = np.sin(t * 2 * OM)
    # red comes the longer way
    rx = 82 + 29 * go + 3.0 * melt + 4.2 * sway; cx = 170 - 23 * go2 - 1.0 * melt + 4.2 * sway
    red = dict(x=rx, lean=.02 + .05 * look + .10 * bump(t, 1.4, 2.9) + .10 * hold + .02 * sway, nod=.26 * (1 - look) - .10 * look + .34 * melt + .03 * sway, curl=.10 + .12 * melt, dip=.5 * breath * (1 - go) + 2.0 * bump(t, 1.5, 3.0) + 1.0 * melt,
               f1=(74 + 29 * ease(t, 2.2, 3.2), 7 * bump(t, 2.2, 3.2)), f2=(88 + 31 * ease(t, 1.5, 2.4), 7 * bump(t, 1.5, 2.4)),
               swing=-.9 * bump(t, 1.6, 3.1) + .55 * bump(t, 3.0, 3.9) - .25 * bump(t, 3.8, 4.5) + .30 * np.sin((t - 5.0) * OM) * ease(t, 4.6, 6.2), hair=1.1 * bump(t, 1.6, 3.1) - .7 * bump(t, 3.0, 4.0) + .5 * np.sin((t - 5.0) * OM) * ease(t, 4.6, 6.2), hem=t * OM)
    cyan = dict(x=cx, lean=.0 + .04 * look + .07 * bump(t, 1.9, 3.2) + .07 * hold - .02 * sway, nod=.16 * (1 - look) + .05 + .13 * melt - .03 * sway, curl=.10 + .10 * melt, dip=.5 * np.sin(t * OM + 1) * (1 - go) + 1.5 * bump(t, 1.9, 3.3) + 1.5 * melt,
                f1=(178 - 24 * ease(t, 2.5, 3.5), 7 * bump(t, 2.5, 3.5)), f2=(166 - 22 * ease(t, 1.9, 2.8), 7 * bump(t, 1.9, 2.8)),
                swing=.8 * bump(t, 2.0, 3.4) - .4 * bump(t, 3.3, 4.2) + .3 * np.sin((t - 5.0) * OM) * ease(t, 4.6, 6.2))
    return red, cyan, dict(arms=arms, hold=hold, melt=melt, sway=sway, look=look, t=t)


def layers(t):
    red, cyan, m = state(t); R, C = RED.pose(red), CYAN.pose(cyan); a, h = m['arms'], m['hold']
    # hands: hanging, then reaching out, then on the other's back
    def hand(fig, other, up, on, late=0., rise=1.):
        rest = fig.hip + v(fig.k * 4 + 1.0 * np.sin(m['t'] * OM), fig.h * .09); reach = fig.shoulder + v(fig.k * fig.h * .25, -fig.h * up)
        a2, h2 = ease(m['t'], 2.0 + late, 3.3 + late), ease(m['t'], 2.9 + late, 4.2 + late)
        lift = v(-fig.k * fig.h * .02, -fig.h * .05) * rise * np.sin(np.pi * h2)
        return mix(mix(rest, reach, a2), on, h2) + lift
    stroke = 3.0 * np.sin((t - 5.2) * OM) * ease(t, 5.0, 6.5)
    r1 = hand(R, C, -.05, C.back(.34, 8) + v(0, -stroke)); r2 = hand(R, C, .02, C.back(.90, 14), .15)
    c1 = hand(C, R, -.10, R.back(.74, 11) + v(0, stroke), .15, -.7); c2 = hand(C, R, -.12, R.back(.25, 16), .2, -1.)
    return [(R.arm(r2, +1, True), 1), (C.arm(c2, -1, True), 2), (C.body(), 2), (R.body(), 1), (R.arm(r1, +1), 1), (C.arm(c1, -1), 2)]


def frame(t): return reduce(layers(t))


if __name__ == '__main__':
    from PIL import Image; import sys
    pal = np.array([[0, 0, 0], [255, 0, 0], [0, 255, 255]], np.uint8); ts = [float(x) for x in sys.argv[2].split(',')]; n = int(sys.argv[3])
    s = np.vstack([np.hstack([pal[frame(t)][20:184, 40:216] for t in ts[i:i + n]]) for i in range(0, len(ts), n)]); Image.fromarray(s).resize((s.shape[1] * 2, s.shape[0] * 2), 0).save(sys.argv[1])
