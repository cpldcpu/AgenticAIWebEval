# Vector movies: 3D faces -> a flat map of visible areas -> corners tracked from picture to picture -> a packed stream.
# A picture is a set of edges, each with the XOR of the colours on its two sides; the blitter draws them and fills.
import numpy as np
EPS = 1e-9
class Scene:
    """one picture: faces = [(name, corners Nx3 in camera space, colour, order)]; a colour is a palette index. lines are extra edges"""
def project(P, focal, cx, cy): return np.c_[P[:, 0] / P[:, 2] * focal + cx, P[:, 1] / P[:, 2] * focal + cy]
def clip_near(P, names, near):
    out, n = [], []
    for i in range(len(P)):
        a, b = P[i - 1], P[i]
        if (a[2] >= near) != (b[2] >= near): out.append(a + (b - a) * (near - a[2]) / (b[2] - a[2])); n.append(('n', names[i - 1], names[i]) if str(names[i - 1]) < str(names[i]) else ('n', names[i], names[i - 1]))
        if b[2] >= near: out.append(b); n.append(names[i])
    return np.array(out), n
def picture(faces, W, H, focal, cx, cy, back=0, near=.05, flat=(), perm=None, truth=False):
    """faces: (corner names, Nx3, colour or function(point ids) -> colour, bias). flat: polygons that only recolour the back: (names, Nx2, colour).
    -> {(name a, name b): (xa, ya, xb, yb, xor)} with every corner snapped once"""
    poly, plane, col, tag = [], [], [], []; E = {}                  # E: edge name -> endpoints on the screen
    def edges(names, q):
        for i in range(len(names)):
            a, b = names[i - 1], names[i]
            k = (a, b) if str(a) < str(b) else (b, a)
            if k not in E: E[k] = (q[i - 1], q[i]) if k == (a, b) else (q[i], q[i - 1])
    for names, P, c, bias in faces:
        if P[:, 2].min() < near: P, names = clip_near(P, names, near)
        if len(P) < 3: continue
        q = project(P, focal, cx, cy)
        if q[:, 0].max() < 0 or q[:, 0].min() > W or q[:, 1].max() < 0 or q[:, 1].min() > H: continue
        n = np.zeros(3)
        for i in range(1, len(P) - 1): n += np.cross(P[i] - P[0], P[i + 1] - P[0])
        d = n @ P[0]
        if abs(d) < 1e-12: d = 1e-12
        area = sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))
        if abs(area) < .5: continue
        poly.append(q); plane.append(n / d); tag.append(tuple(names)); col.append((c, bias)); edges(names, q)          # 1/z at a pixel is linear
    nf = len(poly); bb = np.array([(*q.min(0), *q.max(0)) for q in poly]).reshape(-1, 4)
    for i in range(nf):                                    # where two faces pass through each other
        for j in np.nonzero((bb[:, 0] < bb[i, 2]) & (bb[:, 2] > bb[i, 0]) & (bb[:, 1] < bb[i, 3]) & (bb[:, 3] > bb[i, 1]))[0]:
            if j <= i or not col[i][1] == col[j][1] == 0 or len(set(tag[i]) & set(tag[j])) > 1: continue
            g = plane[i] * (1 + col[i][1]) - plane[j] * (1 + col[j][1]); a, b, c = g[0] / focal, g[1] / focal, g[2] - g[0] * cx / focal - g[1] * cy / focal
            h = np.hypot(a, b)
            if h < 1e-12: continue
            o = np.array([-a, -b]) * c / h / h; u = np.array([-b, a]) / h; lo, hi = -1e9, 1e9
            for q in (poly[i], poly[j]):
                v = q @ (a, b) + c; w = q @ u - o @ u; r = [w[k - 1] + (w[k] - w[k - 1]) * v[k - 1] / (v[k - 1] - v[k]) for k in range(len(q)) if (v[k - 1] > 0) != (v[k] > 0)]
                if len(r) < 2: lo = 1e9; break
                lo, hi = max(lo, min(r)), min(hi, max(r))
            if hi - lo > 1e-3: n = (*sorted((str(tag[i]), str(tag[j]))),); E[(('c0', *n), ('c1', *n))] = (o + u * lo, o + u * hi) if str(tag[i]) <= str(tag[j]) else (o + u * hi, o + u * lo)
    for names, q, c in flat: poly.append(q); col.append((c, 0)); edges(names, q)
    if truth: x, y = np.meshgrid(np.arange(W) - .4, np.arange(H + 1) - 1e-3); return lookup(np.c_[x.ravel().clip(0), y.ravel().clip(0)], poly, plane, col, nf, W, H, back, cx, cy, focal, perm).reshape(H + 1, W)
    B = [(0, 0), (W, 0), (W, H), (0, H)]
    for i in range(4): E[(f'b{i - 1 & 3}', f'b{i}')] = (np.array(B[i - 1], float), np.array(B[i], float))
    keys = list(E); A0 = np.array([E[k][0] for k in keys]); A1 = np.array([E[k][1] for k in keys]); D = A1 - A0
    m = len(keys)
    # crossings of every pair of edges
    c = A0[None] - A0[:, None]; den = D[:, None, 0] * D[None, :, 1] - D[:, None, 1] * D[None, :, 0]
    with np.errstate(all='ignore'):
        t = (c[..., 0] * D[None, :, 1] - c[..., 1] * D[None, :, 0]) / den; u = (c[..., 0] * D[:, None, 1] - c[..., 1] * D[:, None, 0]) / den
    L = np.hypot(*D.T); tol = 1e-7
    hit = (abs(den) > 1e-9) & (t > tol) & (t < 1 - tol) & (u > -tol) & (u < 1 + tol)
    segs = []                                              # (edge, t0, t1, id0, id1)
    for i in range(m):
        if L[i] < 1e-6: continue
        js = np.nonzero(hit[i])[0]; ts = t[i, js]; o = np.argsort(ts)
        pts = [(0., keys[i][0])] + [(ts[k], (js[k], u[i, js[k]])) for k in o] + [(1., keys[i][1])]
        last = 0
        for k in range(1, len(pts)):
            if (pts[k][0] - pts[last][0]) * L[i] > 1e-3 or k == len(pts) - 1: segs.append((i, pts[last], pts[k])); last = k
    if not segs: return {}, None
    si = np.array([s[0] for s in segs]); mid = np.array([(s[1][0] + s[2][0]) / 2 for s in segs]); ln = np.array([(s[2][0] - s[1][0]) for s in segs]) * L[si]
    M = A0[si] + D[si] * mid[:, None]; Nn = np.c_[-D[si, 1], D[si, 0]] / L[si][:, None] * np.minimum(2e-4, np.maximum(ln, 1e-4) * .01)[:, None]
    S = np.concatenate([M + Nn, M - Nn])
    colour = lookup(S, poly, plane, col, nf, W, H, back, cx, cy, focal, perm)
    k = len(segs); x = colour[:k] ^ colour[k:]
    # neighbouring pieces with the same colours are one edge
    out = []; 
    for j, (i, p, q) in enumerate(segs):
        if not x[j]: continue
        if out and out[-1][0] == i and out[-1][3] == x[j] and out[-1][2] is segs[j - 1][2] and segs[j - 1][0] == i and x[j - 1] == x[j]: out[-1][2] = q
        else: out.append([i, p, q, x[j]])
    pr = {}
    for j, s in enumerate(segs):
        if x[j]: z = tuple(sorted((int(colour[j]), int(colour[j + k])))); pr[z] = pr.get(z, 0) + ln[j] + 25
    return (keys, A0, D, out), pr
