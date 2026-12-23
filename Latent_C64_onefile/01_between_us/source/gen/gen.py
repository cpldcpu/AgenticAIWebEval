"""All picture data of BETWEEN US: the vase bank, shapes, tables, wheel. Writes ../src/gen_*.bin and gen.inc."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from shapes import P, NAMES, H
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
def put(name, data): open(os.path.join(OUT, name), 'wb').write(bytes(int(v) & 255 for v in data))

# ---- the vase bank ($4000-$7FFF): 14 screens (only row 0) and 8 character sets (only line 0 of each character)
TH = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def light(nx):
    nz = np.sqrt(max(0, 1 - nx * nx))
    lam = max(0.0, -0.62 * nx + 0.78 * nz)                 # light from the upper left, in front
    rim = 0.30 * max(0.0, (nx - 0.80) / 0.20)              # a little light comes back on the far edge
    return 0.04 + 0.96 * lam ** 1.25 + rim


def shade(w, x, ph):                                       # x: -w .. w-1; returns the pixel pair 1 to 3
    if x < -w or x >= w: return 0
    v = light((x + .5) / w) * 2.0                          # 0..2: dark, middle, light
    t = TH[ph, x & 3]
    k = int(np.floor(v + t)); k = min(2, max(0, k))
    return (3, 1, 2)[k]                                    # dark = colour RAM, middle = $D022, light = $D023


bank = np.zeros(16384, np.uint8)
free = [c for c in range(256) if not (c < 5 or 128 <= c < 133)]
BLANK = free.pop(0)
for k in range(14):
    for col in range(40):
        c = BLANK
        if 20 - (k + 1) <= col <= 20 + k:
            c = free.pop(0)
            for f in range(4):
                for ph in range(2):
                    w = 4 * k + f; b = 0
                    for p in range(4):
                        b = b << 2 | shade(w, (col - 20) * 4 + p, ph)
                    bank[(f + 4 * ph) * 2048 + c * 8] = b
        bank[k * 1024 + col] = c
print('codes left in the vase bank:', len(free))
put('gen_bank1.bin', bank)

# ---- width to $D018
BIAS = 16 + 64 + 64                                        # widths are stored with +16, the mul table and the waves with +64
def tab(ph):
    r = []
    for s in range(256):
        w = min(55, max(0, s - BIAS)); r.append(((w >> 2) << 4) | (((w & 3) + 4 * ph) << 1))
    return r
put('gen_tab.bin', tab(0) + tab(1))

# ---- shapes
put('gen_shapes.bin', [v + 16 for n in NAMES for v in P[n]])

# ---- sines for the waves, as index into the mul table (64 = 0)
x = np.arange(256) * 2 * np.pi / 256
def norm(v, a): return np.rint(v / np.abs(v).max() * a).astype(int) + 64
waves = [norm(np.sin(x), 15), norm(np.sin(3 * x), 7), norm(np.sin(x) + .6 * np.sin(2 * x + 1) + .4 * np.sin(5 * x), 16)]
put('gen_waves.bin', np.concatenate(waves + [norm(np.cos(x), 55)]))
put('gen_wob.bin', [0x18 | min(7, max(0, int(np.floor(4 + (v - 64) / 55 * 4)))) for v in range(256)])
put('gen_ease.bin', [int(round(63 * (t * t * (3 - 2 * t)))) for t in np.arange(64) / 63])

# ---- mul table: start values and steps in 8.8
step = [int(round(t * 256 / 63)) for t in range(64)]
st = [64 * 256 + 128 - 64 * s for s in step]
put('gen_mul.bin', [s & 255 for s in step] + [s >> 8 for s in step] + [s & 255 for s in st] + [(s >> 8) & 255 for s in st])

# ---- the wheel and the lower picture: $C000 screen, $C800 characters
PLATE, RIM = 80, 112                                       # row 0: 28 codes, row 1: 4 phases x 32 codes
low = np.zeros(4096, np.uint8)
def putchars(img, code, ch=0):                             # img: 8 x 4n multicolour pixels
    for c in range(img.shape[1] // 4):
        for y in range(8):
            low[2048 + (code + c) * 8 + y] = sum(int(img[y, c * 4 + i]) << (6 - 2 * i) for i in range(4))
def lv(v, x, y): return (3, 1, 2)[min(2, max(0, int(np.floor(v * 2 + TH[y & 3, x & 3]))))]
img = np.zeros((8, 28 * 4), int)
for y in range(8):
    R = [52, 54, 54, 54, 53, 50, 22, 20][y]
    for i in range(112):
        x = i - 56 + .5
        if abs(x) < R:
            img[y, i] = 2 if y == 0 and x < R * .5 else lv(light(x / R) * (1, 1, .85, .7, .5, .25, .7, .5)[y], i, y)
img[img == 3] = 1                                          # its colour RAM belongs to the vase
putchars(img, PLATE)
for ph in range(4):
    img = np.zeros((8, 32 * 4), int)
    for y in range(8):
        R = [58, 62, 63.5, 63.5, 63.5, 63.5, 62, 58][y]
        for i in range(128):
            x = i - 64 + .5
            if abs(x) < R:
                a = np.degrees(np.arcsin(x / R))
                m = ((a - ph * 22.5 / 4 * 1.0) % 22.5) / 22.5
                v = light(x / R) * (1.1, 1, .9, .8, .75, .7, .5, .3)[y]
                if 1 <= y <= 5 and m < .22: v *= .15
                img[y, i] = lv(v, i, y)
    putchars(img, RIM + ph * 32)
scr = np.full(1024, 255)
scr[6:34] = PLATE + np.arange(28)
scr[44:76] = RIM + np.arange(32)
for c in range(40): scr[80 + c] = 2 * c; scr[120 + c] = 2 * c + 1
low[:1024] = scr

put('gen_lower.bin', low)

from font import FONT
import song
from story import GLAZES, SKIES, script
fw, fo, fd = [], [], []
seen = {}
for c in range(32, 96):
    w, rows = FONT.get(chr(c), FONT[' '])
    key = tuple(rows)
    if key not in seen: seen[key] = len(fd); fd += rows
    fw.append(w); fo.append(seen[key])
put('gen_font.bin', fd)
with open(os.path.join(OUT, 'gen.inc'), 'w') as f:
    f.write(f'; generated by gen/gen.py\nNSHAPES = {len(NAMES)}\nRIMCODE = {RIM}\n')
    f.write('font: .incbin "gen_font.bin"\n')
    f.write('fontw: .byte ' + ','.join(map(str, fw)) + '\n')
    f.write('fontlo: .byte ' + ','.join(f'<(font+{o})' for o in fo) + '\n')
    f.write('fonthi: .byte ' + ','.join(f'>(font+{o})' for o in fo) + '\n')
    names = list(GLAZES)
    for n in names: f.write(f'glaze_{n}: .byte ' + ','.join(map(str, GLAZES[n])) + '\n')
    f.write('glazelo: .byte ' + ','.join(f'<glaze_{n}' for n in names) + '\n')
    f.write('glazehi: .byte ' + ','.join(f'>glaze_{n}' for n in names) + '\n')
SK = list(SKIES)
with open(os.path.join(OUT, 'gen.inc'), 'a') as f:
    for n in SK: f.write(f'sky_{n}: .byte ' + ','.join(map(str, SKIES[n])) + '\n')
    f.write('skylo: .byte ' + ','.join(f'<sky_{n}' for n in SK) + '\nskyhi: .byte ' + ','.join(f'>sky_{n}' for n in SK) + '\n')
open(os.path.join(OUT, 'gen_script.s'), 'w').write(script(NAMES, names, SK))
open(os.path.join(OUT, 'gen_song.inc'), 'w').write(song.compile_())
