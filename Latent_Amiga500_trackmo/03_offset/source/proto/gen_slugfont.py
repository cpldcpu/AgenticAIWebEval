"""Writes data/slugfont.bin: the slug strip's placeholder type (M0), 4 grey levels in 2 hires planes.

Source glyph shapes: the 10-row pixel font of 01_tribar (read from its gen_gfx.py as data, ASCII 32-95).
Each source pixel becomes 2x2 hires pixels; a 3x3 [1 2 1] blur then 4 levels of coverage give soft edges.
Level 0 = paper .. 3 = ink; plane 0 = low bit, plane 1 = high bit.
File: 64 glyphs of 180 bytes: u16 advance, u16 0, then 22 rows of u32 (plane 0), 22 rows (plane 1),
rows left-aligned in 32 pixels. The final type (M7) replaces this."""
import os, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
TRIBAR = os.path.join(HERE, '..', '..', '..', '01_tribar', 'source', 'proto', 'gen_gfx.py')
GH = 22

F = {}
for m in re.finditer(r"^g\((['\"])(.)\1, '([^']*)'\)", open(TRIBAR).read(), re.M):
    F[m.group(2)] = m.group(3).split()

out = bytearray()
for c in range(32, 96):
    rows = F.get(chr(c), F['?'])
    w = len(rows[0])
    bm = np.array([[ch == 'X' for ch in r] for r in rows], float)       # 10 x w
    big = np.kron(bm, np.ones((2, 2)))                                  # 20 x 2w
    pad = np.zeros((GH + 2, 32 + 2))
    pad[2:22, 2:2 + 2 * w] = big
    k = np.array([1, 2, 1], float)
    t = sum(k[i] * pad[:, i:i + 32] for i in range(3)) / 4              # horizontal
    t = np.array([sum(k[j] * t[j + i:j + i + 1][0] for j in range(3)) / 4 for i in range(GH)])
    lev = np.clip(np.rint(t * 3), 0, 3).astype(int)                     # 22 x 32
    adv = 2 * w + 3 if chr(c) != ' ' else 10
    out += adv.to_bytes(2, 'big') + (0).to_bytes(2, 'big')
    for plane in range(2):
        for r in range(GH):
            v = 0
            for x in range(32):
                if (lev[r, x] >> plane) & 1:
                    v |= 1 << (31 - x)
            out += v.to_bytes(4, 'big')
open(os.path.join(HERE, '..', 'data', 'slugfont.bin'), 'wb').write(bytes(out))
print(len(out), 'bytes')
