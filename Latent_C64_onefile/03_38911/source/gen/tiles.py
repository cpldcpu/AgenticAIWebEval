"""From the picture to tiles: share shapes between cells, then merge the most similar ones until they fit."""
from itertools import permutations
import numpy as np
from paint import PAL
P = PAL.astype(float); D = np.sqrt(((P[:, None] - P[None]) ** 2 * [.3, .59, .11]).sum(2)) / 100


def reduce(bits, cols, target):
    """bits [rows, columns, 8], cols [rows, columns, 3] -> tiles [n, 8], index of each cell, colours of each cell, error"""
    R, C = bits.shape[:2]; n = R * C; px = np.stack([bits.reshape(n, 8) >> s & 3 for s in (6, 4, 2, 0)], 2).reshape(n, 32); full = np.concatenate([np.zeros((n, 1), int), cols.reshape(n, 3)], 1)
    want = np.take_along_axis(full, px, 1)                   # the colour that every dot should have
    # the order of the three colours is free: try all six and take the shape that is known already
    known = {}; shape = np.zeros((n, 32), int)
    for i in range(n):
        best = None; used = [k for k in (1, 2, 3) if (px[i] == k).any()]
        for p in permutations((1, 2, 3)):
            m = np.array([0, *p]); s = m[px[i]]; k = s.tobytes(); c = np.zeros(4, int)
            for u in used: c[m[u]] = full[i, u]
            if best is None or known.get(k, 0) > best[0]: best = known.get(k, 0), k, s, c
        known[best[1]] = known.get(best[1], 0) + 1; shape[i] = best[2]; full[i] = best[3]
    T, idx = np.unique(shape, axis=0, return_inverse=True); idx = idx.ravel(); start = len(T)
    # free colours of a cell may help when another tile takes over: give them the colour that is most common next to it
    cost = np.zeros((len(T), len(T)), np.float32); perms = [np.array([0, *p]) for p in permutations((1, 2, 3))]
    how = {}
    for i in range(n):
        c = np.full(len(T), 1e9, np.float32); h = np.zeros(len(T), int)
        for j, p in enumerate(perms):
            f = np.zeros(4, int); f[p] = full[i]
            e = (D[f[T], want[i][None]] ** 2).sum(1)
            b = e < c; c[b] = e[b]; h[b] = j
        cost[idx[i]] += c; how[i] = h
    alive = np.ones(len(T), bool); to = np.arange(len(T)); np.fill_diagonal(cost, np.inf); err = 0; big = cost.copy()
    while alive.sum() > target:
        k = int(np.argmin(big)); a, b = divmod(k, len(T)); err += big[a, b]
        to[to == a] = b; alive[a] = False; row = cost[b].copy(); cost[b] += np.where(np.isinf(cost[a]), 0, cost[a]); big[b] = np.where(alive, cost[b], np.inf); big[b, b] = np.inf; big[a] = np.inf; big[:, a] = np.inf
    F = np.zeros((n, 4), int); I = to[idx]
    for i in range(n):
        if I[i] == idx[i]: F[i] = full[i]
        else: F[i][perms[how[i][I[i]]]] = full[i]
    got = np.take_along_axis(F, T[I], 1)
    return T, I.reshape(R, C), F[:, 1:].reshape(R, C, 3), got.reshape(R, C, 8, 4), start, int((got != want).sum())


if __name__ == '__main__':
    import os; HERE_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../build'); os.makedirs(HERE_, exist_ok=True)
    import town
    from PIL import Image
    c = town.build(); a, bits, cols, _ = town.cells(c.a)
    for t in (1258, ):
        T, I, F, got, start, bad = reduce(bits, cols, t); print('shapes', start, '->', len(np.unique(I)), '| dots changed', bad, '| colour sets', len(np.unique(F.reshape(-1, 3), axis=0)))
        o = got.transpose(0, 2, 1, 3).reshape(168, 640); im = Image.fromarray(PAL[o]).resize((2560, 336), 0); s = Image.new('RGB', (1280, 680)); s.paste(im.crop((0, 0, 1280, 336)), (0, 0)); s.paste(im.crop((1280, 0, 2560, 336)), (0, 344)); s.save(HERE_ + '/town3.png')
