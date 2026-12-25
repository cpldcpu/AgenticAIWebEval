"""Planes: a twisting block for SLIVER's engine (its converter is used as it is, with room for 24 edges) -> gen/planes.bin, gen/planes_h.inc"""
import math, os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); G = D + '/../../gen'; sys.path.insert(0, D + '/../../../../../Latent_Plus4_onefile/02_sliver/source/art')
import shapes as S
S.OUT = os.environ.get('POUT', G); E = S.MAXE = 24; F = S.MAXF = 14; L = S.MAXL = 48
S.H = dict(H_EA=4, H_EB=4 + E, H_F1=4 + 2 * E, H_F2=4 + 3 * E, H_FCOL=4 + 4 * E, H_FS=4 + 4 * E + F, H_FL=4 + 4 * E + 2 * F, H_POS=4 + 4 * E + 2 * F + L)
HEIGHT, SCALE, KEYS, WIDE, MOVE, TILT = 1.5, *(lambda v: (float(v[0]), 94, float(v[1]), float(v[2]), .25))(os.environ.get('PL', os.environ.get('SZ', '45') + ',1.0,0').split(','))
FACES = [[0, 1, 2, 3], [7, 6, 5, 4]] + [f for i in range(4) for f in ([4 + i, (i + 1) % 4, i], [4 + i, 4 + (i + 1) % 4, (i + 1) % 4])]; COL = [3, 3] + [1, 2] * 4


def block(w, h, a=1., b=1.):                                                 # a square column, its upper end turned by w against the lower one
    c = lambda t, y, r: [[r * math.cos(t + i * math.pi / 2), y, r * math.sin(t + i * math.pi / 2)] for i in range(4)]; return np.array(c(-w / 2, -h, a) + c(w / 2, h, b))


def verts(f, r):
    e = S.ease; g = e(f / 70) * (1 - e((f - KEYS * 8 + 70) / 60)); thick = .04 + .96 * e((f - 30) / 170) * (1 - .92 * e((f - KEYS * 8 + 330) / 290)); u = f / 96.                                                            # a figure for each bar or two: plain, twisted, tapered, tall, flat
    w = .02 + .76 * e((u - 1) / 2.2); a = 1 - .6 * e((u - 3) / 1.8); h = HEIGHT + .2 * e((u - 3) / 2); q = WIDE
    P = block(w, h * g, a * q * thick, q * thick); t = r / 170; c, z = math.cos(t), math.sin(t); P = P @ np.array([[c, 0, z], [0, 1, 0], [-z, 0, c]]); P = P @ S.rot(0, 0, math.pi / 2 + TILT)              # about its own axis, then laid down
    return S.turn(P, .04 * math.sin(r / 80), .11 * math.sin(r / 105), .05 * math.sin(r / 64)) + [MOVE * math.sin(r / 95), 0, 0]


def check():                                                                 # every face looks outwards and no corner lies in front of one: only then are the hidden faces those that look away
    worst = 0
    for f in range(80, KEYS * 8 - 80, 5):
        P = verts(f, f * .7)
        for q in FACES: n = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]); n /= np.linalg.norm(n); assert n @ (P[q].mean(0) - P.mean(0)) > 0, ('inside out', f, q); worst = max(worst, ((P - P[q[0]]) @ n).max())
    print(f'planes: faces look outwards; furthest corner in front of a face {worst:.3f}'); assert worst < .02


if __name__ == '__main__':
    check()
    S.part('planes', KEYS, verts, FACES, scale=SCALE, col=COL, ramps=('sea', 'violet', 'fire'), limit=float(os.environ.get('LI', .92)), slow=.12, gain=float(os.environ.get('GN', .55)), amb=.2)
    open(G + '/planes_h.inc', 'w').write(''.join(f'{k} = {v}\n' for k, v in S.H.items()))
