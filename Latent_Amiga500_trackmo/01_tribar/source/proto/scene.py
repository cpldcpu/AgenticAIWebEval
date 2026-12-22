"""Vector movies for the Amiga: scenes of axis-aligned boxes turned into XOR edge lists.

A frame is a set of boxes seen in orthographic projection. Each box shows up to three faces, one
colour per axis (1, 2, 3: two bitplanes). The visible picture is a flat map of colour regions;
every boundary between two regions becomes one segment tagged with the bitplanes where its two
colours differ. The Amiga draws the segments with the blitter (one XOR dot per row) and fills the
box around them once (exclusive fill), so nothing is drawn twice.

How a frame is worked out: all face edges (and the window's border, if the scene is clipped) are
split where they meet; each piece looks at the colour just to its left and to its right (the
nearest face at that point, by its depth); pieces whose two colours differ are kept, merged into
longer runs where they line up, and rounded once at the end. Points are shared by value, so every
point keeps an even number of segments in each bitplane and the fill cannot leak.

Stream format (big-endian), read by movie.c:
  u16 frames, u16 max points, u16 max segments
  per frame: u8 mode, u8 bands, [u16 first row,] per band: u8 w0, u8 w1 (words), u8 rows - 1, and
             but for the last u8 rows to the next band; u16 ramp[3] (8.8 colour ramp index at the
             top, per axis), then by mode:
    1 steps: every point of the last frame moved: points * u8 (dx << 4 | dy & 15, nibbles)
    2 patch: u8 n, n * (u8 k, u8 d) (point k moved by nibbles) or (0x80, u8 k, s8 dx, s8 dy)
    3 new:   u8 points, then each point:
               0x00-0x7f i, d       the last frame's point i moved by d (nibbles)
               0x80, i, dx, dy      the last frame's point i moved by (s8 dx, s8 dy)
               0xc0 | x8 << 1 | y8, x, y   a new point (x8, y8: bit 8 of x and y)
             u8 segments, each (u8 da << 2 | planes, [u8 da if da >= 63,] u8 b): point a is the
             last segment's a plus da, point b is b
  Modes 1 and 2 keep the last frame's segments.
"""
import math, struct
import numpy as np
from PIL import Image, ImageDraw

MARG = 24                                   # rows above and below the visible screen
PH = 256 + 2 * MARG
W = 320
LIGHT = (-0.4, 0.7, 0.6)                    # screen right, up, toward the viewer

# ---- view
def turn(a, b, ang):
    c, s = math.cos(ang), math.sin(ang)
    for i in range(3):
        x, y = a[i], b[i]
        a[i], b[i] = x * c - y * s, x * s + y * c

def view(yaw=0.0, pitch=0.0, roll=0.0):
    """rows: screen right, screen up, toward the viewer; starts looking along -(1,1,1) with z up;
    angles in radians"""
    r2, r3, r6 = math.sqrt(2), math.sqrt(3), math.sqrt(6)
    M = [[1 / r2, -1 / r2, 0], [-1 / r6, -1 / r6, 2 / r6], [1 / r3, 1 / r3, 1 / r3]]
    turn(M[0], M[2], yaw)
    turn(M[1], M[2], pitch)
    turn(M[0], M[1], roll)
    return np.array(M)

def view_front(yaw=0.0, pitch=0.0, roll=0.0):
    """looking along +y (x right, z up), then turned: yaw about screen up, pitch about screen
    right (positive: from above), roll in the screen plane; radians"""
    M = [[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]]
    turn(M[0], M[2], yaw)
    turn(M[1], M[2], pitch)
    turn(M[0], M[1], roll)
    return np.array(M)

class Cam:
    def __init__(self, M, scale=1.0, cx=160.0, cy=128.0, centre=(0, 0, 0)):
        self.M, self.s, self.cx, self.cy = M, scale, cx, cy + MARG
        self.c = np.array(centre, float)

    def project(self, P):                   # (n,3) -> (n,2) screen, (n,) depth (bigger: nearer)
        q = (np.asarray(P, float) - self.c) @ self.M.T
        return np.stack([self.cx + self.s * q[:, 0], self.cy - self.s * q[:, 1]], 1), q[:, 2] * self.s

def ramps(M):
    """the copper ramp index (8.8) at the top of each axis colour: Lambert term of the side of
    that axis that faces the viewer"""
    out = []
    for a in range(3):
        lam = sum(M[i][a] * LIGHT[i] for i in range(3)) * (1 if M[2][a] >= 0 else -1)
        out.append(int(18 * 256 + max(0.0, lam) * 16384 * 50 / 64))
    return out

