"""The title: letters made of raster lines, and the table for the wobble of a picture that has not found its rhythm yet."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gen'); W = lambda n, b: open(os.path.join(OUT, n), 'wb').write(bytes(int(v) & 255 for v in b))
F = os.environ.get('FONT', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'); f = ImageFont.truetype(F, 96); im = Image.new('L', (900, 160)); d = ImageDraw.Draw(im); x = 10
for ch in 'FLYBACK': d.text((x, 10), ch, 255, font=f); x += d.textlength(ch, font=f) + 4
im = im.crop(im.getbbox()).resize((300, 72), Image.LANCZOS); a = np.zeros((72, 320), int); a[:, 10:310] = np.array(im) > 128
a[np.arange(72) % 8 >= 6] = 0                                # the gaps between the lines
ch = {(0,) * 8: 0}; codes = []
for r in range(9):
    for c in range(40): t = tuple(int(''.join(map(str, a[y, c * 8:c * 8 + 8])), 2) for y in range(r * 8, r * 8 + 8)); ch.setdefault(t, len(ch)); codes.append(ch[t])
print('title:', len(ch), 'characters'); assert len(ch) <= 200
W('ti_scr.bin', codes); W('ti_ch.bin', sum(map(list, ch), []))
i = np.arange(256); w = []
for amp in (0, .8, 1.8, 3.6): w += list(np.clip(np.round(3.5 + amp * (np.sin(i * 2 * np.pi / 64) * .7 + np.sin(i * 2 * np.pi * 7 / 256) * .4)), 0, 7).astype(int) | 0xC8)
W('ti_wob.bin', w)
