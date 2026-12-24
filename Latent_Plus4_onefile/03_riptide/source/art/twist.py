"""The tower: every line of a square pillar with the dragon's eye on each side, for 32 angles of a quarter turn and the 8 different rows of the texture
-> gen/tower.bin: brightness (32 x 8 x 16 cells), hues"""
import os
import numpy as np
from PIL import Image
from roto import TEX
from ted import PAL
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen'); NA, NC = 32, 16
t = TEX['eye'].copy()
t[:, 0] = t[:, 15] = 0x48; t[0] = 0x32
lum, hue = np.zeros((NA, 8, 32), int), np.zeros((NA, 8, 32), int); R = 15.9; h = R / np.sqrt(2)
for a in range(NA):
    th = (a + .5) / NA * np.pi / 2 - np.pi / 4
    for b in range(32):
        x = b - 15.5
        for k in (-1, 0, 1):
            f = th + k * np.pi / 2; c, s = np.cos(f), np.sin(f)             # the side that looks along (s, c); its points: h * (s, c) + q * (c, -s)
            if c <= .02: continue
            q = (x - h * s) / c
            if abs(q) <= h:
                u = min(15, int((q + h) / (2 * h) * 16)); l = c * .87 - s * .34 + .16
                for v in range(8):
                    p = t[v, u]; hu = p & 15; lu = p >> 4
                    if hu: hue[a, v, b] = hu; lum[a, v, b] = np.clip(round(lu * l + (.35 if l > .9 else -.25)), 0, 7)
pack = lambda m, hi: (m[..., 0::2] << 4 | m[..., 1::2] if hi else m[..., 1::2] << 4 | m[..., 0::2]).astype(np.uint8)
open(os.path.join(OUT, 'tower.bin'), 'wb').write(pack(lum, 1).tobytes() + pack(hue, 0).tobytes())
open(os.path.join(OUT, 'sine.bin'), 'wb').write(np.round(127 * np.sin(np.arange(256) * np.pi / 128)).astype(np.int8).tobytes())
if __name__ == '__main__':
    o = []
    for tw in (0, .35, 1.1):
        im = np.zeros((40, 32), int)
        for r in range(40): a = int(6 + r * tw) % 32; v = int(r * .73) & 15; v = v if v < 8 else 15 - v; im[r] = lum[a, v] << 4 | hue[a, v]
        o += [im, np.zeros((40, 4), int)]
    Image.fromarray(PAL[np.hstack(o)]).resize((108 * 8, 320), 0).save(os.path.join(OUT, 'twist.png'))
