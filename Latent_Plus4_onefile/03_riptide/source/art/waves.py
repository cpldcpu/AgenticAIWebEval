"""The ripple's tables: two sines in 7 heights, 256 steps stored twice -> gen/wa.bin, wb.bin; the addition for every pair of lines -> gen/waves.inc"""
import os
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen'); i = np.arange(512) * 2 * np.pi / 256; a = b = b''
for l in range(7): h = l / 6; a += (np.round(2 * h * np.sin(i)) + 0x12).astype(np.uint8).tobytes(); b += np.floor(1.5 * h * np.sin(i) + 2.01 - .5 * (l > 0)*h + .0).clip(0, 3).astype(np.uint8).tobytes()
open(os.path.join(OUT, 'wa.bin'), 'wb').write(a); open(os.path.join(OUT, 'wb.bin'), 'wb').write(b); T = []
for q in range(100):
    ph = sum(256 / (3.2 + .32 * j) for j in range(q - 70)) if q >= 70 else (q - 70) * 256 / 26                  # far waves are flat and close together; above the water long ones
    T += [f'        lda WA+{int(ph) & 255},y', f'        adc WB+{int(ph * .43) & 255},x', f'        sta W07+{q % 4 * 25 + q // 4}']
open(os.path.join(OUT, 'waves.inc'), 'w').write('\n'.join(T) + '\n')
