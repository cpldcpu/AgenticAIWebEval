# The crane: a real crease pattern, folded by a solver that keeps every panel rigid. -> data/crane.npz: corner positions per step
import numpy as np, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S2 = 2 ** .5; r = S2 - 1
V = {'O': (0, 0), 'A': (S2, 0), 'C': (-S2, 0), 'B': (0, S2), 'D': (0, -S2), 'FB': (0, r), 'FD': (0, -r)}
for sx in (1, -1):
    for sy in (1, -1): V[f'I{sx}{sy}'] = (sx * r, sy * r); V[f'M{sx}{sy}'] = (sx * S2 / 2, sy * S2 / 2)
CUTS = {1: [(.93, .90), (.36, .27)], -1: [(.93, .90)]}      # reverse folds: distances from the tip on the spine and the bisector
F = []; C = {}                                             # faces; creases: pair -> (sign, stage)
def crease(a, b, *k): C[frozenset((a, b))] = k
def at(p, q, d): p, q = np.array(p), np.array(q); return tuple(p + (q - p) * d / np.linalg.norm(q - p))
for sx, tip in ((1, 'A'), (-1, 'C')):
    n = len(CUTS[sx])
    for i, (a, b) in enumerate(CUTS[sx]):
        V[f'P{sx}{i}'] = at(V[tip], (0, 0), a)
        for sy in (1, -1): V[f'Q{sx}{sy}{i}'] = at(V[tip], V[f'I{sx}{sy}'], b); V[f'R{sx}{sy}{i}'] = at(V[tip], V[f'M{sx}{sy}'], a)
    for sy, w in ((1, 'B'), (-1, 'D')):
        I, M, FW = f'I{sx}{sy}', f'M{sx}{sy}', 'F' + w
        p, q, e = 'O', I, M
        for i in range(n):
            P, Q, R = f'P{sx}{i}', f'Q{sx}{sy}{i}', f'R{sx}{sy}{i}'
            F += [(p, P, Q, q), (q, Q, R, e)]
            crease(q, Q, 1, 'petal'); crease(p, P, -1 if i % 2 == 0 else 1, 'base' if i == 0 else ('spine', i))
            s = REV = 1 if i % 2 == 0 else -1
            crease(P, Q, s, ('rev', sx, i)); crease(Q, R, -s, ('rev', sx, i))
            p, q, e = P, Q, R
        F += [(p, tip, q), (q, tip, e)]
        crease(q, tip, 1, 'petal'); crease(p, tip, 1 if n % 2 else -1, ('spine', n))
        F += [('O', I, FW), (FW, I, w), (I, M, w)]
        crease('O', I, 1, 'base'); crease(I, w, 1, 'petal'); crease(I, FW, -1, 'wing'); crease(I, M, 1, 'mid')
        crease('O', FW, 0, 'flat'); crease(FW, w, 0, 'flat')
N = list(V); ix = {n: i for i, n in enumerate(N)}; P2 = np.array([V[n] for n in N])
def ccw(f):
    p = P2[[ix[n] for n in f]]; a = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    return tuple(ix[n] for n in (f if a > 0 else f[::-1]))
F = [ccw(f) for f in F]
hinges = []
for i, f in enumerate(F):
    for j, g in enumerate(F):
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            if i < j and any((g[m], g[(m + 1) % len(g)]) == (b, a) for m in range(len(g))):
                c = [x for x in f if x not in (a, b)]; d = [x for x in g if x not in (a, b)]
                hinges.append((a, b, c[0], d[0], *C.get(frozenset((N[a], N[b])), (0, 'flat'))))
pairs = sorted({(min(a, b), max(a, b)) for f in F for a in f for b in f if a != b})
pa, pb = np.array(pairs).T; rest = np.linalg.norm(P2[pa] - P2[pb], axis=1)
ha, hb, hc, hd = np.array([h[:4] for h in hinges]).T
quads = [f for f in F if len(f) == 4]
def angles(X):
    e = X[..., hb, :] - X[..., ha, :]; e = e / np.linalg.norm(e, axis=-1, keepdims=True)
    n1 = np.cross(e, X[..., hc, :] - X[..., ha, :]); n2 = np.cross(X[..., hd, :] - X[..., ha, :], e)
    n1 /= np.linalg.norm(n1, axis=-1, keepdims=True); n2 /= np.linalg.norm(n2, axis=-1, keepdims=True)
    return np.arctan2((np.cross(n1, n2) * e).sum(-1), (n1 * n2).sum(-1))
PULL = None                                               # (corners, places, weight): steers the tips during a reverse fold
def residual(X, target, weight):
    l = np.linalg.norm(X[..., pa, :] - X[..., pb, :], axis=-1) - rest
    a = angles(X) - target; a = (a + np.pi) % (2 * np.pi) - np.pi
    out = [l * 30, a * weight, X.mean(-2) * .1]
    if PULL: d = (X[..., PULL[0], :] - PULL[1]) * PULL[2]; out.append(d.reshape(*d.shape[:-2], -1))
    return np.concatenate(out, -1)
