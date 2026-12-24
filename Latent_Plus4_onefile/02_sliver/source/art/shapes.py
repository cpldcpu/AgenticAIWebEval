"""SLIVER's solids. A part is a solid with up to 16 corners, 18 edges and 12 faces that moves for some seconds.
Stored are the corners on the screen every 8 frames, as steps per frame, the visible faces of every frame and three colours."""
import itertools, math, os, sys
import numpy as np
from scipy import ndimage as ndi
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen')
MAXE, MAXF, MAXL = 18, 12, 40
H = dict(H_EA=4, H_EB=4 + MAXE, H_F1=4 + 2 * MAXE, H_F2=4 + 3 * MAXE, H_FCOL=4 + 4 * MAXE, H_FS=4 + 4 * MAXE + MAXF, H_FL=4 + 4 * MAXE + 2 * MAXF, H_POS=4 + 4 * MAXE + 2 * MAXF + MAXL)
DIST = 6.


def rot(ax, ay, az):
    cx, sx, cy, sy, cz, sz = [g(a) for a in (ax, ay, az) for g in (math.cos, math.sin)]
    return np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


def ease(t):
    t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def ramp(name):
    """16 steps from dark to bright, as TED colours: luminance << 4 | hue"""
    R = dict(blue=[0x06, 0x0d, 0x16, 0x1d, 0x26, 0x2d, 0x36, 0x3d, 0x46, 0x4d, 0x56, 0x5d, 0x63, 0x6d, 0x73, 0x71],
             fire=[0x02, 0x12, 0x12, 0x22, 0x22, 0x32, 0x38, 0x38, 0x48, 0x48, 0x58, 0x57, 0x67, 0x67, 0x77, 0x71],
             green=[0x05, 0x05, 0x15, 0x15, 0x25, 0x25, 0x35, 0x35, 0x45, 0x4f, 0x5f, 0x5a, 0x6a, 0x6f, 0x77, 0x71],
             violet=[0x04, 0x0e, 0x14, 0x1e, 0x24, 0x2e, 0x34, 0x34, 0x44, 0x44, 0x54, 0x54, 0x64, 0x64, 0x74, 0x71],
             red=[0x02, 0x02, 0x12, 0x12, 0x22, 0x22, 0x32, 0x32, 0x42, 0x42, 0x52, 0x52, 0x62, 0x62, 0x72, 0x71],
             grey=[0x01, 0x01, 0x11, 0x11, 0x21, 0x21, 0x31, 0x31, 0x41, 0x41, 0x51, 0x51, 0x61, 0x61, 0x71, 0x71],
             sea=[0x06, 0x06, 0x16, 0x16, 0x26, 0x26, 0x33, 0x33, 0x43, 0x43, 0x53, 0x53, 0x63, 0x63, 0x73, 0x71])
    return R[name]


def cell(c):                                   # a colour for the attribute of a multicolour cell: only hues 0-7
    h = c & 15
    h = {8: 7, 9: 7, 10: 5, 11: 2, 12: 5, 13: 6, 14: 6, 15: 5}.get(h, h)
    return c & 0x70 | 8 | h


def colouring(faces, fixed=None):
    """three colours, neighbours differ"""
    if fixed: return fixed
    n = len(faces); E = [set(frozenset(p) for p in zip(f, f[1:] + f[:1])) for f in faces]
    nb = [[j for j in range(n) if j != i and E[i] & E[j]] for i in range(n)]
    c = [0] * n

    def go(i):
        if i == n: return True
        for k in sorted((1, 2, 3), key=lambda k: c[:i].count(k)):
            if all(c[j] != k for j in nb[i] if j < i):
                c[i] = k
                if go(i + 1): return True
        c[i] = 0; return False
    assert go(0), 'no three colours'
    return c


