"""The picture that is shown while the tape loads: src/loading.scr"""
import numpy as np, os, pack, scenes as Q
from figures import camera
from text import caption
img = Q.LETTERS.copy(); img[:, 128:] *= 2; img = np.roll(img, -48, 0)
camera(128, 32, .5); small = Q.pair(0, Q.red_still, Q.cyan_solo, Q.still_hands, Q.cyan_hands); camera()
img = np.where(img > 0, img, np.roll(small, 12, 0)).astype(np.uint8); caption(img, 'LOADING TAKES TEN MINUTES')
os.system(f'gcc -O3 -march=native -o /tmp/clash_solve {pack.here}/solve.c'); g = pack.solve(img[None], 'naive'); b, a = g['bits'][0, 0], g['att'][0, 0]
scr = bytearray(6912)
for y in range(192): p = (y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2; scr[p:p + 32] = bytes(b[y])
scr[6144:] = bytes(pack.ATTR[i] for i in a.ravel()); open(pack.here + '/../src/loading.scr', 'wb').write(scr)