def lookup(S, poly, plane, col, nf, W, H, back, cx, cy, focal, perm=None):
    n = len(S); best = np.zeros(n); c = np.full(n, back)
    ray = np.c_[(S - (cx, cy)) / focal, np.ones(n)]
    for i in list(range(nf, len(poly))) + list(range(nf)):
        q = poly[i]; lo, hi = q.min(0), q.max(0)
        w = np.nonzero((S[:, 0] >= lo[0]) & (S[:, 0] <= hi[0]) & (S[:, 1] >= lo[1]) & (S[:, 1] <= hi[1]))[0]
        if not len(w): continue
        p = S[w]; ins = np.zeros(len(w), bool); a = q[-1]
        for b in q:
            f = (a[1] > p[:, 1]) != (b[1] > p[:, 1])
            if f.any(): ins ^= f & (p[:, 0] < a[0] + (p[:, 1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1] if b[1] != a[1] else 1))
            a = b
        w = w[ins]
        if i >= nf: c[w] = col[i][0]; continue
        z = ray[w] @ plane[i] * (1 + col[i][1]); f = z > best[w]
        best[w[f]] = z[f]; c[w[f]] = col[i][0]
    if perm is not None: c = perm[c]
    c[(S[:, 0] < 0) | (S[:, 0] > W) | (S[:, 1] < 0) | (S[:, 1] > H)] = 0
    return c