class Cost:
    """how long the program needs for a picture, in frames; the same steps as src/b_vec.s"""
    def __init__(s, edges, ef, col): s.edges, s.ef, s.col, s.old, s.vis = edges, ef, col, [{}, {}], [0, 0]

    def frame(s, pos, vis, par, keep=True):
        P = pos / 256.; cyc = 700 + 95 * len(P); chg = vis ^ s.vis[par]; old = s.old[par]; new = {}
        span = lambda a, b: 112 + 17 * np.abs((a >> 2) - (b >> 2))
        for e, (a, b) in enumerate(s.edges):
            v = 0
            for f in s.ef[e]: v ^= s.col[f] if vis >> f & 1 else 0
            if P[a, 1] > P[b, 1]: a, b = b, a
            y0, y1 = [int(math.ceil((P[i, 1] - .5 - par) / 2)) for i in (a, b)]; L = np.arange(y0, y1)
            x = (P[a, 0] + (2 * L + par + .5 - P[a, 1]) * (P[b, 0] - P[a, 0]) / max(P[b, 1] - P[a, 1], .01)).astype(int) if y1 > y0 else np.zeros(0, int)
            vo = old.get(e, (0,) * 5)[4]; new[e] = (y0, x, int(P[a, 0]), int(P[b, 0]), v); cyc += 90
            if not v and not vo and not chg: continue
            cyc += 430
            if not vo: cyc += 40 * len(L); continue
            o0, ox = old[e][:2]; o1 = o0 + len(ox); lo, hi = max(y0, o0), min(y1, o1)
            if hi > lo:
                n_, o_ = x[lo - y0:hi - y0], ox[lo - o0:hi - o0]; c = np.abs((n_ >> 2) - (o_ >> 2))
                cyc += np.where(n_ == o_, 29, np.where(c == 0, 98, np.where(c == 1, 122, 75 + span(n_, o_)))).sum()
            for xs, k0, ref in ((x, y0, None), (ox, o0, None)):
                k = np.arange(k0, k0 + len(xs)); m = (k < lo) | (k >= hi)
                if m.any(): q = np.where(k < lo, int(P[a, 0]), int(P[b, 0]))[m]; cyc += (45 + span(xs[m], q)).sum()
        for f in range(len(s.col)):
            if chg >> f & 1:
                l = [new[e] for e in range(len(s.edges)) if f in s.ef[e]]; n = sum(len(q[1]) for q in l); X = np.concatenate([q[1] for q in l])
                cyc += 150 + 80 * len(l) + n * 42 + n / 2 * (120 + 17 * (np.ptp(X) / 4 if n else 0) * .5)
        if keep: s.old[par], s.vis[par] = new, vis
        return float(cyc) / COSTUNIT


COSTUNIT = 20280.


