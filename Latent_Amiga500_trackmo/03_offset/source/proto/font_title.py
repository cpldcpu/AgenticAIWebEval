#!/usr/bin/env python3
"""data/font_title.bin: the bold face reduced to the glyphs the colophon title uses (format of proto/font_format.md,
no kerning table: colo_gen.py bakes the positions). 21 KB of font_bold.bin shrink to about 3 KB of chip RAM.
Usage: python font_title.py [chars=OFSET]"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, '..', 'data'))
chars = sys.argv[1] if len(sys.argv) > 1 else 'OFSET'
b = open(os.path.join(DATA, 'font_bold.bin'), 'rb').read()
assert b[:4] == b'FNT1'
first, n = b[4], b[5]
out = bytearray(b[:16])
struct.pack_into('>HH', out, 12, 0, 16 + 8 * n)            # no kerning pairs
tab = bytearray(8 * n)
data = bytearray()
base = 16 + 8 * n
for i in range(n):
    off, adv, xoff, yoff, w, h, wpr = struct.unpack('>HBbbBBB', b[16 + 8 * i:24 + 8 * i])
    ch = chr(first + i)
    if ch in chars and off:
        size = h * wpr * 2
        struct.pack_into('>HBbbBBB', tab, 8 * i, base + len(data), adv, xoff, yoff, w, h, wpr)
        data += b[off:off + size]
    else:
        struct.pack_into('>HBbbBBB', tab, 8 * i, 0, adv, xoff, yoff, 0, 0, 0)
out += tab + data
open(os.path.join(DATA, 'font_title.bin'), 'wb').write(out)
print('font_title.bin', len(out), 'bytes for', chars)
