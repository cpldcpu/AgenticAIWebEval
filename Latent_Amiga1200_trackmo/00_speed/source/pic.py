"""A test picture: HAM8, 320 x 256, from one of our own pictures; and eight sprites, 64 pixels wide. -> data/pic.bin (64 colours high and low, 8 planes), data/spr.bin"""
import os, numpy as np; from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__))); import sys; sys.path.insert(0, '../../tools'); import ham8
im = Image.open('../../../Latent_Amiga500_trackmo/11_slower/source/art/agy/eye.jpg').convert('RGB'); w, h = im.size; c = int(h * 1.25); im = im.crop(((w - c) // 2, 0, (w + c) // 2, h)).resize((320, 256), Image.LANCZOS)
a = np.asarray(im).astype(float); pal, codes, out = ham8.encode(a); print('mean error', abs(out - a).mean().round(2), 'of 255; colours', len(np.unique(out.reshape(-1, 3), axis=0)))
os.makedirs('../check', exist_ok=True); Image.fromarray(out.astype(np.uint8)).save('../check/ham8.png'); open('data/pic.bin', 'wb').write(ham8.palette(pal) + ham8.planar(codes))
s = b''
for n in range(8):                                         # a ring of light, 64 x 64, three colours, each sprite another ring; control words are 64 bits wide too
    y, x = np.mgrid[0:64, 0:64] - 31.5; r = np.hypot(x, y); v = (r < 31) * 1 + (r < 28) * 1 - (r < 12 + n) * 1; v = v * (r > 4 + n) * (r < 31); ys, xs = 0x2c + 20 + (n % 4) * 56, 0x80 + 8 + n * 34
    c = bytes([ys, xs >> 1]) + bytes(6) + bytes([ys + 64 & 255, xs & 1 | (ys + 64 > 255) * 2]) + bytes(6); s += c + b''.join(np.packbits(v[k] >> b & 1).tobytes() for k in range(64) for b in (0, 1)) + bytes(16)
open('data/spr.bin', 'wb').write(s)