def part(name, nkeys, verts, faces, scale=42., col=None, ramps=('blue',) * 3, light=(-.45, -.6, -.65), glass=False, flat=False, amb=.18, both=False, cx=64., cy=80., colours=None, loop=False, limit=.93, slow=.25, gain=1.):
    """verts(t) with t in frames -> n x 3; faces: lists of corners"""
    N = nkeys * 8
    faces = [list(f) for f in faces]; col = colouring(faces, col)
    holes = faces[1:] if loop else []
    if loop: faces, col = faces[:1], col[:1]
    around = [[f] + (holes if i == 0 else []) for i, f in enumerate(faces)]                     # a letter's hole belongs to its face
    lines = [[tuple(sorted(p)) for f in fs for p in zip(f, f[1:] + f[:1])] for fs in around]
    edges = sorted({e for l in lines for e in l}); ef = [[i for i, l in enumerate(lines) if e in l] for e in edges]
    assert len(edges) <= MAXE and len(faces) <= MAXF and all(len(x) <= 2 for x in ef), (len(edges), len(faces))

    def proj(P):
        k = DIST / (DIST + P[:, 2]); return np.c_[cx + .5 + P[:, 0] * k * scale / 2, cy + P[:, 1] * k * scale]
    two = verts.__code__.co_argcount == 2; vt = verts if two else lambda f, r: verts(f)                # f: time, r: time of the turning, which may slow down
    nv = len(vt(0, 0)); assert nv <= 16
    fix = lambda S: np.round(S * 256).astype(int)
    lim = lambda S: np.c_[np.clip(S[:, 0], 4, 123.9), np.clip(S[:, 1], 0, 159.4)]
    plan = None                                                          # first pass: how fast may it turn? then the same, smoothly
    PASSES = 12 if two else 1
    for go in range(PASSES):
        R = proj(vt(0, 0)); pos = fix(lim(R)); start = pos.copy(); over = 0; turned = 0.; speed = .6; cost = Cost(edges, ef, col); costs, speeds = [], []; behind = worst = 0.
        keys, bri, late = [], [], []
        allm = (1 << len(faces)) - 1
        vis = np.zeros(N, int); L = np.array(light) / np.linalg.norm(light)
        for k in range(nkeys):
            w = np.zeros((3, 2)); best = None

            def run(dr, keep=False):
                R = proj(vt(8 * k + 8, turned + 8 * dr)); d = np.round((fix(lim(R)) - pos) / 64).astype(int) * 8; q0 = pos; m, c = [], []
                for j in range(8):
                    q0 = q0 + d; f = 8 * k + j; bits = 0
                    for i, fa in enumerate(faces):
                        q = q0[fa] / 256.; a = (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum() / 2
                        if glass or both or a < 0: bits |= 1 << i
                    if f >= N - 2: bits = 0
                    m.append(bits); c.append(cost.frame(q0, bits, f & 1, keep) if f < N - 2 else 0)
                return dr, R, d, m, c
            import copy
            if plan is not None: tries = [float(np.interp(turned + 4 * speed, *plan))]
            else: tries = [min(1., max(slow, speed + x)) for x in (.25, .15, .07, 0, -.07, -.15, -.25, -.4)] if two else [1.]
            for dr in tries:
                saved = cost.old[:], cost.vis[:]; t = run(dr, True); after = cost.old, cost.vis; cost.old, cost.vis = saved
                b, m3 = behind, 0.                                          # a slow picture borrows time from the next ones
                for c in t[4]: b = max(0., b + c - limit); m3 = max(m3, b)
                if best is None or m3 < best[1] - .03: best = (t, m3, after, b)
                if m3 < .55 and b < .35: best = (t, m3, after, b); break
            (speed, R, d, m, c), _, (cost.old, cost.vis), behind = best; worst = max(worst, best[1]); late.append(best[1]); assert abs(d).max() < 1024, (name, k, 'too fast')
            turned += 8 * speed; mid = turned - 4 * speed; pos = pos + 8 * d; vis[8 * k:8 * k + 8] = m; costs += c; speeds.append(speed)
            over = max(over, 4 - R[:, 0].min(), -R[:, 1].min(), (R[:, 0] - 123.9).max(), (R[:, 1] - 159.4).max())
            P = vt(8 * k + 4, mid); C = P.mean(0)
            for i, fa in enumerate(faces):
                if not vis[min(8 * k + 4, N - 3)] >> i & 1: continue
                q = P[fa]; n = np.cross(q[1] - q[0], q[2] - q[0]); ln = np.linalg.norm(n)
                if ln < 1e-6: continue
                n /= ln; n = -n if n[2] > 0 and not glass else n
                b = amb + (1 - amb) * max(0, float(n @ L)); q2 = proj(P)[fa]
                a = abs((q2[:, 0] * np.roll(q2[:, 1], -1) - np.roll(q2[:, 0], -1) * q2[:, 1]).sum()) + 1e-3
                w[col[i] - 1] += (a * b, a)
            bri.append([w[c, 0] / w[c, 1] if w[c, 1] else (bri[-1][c] if bri else amb) for c in range(3)])
            keys.append(d)
        if go > 1 and worst < 1.5: break
        if two and 0 < go < PASSES - 1:                                          # where it falls behind it has to turn slower, a little earlier too
            at = np.cumsum([0] + [8 * q for q in speeds])[:-1] + 4 * np.array(speeds); g, q = plan; l = np.interp(g, at, ndi.maximum_filter1d(np.array(late), 5), right=0)
            plan = g, np.maximum(low, ndi.gaussian_filter1d(q * (1 - .1 * np.clip((l - 1) / 1.5, 0, 1)), 3, mode='nearest'))
        if two and go < 1:
            at = np.cumsum([0] + [8 * q for q in speeds])[:-1] + 4 * np.array(speeds); g = np.arange(0, turned + 400, 4.); q = np.interp(g, at, speeds)
            plan = g, ndi.gaussian_filter1d(ndi.minimum_filter1d(q, 5), 9, mode='nearest') * gain; low = plan[1] * .7
    out = bytearray([nv, len(edges), nkeys, 0])
    pad = lambda v, n: bytes(v) + bytes(n - len(v))
    out += pad([a for a, _ in edges], MAXE) + pad([b for _, b in edges], MAXE)
    out += pad([x[0] for x in ef], MAXE) + pad([x[1] if len(x) > 1 else 255 for x in ef], MAXE)
    out += pad([c * 0x55 for c in col], MAXF)
    fs, fl = [], []
    for i in range(len(faces)):
        l = [e for e in range(len(edges)) if i in ef[e]]; fs.append(len(fl)); fl += l[:-1] + [l[-1] | 128]
    out += pad(fs, MAXF) + pad(fl, MAXL)
    words = lambda a: b''.join(int(v & 0xffff).to_bytes(2, 'little') for v in a.ravel())
    out += words(start)
    for k in range(nkeys):
        c = list(colours(k, bri[k])) if colours else [ramp(ramps[i])[min(15, int(bri[k][i] * 16))] for i in range(3)]
        out += bytes(int(v) // 8 & 255 for v in keys[k].ravel()) + bytes(int(v) & 255 for v in vis[8 * k:8 * k + 8]) + bytes(int(v) >> 8 for v in vis[8 * k:8 * k + 8]) + bytes([c[0], c[1], cell(c[2])])
    assert len(out) <= 0x1100, (name, len(out))
    open(os.path.join(OUT, name + '.bin'), 'wb').write(out)
    np.save(os.path.join(OUT, name + '_cost.npy'), costs)
    print(f'{name}: {nv} corners, {len(edges)} edges, {len(faces)} faces, {N} frames, {len(out)} bytes, cost mean {np.mean(costs):.2f} max {max(costs):.2f} behind {worst:.2f} ({" ".join(f"{i}:{q:.1f}" for i, q in enumerate(late) if q > 1)}), pass {go}, turning {min(speeds):.2f}-{np.mean(speeds):.2f}-{max(speeds):.2f}' + (f', CLIPPED by {over:.1f}' if over > 0 else ''))


def orient(V, faces):
    """corners of convex faces in the order that gives a positive area when seen from the front (z towards the back)"""
    r = []
    c = V.mean(0)
    for f in faces:
        q = V[f]; n = np.cross(q[1] - q[0], q[2] - q[0])
        r.append(f if n @ (q.mean(0) - c) > 0 else f[::-1])
    # outward normal towards the viewer has z < 0; then x to the right, y down gives a positive area for ... checked by test
    return r


CUBE = np.array(list(itertools.product((-1, 1), repeat=3)), float)
CF = orient(CUBE, [[4, 5, 7, 6], [0, 1, 3, 2], [2, 3, 7, 6], [0, 1, 5, 4], [1, 3, 7, 5], [0, 2, 6, 4]])
PI2 = 2 * math.pi
turn = lambda P, a, b, c: P @ rot(PI2 * a, PI2 * b, PI2 * c).T


def between(shapes, f, each, move):
    """from one shape to the next: every `each` frames, the change takes `move` frames"""
    k = int(f // each); t = ease((f - k * each) / move)
    A = shapes[min(k, len(shapes) - 1)]; B = shapes[min(k + 1, len(shapes) - 1)]
    return A * (1 - t) + B * t


def kick(f, amount=.12):                                                 # a push on every beat of 20 frames
    return 1 + amount * max(0, 1 - (f % 20) / 10) ** 2


def part_sheet():
    # one sheet, seen from both sides, wanders over the title and shows it: letters 01 are black until the end
    Q = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], float)

    def v(f):
        a = ease(f / 60) * (1 - ease((f - 548) / 44)); P = Q * [.62 * a, 1.35 * min(1, f / 24) * (1 - ease((f - 556) / 36) * .97), 1]
        P = turn(P, .02 * math.sin(f / 50), f / 200, .03 * math.sin(f / 90)); return P + [1.05 * math.sin(PI2 * f / 320), 0, 0]

    def c(k, b):
        up = ramp('sea')[max(0, min(13, int((k - 58) * 1.2)))] if k >= 58 else 0
        return up, ramp('blue')[min(12, 3 + int(b[1] * 10))], cell(ramp('grey')[min(15, 6 + int(b[1] * 9))] if k < 68 else up)
    part('sheet', 74, v, [[0, 1, 2, 3]], scale=48, col=[2], both=True, colours=c)


def part_cube():
    part('cube', 79, lambda f, r: turn(CUBE * [1, ease(f / 50), ease((f - 44) / 100)] * (1 - ease((f - 560) / 66)), r / 700, r / 290 + .1, r / 600), CF, scale=38, ramps=('blue', 'blue', 'sea'))


def part_morph():
    top = lambda s: CUBE * np.where(CUBE[:, 1:2] < 0, [[s, 1, s]], [[1, 1, 1]])
    S = [CUBE * [.03, 1, .03], CUBE, top(.06) * [1.05, 1, 1.05], top(.5), CUBE * [1.15, .28, 1.15], CUBE * [.36, 1.35, .36], CUBE * [1.3, .7, .22], np.c_[CUBE[:, 0] + .6 * CUBE[:, 1], CUBE[:, 1] * .8, CUBE[:, 2] * .8], CUBE * [.02, .02, .02]]
    part('morph', 78, lambda f, r: turn(between(S, f + 40, 80, 40), .07 + .03 * math.sin(r / 60), r / 300, .02 * math.sin(r / 50)), CF, scale=36, ramps=('fire', 'red', 'fire'), limit=.88)


HEX = np.array([[math.cos(i * PI2 / 6), 0, math.sin(i * PI2 / 6)] for i in range(6)] + [[0, -1, 0], [0, 1, 0]])
HF = orient(HEX, [[i, (i + 1) % 6, 6] for i in range(6)] + [[i, (i + 1) % 6, 7] for i in range(6)])


def part_gem():
    def v(f, r):
        g = ease(f / 80) * (1 - ease((f - 540) / 78)); sq = 1
        P = HEX * [.92 / sq ** .5, 1.15 * sq, .92 / sq ** .5]
        return turn(P, .04 * math.sin(r / 60), r / 300, .05 * math.sin(r / 70)) * g + [.8 * math.sin(r / 90), .12 * math.sin(r / 40), 0]
    part('gem', 78, v, HF, scale=46, limit=.93, ramps=('green', 'green', 'sea'))


def part_glass():
    def c(k, b): return 0x36, 0x5d, cell(0x77)
    part('glass', 78, lambda f, r: turn(CUBE, r / 700, r / 420, r / 600) * ease(f / 80) * (1 - ease((f - 540) / 78)), CF, scale=40, col=[3, 3, 2, 2, 1, 1], colours=c)


TET = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float)
TF = orient(TET, [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]])


