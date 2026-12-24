"""The full-colour texture for the rotozoomer, 16 x 16 TED colours -> gen/rtex.bin (brightness 256, hue 256); python roto.py shows it"""
import os
import numpy as np
from PIL import Image
from fli import lab, P, COL, HERE, OUT
from ted import PAL
im = Image.open(os.path.join(HERE, 'dragon_gpt.png')).convert('RGB')


def quant(a, sat=1.25):
    a = a.astype(float); g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * sat, 0, 255); L = lab(a); return COL[(((L[:, :, None] - P) ** 2) * [1, .8, .8]).sum(3).argmin(2)]


def crop(x, y, w): return quant(np.asarray(im.crop((x, y, x + w, y + w)).resize((16, 16), Image.BOX)))


def eye():                                                                 # the dragon's eye, made for 16 x 16
    y, x = np.mgrid[0:16, 0:16] - 7.5; o = np.zeros((16, 16), int); r = np.hypot(x, y); a = np.arctan2(y, x)
    o[:] = np.where((x.astype(int) + y.astype(int)) % 4 < 2, 0x15, 0x25); lid = np.abs(y) < 6.2 * np.sqrt(np.clip(1 - (x / 8.2) ** 2, 0, 1)); o[~lid] = np.where((np.arange(16)[None] + np.arange(16)[:, None] // 2 * 2) % 4 < 2, 0x33, 0x23)[~lid]
    ring = [0x71, 0x77, 0x67, 0x58, 0x48, 0x32, 0x22, 0x12]; k = np.clip(r * .95, 0, 7).astype(int); o[lid] = np.array(ring)[k][lid]; o[(np.abs(x) < 1.6 * np.clip(1 - np.abs(y) / 6, 0, 1) + .1) & lid] = 0; e = lid & (np.abs(y) > 6.2 * np.sqrt(np.clip(1 - (x / 8.2) ** 2, 0, 1)) - 1.1); o[e] = 0x02; o[5, 9] = o[4, 9] = 0x71; return o


TEX = dict(eye=eye(), head=crop(255, 170, 460), eye2=crop(440, 210, 180), scales=crop(1040, 300, 260), moon=crop(70, 50, 500))
def view(t, ang, z, ux=0, uy=0):
    y, x = np.mgrid[0:32, 0:64]; x, y = x - 31.5, y - 15.5; c, s = np.cos(ang) * z, np.sin(ang) * z; u = np.floor(x * c - y * s + ux).astype(int); v = np.floor(x * s + y * c + uy).astype(int); return PAL[t.ravel()[(u + 16 * v) & 255]]
if __name__ == '__main__':
    t = TEX['eye'].ravel(); open(os.path.join(OUT, 'rtex.bin'), 'wb').write(bytes((t >> 4).astype(np.uint8)) + bytes((t & 15).astype(np.uint8)))
    open(os.path.join(OUT, 'qsin.bin'), 'wb').write(bytes(np.round(255 * np.sin(np.arange(65) * np.pi / 128)).astype(np.uint8)))
    rows = [np.hstack([view(t, a, z, 8, 8) for a, z in ((0, .4), (.5, .55), (2.2, .95))]) for t in TEX.values()]
    a = np.vstack(rows); Image.fromarray(a).resize((a.shape[1] * 6, a.shape[0] * 6), 0).save(os.path.join(OUT, 'roto.png'))
