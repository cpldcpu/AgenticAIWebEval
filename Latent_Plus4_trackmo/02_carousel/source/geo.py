"""Flat faces, z-buffer, no antialiasing. A class = (material, direction of the face on the object)."""
import math, numpy as np
W, H, NV = 320, 200, 48
class Scene:
    def __init__(s): s.polys = []; s.cam = lambda k: dict(a=2 * math.pi * k / NV, pitch=math.radians(25), dist=4.3, fov=550., cy=117., at=(0, .30, 0)); s.n = 25; s.sym = True; s.text = []; s.emit = set()
    def out(s, p, c, m, bias=0., tex=None, n=None):             # wound so that it faces away from c
        p = np.array(p, float); q = np.cross(p[1] - p[0], p[2] - p[0]); q /= np.linalg.norm(q)
        if q @ (p.mean(0) - np.array(c, float)) < 0:
            p = p[::-1]; q = -q; tex = None if tex is None else (tex[0], tex[1][::-1])
        s.polys.append((p, q if n is None else np.array(n, float), m, bias, tex))
    def box(s, x0, x1, y0, y1, z0, z1, m, top=None):
        c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        for p in ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]): s.out(p, c, m)
        if top: s.out([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], c, top)
    def frustum(s, x, z, r0, r1, y0, y1, n, m, rot=0., top=None):
        f = lambda r, y: [(x + r * math.sin(rot + (k + .5) * 2 * math.pi / n), y, z + r * math.cos(rot + (k + .5) * 2 * math.pi / n)) for k in range(n)]; a, b = f(r0, y0), f(r1, y1); c = (x, (y0 + y1) / 2 - 1.5 * (r0 - r1), z)
        for k in range(n): s.out([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], c, m)
        if top: s.out(b, (x, y0, z), top)
    def pyramid(s, x, z, r, y0, y1, n, m, cap=0., capm=None, rot=0.):
        b = [(x + r * math.sin(rot + (k + .5) * 2 * math.pi / n), y0, z + r * math.cos(rot + (k + .5) * 2 * math.pi / n)) for k in range(n)]; t = np.array((x, y1, z)); c = (x, y0 + .3 * (y1 - y0), z)
        for k in range(n):
            p, q = np.array(b[k]), np.array(b[(k + 1) % n])
            if cap: a, d = p + (t - p) * (1 - cap), q + (t - q) * (1 - cap); s.out([p, q, d, a], c, m); s.out([a, d, t], c, capm)
            else: s.out([p, q, t], c, m)
    def table(s, top, rim, n=8, R=1.0, d=.13):
        ring = [(R * math.sin((k + .5) * 2 * math.pi / n), 0, R * math.cos((k + .5) * 2 * math.pi / n)) for k in range(n)]; top is not None and s.out(ring, (0, -1, 0), top)
        for k in range(n): a, b = ring[k], ring[(k + 1) % n]; s.out([a, b, (b[0], -d, b[2]), (a[0], -d, a[2])], (0, -d / 2, 0), rim)
    def finish(s, step=.1):
        """classes: 0 is nothing"""
        key = {}; s.NOR = [np.zeros(3)]; s.MAT = [0]; s.CL = []
        def cls(m, q):
            q = np.zeros(3) if m in s.emit else np.array((q[0], max(0., q[1]), q[2])); k = (m,) + tuple(int(round(v / step)) for v in q)
            if k not in key: key[k] = len(s.MAT); s.MAT.append(m); s.NOR.append(q)
            return key[k]
        for p, q, m, b, tex in s.polys: s.CL.append(None if tex is not None else cls(m, q))
        s.TEXCL = {}
        for p, q, m, b, tex in s.polys:
            if tex is not None:
                for v in np.unique(tex[0]): s.TEXCL[int(v)] = 0 if v == 0 else cls(int(v), np.zeros(3))
        for t in s.text: s.txtcl = cls(t[3], np.zeros(3))
        s.NOR = np.array(s.NOR); s.MAT = np.array(s.MAT); s.NC = len(s.MAT); s.key = key
        s.MIR = np.array([0] + [key.get((k[0], -k[1], k[2], k[3]), -1) for k in key]) if s.sym else None
        if s.sym: assert (s.MIR >= 0).all(), 'not symmetric'
        return s
    def view(s, k):
        c = s.cam(k); a, pitch, dist, fov, cy = c['a'], c['pitch'], c['dist'], c['fov'], c['cy']; at = np.array(c['at'], float); cp, sp = math.cos(pitch), math.sin(pitch); im = np.zeros((H, W), np.uint8); zb = np.zeros((H, W))
        for (p, q, m, b, tex), cl in zip(s.polys, s.CL):
            v = p; v = np.stack([v[:, 0] * math.cos(a) + v[:, 2] * math.sin(a), v[:, 1], -v[:, 0] * math.sin(a) + v[:, 2] * math.cos(a)], 1) - at; X, Y, Z = v[:, 0], v[:, 1] * cp - v[:, 2] * sp, dist - (v[:, 1] * sp + v[:, 2] * cp)
            if (Z < .05).any():                                    # clip at the near plane
                q_ = []; P_ = np.stack([X, Y, Z], 1)
                for i in range(len(P_)):
                    A, B = P_[i], P_[(i + 1) % len(P_)]
                    if A[2] >= .05: q_.append(A)
                    if (A[2] >= .05) != (B[2] >= .05): q_.append(A + (B - A) * (.05 - A[2]) / (B[2] - A[2]))
                if len(q_) < 3 or tex is not None: continue
                X, Y, Z = np.array(q_).T
            sx, sy, iz = W / 2 + fov * X / Z, cy - fov * Y / Z, 1 / Z
            if (np.roll(sx, -1) * sy - sx * np.roll(sy, -1)).sum() < 1e-6: continue
            x0, x1, y0, y1 = max(0, int(sx.min())), min(W, int(sx.max()) + 2), max(0, int(sy.min())), min(H, int(sy.max()) + 2)
            if x0 >= x1 or y0 >= y1: continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); ins = np.ones(gx.shape, bool)
            for i in range(len(sx)): j = (i + 1) % len(sx); ins &= (sx[j] - sx[i]) * (gy - sy[i]) - (sy[j] - sy[i]) * (gx - sx[i]) <= 1e-6
            A = np.stack([sx, sy, np.ones(len(sx))], 1); co = np.linalg.lstsq(A, iz, rcond=None)[0]; z = co[0] * gx + co[1] * gy + co[2]; zz = z + b; r = zb[y0:y1, x0:x1]; ok = ins & (zz > r); r[ok] = zz[ok]
            if tex is None: im[y0:y1, x0:x1][ok] = cl
            else:
                T, uv = tex; uv = np.array(uv, float); cu, cv_ = (np.linalg.lstsq(A, uv[:, i] * iz, rcond=None)[0] for i in (0, 1)); f = lambda c_: (c_[0] * gx + c_[1] * gy + c_[2]) / z
                lut = np.zeros(256, np.uint8)
                for kk, vv in s.TEXCL.items(): lut[kk] = vv
                if k < s.plain: lut[41] = 0                       # 41: the sides
                cnt = np.zeros((256,) + gx.shape, np.uint8)[:s.NC + 1]
                for ox in (-.33, 0, .33):
                    for oy in (-.33, 0, .33):
                        z_ = co[0] * (gx + ox) + co[1] * (gy + oy) + co[2]; f = lambda c_: (c_[0] * (gx + ox) + c_[1] * (gy + oy) + c_[2]) / z_; u, v_ = np.clip(f(cu), 0, T.shape[1] - 1e-3).astype(int), np.clip(f(cv_), 0, T.shape[0] - 1e-3).astype(int); q_ = lut[T[v_, u]]
                        for c_ in np.unique(q_): cnt[c_] += q_ == c_
                cnt[lut[40]] = np.where(cnt[lut[40]] >= 4, 9, cnt[lut[40]]); im[y0:y1, x0:x1][ok] = cnt.argmax(0)[ok].astype(np.uint8)
        for row, col, txt, _ in s.text: put(im, row, col, txt, s.txtcl)
        return im