def part_star():
    F2 = TF + [[a + 4 for a in f] for f in orient(-TET, [list(f) for f in TF])]

    def v(f, r):
        g = ease(f / 80) * (1 - ease((f - 540) / 78)); d = .55 * (1 - ease((f - 130) / 140) + ease((f - 450) / 140))
        A = turn(TET, r / 600, r / 340, 0) * .92 * g; B = turn(-TET, -r / 560, r / 400, 0) * .92 * g
        return np.r_[A + [d, 0, 0], B - [d, 0, 0]]
    part('star', 78, v, F2, scale=38, col=[1, 2, 3, 2, 2, 3, 1, 3], ramps=('violet', 'red', 'violet'), limit=.87, gain=.9)


GLYPH = dict(L=[(-.7, -1), (-.2, -1), (-.2, .5), (.75, .5), (.6, 1), (-.7, 1)],
             A=[(-.25, -1), (.25, -1), (.85, 1), (.33, 1), (.2, .55), (-.2, .55), (-.33, 1), (-.85, 1), None, (0, -.45), (.12, .12), (-.12, .12)],
             T=[(-.8, -1), (.8, -1), (.68, -.5), (.27, -.5), (.27, 1), (-.27, 1), (-.27, -.5), (-.8, -.5)],
             E=[(-.65, -1), (.7, -1), (.58, -.55), (-.15, -.55), (-.15, -.22), (.45, -.22), (.45, .22), (-.15, .22), (-.15, .55), (.7, .55), (.58, 1), (-.65, 1)],
             N=[(-.75, -1), (-.3, -1), (.3, .15), (.3, -1), (.75, -1), (.75, 1), (.3, 1), (-.3, -.15), (-.3, 1), (-.75, 1)])