def gray(res, keep=1):
    """colour numbers so that common edges need few planes -> order: old colour -> new"""
    import itertools
    n = np.zeros((8, 8))
    for pairs in res:
        for (a, b), l in pairs.items(): n[a, b] += l
    n = n + n.T; pop = np.array([[bin(a ^ b).count('1') for b in range(8)] for a in range(8)]); best = None
    for p in itertools.permutations(range(keep, 8)):
        q = list(range(keep)) + list(p); c = (n * pop[np.ix_(q, q)]).sum()
        if best is None or c < best[0]: best = (c, q)
    return best[1], (n * pop).sum() / 2, best[0] / 2
def tidy(pic, W, H, near=1.3):
    """names for all corners, snapped to pixels, tiny pieces gone, every row's colours add up again -> edges {(ida, idb): xor}, points {id: (x, y)}"""
    if not pic: return {}, {}
    keys, A0, D, out = pic; pts = {}
    def name(i, p):
        t, n = p
        if isinstance(n, tuple) and len(n) == 2 and isinstance(n[0], np.integer):
            j, u = n; j = int(j)
            if u < 1e-6: n = keys[j][0]
            elif u > 1 - 1e-6: n = keys[j][1]
            else: n = ('x', *sorted((keys[i], keys[j]), key=str))
        if n not in pts: v = A0[i] + D[i] * t; pts[n] = (min(max(v[0], 0), W), min(max(v[1], 0), H))
        return n
    e = {}
    for i, p, q, x in out:
        a, b = name(i, p), name(i, q); k = (a, b) if str(a) < str(b) else (b, a); e[k] = e.get(k, 0) ^ int(x)
    return merge({k: x for k, x in e.items() if x}, pts, near)