def prune(s):
    """renders all views and drops the classes that are never seen"""
    s.V = np.stack([s.view(k) for k in range(s.n)]); u = set(np.unique(s.V).tolist()) | {0}
    if s.sym: u |= {int(s.MIR[c]) for c in u}
    u = sorted(u); lut = np.zeros(256, int); lut[u] = np.arange(len(u)); s.V = lut[s.V].astype(np.uint8); s.NOR = s.NOR[u]; s.MAT = s.MAT[u]; s.NC = len(u)
    if s.sym: s.MIR = lut[s.MIR[u]]
    return s
# a plain 5 x 7 letter set, bits of each column from the top
F5 = {k: [int(v[i:i + 2], 16) for i in range(0, 10, 2)] for k, v in {'A': '7E1111117E', 'B': '7F49494936', 'C': '3E41414122', 'D': '7F4141221C', 'E': '7F49494941', 'F': '7F09090901', 'G': '3E4149497A', 'H': '7F0808087F', 'I': '00417F4100', 'J': '2040413F01', 'K': '7F08142241', 'L': '7F40404040', 'M': '7F020C027F', 'N': '7F0408107F', 'O': '3E4141413E', 'P': '7F09090906', 'Q': '3E4151215E', 'R': '7F09192946', 'S': '4649494931', 'T': '01017F0101', 'U': '3F4040403F', 'V': '1F2040201F', 'W': '3F4038403F', 'X': '6314081463', 'Y': '0708700807', 'Z': '6151494543',
     '0': '3E5149453E', '1': '00427F4000', '2': '4261514946', '3': '2141454B31', '4': '1814127F10', '5': '2745454539', '6': '3C4A494930', '7': '0171090503', '8': '3649494936', '9': '064949291E', '.': '0060600000', ',': '0050300000', '/': '2010080402', ':': '0036360000', '-': '0808080808', '&': '3649552250', "'": '0005030000', ' ': '0000000000'}.items()}
def put(im, row, col, txt, c):
    for i, ch in enumerate(txt):
        for x, b in enumerate(F5[ch]):
            for y in range(7):
                if b >> y & 1: im[row * 8 + y, (col + i) * 8 + 1 + x] = c
