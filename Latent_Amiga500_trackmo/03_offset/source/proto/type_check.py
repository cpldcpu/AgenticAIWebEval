"""Compares the colophon page in a chip RAM dump with the glyph layout rendered by proto/colo_gen.py (pixel exact).
python type_check.py <check prefix> <frame> <page>      (dump from capture.mjs <dir> dump <frame>, page 0..2 complete in memory)"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import colo_gen as G, mech_dbg

prefix, frame, page = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
r = mech_dbg.read(prefix, frame)
chip = Path(f"{prefix}_d{frame:05d}_chip.bin").read_bytes()
a = r['page']
pl = []
for p in range(2):
    raw = np.frombuffer(chip[a + p * 80 * 224: a + (p + 1) * 80 * 224], np.uint8).reshape(224, 80)
    pl.append(np.unpackbits(raw, axis=1))
got = pl[0] + 2 * pl[1]
glyphs, pages = G.build()
want = G.render_page(glyphs, pages, page)
diff = int((got != want).sum())
print(f'page at ${a:x}: {got.shape[1]}x{got.shape[0]}, ink pixels on the Amiga {int((got > 0).sum())}, in the reference {int((want > 0).sum())}, differing pixels {diff}')
if diff:
    ys, xs = np.nonzero(got != want)
    print('first differences at', list(zip(xs[:10].tolist(), ys[:10].tolist())))