def solve(X, target, weight, it=25):
    n = X.size; lam = 1e-4; r0 = residual(X, target, weight); E = np.eye(n).reshape(n, -1, 3) * 1e-6
    for _ in range(it):
        J = ((residual(X + E, target, weight) - r0) / 1e-6).T
        while True:
            d = -np.linalg.solve(J.T @ J + lam * np.eye(n), J.T @ r0).reshape(-1, 3); m = abs(d).max()
            if m > .2: d *= .2 / m
            r1 = residual(X + d, target, weight)
            if r1 @ r1 < r0 @ r0 or lam > 1e6: break
            lam *= 6
        if lam > 1e6: break
        done = (r0 @ r0 - r1 @ r1) < 1e-9; X = X + d; r0 = r1; lam = max(lam / 5, 1e-9)
        if done: break
    return X
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
FULL = np.radians(172)
def goal(base, petal, wing):                               # up to the bird base, and the wings
    T = []
    for *_, sign, st in hinges:
        v = {'flat': 0, 'base': base * FULL, 'petal': petal * FULL, 'wing': petal * FULL - wing * np.radians(80),
             'mid': base * (1 - petal) * FULL + wing * np.radians(80)}.get(st, 0)
        if st[0] == 'spine': v = -base * FULL; sign = 1
        T.append(sign * v)
    return np.array(T), np.full(len(T), .3)
def place(X):                                              # upright, the neck along +x
    g = lambda *n: X[[ix[k] for k in n]].mean(0)
    x = g('I11', 'I1-1') - g('I-11', 'I-1-1'); x /= np.linalg.norm(x)
    y = g('I11', 'I-11') - g('I1-1', 'I-1-1'); y -= x * (x @ y); y /= np.linalg.norm(y)
    return (X - X[0]) @ np.array([x, y, np.cross(x, y)]).T
mir = np.array([ix[n] for n in [('D' if n == 'B' else 'B' if n == 'D' else 'FD' if n == 'FB' else 'FB' if n == 'FD' else
      next((m for m in N if n[0] == m[0] and np.allclose(V[m], (V[n][0], -V[n][1]))), n)) for n in N]])
def even(X): X = place(X); return (X + X[mir] * (1, -1, 1)) / 2     # the crane is the same left and right
def beyond(sx, i): return [k for k, n in enumerate(N) if n == ('A' if sx > 0 else 'C') or (n[0] in 'PQR' and n[1:].startswith(str(sx)) and int(n[-1]) > i)]
def reflect(X, sx, i):                                     # the end of an inside reverse fold: everything beyond the crease mirrored
    X = X.copy(); P, Q = X[ix[f'P{sx}{i}']], X[ix[f'Q{sx}1{i}']]; d = Q - P; d[1] = 0; n = np.array([d[2], 0, -d[0]]); n /= np.linalg.norm(n)
    b = beyond(sx, i); X[b] -= 2 * ((X[b] - P) @ n)[:, None] * n; return X
def report(k, t, X, T): print(k, t, 'stretch %.4f' % abs(np.linalg.norm(X[pa] - X[pb], axis=1) - rest).max(), 'angle error %.1f' % np.degrees(abs((angles(X) - T + np.pi) % (2 * np.pi) - np.pi).max()), flush=True)
def slide(X, sx, i, k):                                    # an inside reverse fold whose crease travels from the tip to its place: exact at every k
    X = X.copy(); tip = ix['A' if sx > 0 else 'C']; a, b = np.array(CUTS[sx][i]) * max(k, .004)
    on = lambda n, d: X[tip] + (X[ix[n]] - X[tip]) * d / np.linalg.norm(X[ix[n]] - X[tip])
    up = (lambda k, sy: ('O', f'I{sx}{sy}', f'M{sx}{sy}')[k]) if i == 0 else (lambda k, sy: (f'P{sx}0', f'Q{sx}{sy}0', f'R{sx}{sy}0')[k])
    new = {f'P{sx}{i}': on(up(0, 1), a)}
    for sy in (1, -1): new[f'Q{sx}{sy}{i}'] = on(up(1, sy), b); new[f'R{sx}{sy}{i}'] = on(up(2, sy), a)
    for n, v in new.items(): X[ix[n]] = v
    if i + 1 < len(CUTS[sx]):                              # the next crease has not begun: it waits at the tip
        for n in (f'P{sx}1', f'Q{sx}11', f'Q{sx}-11', f'R{sx}11', f'R{sx}-11'):
            w = new[n[:-1] + '0']; X[ix[n]] = X[tip] + (w - X[tip]) * .004
    return reflect(X, sx, i)
WING, FLAP = 70, 40
if __name__ == '__main__':
    X = np.c_[P2, np.zeros(len(P2))]; X[:, 2] = .02 * (1 - np.hypot(*P2.T)); X[ix['A'], 2] -= .01
    out = []
    for name in ('base', 'petal'):
        for t in range(0 if name == 'base' else 1, 91):
            s = ease(t / 90); T, W = goal(s if name == 'base' else 1, 0 if name == 'base' else s, 0)
            X = even(solve(X, T, W)); out.append(X)
            if t % 30 == 0: report(name, t, X, T)
    B = X
    for t in range(1, 61): X = slide(slide(B, 1, 0, ease(t / 60)), -1, 0, ease(t / 60)); out.append(X)
    B = X
    for t in range(1, 41): X = slide(B, 1, 1, ease(t / 40)); out.append(X)
    B = X
    for t in range(1, WING + FLAP + 1):                    # the wings turn on the line through I, F and I: exact as well. The last steps are for the flight
        s = ease(t / WING) if t <= WING else 1 + .35 * (t - WING) / FLAP
        X = B.copy()
        for sy, w in ((1, 'B'), (-1, 'D')):
            a = X[ix[f'I1{sy}']]; e = X[ix[f'I-1{sy}']] - a; e /= np.linalg.norm(e); v = X[ix[w]] - a; h = np.radians(82) * s * sy
            X[ix[w]] = a + v * np.cos(h) + np.cross(e, v) * np.sin(h) + e * (e @ v) * (1 - np.cos(h))
        out.append(X)
    np.savez('data/crane.npz', X=np.array(out), names=N, faces=np.array([f + (-1,) * (4 - len(f)) for f in F]))
