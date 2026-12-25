"""Pattern: a torus that turns about its own axis. Its outline and its light stay as they are, so every block (2 x 4 pixels) of the picture keeps
its place in the pattern but for one number that is the same everywhere. -> gen/torus_code.inc (one line of loads for each cell), torus_tex.bin
(patterns of 16 x 16), torus_att.bin"""
import math, os, sys, numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../art'); G = D + '/../../gen/'
from ted import PAL
COLS, ROWS, C0, R0 = 28, 22, 6, 1; W, H = COLS * 8, ROWS * 8; R1, R2, TILT, ROLL = 71., 35., .86, .30; NU, NV = 128, 48


def trace():
    X, Y = np.meshgrid(np.arange(W // 2) * 2 + 1 - W / 2, np.arange(H // 4) * 4 + 2 - H / 2); ct, st, cr, sr = math.cos(TILT), math.sin(TILT), math.cos(ROLL), math.sin(ROLL)
    x, y = X * cr + Y * sr, -X * sr + Y * cr; z = np.full(X.shape, -150.); hit = np.zeros(X.shape, bool)
    def at(z): k = 1 + z / 420.; a, b = x * k, y * k; return a, b * ct - z * st, b * st + z * ct
    for i in range(240): a, b, c = at(z); d = np.hypot(np.hypot(a, b) - R1, c) - R2; hit |= np.abs(d) < .05; z = np.where(hit, z, z + d * .8)
    ok = hit & (z < 200); a, b, c = at(z); q = np.hypot(a, b) - R1; t = np.arctan2(b, a); n = np.stack([np.cos(t) * q, np.sin(t) * q, c], -1) / R2
    n = n @ np.array([[1, 0, 0], [0, ct, -st], [0, st, ct]]); nx, ny = n[..., 0] * cr - n[..., 1] * sr, n[..., 0] * sr + n[..., 1] * cr
    L = np.array([-.55, -.62, -.56]); L /= np.linalg.norm(L); l = np.clip(nx * L[0] + ny * L[1] + n[..., 2] * L[2], 0, 1); return ok, t / 2 / np.pi % 1 * NU, np.arctan2(c, q) / 2 / np.pi % 1 * NV, l


RAMP = [0x02, 0x12, 0x22, 0x32, 0x38, 0x48, 0x58, 0x57, 0x67, 0x77, 0x71]
def tiles():                                                                 # u, v 0-15: four patterns that fit together on all sides
    v, u = np.mgrid[0:16, 0:16]; A = ((u // 8 + v // 8) & 1); B = (((u + v) // 4) & 1); a, b = (u + .5) % 8 - 4, (v + .5) % 8 - 4; C = (np.hypot(a, b) < 2.7) * 1; E = ((u % 8 < 6) & (v % 8 < 6)) * 1; return [A, C, B, E]


if __name__ == '__main__':
    ok, u, v, l = trace(); ui = np.floor(u).astype(int); vi = np.floor(v - ui / 16.).astype(int)                # the place, sheared: 16 steps along u are one along v
    A = (ui + 16 * vi) & 255; code = []; att = np.zeros((25, 40), np.uint8); n = cyc = 0
    for r in range(ROWS):
        for c in range(COLS):
            o = ok[r * 2:r * 2 + 2, c * 4:c * 4 + 4]
            if not o.any(): continue
            q = A[r * 2:r * 2 + 2, c * 4:c * 4 + 4]; m = l[r * 2:r * 2 + 2, c * 4:c * 4 + 4]; att[r + R0, c + C0] = RAMP[min(10, int((.05 + .95 * m[o].mean()) * 11))]; op = 'lda'; n += 1; cyc += 5 + 4 * o.sum()
            for j in range(2):
                for i in range(4):
                    if o[j, i]: code.append(f' {op} TX+{(j * 4 + i) * 512 + q[j, i]},x'); op = 'ora'
            code.append(f' sta SCR+{(r + R0) * 40 + c + C0}')
    open(G + 'torus_code.inc', 'w').write('\n'.join(code) + '\n'); att.tofile(G + 'torus_att.bin'); T = []
    p = np.arange(256) % 16; q = np.arange(256) // 16
    for t in tiles(): V = np.arange(256)[:, None]; T.append(np.array([t[int(np.floor(k // 16 + (k % 16) / 16.)) % 16, k % 16] for k in range(256)]))
    np.concatenate(T).astype(np.uint8).tofile(G + 'torus_tex.bin'); print(f'torus: {n} cells, {cyc} cycles, {len(code) * 3} bytes')
    ch = np.zeros((256, 8), np.uint8)                                          # the characters: 4 x 2 blocks, one bit each
    for k in range(256):
        for y in range(8): ch[k, y] = sum(3 << (6 - 2 * i) for i in range(4) if k >> (y // 4 * 4 + i) & 1)
    ch.tofile(G + 'torus_chr.bin')