def part_board():
    # three strips woven: where two cross, their colours make the third one
    P = np.concatenate([np.array([(-1.15, .18, 0), (1.15, .18, 0), (1.15, .56, 0), (-1.15, .56, 0)]) @ rot(0, 0, i * PI2 / 3).T for i in range(3)])

    def v(f, r):
        g = ease(f / 110) * (1 - ease((f - 510) / 108))
        return turn(P * [1, max(.02, ease((f - 10) / 110)), 1], .13 * math.sin(r / 50 + .4), .13 * math.sin(r / 41), r / 420) * g
    c = lambda k, b: (0x53, 0x36, cell(0x57))
    part('board', 78, v, [[4 * i + j for j in range(4)] for i in range(3)], scale=46, col=[1, 2, 3], both=True, colours=c, limit=.83, slow=.12, gain=.72)


def part_ribbon():
    X = np.linspace(-1, 1, 5)

    def v(f, r):
        g = ease(f / 140) * (1 - ease((f - 500) / 118)); w = r / 13
        z = .42 * np.sin(X * 3.3 - w) * (.45 + .55 * (X + 1) / 2); x = X * 1.5 * g + .10 * np.sin(2 * (X * 3.3 - w)); y = .20 * np.sin(X * 2.2 - w * .8)
        P = np.r_[np.c_[x, y - .62 * g, z], np.c_[x + .1, y + .62 * g, z]]
        return turn(P, .05 * math.sin(r / 45), .10 * math.sin(r / 60), .05 * math.sin(r / 52))
    c = lambda k, b: (0x44, 0x24, cell(0x72))
    part('ribbon', 78, v, [[i, i + 1, i + 6, i + 5] for i in range(4)], scale=45, col=[1, 2, 3, 2], both=True, colours=c, limit=.82, slow=.12, gain=.8)


