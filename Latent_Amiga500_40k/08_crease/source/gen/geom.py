"""Paper geometry for CREASE: the folded-ribbon alphabet, the crane and the kaleidocycle.
Everything is computed from a few coordinates; nothing here is drawn by hand or by an image model."""
import math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

# ---- the alphabet: strokes on a 4 x 6 grid. A stroke is one strip of paper, folded at each corner.
STROKES = {
    'A': [[(0, 6), (2, 0), (4, 6)], [(0.9, 4.2), (3.1, 4.2)]],
    'B': [[(0, 3), (3.4, 3), (3.4, 6), (0, 6), (0, 0), (2.8, 0), (2.8, 3)]],
    'C': [[(4, 0), (0, 0), (0, 6), (4, 6)]],
    'D': [[(0, 6), (0, 0), (3.8, 1.6), (3.8, 4.4), (0, 6)]],
    'E': [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3.2, 3)]],
    'F': [[(4, 0), (0, 0), (0, 6.5)], [(0, 3), (3.2, 3)]],
    'G': [[(4, 0), (0, 0), (0, 6), (4, 6), (4, 3.2), (2, 3.2)]],
    'H': [[(0, -.5), (0, 6.5)], [(4, -.5), (4, 6.5)], [(0, 3), (4, 3)]],
    'I': [[(2, -.5), (2, 6.5)]],
    'K': [[(0, -.5), (0, 6.5)], [(4, -.3), (0.6, 3), (4, 6.3)]],
    'L': [[(0, -.5), (0, 6), (4, 6)]],
    'M': [[(0, 6.5), (0, 0), (2, 3.6), (4, 0), (4, 6.5)]],
    'N': [[(0, 6.5), (0, 0), (4, 6), (4, -.5)]],
    'O': [[(0, 0), (4, 0), (4, 6), (0, 6), (0, 0)]],
    'P': [[(0, 6.5), (0, 0), (4, 0), (4, 3.4), (0, 3.4)]],
    'R': [[(0, 6.5), (0, 0), (4, 0), (4, 3.2), (0.8, 3.2), (4, 6.3)]],
    'S': [[(4, 0), (0, 0), (0, 3), (4, 3), (4, 6), (0, 6)]],
    'T': [[(-.2, 0), (4.2, 0)], [(2, 0), (2, 6.5)]],
    'U': [[(0, -.5), (0, 6), (4, 6), (4, -.5)]],
    'V': [[(0, -.4), (2, 6), (4, -.4)]],
    'W': [[(0, -.5), (0.6, 6), (2, 2.6), (3.4, 6), (4, -.5)]],
    'X': [[(0, -.3), (4, 6.3)], [(4, -.3), (0, 6.3)]],
    'Y': [[(0, -.3), (2, 3), (4, -.3)], [(2, 3), (2, 6.5)]],
    'Z': [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    '0': [[(0, 0), (4, 0), (4, 6), (0, 6), (0, 0)]],
    '2': [[(0, 0), (4, 0), (4, 3), (0, 3), (0, 6), (4, 6)]],
    '4': [[(0, -.5), (0, 3.6), (4, 3.6)], [(3, 1.5), (3, 6.5)]],
    '5': [[(4, 0), (0, 0), (0, 3), (4, 3), (4, 6), (0, 6)]],
    '6': [[(4, 0), (0, 0), (0, 6), (4, 6), (4, 3), (0, 3)]],
    '8': [[(0, 3), (0, 0), (4, 0), (4, 6), (0, 6), (0, 3), (4, 3)]],
    '.': [[(1.4, 6), (2.6, 6)]],
    '-': [[(0.6, 3), (3.4, 3)]],
}


def unit(v):
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n)


def cut(p, d, h, line_p, line_d):
    """The two points where the strip through p along d (half width h) meets a line."""
    n = (-d[1], d[0])
    out = []
    for s in (-h, h):
        a = (p[0] + n[0] * s, p[1] + n[1] * s)
        den = d[0] * line_d[1] - d[1] * line_d[0]
        t = ((line_p[0] - a[0]) * line_d[1] - (line_p[1] - a[1]) * line_d[0]) / den
        out.append((a[0] + d[0] * t, a[1] + d[1] * t))
    return out


def mirror(q, a, b):
    d = unit((b[0] - a[0], b[1] - a[1]))
    v = (q[0] - a[0], q[1] - a[1])
    k = v[0] * d[0] + v[1] * d[1]
    return (a[0] + 2 * d[0] * k - v[0], a[1] + 2 * d[1] * k - v[1])


