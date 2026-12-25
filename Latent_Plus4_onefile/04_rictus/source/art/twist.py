"""The twisting column: one line of it for 40 angles (a quarter turn), 160 dots across -> gen/tw.bin: 5 x 8 lines as a row of cells, gen/tw_a.bin, tw_c.bin: colours of the 40 cells, gen/rain.bin"""
import os
import numpy as np
from PIL import Image
from ted import PAL, bn
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen'); NP = 40; S = 4
th = np.linspace(0, 2 * np.pi, 7200, endpoint=False); r = 46 * (.80 + .20 * np.cos(4 * th)) * (1 + .05 * np.cos(8 * th)); X, Z = r * np.cos(th), r * np.sin(th)
nx, nz = np.gradient(Z), -np.gradient(X); l = np.hypot(nx, nz); nx, nz = nx / l, nz / l; hol = np.clip((r / 46 - .6) / .4, 0, 1)                         # dark in the hollows
W = 160 * S; img = np.zeros((NP, W)); cov = np.zeros((NP, W), bool)
for p in range(NP):
    a = p / NP * np.pi / 2; c, s = np.cos(a), np.sin(a); x = X * c - Z * s; z = X * s + Z * c; mx, mz = nx * c - nz * s, nx * s + nz * c
    i = np.round((x / 1.0 + 80) * S).astype(int); o = np.argsort(z); d = np.clip(mx * .55 + mz * .83, 0, 1); v = (.20 + .68 * d + .5 * d ** 14) * (.34 + .66 * hol)
    img[p, i[o]] = v[o]; cov[p, i[o]] = True
    k = np.flatnonzero(cov[p]); lo, hi = k.min(), k.max(); img[p, lo:hi + 1] = np.interp(np.arange(lo, hi + 1), k, img[p, k]); cov[p, lo:hi + 1] = True
def pack(q, name): b = (q.reshape(NP, 40, 4) * [64, 16, 4, 1]).sum(2).astype(np.uint8); open(os.path.join(G, name + '.bin'), 'wb').write(b''.join(b[k * 8:k * 8 + 8].T.tobytes() for k in range(5)))   # 01, 10: the cell's colours; 11: $FF16, new on every line
v = img.reshape(NP, 160, S).mean(2); c = cov.reshape(NP, 160, S).mean(2); n = bn(NP, 160) - .5
q = np.clip(np.round(v * 3.15 - .12 + n * .38), 0, 3).astype(int); q[c < .5] = 0; pack(q, 'tw')
# the second one: a square pillar; each side has a frame and a panel in the colours of $FF16
RC = 57; q2 = np.zeros((NP, 160), int)
for p in range(NP):
    a = p / NP * np.pi / 2; x = (np.arange(160 * 8) + .5) / 8 - 80; r = np.zeros((160 * 8), int)
    for f in range(-1, 3):                                                 # sides that may face us
        t = a + f * np.pi / 2 - np.pi / 4; nzf = np.cos(t)
        if nzf <= .01: continue
        cx, h = RC / 2 ** .5 * np.sin(t), RC / 2 ** .5 * nzf; u = (x - cx) / h; m = np.abs(u) <= 1; d = max(0., np.cos(t - .5)); w = 1.2 / h
        base = 2 if d > .62 else 1; pan = 3 if d > .8 else 2 if d > .45 else 1
        r[m] = np.where(np.abs(u[m]) > 1 - w * 1.4, 3 if d > .7 else 2, np.where(np.abs(u[m]) > .66, base, np.where(np.abs(u[m]) > .66 - w * 1.6, 0, np.where(np.abs(u[m]) < .20, base if pan == 3 else 0, pan))))
    k = r.reshape(160, 8); q2[p] = [np.bincount(z, minlength=4).argmax() for z in k]
pack(q2, 'tw2')
for k in range(5): open(os.path.join(G, f'tw2_{k}.bin'), 'wb').write(open(os.path.join(G, 'tw2.bin'), 'rb').read()[k * 320:k * 320 + 320])
def cols(hues, lum=(0x10, 0x40)):                                          # colours from left to right: 01 dark, 10 middle
    f, g = [], []
    for x in range(40): t = min(max((x - 8) / 24, 0), .999); h = hues[int(t * len(hues))]; f.append((0x20 if h == 6 else lum[0]) | h); g.append(lum[1] | h)
    return f, g
SETS = [cols(h) for h in ((2, 11, 4, 14, 6, 13), (13, 6, 3, 12, 5, 15), (9, 8, 2, 11, 4, 14), (7, 10, 8, 2, 11, 4))]; C1, C2 = SETS[0]
pk = lambda c: bytes(a >> 4 | b & 0x70 for a, b in zip(*c)) + bytes((a & 15) << 4 | b & 15 for a, b in zip(*c))
open(os.path.join(G, 'tw_cols.bin'), 'wb').write(b''.join(pk(c)[:40] for c in SETS) + b''.join(pk(c)[40:] for c in SETS))
open(os.path.join(G, 'tw_a.bin'), 'wb').write(pk(SETS[0])[:40]); open(os.path.join(G, 'tw_c.bin'), 'wb').write(pk(SETS[0])[40:])
band = [0x77, 0x77, 0x67, 0x6A, 0x5A, 0x58, 0x68, 0x72, 0x62, 0x6B, 0x74, 0x64, 0x6E, 0x73, 0x63, 0x75, 0x65, 0x7F, 0x7F, 0x71, 0x71, 0x7F, 0x7A, 0x77]
rain = np.array([band[int(i / 4) % 24] for i in range(96)], np.uint8); open(os.path.join(G, 'rain.bin'), 'wb').write(np.tile(rain, 3)[:256].tobytes())
im = np.zeros((160, 480, 3), np.uint8); y = np.arange(160); ph = ((y * 1.0 + 9 * np.sin(y / 26)) * .625).astype(int) % NP; ph2 = (y * .3).astype(int) % NP
for x0, qq, pp, st in ((0, q, ph, 0), (160, q2, ph, 1), (320, q2, ph2, 2)):
    for k in range(160): pal = np.stack([np.zeros((160, 3)), PAL[np.repeat(SETS[st][0], 4)], PAL[np.repeat(SETS[st][1], 4)], np.tile(PAL[rain[k % 96]], (160, 1))]); im[k, x0:x0 + 160] = pal[qq[pp[k]], np.arange(160)]
Image.fromarray(im).resize((1920, 640), 0).save(os.path.join(G, 'tw.png'))