# ---- faces of boxes
def box_faces(cam, boxes):
    """boxes: (lo, ext) pairs; -> list of (quad (4,2), depth plane (a, b, c), colour)"""
    faces = []
    M = cam.M
    for lo, ext in boxes:
        lo = np.asarray(lo, float); ext = np.asarray(ext, float)
        if np.any(ext <= 0): continue
        for a in range(3):
            if abs(M[2][a]) < 1e-9: continue           # edge on
            side = lo.copy()
            if M[2][a] > 0: side[a] += ext[a]          # the side of axis a toward the viewer
            i, j = (a + 1) % 3, (a + 2) % 3
            corners = []
            for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = side.copy(); p[i] += di * ext[i]; p[j] += dj * ext[j]
                corners.append(p)
            q, z = cam.project(corners)
            area = 0.5 * sum(q[k][0] * q[(k + 1) % 4][1] - q[(k + 1) % 4][0] * q[k][1] for k in range(4))
            if abs(area) < 1e-6: continue
            A = np.array([[q[0][0], q[0][1], 1], [q[1][0], q[1][1], 1], [q[3][0], q[3][1], 1]])
            plane = np.linalg.solve(A, np.array([z[0], z[1], z[3]]))
            if area < 0: q = q[::-1]                    # counter-clockwise in screen terms
            faces.append((q, plane, a + 1))
    return faces

# ---- the flat map
EPS = 1e-7

def colour_at(faces, pts, window):
    """colour of the nearest face at each point (n,2); 0 outside every face or the window"""
    pts = np.asarray(pts, float)
    n = len(pts)
    best = np.full(n, -1e18); col = np.zeros(n, int)
    for q, plane, c in faces:
        inside = np.ones(n, bool)
        for k in range(4):
            a, b = q[k], q[(k + 1) % 4]
            cr = (b[0] - a[0]) * (pts[:, 1] - a[1]) - (b[1] - a[1]) * (pts[:, 0] - a[0])
            inside &= cr >= -1e-9
        z = plane[0] * pts[:, 0] + plane[1] * pts[:, 1] + plane[2]
        take = inside & (z > best)
        best[take] = z[take]; col[take] = c
    if window:
        x0, y0, x1, y1 = window
        out = (pts[:, 0] < x0) | (pts[:, 0] > x1) | (pts[:, 1] < y0) | (pts[:, 1] > y1)
        col[out] = 0
    return col