def ribbon(ch, unitx, unity, h):
    """Segments of a letter: (final quad, quad folded back over its crease, side 0/1, step)."""
    out = []
    for si, st in enumerate(STROKES[ch]):
        pts = [(x * unitx, y * unity) for x, y in st]
        ds = [unit((b[0] - a[0], b[1] - a[1])) for a, b in zip(pts, pts[1:])]
        lines = [(pts[0], (-ds[0][1], ds[0][0]))]
        for i in range(1, len(ds)):
            lines.append((pts[i], unit((ds[i - 1][0] + ds[i][0], ds[i - 1][1] + ds[i][1]))))
        lines.append((pts[-1], (-ds[-1][1], ds[-1][0])))
        for i, d in enumerate(ds):
            a = cut(pts[i], d, h, *lines[i])
            b = cut(pts[i], d, h, *lines[i + 1])
            quad = [a[0], a[1], b[1], b[0]]
            back = [mirror(q, a[0], a[1]) for q in quad]
            out.append((quad, back, i & 1, si + i))
    return out


# ---- solids: faces (vertices, colour) -> what is visible, as loops per bitplane
def visible_planes(faces, planes, minarea=1.5):
    """faces: (2D polygon, depth, colour), larger depth = nearer. Returns loops for each plane."""
    front = None
    seen = []
    for poly, _, col in sorted(faces, key=lambda f: -f[1]):
        p = Polygon(poly).buffer(0)
        if p.is_empty:
            continue
        v = p if front is None else p.difference(front)
        if v.area > 0.2:
            seen.append((v, col))
        front = p if front is None else front.union(p)
    out = []
    for b in range(planes):
        u = unary_union([v.buffer(0.02) for v, c in seen if c >> b & 1])
        loops = []
        for g in (u.geoms if isinstance(u, MultiPolygon) else [u]):
            if g.is_empty or g.geom_type != 'Polygon' or g.area < minarea:
                continue
            for r in [g.exterior, *g.interiors]:
                q = Polygon(r).simplify(0.45)
                if q.is_empty or q.area < minarea:
                    continue
                pts = [(round(x), round(y)) for x, y in list(q.exterior.coords)[:-1]]
                pts = [p for i, p in enumerate(pts) if p != pts[i - 1]]
                if len(pts) >= 3:
                    loops.append(pts)
        out.append(loops)
    return out, seen


def crane(phase, yaw, pitch, roll, size):
    """The origami crane: phase 0..1 of the wing beat. Returns faces for visible_planes().
    Colours 1-4: the paper's front, lit; 5-7: its coloured back (under the wings)."""
    f = math.sin(2 * math.pi * phase)
    lag = math.sin(2 * math.pi * (phase - 0.13))
    a1, a2 = 0.30 + 0.62 * f, 0.30 + 0.78 * lag
    V = {
        'front': (.52, 0, -.02), 'back': (-.52, 0, -.02), 'keel': (0, 0, -.48), 'hump': (0, 0, .30),
        'nl': (.10, .13, .04), 'nr': (.10, -.13, .04), 'neck': (.46, 0, -.16), 'head': (1.12, 0, .74),
        'beak': (1.42, 0, .46), 'cheek': (.99, 0, .56),
        'tl': (-.10, .13, .04), 'tr': (-.10, -.13, .04), 'rump': (-.46, 0, -.16), 'tail': (-1.28, 0, .80),
    }
    for s, k in ((1, 'l'), (-1, 'r')):
        y1, z1 = 1.0 * math.cos(a1), 1.0 * math.sin(a1)
        y2, z2 = y1 + 1.0 * math.cos(a2), z1 + 1.0 * math.sin(a2)
        V['f0' + k] = (.44, s * .06, .02); V['b0' + k] = (-.44, s * .06, .02); V['m0' + k] = (0, s * .06, .16)
        V['f1' + k] = (.30, s * y1, z1); V['b1' + k] = (-.40, s * y1, z1); V['m1' + k] = (-.04, s * y1, z1 + .10)
        V['t' + k * 2] = (-.18, s * y2, z2)
    F = []
    body = lambda *n: F.append((n, 'body'))
    wing = lambda *n: F.append((n, 'wing'))
    for k, n, t in (('l', 'nl', 'tl'), ('r', 'nr', 'tr')):
        body('front', 'keel', n); body('back', 'keel', t); body('keel', n, t)
        body('front', 'hump', n); body('back', 'hump', t); body('hump', n, t)
        body('neck', 'head', n); body('rump', 'tail', t)
        body('head', 'beak', 'cheek')
        wing('f0' + k, 'f1' + k, 'm1' + k, 'm0' + k); wing('b0' + k, 'b1' + k, 'm1' + k, 'm0' + k)
        wing('f1' + k, 't' + k * 2, 'm1' + k); wing('b1' + k, 't' + k * 2, 'm1' + k)
    cy, sy, cp, sp, cr, sr = (g(a) for a in (yaw, pitch, roll) for g in (math.cos, math.sin))
    def rot(v):
        x, y, z = v
        y, z = y * cr - z * sr, y * sr + z * cr             # roll about the flight axis
        x, y = x * cy - y * sy, x * sy + y * cy             # yaw
        y, z = y * cp - z * sp, y * sp + z * cp             # pitch towards the viewer
        return np.array((x, y, z))                          # view along -y: screen x = x, y = -z, depth = -y
    P = {k: rot(v) for k, v in V.items()}
    light = np.array((-.45, -.62, .75)); light /= np.linalg.norm(light)
    out = []
    for names, kind in F:
        q = [P[n] for n in names]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        n = n / (np.linalg.norm(n) + 1e-9)
        up = rot((0, 0, 1))
        if n @ up < 0:
            n = -n                                          # n: the paper's upper side
        facing = n @ np.array((0, -1, 0)) > 0               # do we see the upper side?
        lit = abs(n @ light) if kind == 'body' else (n @ light if facing else -(n @ light))
        if kind == 'wing' and not facing:
            c = 5 + min(2, max(0, int((lit + .45) * 2.6)))
        else:
            c = 1 + min(3, max(0, int((lit + .12) * 3.6)))
        depth = np.mean([-p[1] for p in q])
        out.append(([(p[0] * size, -p[2] * size) for p in q], depth, c))
    return out


