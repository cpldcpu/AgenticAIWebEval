"""Mosaic floor: 48 slopes x 20 cuts in six bitmaps ($2000-$DFFF), 51 cells for each cut, 5 rows of 8 cuts in 256 cells; tables"""
import os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import play
G = D + '/../../gen/'; g = play.setup(); L = play.store(g)
if __name__ == '__main__':
    M = np.zeros(0xC000, np.uint8); pk = (L.reshape(48, 20, 51, 4) * np.array([64, 16, 4, 1])).sum(-1).astype(np.uint8)
    for j in range(48):
        for k in range(20): q = k + 20 * (j & 1); o = (j >> 1) * 2048 + (q >> 3) * 408 + (q & 7); M[o:o + 408:8] = pk[j, k]
    M.tofile(G + 'floor_maps.bin'); P = [play.params(g, t) for t in range(play.NF)]                    # slope, x0, k, their steps, limit, wrap
    r = lambda v: np.floor(v * 256 + .5).astype(int); pp = r(g.P); J = r(g.s / g.c * 256); st = {}; sg = lambda v: v - 65536 if v > 32767 else v
    for j, x, k, dx, dk, lim, W, J2 in P: st.setdefault(j * 2 + int(W < 32768), []).append((sg(dx), sg(dk)))
    dx, dk = np.zeros((2, 96), int)
    for q, v in st.items(): dx[q], dk[q] = min(a for a, b in v), min(b for a, b in v)                    # the least steps for each slope; each frame adds 0-15 and 0-15 times 4
    s = np.array([[q := j * 2 + (W < 32768), x & 255, x >> 8, k & 255, k >> 8, (sg(a) - dx[q]) * 16 + (sg(b) - dk[q] >> 2)] for j, x, k, a, b, lim, W, J2 in P]); assert s.max() < 256 and max((sg(p[3]) - dx[p[0] * 2 + (p[6] < 32768)]) for p in P) < 16
    s = s.astype(np.uint8); s[:341].tofile(G + 'floor_s1.bin'); s[341:441].tofile(G + 'floor_s2.bin'); s[441:].tofile(G + 'floor_s3.bin')
    for n, v in dict(P=pp, J=-J, DX=dx, DK=dk).items(): (v & 255).astype(np.uint8).tofile(f'{G}floor_{n}L.bin'); (v >> 8 & 255).astype(np.uint8).tofile(f'{G}floor_{n}H.bin')
    for n, v in dict(C15=play.C15, C16=play.C16, LP=play.LP).items(): v.astype(np.uint8).tofile(f'{G}floor_{n}.bin')
