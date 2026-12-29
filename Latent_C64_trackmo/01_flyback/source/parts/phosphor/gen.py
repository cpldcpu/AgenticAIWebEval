"""A round dot of phosphor in four quarters, 24 x 21 each, shown twice as large."""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gen'); b = []
for qy in (0, 1):
    for qx in (0, 1):
        for y in range(21):
            Y = (20.5 - y) if qy == 0 else (y + .5); bits = ''
            for x in range(24): X = (23.5 - x) if qx == 0 else (x + .5); bits += '1' if X * X + Y * Y < 20.4 ** 2 else '0'
            b += [int(bits[i:i + 8], 2) for i in (0, 8, 16)]
        b.append(0)
open(os.path.join(OUT, 'ph_dot.bin'), 'wb').write(bytes(b))