def kaleido_hinges(alpha):
    """Six hinges of the symmetric ring at turning angle alpha: (centre, direction) each."""
    ue = (math.cos(alpha), math.sin(alpha))
    n = math.hypot(2 * math.sin(alpha), math.cos(alpha))
    uo = (2 * math.sin(alpha) / n, -math.cos(alpha) / n)      # so that u_e . u_o = 0 at 60 degrees
    te = ue[1] / ue[0]; to = uo[1] / uo[0]
    re, ro, z = 4 / 3 * (te - to / 2), 4 / 3 * (te / 2 - to), 1.0
    if re < 0:
        re, ro, z = -re, -ro, -z
    s = 1 / math.sqrt((ro / 2 - re) ** 2 + .75 * ro * ro + z * z)
    H = []
    for k in range(6):
        r, zz, u = ((re, -z / 2, ue) if k % 2 == 0 else (ro, z / 2, uo))
        a = math.radians(60 * k); c, si = math.cos(a), math.sin(a)
        H.append((np.array((r * c, r * si, zz)) * s, np.array((u[0] * c, u[0] * si, u[1]))))
    return H


def kaleido(alpha, size, half, tilt=0.0):
    """Ring of six tetrahedra turning through itself. half: half the hinge length (centre distance 1).
    Four strips of faces, one after the other on top; colour = strip * 4 + light 0..3."""
    H = kaleido_hinges(alpha)
    ct, st = math.cos(tilt), math.sin(tilt)
    light = np.array((-.5, .45, .74))
    F = []
    for k in range(6):
        (c0, u0), (c1, u1) = H[k], H[(k + 1) % 6]
        a, b = c0 + u0 * half, c0 - u0 * half
        c, d = c1 + u1 * half, c1 - u1 * half
        e = k & 1
        for tri, strip in (((a, b, c), 0 if not e else 2), ((a, b, d), 2 if not e else 0),
                           ((c, d, a), 1 if not e else 3), ((c, d, b), 3 if not e else 1)):
            q = [np.array((p[0], p[1] * ct - p[2] * st, p[1] * st + p[2] * ct)) for p in tri]
            n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n) + 1e-9
            ctr = (a + b + c + d) / 4; ctr = np.array((ctr[0], ctr[1] * ct - ctr[2] * st, ctr[1] * st + ctr[2] * ct))
            if n @ (q[0] - ctr) < 0:
                n = -n
            if n[2] <= 0.01:
                continue
            lit = min(3, max(0, int((n @ light) * 2.2 + 1.3)))
            F.append(([(p[0] * size, -p[1] * size) for p in q], np.mean([p[2] for p in q]), strip * 4 + lit, k))
    return F


