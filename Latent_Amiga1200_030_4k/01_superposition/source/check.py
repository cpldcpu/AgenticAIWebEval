"""What the 68030 should draw, from src/data.i alone: check/python.png"""
import re, os, numpy as np; from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); t = open(D + '/src/data.i').read(); w = np.array([int(v) for l in t[t.index('weights:'):t.index('runs:')].split('\n')[1:] if 'dc.b' in l for v in l.split('dc.b')[1].split(',')])
d16 = np.array([int(v) for v in re.search(r'dither:\s*dc.w\s*(\S+)', t)[1].split(',')]).reshape(4, 4); NX, NY, KO = 33, 25, 16; n = 5 * NX + 5 * NY + 10 * (KO + 1) + 24
def lin(p, st): f = np.arange(st); return np.stack([p[..., k:k + 1] * 16 + ((p[..., k + 1:k + 2] - p[..., k:k + 1]) * 16 // st) * f >> 4 for k in range(p.shape[-1] - 1)], -2).reshape(*p.shape[:-1], -1)
def picture(v, breath=3):          # the breath adds 0 to 6 to the sum of the inner curves
    r, i = [], 0
    for a, b in ((5, NX), (5, NY), (10, KO + 1), (6, 4)): r.append(np.cumsum(v[i:i + a * b].reshape(a, b), 1)); i += a * b
    fx, fy, o, pal = r; X, Y = lin(fx, 4) & 255, lin(fy, 4) & 255; T = lin(o[:5], 16) * 256 + lin(o[5:], 16)
    s = sum(T[j][(X[j][None] + Y[j][:, None] + breath) & 255] for j in range(5)); p = np.concatenate([s[:, :1] * 0, s[:, :-1]], 1); z = np.stack([p + s, 2 * s], 2).reshape(96, 256) + np.tile(d16[::-1], (24, 64))
    z = z & 65535; L = (((z >> 8) + 16 & 255) - 48).clip(0, 191) // 6; c = z & 255; C = np.where(c < 128, c, np.where(c < 192, 127, 0)) >> 4
    q = pal.reshape(2, 3, 4); u = np.arange(32) * 24; k, f = u >> 8, (u & 255) / 256; P = q[:, :, k] * (1 - f) + q[:, :, k + 1] * f; c8 = np.arange(8)[:, None, None] / 8; P = (P[0] * (1 - c8) + P[1] * c8) * 2
    return P[C, :, L].clip(0, 255).astype(np.uint8)
def colour0(v): p = np.cumsum(v[-24:].reshape(6, 4), 1)[:3, 0] * 2; return p.clip(0, 255)
if __name__ == '__main__': A = [picture(w[i:i + n]) for i in range(0, len(w), n)]; Image.fromarray(np.concatenate([a.repeat(2, 0) for a in A[:3]], 1)).save(D + '/../check/python.png')