def part_letter(i, ch, frames):
    scale = dict(L=62, A=43, T=60, E=49, N=40)[ch]
    g = GLYPH[ch]; cut = g.index(None) if None in g else len(g); P = np.array([[x, y, 0] for x, y in [q for q in g if q]], float); n = len(P)
    loops = [list(range(cut))] + ([list(range(cut, n))] if cut < n else [])
    R = [('sea', 'blue'), ('fire', 'red'), ('green', 'green'), ('violet', 'violet'), ('blue', 'sea'), ('red', 'fire')][i]

    def v(f):
        a = ease(f / 42); z = ease((f - frames + 42) / 38)
        return turn(P * [1.2, 1, 1], .03 * math.sin(f / 20 + i), -.25 + .25 * a + f / dict(L=330, A=1000, T=360, E=560, N=1300)[ch] * (1 if i % 2 else -1) + .25 * z, .02 * math.sin(f / 17)) + [0, 0, 1.2 * (1 - a)]
    part(f'let{i}', frames // 8, v, loops, scale=scale, both=True, loop=True, col=[1] * len(loops), colours=lambda k, b: (ramp(R[0])[min(15, 3 + int(b[0] * 13))], 0, 8))


def part_last():
    def v(f, r):
        g = ease(f / 40) * (1 - ease((f - 600) / 32))
        return turn(HEX * [.8, 1.05, .8], .05 * math.sin(r / 50), r / 380, .05 * math.sin(r / 70)) * g + [1.05 * math.sin(PI2 * r / 320), .16 * math.sin(PI2 * r / 213), 0]
    part('last', 80, v, HF, scale=42, limit=.93, slow=.15, col=[3, 2] * 3 + [2, 3] * 3, colours=lambda k, b: (0x26, 0x46, cell(0x73)))


ORDER = ['sheet', 'cube', 'morph', 'gem', 'glass', 'star', 'let0', 'let1', 'let2', 'let3', 'let4', 'let5', 'last']
if __name__ == '__main__':
    from multiprocessing import Pool
    jobs = [(f, ()) for f in (part_gem, part_board, part_ribbon, part_star, part_cube, part_morph, part_glass, part_last, part_sheet)] + [(part_letter, (i, ch, 152)) for i, ch in enumerate('LATENT')]
    with Pool(6) as pool:
        for q in [pool.apply_async(f, a) for f, a in jobs if not sys.argv[1:] or f.__name__[5:] in sys.argv[1:]]: q.get()
    open(os.path.join(OUT, 'shapes.inc'), 'w').write(''.join(f'{k} = {v}\n' for k, v in H.items()))
