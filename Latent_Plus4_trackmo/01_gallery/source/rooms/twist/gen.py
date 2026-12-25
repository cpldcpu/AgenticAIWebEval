"""Column: 50 angles of a quarter turn x 16 rows of texture = 800 lines in four bitmaps -> gen/twist_*.bin"""
import os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../../art']
import play as p
G = D + '/../../gen/'; NA, NV, CW = 50, 16, 24; W = CW * 4; R = 43.; Z = 170.
BAY = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16


def line(a, v):
    """codes of 96 wide dots: 0 background, 1 ivory, 2 dark, 3 colour"""
    out = np.zeros(W, np.uint8); th = (a + .5) / NA * np.pi / 2; xs = np.arange(W) + .5 - W / 2
    for f in range(4):
        t0 = th + f * np.pi / 2; a0 = np.array([R * np.cos(t0), R * np.sin(t0)]); b0 = np.array([-R * np.sin(t0), R * np.cos(t0)])       # corner f and the next; y points to us
        n = (a0 + b0) / 2; n = n / np.hypot(*n)
        if n @ (np.array([0, Z]) - a0) <= 0: continue
        d = b0 - a0; u = (xs * (Z - a0[1]) / Z - a0[0]) / (d[0] + xs * d[1] / Z); on = (u >= 0) & (u < 1); s = (max(0., n @ np.array([-.5, .866])) - .45) / .4    # light from the upper left
        U = u * 3; V = (v + .5) / NV / 2; loz = (abs((U % 1) - .5) + abs(V - .5)) < .5; border = (u < .03) | (u > .97); thr = BAY[v % 4, np.arange(W) % 4]
        out = np.where(on, np.where(loz & ~border, 3, np.where(np.where(border, s + .35, s) < thr, 2, 1)), out)
    return out


L = np.array([[line(a, v) for v in range(NV)] for a in range(NA)])
if __name__ == '__main__':
    M = np.zeros(0x8000, np.uint8); pk = (L.reshape(NA, NV, CW, 4) * np.array([64, 16, 4, 1])).sum(-1).astype(np.uint8)
    for a in range(NA):
        for v in range(NV): b = (a >= 25) + 2 * (v >> 3); o = b * 0x2000 + 128 + (a % 25) * 320 + (v & 7); M[o:o + CW * 8:8] = pk[a, v]
    M.tofile(G + 'twist_maps.bin'); i = np.arange(256); a5 = i * NA >> 8; row = (a5 % 25) * 40 + 16; f = p.fold(p.VT[i & 127])
    for n, t in dict(T1=p.T1[:512] & 255, RL=row & 255, RH=row >> 8, BA=np.concatenate([8 + 8 * (a5 >= 25) + k for k in range(4)]), LUM=p.LUMS * 16, SV=f & 7, VB=(f >> 3) * 16, HUE=np.array(p.HUES)[(p.VT[i & 127] >> 5) & 3], SX=p.SX).items():
        np.asarray(t).astype(np.uint8).tofile(f'{G}twist_{n}.bin')
