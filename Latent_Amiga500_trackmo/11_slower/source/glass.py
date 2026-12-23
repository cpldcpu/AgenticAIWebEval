# A wine glass falls, breaks, and time stops: facets are the splinters, dots are the drops. The eye is at the height of the table,
# so the table's mirror picture is the same picture upside down. glass.py -> data/show.bin
import sys, os, pickle, warnings; warnings.filterwarnings('ignore')
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, vec
W, H, FOCAL, CX, CY, FR, NEAR, N = 320, 140, 300, 160, 140, 320, .3, 190
ease = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); rng = np.random.default_rng(11)
# --- the glass: rings of (radius, height)
RINGS = [(.62, .0), (.09, .10), (.09, .95), (.66, 1.42), (.62, 2.35)]; S = 5
def corner(i, k): a = 2 * np.pi * (k + .5 * (i & 1)) / S; r, z = RINGS[i]; return np.array([r * np.cos(a), r * np.sin(a), z])
K = (0, 2, 4, 5); SHARD = []                                                 # triangles between the rings, two by two where they are large
for i in range(len(RINGS) - 1):
    if i == 1:                                        # the stem: three long sides
        for k in range(3): a = [corner(i, K[k + n]) if n < 2 else corner(i + 1, K[k + 3 - n]) for n in range(4)]; SHARD += [np.array(a[:3]), np.array([a[0], a[2], a[3]])]
        continue
    for k in range(S):
        o = i & 1; SHARD.append(np.array([corner(i, k), corner(i, k + 1), corner(i + 1, k + (1 if o else 0) + (0 if o else 0))])); SHARD.append(np.array([corner(i + 1, k), corner(i + 1, k + 1), corner(i, k + (0 if o else 1))]))
C = np.array([s.mean(0) for s in SHARD]); NS = len(SHARD); out = C * [1, 1, 0]; out /= np.linalg.norm(out, axis=1)[:, None] + 1e-6
VEL = out * rng.uniform(.9, 2.6, (NS, 1)) + rng.normal(0, .35, (NS, 3)) + np.c_[np.zeros((NS, 2)), .25 + C[:, 2] * .75 + rng.uniform(0, .9, NS)]
AX = rng.normal(size=(NS, 3)); AX /= np.linalg.norm(AX, axis=1)[:, None]; SPIN = rng.uniform(1.2, 4.5, NS)
r = .55 * rng.random(N) ** .5; a = rng.uniform(0, 7, N); D0 = np.c_[r * np.cos(a), r * np.sin(a), rng.uniform(1.2, 2.0, N)]
DV = np.c_[np.cos(a), np.sin(a), 0 * a] * (rng.uniform(.3, 3.4, N) * (r + .25) * 1.5)[:, None] + rng.normal(0, .3, (N, 3)) + np.c_[np.zeros((N, 2)), rng.uniform(.3, 3.6, N)]
HIT, STOP, STILL = 0, 60, 150           # the glass stands whole in the photograph before; from STILL on the show may stand completely still
def clock(f):                                              # seconds since the impact; stands almost still between STOP and 230, then runs back
    g = f if f < 160 else FR - 1 - f            # whole in the first and in the last picture, as in the photograph
    x = min(g - HIT, STOP - HIT) / (STOP - HIT); return .62 * (1 - (1 - x) ** 3) + max(g - STOP, 0) * .0004
def rot(ax, t):
    k = np.array([(0, -ax[2], ax[1]), (ax[2], 0, -ax[0]), (-ax[1], ax[0], 0)]); return np.eye(3) + np.sin(t) * k + (1 - np.cos(t)) * k @ k
def eye(f):
    a = .4 + f * 2 * np.pi / FR; d = 6.6 - 1.7 * ease((f - 60) / 60) + 1.7 * ease((f - 200) / 60); e = np.array([np.cos(a) * d, np.sin(a) * d, .0]); z = -e / d; x = np.array([-z[1], z[0], 0]) * -1; return e, np.array([x, (0, 0, -1), z])
G = 3.2; LIGHT = np.array([.35, .5, .79])
def world(f):
    t = clock(f)
    if t <= 0: h = .5 * 9 * (HIT / 25) ** 2 - .5 * 9 * ((HIT / 25 + t)) ** 2; return [s + (0, 0, h) for s in SHARD], D0 + (0, 0, h)
    m = C + VEL * t - np.array([0, 0, G / 2]) * t * t; P = []
    for i, s in enumerate(SHARD):
        q = (s - C[i]) @ rot(AX[i], SPIN[i] * t).T * (1 - .12 * min(t / .1, 1)) + m[i]; low = q[:, 2].min(); P.append(q + (0, 0, max(.02 - low, 0)))
    d = D0 + DV * t - np.array([0, 0, G / 2]) * t * t; d[:, 2] = np.maximum(d[:, 2], .015); return P, d