def flat_map(faces, window=None):
    """-> list of (p, q, value) float segments, the boundaries of the visible picture"""
    segs = []
    for q, plane, c in faces:
        for k in range(4): segs.append((q[k], q[(k + 1) % 4]))
    if window:
        x0, y0, x1, y1 = window
        segs += [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    if not segs: return []
    P = np.array([s[0] for s in segs], float); Q = np.array([s[1] for s in segs], float)
    D = Q - P
    L2 = (D ** 2).sum(1)
    keep = L2 > 1e-12
    P, Q, D, L2 = P[keep], Q[keep], D[keep], L2[keep]
    n = len(P)
    pieces = []
    for i in range(n):
        d = D[i]
        den = d[0] * D[:, 1] - d[1] * D[:, 0]
        w = P - P[i]
        ts = [0.0, 1.0]
        par = np.abs(den) < 1e-9 * np.sqrt(L2[i] * L2)
        # crossing lines
        with np.errstate(divide='ignore', invalid='ignore'):
            t = (w[:, 0] * D[:, 1] - w[:, 1] * D[:, 0]) / den
            u = (w[:, 0] * d[1] - w[:, 1] * d[0]) / den
        ok = ~par & (t > -1e-9) & (t < 1 + 1e-9) & (u > -1e-9) & (u < 1 + 1e-9)
        ts += list(t[ok])
        # collinear overlaps: the other segment's end points split this one
        col = par & (np.abs(w[:, 0] * d[1] - w[:, 1] * d[0]) < 1e-7 * np.sqrt(L2[i]))
        for j in np.nonzero(col)[0]:
            for e in (P[j], Q[j]):
                tt = ((e[0] - P[i][0]) * d[0] + (e[1] - P[i][1]) * d[1]) / L2[i]
                if 0 < tt < 1: ts.append(tt)
        ts = sorted(min(1.0, max(0.0, x)) for x in ts)
        uniq = [ts[0]]
        for x in ts[1:]:
            if (x - uniq[-1]) * math.sqrt(L2[i]) > 1e-6: uniq.append(x)
        uniq[-1] = 1.0
        for a, b in zip(uniq, uniq[1:]):
            pieces.append((P[i] + d * a, P[i] + d * b))
    # dedupe (shared edges, collinear overlaps)
    seen = {}
    for p, q in pieces:
        k1 = (round(p[0], 5), round(p[1], 5)); k2 = (round(q[0], 5), round(q[1], 5))
        key = (k1, k2) if k1 <= k2 else (k2, k1)
        if key not in seen: seen[key] = (p, q)
    pieces = list(seen.values())
    if not pieces: return []
    A = np.array([p for p, q in pieces]); B = np.array([q for p, q in pieces])
    mid = (A + B) / 2
    d = B - A
    nrm = np.stack([-d[:, 1], d[:, 0]], 1) / np.sqrt((d ** 2).sum(1))[:, None]
    cl = colour_at(faces, mid + nrm * 1e-4, window)
    cr = colour_at(faces, mid - nrm * 1e-4, window)
    v = cl ^ cr
    out = [(tuple(A[k]), tuple(B[k]), int(v[k])) for k in range(len(pieces)) if v[k]]
    return merge(out)

def merge(segs):
    """join runs: a point with exactly two segments, in line and with the same value"""
    key = lambda p: (round(p[0], 5), round(p[1], 5))
    segs = [list(s) for s in segs]
    alive = [True] * len(segs)
    at = {}
    for i, (p, q, v) in enumerate(segs):
        at.setdefault(key(p), []).append(i); at.setdefault(key(q), []).append(i)
    changed = True
    while changed:
        changed = False
        for k, lst in list(at.items()):
            lst = [i for i in lst if alive[i]]
            at[k] = lst
            if len(lst) != 2: continue
            i, j = lst
            if segs[i][2] != segs[j][2]: continue
            a = segs[i][0] if key(segs[i][1]) == k else segs[i][1]
            b = segs[j][0] if key(segs[j][1]) == k else segs[j][1]
            pk = segs[i][1] if key(segs[i][1]) == k else segs[i][0]
            cr = (pk[0] - a[0]) * (b[1] - a[1]) - (pk[1] - a[1]) * (b[0] - a[0])
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            if ln < 1e-9 or abs(cr) / ln > 1e-6: continue
            # i becomes a..b, j dies
            alive[j] = False
            segs[i] = [a, b, segs[i][2]]
            at[k] = []
            for e in (key(b),):
                at[e] = [i if x == j else x for x in at.get(e, [])]
            changed = True
    return [tuple(s) for s, al in zip(segs, alive) if al]

def quantise(segs):
    """round, cancel pairs per plane; -> points sorted by row, [(a, b, planes)] (a is the upper end)"""
    count = {}
    for p, q, v in segs:
        a = (int(math.floor(p[0] + 0.5)), int(math.floor(p[1] + 0.5)))
        b = (int(math.floor(q[0] + 0.5)), int(math.floor(q[1] + 0.5)))
        if a == b: continue
        if (a[1], a[0]) > (b[1], b[0]): a, b = b, a
        for pl in (1, 2):
            if v & pl: count[(a, b, pl)] = count.get((a, b, pl), 0) ^ 1
    lines = {}
    for (a, b, pl), n in count.items():
        if n: lines[(a, b)] = lines.get((a, b), 0) | pl
    pts = sorted({p for ab in lines for p in ab}, key=lambda p: (p[1], p[0]))
    idx = {p: i for i, p in enumerate(pts)}
    return pts, sorted((idx[a], idx[b], v) for (a, b), v in lines.items())

def simulate(pts, sg):
    """the blitter: one XOR dot per row on rows (y0, y1], then an exclusive fill right to left;
    None if a row ends with the fill on (it would leak)"""
    planes = np.zeros((2, PH, W), np.uint8)
    for a, b, v in sg:
        (x0, y0), (x1, y1) = pts[a], pts[b]
        if y0 > y1: x0, y0, x1, y1 = x1, y1, x0, y0
        for y in range(y0 + 1, y1 + 1):
            x = int(math.floor(x0 + (x1 - x0) * (y - y0) / (y1 - y0) + 0.5))
            for p in (0, 1):
                if v >> p & 1: planes[p, y, x] ^= 1
    filled = np.cumsum(planes[:, :, ::-1], axis=2)[:, :, ::-1] & 1
    if filled[:, :, 0].any(): return None
    return filled[0] | (filled[1] << 1)

def reference(faces, window=None):
    """a painter's render by face depth at the face centre (fine for boxes that do not overlap)"""
    im = Image.new('L', (W, PH), 0)
    dr = ImageDraw.Draw(im)
    order = sorted(faces, key=lambda f: f[1][0] * f[0][:, 0].mean() + f[1][1] * f[0][:, 1].mean() + f[1][2])
    for q, plane, c in order:
        dr.polygon([tuple(p) for p in q], fill=c)
    a = np.array(im)
    if window:
        x0, y0, x1, y1 = window
        m = np.zeros_like(a); m[int(math.ceil(y0)):int(y1) + 1, int(math.ceil(x0)):int(x1) + 1] = 1
        a = a * m
    return a

def check(pts, sg, faces, window=None):
    """-> wrong pixels away from any edge (dots and polygon edges may disagree by a few pixels
    next to them), or -1 if the fill leaks"""
    img = simulate(pts, sg)
    if img is None: return -1
    ref = reference(faces, window)
    near = Image.new('L', (W, PH), 0)
    dr = ImageDraw.Draw(near)
    for a, b, v in sg: dr.line([pts[a], pts[b]], fill=1, width=5)
    near = np.array(near)
    return int(((img != ref) & (near == 0)).sum())

# ---- a frame and the stream
SCREEN = (0, 0, W - 1, PH - 1)

class Frame:
    def __init__(self, cam, boxes, window=SCREEN):
        self.faces = box_faces(cam, boxes)
        self.window = window
        self.pts, self.sg = quantise(flat_map(self.faces, window))
        if self.pts:
            xs = [p[0] for p in self.pts]; ys = [p[1] for p in self.pts]
            assert min(xs) >= 0 and max(xs) <= 319 and min(ys) >= 0 and max(ys) < PH, (min(xs), max(xs), min(ys), max(ys))
            self.box = (min(xs) >> 4, max(xs) >> 4, min(ys), max(ys))
        else:
            self.box = (0, 0, 1, 0)
        self.ramp = ramps(cam.M)

def _point_refs(p, prev):
    """the cheapest code for point p against the last frame's points"""
    best = None
    for i, q in enumerate(prev[:128]):
        dx, dy = p[0] - q[0], p[1] - q[1]
        if -8 <= dx <= 7 and -8 <= dy <= 7: cost = 2
        elif -128 <= dx <= 127 and -128 <= dy <= 127: cost = 4
        else: continue
        if best is None or cost < best[0]:
            best = (cost, i, dx, dy)
            if cost == 2: break
    if best and best[0] == 2: return bytes([best[1], ((best[2] & 15) << 4) | (best[3] & 15)])
    if best: return bytes([0x80, best[1], best[2] & 255, best[3] & 255])
    return bytes([0xc0 | ((p[0] >> 8) << 1) | (p[1] >> 8), p[0] & 255, p[1] & 255])

def _segs(sg):
    out = bytearray([len(sg)])
    pa = 0
    for a, b, v in sg:
        da = a - pa
        if da < 63: out.append((da << 2) | v)
        else: out += bytes([(63 << 2) | v, da])
        out.append(b)
        pa = a
    return bytes(out)

def bands(pts, sg, step=4, cost=60, most=12):
    """the rows that hold dots, grouped into bands of rows, each with the words its dots need
    (the clear and the fill work band by band): -> [(w0, w1, y0, y1)]. Two neighbours merge when
    that adds fewer than `cost` words (about what a blit's setup costs)"""
    lo, hi = {}, {}
    for a, b, v in sg:
        (x0, y0), (x1, y1) = pts[a], pts[b]
        if y0 == y1: continue
        if y0 > y1: x0, y0, x1, y1 = x1, y1, x0, y0
        for y in range(y0 + 1, y1 + 1):
            x = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
            lo[y] = min(lo.get(y, 999), int(math.floor(x)) - 1)
            hi[y] = max(hi.get(y, -1), int(math.ceil(x)) + 1)
    if not lo: return []
    ch = {}
    for y in lo:
        k = y // step
        c = ch.get(k)
        w0, w1 = max(0, lo[y]) >> 4, min(W - 1, hi[y]) >> 4
        ch[k] = (min(c[0], w0), max(c[1], w1), min(c[2], y), max(c[3], y)) if c else (w0, w1, y, y)
    area = lambda r: (r[1] - r[0] + 1) * (r[3] - r[2] + 1)
    while True:
        out = []
        for k in sorted(ch):
            c = ch[k]
            if out:
                r = out[-1]
                m = (min(r[0], c[0]), max(r[1], c[1]), r[2], c[3])
                if (area(m) - area(r) - area(c) < cost or c[2] - r[3] - 1 > 255) and m[3] - m[2] < 256:
                    out[-1] = m; continue
            out.append(c)
        if len(out) <= most: return out
        cost *= 2

def encode(frames):
    """-> stream bytes (format in the module notes), frames with a new segment list, max points,
    max segments"""
    data = bytearray()
    mp = max([len(f.pts) for f in frames] + [1]); ms = max([len(f.sg) for f in frames] + [1])
    assert mp <= 255 and ms <= 255, (mp, ms)
    data += struct.pack('>HHH', len(frames), mp, ms)
    prev, prev_sg = [], None
    segframes = 0
    nbands, fillw = [], 0
    for f in frames:
        pts = list(f.pts)
        # keep the last frame's order where a new point is the only one near an old one
        near = {}
        for j, p in enumerate(pts):
            if not prev: break
            d, i = min((abs(p[0] - q[0]) + abs(p[1] - q[1]), i) for i, q in enumerate(prev))
            near[j] = (d, i)
        slot = {}
        taken = set()
        for j, (d, i) in sorted(near.items(), key=lambda z: z[1][0]):
            if i not in taken and d <= 24: slot[j] = i; taken.add(i)
        order = [None] * len(prev)
        rest = []
        for j in range(len(pts)):
            if j in slot: order[slot[j]] = j
            else: rest.append(j)
        order = [j for j in order if j is not None] + rest
        where = {j: n for n, j in enumerate(order)}
        new_pts = [pts[j] for j in order]
        new_sg = sorted((min(where[a], where[b]), max(where[a], where[b]), v) for a, b, v in f.sg)
        bd = bands(f.pts, f.sg)
        head = bytearray([len(bd)])
        if bd: head += struct.pack('>H', bd[0][2])
        for j, (w0, w1, y0, y1) in enumerate(bd):
            head += bytes([w0, w1, y1 - y0])
            if j + 1 < len(bd): head += bytes([bd[j + 1][2] - y1 - 1])
        head += struct.pack('>HHH', *f.ramp)
        nbands.append(len(bd)); fillw += sum((w1 - w0 + 1) * (y1 - y0 + 1) for w0, w1, y0, y1 in bd)
        body, mode = None, 0
        if new_sg == prev_sg and len(new_pts) == len(prev):
            dl = [(p[0] - q[0], p[1] - q[1]) for p, q in zip(new_pts, prev)]
            moved = [(k, dx, dy) for k, (dx, dy) in enumerate(dl) if dx or dy]
            patch = bytearray([len(moved)])
            for k, dx, dy in moved:
                if -8 <= dx <= 7 and -8 <= dy <= 7: patch += bytes([k, ((dx & 15) << 4) | (dy & 15)])
                else: patch += bytes([0x80, k, dx & 255, dy & 255])
            cands = [(len(patch), 2, bytes(patch))]
            if all(-8 <= dx <= 7 and -8 <= dy <= 7 for dx, dy in dl):
                cands.append((len(dl), 1, bytes(((dx & 15) << 4) | (dy & 15) for dx, dy in dl)))
            if all(-128 <= dx <= 127 and -128 <= dy <= 127 for dx, dy in dl) or cands:
                _, mode, body = min(cands)
        if body is None:
            mode = 3
            body = bytes([len(new_pts)]) + b''.join(_point_refs(p, prev) for p in new_pts) + _segs(new_sg)
            segframes += 1
        data += bytes([mode]) + head + body
        prev, prev_sg = new_pts, new_sg
    encode.stats = (max(nbands + [0]), fillw // max(1, len(frames)))
    return bytes(data), segframes, mp, ms

def preview(frame):
    pal = [(0, 0, 0), (200, 120, 60), (120, 70, 40), (240, 200, 150)]
    img = simulate(frame.pts, frame.sg)
    im = Image.new('RGB', (W, PH))
    if img is None: return im
    im.putdata([pal[c] for c in img.flatten()])
    return im
