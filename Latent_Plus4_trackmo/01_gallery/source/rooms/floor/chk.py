"""watch: 0040:32 (the room's zero page)"""
import numpy as np, play
g = play.setup(); L = play.store(g); X0, Y0 = 32, 59
def compare(a, w, n):
    best = (0,)
    for d in (0, -1, 1):
        t = w[0] + d; k = 0
        for r in range(6):
            tt = t + 256 * r
            if tt < 0: continue
            c = n(play.codes(g, L, tt, play.LP[tt & 255])); e = (a[Y0:Y0 + play.N, X0:X0 + 320] == c)[:, 8:310].mean(); best = max(best, (round(100 * e, 3), tt))
    return best