GLASS = range(1, 8)
def scene(f):
    P, d = world(f); e, R = eye(f); F = []; whole = clock(f) <= 0
    for i, s in enumerate(P):
        c = (s - e) @ R.T
        if c[:, 2].min() < NEAR: continue
        n = np.cross(s[1] - s[0], s[2] - s[0]); n /= np.linalg.norm(n) + 1e-9; v = s.mean(0) - e; v /= np.linalg.norm(v); n *= -np.sign(n @ v) or 1; w = v - 2 * (v @ n) * n        # what the facet mirrors: a bright window high up, a dark room
        u = w @ LIGHT; g = .5 + .5 * w[2]; b = u * .9 + g * .5 + .25 * (1 - abs(v @ n)); k = 1 + int(np.searchsorted([.02, .28, .52, .78, 1.02, 1.22], b))
        nm = [(i, 0), (i, 1), (i, 2)] if not whole else [tuple(np.round(q * 500).astype(int)) for q in SHARD[i]]
        F.append((nm, c, k, 0))
    return F
def drops(f):
    _, d = world(f); e, R = eye(f); c = (d - e) @ R.T; ok = c[:, 2] > .3; x = np.round(c[:, 0] / c[:, 2] * FOCAL + CX); y = np.round(c[:, 1] / c[:, 2] * FOCAL + CY); ok &= (x >= 0) & (x < W) & (y >= 1) & (y <= H); return np.where(ok, x, 0).astype(int), np.where(ok, y, 210).astype(int)
COL = {1: (4.2, .7, 1.6), 2: (2.6, 4.4, 7.4), 3: (4.4, 6.8, 9.6), 4: (6.8, 9.2, 11.6), 5: (9.6, 11.8, 13.4), 6: (12.6, 13.8, 14.6), 7: (15, 15, 15)}
SKY = [(0, (.6, .5, 1.6)), (.55, (2.2, 1.2, 3.2)), (.86, (5.6, 2.6, 3.6)), (1, (8.4, 4.4, 3.4))]
def dots():                                                # one byte a drop and picture: how its speed changed; 0: a new place follows
    pos = np.zeros((N, 2), int); vel = np.zeros((N, 2), int); out = []
    for f in range(FR):
        x, y = drops(f); q = np.c_[x, y]; a = q - pos - vel; b = bytearray(); fit = (abs(a) <= 7).all(1) & (f > 0)
        for i in range(N): b += bytes([(a[i, 0] + 8) << 4 | (a[i, 1] + 8)]) if fit[i] else bytes([0, x[i] >> 8, x[i] & 255, y[i]])
        vel = np.where(fit[:, None], q - pos, 0); pos = q; out.append(bytes(b))
    return out
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(12) as pool: r, perm = vec.bake(scene, range(FR), W, H, FOCAL, CX, CY, NEAR, COL, pool, 'glass', keep=1)
    pickle.dump((r, perm), open('data/glass.scene', 'wb')); photo = np.load('data/zoom.npz'); ph = photo['pal'][photo['o'][8]][28:228, 56:376].astype(float); ph = np.concatenate([ph[:, :110], ph[:, 210:]], 1).mean(1); ker = np.hanning(17); ker /= ker.sum(); ph = np.stack([np.convolve(np.pad(c, 8, 'edge'), ker, 'valid') for c in ph.T], 1)
    np.save('data/back.npy', ph); sky = [tuple(v * (.95, .85, .95)) for v in ph[:H]]; low = [[a * .5 + b for a, b in zip(sky[max(2 * H - 2 - y, 0)], (.2, .1, .4))] for y in range(H, 200)]
    dim = lambda c: [a * b + d for a, b, d in zip(c, (.5, .46, .52), (.5, .3, .5))]
    b, fields, peak = vec.movie(r, 2, sky + low, None, H, vec.pal16({perm[i]: dim(v) for i, v in COL.items()})); d = dots(); recs = []; p = 0; n = 0
    while p < len(b):
        l = int.from_bytes(b[p:p + 2], 'big'); rec = b[p:p + l]; p += l
        if rec[2] == 0: rec = rec[:4] + b[p - l + 4:p]; rec = (rec, d[n]); n += 1
        recs.append(rec)
    o = b''
    for i, x in enumerate(recs):
        if isinstance(x, tuple):                           # the drops lie at the end; the record's third word says where
            body = x[0][4:]; body += b'\0' * (len(body) & 1); q = x[1] + b'\0' * (len(x[1]) & 1); o += (6 + len(body) + len(q)).to_bytes(2, 'big') + x[0][2:4] + (6 + len(body)).to_bytes(2, 'big') + body + q
        else: o += x
    open('data/show.bin', 'wb').write(o + b'\0\0'); open('src/show.h', 'w').write('#define DROPS %d\n#define FIELDS %d\n' % (N, fields)); print(NS, 'splinters', fields, 'fields', len(o), 'bytes,', len(o) // len(r), 'a picture, drops', sum(map(len, d)) // len(d))
