"""M0 loader test data for 01_tribar/source/data (replaced by the demo's own files in M1)."""
import math, struct, sys
from pathlib import Path
out = Path(sys.argv[1])
W, H = 320, 256
pal = []
for i in range(16):
    t = i / 15
    r, g, b = 0.5 + 0.5 * math.cos(6.28 * (t + 0.0)), 0.5 + 0.5 * math.cos(6.28 * (t + 0.33)), 0.5 + 0.5 * math.cos(6.28 * (t + 0.67))
    pal.append((round(r * 15) << 8) | (round(g * 15) << 4) | round(b * 15))
planes = [bytearray(W // 8 * H) for _ in range(4)]
for y in range(H):
    for x in range(W):
        d = math.hypot(x - 160, (y - 128) * 1.1)
        c = (int(d / 9) + ((x // 32) ^ (y // 32))) & 15
        for p in range(4):
            if c >> p & 1:
                planes[p][y * 40 + x // 8] |= 0x80 >> (x & 7)
(out / 'test_pic.bin').write_bytes(struct.pack('>16H', *pal) + b''.join(planes))
s = 1
big = bytearray()
for i in range(300000):                      # stored file across ~54 tracks: every byte counts
    s = (s * 1103515245 + 12345) & 0x7fffffff
    big.append((s >> 16) & 0xff)
(out / 'test_big.bin').write_bytes(big)
words = 'impossible triangle staircase tumbling blocks copper blitter sprite latent '.split()
txt = ' '.join(words[(i * 7 + i // 13) % len(words)] for i in range(20000)).encode()
(out / 'test_text.bin').write_bytes(txt)
