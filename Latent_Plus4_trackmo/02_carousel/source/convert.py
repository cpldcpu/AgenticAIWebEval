"""A world becomes data for the Plus/4 ($7100-$F3FF) and an exact model (build/modelN.pkl). convert.py WORLD ..."""
import pickle, sys, numpy as np
from scipy import ndimage as nd
import lights, scenes, show
from ted import PAL
CW, CH, NP0 = 40, 25, 216
def cluster(X, n, k, rounds=25, seed=1):
    if len(X) <= k: return np.concatenate([X, np.zeros((k - len(X), 64), X.dtype)])
    y = X.reshape(-1, 8, 8).astype(np.float32); F = feat(X); n = n.astype(np.float32); r = np.random.default_rng(seed); ff = (F ** 2).sum(1); dist = lambda c: np.maximum(0, ff[:, None] + (c ** 2).sum(1)[None] - 2 * F @ c.T); idx = [int(n.argmax())]; d = dist(F[idx]).ravel()
    for _ in range(k - 1): j = int(r.choice(len(F), p=(d * n).astype(float) / (d * n).astype(float).sum())); idx.append(j); d = np.minimum(d, dist(F[[j]]).ravel())
    idx = np.array(idx)
    for _ in range(rounds):
        a = dist(F[idx]).argmin(1); S = np.zeros((k, F.shape[1]), np.float32); np.add.at(S, a, F * n[:, None]); N = np.bincount(a, n, k); e = ((F - (S / np.maximum(N, 1e-9)[:, None])[a]) ** 2).sum(1); o = np.lexsort((e, a)); f = np.r_[True, a[o][1:] != a[o][:-1]]; new = idx.copy(); new[a[o][f]] = o[f]
        if (new == idx).all(): break
        idx = new
    return X[idx]
