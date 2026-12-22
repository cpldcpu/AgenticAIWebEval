"""Splits the Rainbow poster (data/art_rb_planes.bin, 4 planes of 400 lines x 80 bytes = 128,000) into the two disk files of
the memory map (pool.h): rb_p1.bin = first 70,400 bytes (loaded straight into pool A), rb_p2.bin = the other 57,600 (slow RAM,
copied in the closed-press hold)."""
import os
D = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
b = open(os.path.join(D, 'art_rb_planes.bin'), 'rb').read()
assert len(b) == 128000
open(os.path.join(D, 'rb_p1.bin'), 'wb').write(b[:70400])
open(os.path.join(D, 'rb_p2.bin'), 'wb').write(b[70400:])
print('rb_p1.bin 70400, rb_p2.bin', len(b) - 70400)
