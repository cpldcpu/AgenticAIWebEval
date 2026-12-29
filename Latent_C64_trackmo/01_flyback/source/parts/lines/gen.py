"""Raster lines as a surface: 12 lines, each in a strip of 16 raster lines. A line is 40 pieces of 8 dots, given by its height left and right: two characters above each other."""
import numpy as np, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gen'); W = lambda n, b: open(os.path.join(OUT, n), 'wb').write(bytes(int(v) & 255 for v in b))
B4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16
MAXD = 9; ch = {(0,) * 8: 0}; top = [0] * 256; bot = [0] * 256
for a in range(16):
    for b in range(16):
        b2 = a + max(-MAXD, min(MAXD, b - a)); im = np.zeros((18, 8), int)
        for x in range(8):
            y0, y1 = a + (b2 - a) * x / 8, a + (b2 - a) * (x + 1) / 8; lo, hi = sorted((int(np.floor(y0 + .5)), int(np.floor(y1 + .5))))
            if hi > lo: hi -= 1 if y1 > y0 else 0; lo += 1 if y1 < y0 else 0
            im[max(0, lo):hi + 2, x] = 1                     # two raster lines thick, and under them a slope that gets darker downwards
            for y in range(hi + 2, 16): im[y, x] = B4[y & 3, x & 3] < .62 - .065 * (y - hi - 1)
        for k, t in ((0, top), (8, bot)):
            d = tuple(int(''.join(map(str, im[y])), 2) for y in range(k, k + 8)); ch.setdefault(d, len(ch)); t[a << 4 | b] = ch[d]
print('lines:', len(ch), 'characters'); assert len(ch) <= 256
W('li_ch.bin', sum(map(list, ch), []) + [0] * (8 * (256 - len(ch)))); W('li_top.bin', top); W('li_bot.bin', bot)
i = np.arange(320); w = []
for amp in (0, .5, 1.0, 1.5): w += list(np.round(12.4 + amp * (np.sin(i * 2 * np.pi / 32) + .8 * np.sin(i * 2 * np.pi * 3 / 128 + 1)))) + [0] * 192     # four strengths of the waves, two pages each
assert max(w) <= 15; W('li_wave.bin', w)
# letters in relief, 12 lines x 128 columns; heights count upwards, so they are stored negative
G = {'L': '#...#...#...#...#...#...####', 'A': '.##.#..##..######..##..##..#', 'T': '####.##..##..##..##..##..##.', 'E': '#######...###.#...#...####'.ljust(28, '#'), 'N': '#..###.###.##.###.###..##..#'}
G = {'L': ['#...', '#...', '#...', '#...', '#...', '#...', '####'], 'A': ['.##.', '#..#', '#..#', '####', '#..#', '#..#', '#..#'], 'T': ['####', '.##.', '.##.', '.##.', '.##.', '.##.', '.##.'],
     'E': ['####', '#...', '#...', '###.', '#...', '#...', '####'], 'N': ['#..#', '##.#', '##.#', '#.##', '#.##', '#..#', '#..#']}
m = np.zeros((12, 256)); x = 44
for c in 'LATENT':
    for r in range(7):
        for k in range(4):
            if G[c][r][k] == '#': m[r + 2 + (r > 3), x + k] = 1; m[(r + 2 if r < 4 else r + 2), x + k] = max(m[(r + 2 if r < 4 else r + 2), x + k], 1 if r != 4 else m[r + 2, x + k])
    x += 6
m = np.zeros((12, 256)); x = 43
rows = [0, 0, 1, 1, 2, 3, 4, 5, 6, 6]
for c in 'LATENT':
    for q, r in enumerate(rows):
        for k in range(4): m[q + 1, x + k] = G[c][r][k] == '#'
    x += 6
W('li_map.bin', (-9 * m).round().astype(int).reshape(-1))
# the magnet: a hill for 24 distances from its centre (half lines), 96 columns wide, centre in column 48
B = []
for d in range(24): r2 = ((np.arange(96) - 48) / 6.) ** 2 + (d / 2 / 2.6) ** 2; B += list(-np.round(11.4 * np.exp(-r2)).astype(int)) + [0] * 32
W('li_hill.bin', B)
# its path: column and line * 2 of the centre for 160 pictures
t = np.arange(160) * 2 * np.pi / 160; px = np.round(20 + 15 * np.sin(t)).astype(int); py = np.round(11 + 8 * np.sin(2 * t + .5)).astype(int); W('li_path.bin', list(px) + list(py))
