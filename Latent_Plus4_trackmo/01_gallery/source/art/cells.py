"""Pictures for the row pointer rooms: 160 lines, cells of 4 x 4 dots with two colours of their own, black, and one colour for the whole picture"""
import os
import numpy as np
from PIL import Image
from fli import lab, P, COL
from ted import PAL, bn
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(HERE, '..', 'gen')
def convert(a, name, noise=4., lam=700):
    """a: 160 x 160 x 3: the lines of the picture, 160 dots across"""
    o = np.zeros((200, 160, 3)); o[16:176] = a; o[16] = o[175] = 0; L = lab(o); L[L[..., 0] < 4] = 0; d = L[..., 0] > 0; L[..., 0] += np.where(d, (bn(200, 160) - .5) * noise, 0)
    E = np.minimum(((L[:, :, None] - P[None, None]) ** 2 * [1, .7, .7]).sum(3), 4000); cells = E.reshape(50, 4, 40, 4, 121).transpose(0, 2, 1, 3, 4).reshape(2000, 16, 121)
    own = np.argsort(np.minimum(cells, cells[:, :, :1]).sum(1) - 60 * np.stack([(cells.argmin(2) == k).sum(1) for k in range(121)], 1), 1)[:, :20]; i, j = np.triu_indices(20, 1)       # black is always there
    Eo = np.take_along_axis(cells, own[:, None, :], 2); two = np.minimum(Eo[:, :, i], Eo[:, :, j]); best = None
    for g in [c for c in np.argsort(-np.bincount(E.argmin(2).ravel(), minlength=121)) if c][:24]:
        s = np.minimum(np.minimum(cells[:, :, 0], cells[:, :, g])[:, :, None], two).sum(1); e = s.min(1).sum()
        if best is None or e < best[0]: best = (e, g, s)
    e, g, s = best; base = np.minimum(cells[:, :, 0], cells[:, :, g]); u, v = np.zeros(2000, int), np.zeros(2000, int); tot = 0
    at = lambda a, b: (COL[a] >> 4 | COL[b] & 0x70, (COL[a] & 15) << 4 | COL[b] & 15)
    for k in range(2000):                                                  # colours like the neighbours' where that costs little: packs better
        nb = [q for q in ((k - 1) if k % 40 else None, k - 80 if k >= 80 else None, k - 40 if k >= 40 else None) if q is not None]; c = []
        for q in np.argsort(s[k])[:12]: a, b = own[k, i[q]], own[k, j[q]]; c += [(s[k, q], a, b), (s[k, q], b, a)]
        for q in nb: c.append((np.minimum(np.minimum(cells[k][:, u[q]], cells[k][:, v[q]]), base[k]).sum(), u[q], v[q]))
        ref = [at(u[q], v[q]) for q in nb[:2]]
        def cost(t): w = at(t[1], t[2]); return t[0] + lam * sum(min([w[z] != r[z] for r in ref] or [1]) for z in (0, 1))
        t = min(c, key=cost); tot += t[0]; u[k], v[k] = t[1], t[2]
    e = tot; four = np.stack([np.zeros(2000, int), u, v, np.full(2000, g)], 1); px = np.take_along_axis(cells, four[:, None, :], 2).argmin(2)
    seen = PAL[COL[np.take_along_axis(four, px, 1)]].reshape(50, 40, 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(200, 160, 3).astype(np.uint8); Image.fromarray(seen).resize((960, 600), 0).save(os.path.join(G, name + '.png'))
    b = px.reshape(50, 40, 4, 4).transpose(0, 2, 1, 3).reshape(200, 40, 4) @ np.array([64, 16, 4, 1]); bm = np.zeros(6400, np.uint8)
    for y in range(160): bm[y // 8 * 320 + np.arange(40) * 8 + y % 8] = b[y + 16]
    f, h = COL[u].reshape(50, 40), COL[v].reshape(50, 40); print(f'{name}: error {(e / 32000) ** .5:.1f}, {len(np.unique(seen.reshape(-1, 3), axis=0))} colours')
    return bm, [(f[r] >> 4 | h[r] & 0x70, (f[r] & 15) << 4 | h[r] & 15) for r in range(4, 44)], int(COL[g])                        # bitmap, half rows: brightness and hue of the cells, the shared colour