def merge(e, pts, near):                                   # corners closer than this become one: real corners first, crossings join them
    deg = lambda n: 2 if isinstance(n, tuple) and n[0] == 'x' else 1 if isinstance(n, tuple) and n[0] in ('c0', 'c1', 'n') else 0
    grid = {}; to = {}
    for n in sorted(pts, key=lambda n: (deg(n), str(n))):
        x, y = pts[n]; gx, gy = int(x // near), int(y // near); best = None
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for m in grid.get((gx + i, gy + j), ()):
                    d = (pts[m][0] - x) ** 2 + (pts[m][1] - y) ** 2
                    if d < near * near and (best is None or d < best[0]): best = (d, m)
        if best: to[n] = best[1]
        else: to[n] = n; grid.setdefault((gx, gy), []).append(n)
    o = {}
    for (a, b), x in e.items():
        a, b = to[a], to[b]
        if a == b: continue
        k = (a, b) if str(a) < str(b) else (b, a); o[k] = o.get(k, 0) ^ x
    o = {k: x for k, x in o.items() if x}; return o, {n: pts[n] for k in o for n in k}
def close(edges, P):
    """corners where the colours do not add up are joined to the nearest others: returns edges and how many had to be mended"""
    s = {}
    for (a, b), x in edges.items(): s[a] = s.get(a, 0) ^ x; s[b] = s.get(b, 0) ^ x
    bad = {k: v for k, v in s.items() if v}; n = 0; far = 0
    while bad:
        a, x = next(iter(bad.items())); del bad[a]
        if not bad: break
        b = min(bad, key=lambda q: (P[q][0] - P[a][0]) ** 2 + (P[q][1] - P[a][1]) ** 2 + (0 if bad[q] == x else 1)); far = max(far, np.hypot(P[b][0] - P[a][0], P[b][1] - P[a][1]))
        n += np.hypot(P[b][0] - P[a][0], P[b][1] - P[a][1]) > 1; k = (a, b) if str(a) < str(b) else (b, a); v = edges.get(k, 0) ^ x
        if v: edges[k] = v
        else: edges.pop(k, None)
        bad[b] ^= x
        if not bad[b]: del bad[b]
    return edges, n, far
def fill(edges, W, H, planes=3):
    """what the blitter makes of it: a dot a row for each edge, then the exclusive fill from the right"""
    a = np.zeros((H, W + 16), np.uint8)
    for x0, y0, x1, y1, x in edges:
        if y0 == y1: continue
        if y0 > y1: x0, y0, x1, y1 = x1, y1, x0, y0
        ys = np.arange(y0 + 1, y1 + 1); xs = np.round(x0 + (x1 - x0) * (ys - y0) / (y1 - y0)).astype(int); k = ys < H
        np.bitwise_xor.at(a, (ys[k], xs[k]), x)
    return np.bitwise_xor.accumulate(a[:, ::-1], axis=1)[:, ::-1][:, :W]

# ---- tracking: every named corner gets a slot; a slot moves with a predicted step and a small correction
class Packer:
    """stream of a picture: palette words, corners gone/new, corrections, edges gone/new. See play.asm"""
    def __init__(self, W=320, slots=255): self.free = list(range(slots))[::-1]; self.slot = {}; self.pos = {}; self.vel = {}; self.edges = {}; self.stat = dict(new=0, move=0, edge=0, pal=0, head=0); self.pal = [None] * 16; self.W = W
    def add(self, edges, pts, pal, H=200):
        q = {k: (min(int(round(v[0])), self.W - 1), int(round(v[1]))) for k, v in pts.items()}
        E = {k: x for k, x in edges.items() if q[k[0]][1] != q[k[1]][1] and q[k[0]][0] + q[k[1]][0]}                      # flat edges have no dot in a fill
        left = any(q[a][0] == q[b][0] == 0 and q[a][1] != q[b][1] for a, b in edges)      # paper that runs off the left side: no line, but the fill has to get there
        c = {}                                             # the same pixels twice cancel or join
        for k, x in E.items(): z = tuple(sorted((q[k[0]], q[k[1]]))); c.setdefault(z, []).append(k)
        for z, ks in c.items():
            if len(ks) > 1:
                x = 0
                for k in ks: x ^= E.pop(k)
                if x: E[next((k for k in ks if k in self.edges), ks[0])] = x
        used = {n for k in E for n in k}; b = bytearray(); st = self.stat; n0 = 0
        gone = [k for k in self.edges if E.get(k) != self.edges[k]]; new = [k for k in E if self.edges.get(k) != E[k]]
        dead = [n for n in self.slot if n not in used]
        order = list(self.elist) if hasattr(self, 'elist') else []
        ge = []
        for k in gone: i = order.index(k); ge.append(i); order[i] = order[-1]; order.pop()     # the last edge fills the gap
        for n in dead: self.free.append(self.slot.pop(n)); self.pos.pop(n); self.vel.pop(n)
        live = sorted(self.slot, key=self.slot.get); live_slots = [self.slot[n] for n in live]; mv = bytearray(); 
        for n in live:
            x, y = q[n]; px, py = self.pos[n]; vx, vy = self.vel[n]; ax, ay = x - px - vx, y - py - vy
            if abs(ax) <= 7 and abs(ay) <= 7: mv.append((ax + 8) << 4 | (ay + 8))
            else: mv += bytes((0, x >> 8, x & 255, y)); self.vel[n] = (0, 0); self.pos[n] = (x, y); continue
            self.vel[n] = (x - px, y - py); self.pos[n] = (x, y)
        self.free.sort(reverse=True); fresh = [n for n in used if n not in self.slot]; nw = bytearray()
        for n in fresh:
            s = self.free.pop(); self.slot[n] = s; self.pos[n] = q[n]; self.vel[n] = (0, 0); x, y = q[n]; nw += bytes((s & 255, x >> 8, x & 255, y))
        ed = bytearray()
        for k in new: order.append(k); ed += bytes((self.slot[k[0]] & 255, self.slot[k[1]] & 255, E[k]))
        self.edges = E; self.elist = order
        pl = [(i, c) for i, c in enumerate(pal) if self.pal[i] != c]
        for i, c in pl: self.pal[i] = c
        pb = b''.join(bytes((i << 4 | c >> 8, c & 255)) for i, c in pl)
        parts = [('pal', pb, len(pl)), ('edge', bytes(v & 255 for v in ge), len(ge)), ('new', bytes(v & 255 for v in self.dead_slots(dead)), len(dead)), ('move', bytes(mv), max(live_slots) + 1 if live_slots else 0), ('new', bytes(nw), len(fresh)), ('edge', bytes(ed), len(new))]
        out = bytearray()
        for name, data, cnt in parts:
            if cnt is not None: assert cnt < 256, (name, cnt); out.append(cnt); st['head'] += 1
            out += data; st[name] += len(data)
        self.last = [(*q[k[0]], *q[k[1]], E[k]) for k in order]
        xs = [x for e in self.last for x in (e[0], e[2])]; ys = [y for e in self.last for y in (e[1], e[3])]; assert len(order) < 256, len(order)
        box = (min(ys), min(max(ys), H), 0 if left or edgeleft(E, q) else max(min(xs) - 1, 0) >> 4, max(xs) >> 4) if xs else (1, 0, 0, 0)
        return bytes(box) + bytes(out)
    def dead_slots(self, dead): return [self.old[n] for n in dead]
    def pack(self, edges, pts, pal): self.old = dict(self.slot); return self.add(edges, pts, pal)
def edgeleft(E, q): return any(min(q[a][0], q[b][0]) <= 1 for a, b in E)
def half(c, k=0, d=0):                                     # a colour of 0..15 per channel as two neighbours for the checkerboard; green goes the other way
    lo, hi = 0, 0
    for i, v in enumerate(c):
        v = min(max(v, 0), 15); a, b = int(v + .25 + d), int(v + .75 + d); a, b = min(max(a, 0), 15), min(max(b, 0), 15)
        if i == 1: a, b = b, a
        lo = lo << 4 | a; hi = hi << 4 | b
    return lo, hi
def mixrow(c, y): return half(c, 0, .125 if y & 1 else -.125)
def lerp(a, b, t): return [x + (y - x) * t for x, y in zip(a, b)]
def grad(stops, n):                                        # [(place 0..1, colour)] -> n colours
    o = []
    for y in range(n):
        t = y / max(n - 1, 1); k = max(i for i in range(len(stops)) if stops[i][0] <= t or i == 0); k = min(k, len(stops) - 2)
        (a, p), (b, q) = stops[k], stops[k + 1]; o.append(lerp(p, q, min(max((t - a) / (b - a), 0), 1)))
    return o
def pal16(cols):                                           # {index 1..7: colour} -> the 16 colour registers' values, 0 and 8 belong to the Copper
    p = [0] * 16
    for i, c in cols.items(): p[i], p[i + 8] = half(c)
    return p
def record(kind, data, hold=0):
    n = len(data) + 4; pad = n & 1; return (n + pad).to_bytes(2, 'big') + bytes([kind, hold]) + data + b'\0' * pad
def movie(res, hold, back, shade=None, water=None, mpal=None, H=200, slow=()):
    """back: 200 colours for the lines; shade: 200 colours for index 1 (a shadow that follows the light), water: first mirrored line, mpal: the 16 values below it"""
    w = b''
    for y in range(200):
        for c in (back[y], shade[y] if shade else (0, 0, 0)):
            for v in mixrow(c, y): w += v.to_bytes(2, 'big')
    out = [record(1, bytes([hold, (1 if shade else 0) | (2 if water else 0), water or 0, 0]) + w + b''.join(int(c).to_bytes(2, 'big') for c in (mpal or [0] * 16)))]
    P = Packer()
    for i, r in enumerate(res):                            # slow: the screen is full of paper there, every second picture stays for two fields
        s = any(a <= i < b for a, b in slow)
        if not (s and i & 1): out.append(record(0, P.pack(r[0], r[1], r[2]), 2 if s else 0))
    return b''.join(out), len(res) * hold, max(map(len, out[1:]))
JOIN = (1.3, .7, 1., 1.7, .4, 2.1)                          # how close corners may be before they melt together; the retries try others
def render(F, W, H, focal, cx, cy, near=.05, perm=None, flat=()):
    """faces in camera space -> edges, corners, how many pixels of the filled picture are wrong, lengths per colour pair. Another hair's breadth of camera if a corner sits exactly on an edge"""
    best = None; see = None
    for k in range(24):
        j = np.random.default_rng(k).normal(0, 4e-5 * (k > 5) * (1 + k // 12 * 4), 3); G = [(n, P + j, c, b) for n, P, c, b in F]
        pic, pr = picture(G, W, H + 4, focal, cx, cy, 0, near, flat, perm); e, p = tidy(pic, W, H + 4, JOIN[k % 6]); e, bad, far = close(e, p); e, p = cut(e, p, H)
        if see is None: t = picture(F, W, H, focal, cx, cy, 0, near, flat, perm, True); see = around(t)
        q = {n: (min(int(round(v[0])), W - 1), int(round(v[1]))) for n, v in p.items()}
        far = stray(see, fill([(*q[a], *q[b], x) for (a, b), x in e.items()], W, H + 1))
        if best is None or far < best[0]: best = (far, e, p, pr or {})
        if far < 4: break
    return best[1], best[2], best[0], best[3]
def stray(see, got):                                       # line 0 is not shown, line H is
    w = ~(see >> got & 1).astype(bool); return int(w[1:, 2:-2].sum())
def cut(e, p, H):                                          # pictures are made four lines too tall: corners that melt together at the lower edge would leave a line there
    E, P = {}, {}
    for (a, b), x in e.items():
        (xa, ya), (xb, yb) = p[a], p[b]
        if min(ya, yb) >= H - .5: continue
        n, m = a, b
        if ya > H: n = ('h', a, b); P[n] = (xa + (xb - xa) * (H - ya) / (yb - ya), H)
        else: P[a] = p[a]
        if yb > H: m = ('h', a, b); P[m] = (xa + (xb - xa) * (H - ya) / (yb - ya), H)
        else: P[b] = p[b]
        E[(n, m)] = x
    return E, P
def around(t, d=2):                                        # which colours are found within d pixels of every pixel, a bit for each
    m = np.pad(1 << t.astype(np.int64), d, 'edge'); o = np.zeros_like(t, dtype=np.int64); H, W = t.shape
    for y in range(2 * d + 1):
        for x in range(2 * d + 1): o |= m[y:y + H, x:x + W]
    return o
def bake(scene, frames, W, H, focal, cx, cy, near, colours, pool, name, keep=2):
    """scene(f) -> faces, or (faces, {index: colour}). colours: {index: colour 0..15}. Finds a good numbering, then renders everything -> list for movie()"""
    import functools
    f = functools.partial(work, scene, W, H, focal, cx, cy, near); fr = list(frames)
    t = pool.map(functools.partial(f, None), fr[::max(1, len(fr) // 24)], 1); perm, a, b = gray([r[3] for r in t], keep)
    res = pool.map(functools.partial(f, np.array(perm)), fr, 4); out = []
    for e, p, far, pr, c in res: out.append((e, p, pal16({perm[i]: v for i, v in {**colours, **(c or {})}.items()})))
    L = [sum(bin(x).count('1') for x in r[0].values()) for r in out]; bad = [(i, round(float(r[2]), 1)) for i, r in enumerate(res) if r[2] > 5]
    print(name, len(out), 'pictures; edges mean %.0f max %d, lines mean %.0f max %d; with stray pixels: %d %s' % (np.mean([len(r[0]) for r in out]), max(len(r[0]) for r in out), np.mean(L), max(L), len(bad), sorted(bad, key=lambda b: -b[1])[:12]), flush=True)
    return out, perm
def work(scene, W, H, focal, cx, cy, near, perm, f):
    import warnings; warnings.filterwarnings('ignore')
    F = scene(f); c = None
    if isinstance(F, tuple): F, c = F
    flat = [x for x in F if len(x) == 3]; F = [x for x in F if len(x) == 4]
    return (*render(F, W, H, focal, cx, cy, near, perm, flat), c)