def feat(x): x = x.astype(np.float32); return np.concatenate([x * .55, nd.gaussian_filter(x.reshape(-1, 8, 8), (0, .9, .9), mode='nearest').reshape(-1, 64)], 1)
def convert(w):
    s = scenes.get(w); TK = lights.table(w, s); rot = 0 if w in (0, 6, 7) else 1; TS = [(l[2], l[5] * i) for l in show.SCRIPT[w] for i in ((0,) if not l[5] else (0, 12, 24, 40))]; TS = sorted(set(TS)); FE = [np.concatenate([PAL[lights.classcols(s, TK, k, *t, rot)] / 255. for t in TS], 1) / np.sqrt(len(TS)) for k in range(s.n)]
    L = np.zeros((s.n, 1000, 64), np.uint8); P = np.zeros((s.n, 1000, 2), int); third = 0
    for k in range(s.n):
        c = s.V[k].reshape(CH, 8, CW, 8).swapaxes(1, 2).reshape(-1, 64); F = FE[k]
        for i in range(1000):
            u, inv, n = np.unique(c[i], return_inverse=True, return_counts=True)
            if len(u) == 1: P[k, i] = u[0]; continue
            D = ((F[u][:, None] - F[u][None]) ** 2).sum(2) + 1e-4 * (1 - np.eye(len(u))); best = (9e9, 0, 1)
            for x in range(len(u)):
                for y in range(x + 1, len(u)):
                    e = float((np.minimum(D[:, x], D[:, y]) * n).sum())
                    if e < best[0]: best = (e, x, y)
            _, x, y = best; third += int(n.sum() - n[x] - n[y]); l = (D[:, y] < D[:, x])[inv]; a, b = u[x], u[y]
            if l.sum() > 32 or (l.sum() == 32 and l[0]): l = ~l; a, b = b, a
            L[k, i] = l; P[k, i] = a, b
    edge = (P[..., 0] != P[..., 1]) & L.any(2); P[~edge, 1] = P[~edge, 0]; X = L[edge]
    if s.sym:                                                              # 256 patterns and their mirror images
        x8 = X.reshape(-1, 8, 8); wt = np.arange(8) - 3.5; mx = (x8 * wt).sum((1, 2)); my = (x8 * wt[None, None] * wt[None, :, None]).sum((1, 2)); fl = (mx > 0) | ((mx == 0) & (my > 0)); Y = np.where(fl[:, None, None], x8[:, :, ::-1], x8).reshape(-1, 64)
    else: Y = X
    q = np.packbits(Y, axis=1); _, first, n = np.unique(q, axis=0, return_index=True, return_counts=True); T = cluster(Y[first], n, 256 if s.sym else 512); LIB = np.concatenate([T, T.reshape(-1, 8, 8)[:, :, ::-1].reshape(-1, 64)]) if s.sym else T
    A, B = feat(X), feat(LIB); code = np.full(edge.shape, -1); code[edge] = ((A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None] - 2 * A @ B.T).argmin(1); bad = (X != LIB[code[edge]]).sum() / s.n
    pr, ii, cn = np.unique(P[edge], axis=0, return_inverse=True, return_counts=True); ii = ii.ravel(); npall = len(pr)
    if len(pr) > NP0:
        o = np.argsort(-cn, kind='stable'); FF = np.mean(FE, 0); DD = ((FF[:, None] - FF[None]) ** 2).sum(2); keep = o[:NP0]
        for r in o[NP0:]: ii[ii == r] = keep[(DD[pr[r, 0], pr[keep, 0]] + DD[pr[r, 1], pr[keep, 1]]).argmin()]
        P[edge] = pr[ii]
    pr, ii = np.unique(P[edge], axis=0, return_inverse=True); PI = np.full(edge.shape, -1); PI[edge] = ii.ravel(); used = P.any((0, 2)).reshape(CH, CW); used |= used[:, ::-1]; rowa = [int(np.where(u)[0][0]) if u.any() else 20 for u in used]
    assert s.NC <= 40 and len(pr) <= NP0; LT, K = TK; pad = lambda v, n: bytes(int(x) & 255 for x in v).ljust(n, b'\0')
    T_ = pad([s.NC], 1) + pad(rowa, 25) + pad(lights.dirs(s), 40) + pad(K, 40) + pad(pr[:, 0], NP0) + pad(pr[:, 1], NP0) + pad([l[0] for l in LT], 28)
    for f in range(5): T_ += b''.join(pad([x[f] for x in l[1:]], 12) for l in LT)
    lib = np.packbits(LIB, axis=1); H_ = b''.join(lib[:, r].tobytes() for r in range(8)); org = 0x7100 + 4096 + 200; body = bytearray(); ptr = {n: [] for n in 'pic pat bnk lst'.split()}; tot = [0] * 4
    for k in range(s.n):
        m, p, bb = bytearray(), bytearray(), []
        for y in range(CH):
            for x in range(rowa[y], CW - rowa[y]):
                i = y * CW + x
                if edge[k, i]: m.append(int(PI[k, i])); p.append(int(code[k, i]) & 255); bb.append(int(code[k, i]) >> 8)
                else: m.append(NP0 + int(P[k, i, 0]))
        lst = sorted({int(x) for x in PI[k][edge[k]]}); assert len(lst) < 128
        for j, (n, d) in enumerate((('pic', bytes(m)), ('pat', bytes(p)), ('bnk', np.packbits(np.array(bb, np.uint8)).tobytes()), ('lst', bytes([len(lst)]) + bytes(lst)))): ptr[n].append(org + len(body)); body += d; tot[j] += len(d)
    P_ = b''.join(pad([a & 255 for a in ptr[n]], 25) + pad([a >> 8 for a in ptr[n]], 25) for n in ('pic', 'pat', 'bnk', 'lst')); tail = show.block(w) + T_; img = H_ + P_ + bytes(body); at = 0xF400 - len(tail); end = 0x7100 + len(img)
    print(f'world {w}: classes {s.NC}, pairs {npall}->{len(pr)}, cells {sum(20 - a for a in rowa) * 2}, edges per picture {tot[1] / s.n:.0f}, wrong dots {bad:.0f}+{third / s.n:.0f}, ends ${end:04X} of ${at:04X}', flush=True); assert end <= at, 'too big'
    parts = [(0x7100, img), (at, tail)]; pickle.dump(parts, open(f'build/world{w}.pkl', 'wb')); pickle.dump(dict(w=w, code=code.astype(np.int16), P=P.astype(np.uint8), LIB=LIB, TK=TK, NOR=s.NOR, NC=s.NC, MIR=s.MIR, rot=rot, rowa=rowa), open(f'build/model{w}.pkl', 'wb')); return len(tail), len(T_)
if __name__ == '__main__':
    for w in map(int, sys.argv[1:]): a, t = convert(w)
    open('build/tab.inc', 'w').write(f'TLEN = {t}\nSLEN = {a - t}\n')
    by = lambda v: '\n'.join('        .byte ' + ','.join(str(int(x) & 255) for x in v[i:i + 16]) for i in range(0, len(v), 16)) + '\n'; import lights as l
    open('build/math.inc', 'w').write('sq0:\n' + by(l.SQ) + 'cos0:\n' + by(np.abs(l.COS) | np.where(l.COS < 0, 128, 0))); open('build/level.inc', 'w').write(by(l.LV * 16)); open('build/freq.inc', 'w').write('flo:\n' + by([x & 255 for x in show.FREQ]) + 'fhi:\n' + by([x >> 8 for x in show.FREQ]))