# ---- the paper dart: one sheet, 1 wide and 1.207 high, so that the second crease ends in its corner
DART_H = .5 / math.tan(math.radians(22.5))
DART_C = 7.5                                                 # angle of the wing's crease at the nose


def sector(a0, a1):
    """The part of the right half of the sheet between two lines through the nose (degrees from the centre)."""
    far = lambda a: (3 * math.sin(math.radians(a)), DART_H - 3 * math.cos(math.radians(a)))
    p = Polygon([(0, 0), (.5, 0), (.5, DART_H), (0, DART_H)])
    s = Polygon([(0, DART_H), far(a0), far((a0 + a1) / 2), far(a1)])
    return list(p.intersection(s).exterior.coords)[:-1]


def dart(corner, side, close, wing, tilt, size, cy=0.):
    """The sheet with its four folds (each 0..1) seen from above, tilted. Faces: (polygon, plane, side up?, normal)."""
    nose = np.array((0, DART_H, 0.))
    def turn(p, deg, ang):                                    # about the crease through the nose
        k = np.array((math.sin(math.radians(deg)), -math.cos(math.radians(deg)), 0))
        v = p - nose; c, s = math.cos(ang), math.sin(ang)
        return nose + v * c + np.cross(k, v) * s + k * (k @ v) * (1 - c)
    up = lambda poly, z=0.: [np.array((x, y, z)) for x, y in poly]
    pi, e = math.pi, .004
    out = []
    if close == 0:
        out += [up(sector(0, 22.5))]
        f1, f2a, f2b = up(sector(22.5, 45)), up(sector(67.5, 90)), up(sector(45, 67.5))
        f2a = [turn(p, 45, pi * corner) for p in f2a]; f2b = [turn(p, 45, pi * corner) for p in f2b]
        if corner == 1:
            for q in f2a + f2b:
                q[2] += e
        out += [f2a, *[[turn(p, 22.5, pi * side) for p in q] for q in (f1, f2b)]]
        if side == 1:
            for q in out[2]:
                q[2] += 2 * e
            out.pop()
    else:
        fold = lambda q, z: [turn(p, 22.5, pi) + np.array((0, 0, z)) for p in q]
        for a, b, w in ((0, DART_C, 0), (DART_C, 22.5, 1)):
            for q in (up(sector(a, b)), fold(up(sector(45 - b, 45 - a)), e)):
                if w:
                    q = [turn(p, DART_C, -pi / 2 * .97 * wing) for p in q]
                out.append([turn(p, 0, pi / 2 * .97 * close) for p in q])
    ct, st = math.cos(tilt), math.sin(tilt)
    F = []
    for q in out:
        for m in (1, -1):
            r = [np.array((p[0] * m, p[1] - DART_H / 2, p[2])) for p in (q if m == 1 else q[::-1])]
            v = [((p[0]) * size, -(p[1] * ct + p[2] * st) * size + cy) for p in r]
            n = np.zeros(3)
            for a, b, c in zip(r, r[1:] + r[:1], r[2:] + r[:2]):
                n += np.cross(b - a, c - b)
            n /= np.linalg.norm(n) + 1e-12
            F.append((v, r, n, n @ np.array((0, -st, ct)) > 0))
    return F, np.array((0, -st, ct))


def dart_visible(F, view, size, tilt):
    """What is seen of each face: compares the depth of the two faces wherever they overlap."""
    ct, st = math.cos(tilt), math.sin(tilt)
    P = [Polygon(v).buffer(0) for v, *_ in F]
    def depth(i, x, y):                                       # how near the plane of face i is at a screen point
        _, r, n, _ = F[i]
        sx, sy = x / size, -y / size                          # screen: x, y*ct + z*st; view: z*ct - y*st
        o = np.array((sx, sy * ct, sy * st))
        d = n @ view
        return 1e9 if abs(d) < 1e-6 else (n @ (r[0] - o)) / d
    out = []
    for i, p in enumerate(P):
        if p.area < 1:
            continue
        v = p
        for j, q in enumerate(P):
            if i == j or q.area < .5:
                continue
            o = p.intersection(q)
            if o.area < .3:
                continue
            c = o.representative_point()
            if depth(j, c.x, c.y) > depth(i, c.x, c.y):
                v = v.difference(q)
        if v.area > .5:
            out.append((v, F[i][2], F[i][3]))
    return out
