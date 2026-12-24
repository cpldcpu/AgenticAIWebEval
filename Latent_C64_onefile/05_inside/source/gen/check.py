"""Compare what the 6502 drew with the integer model: check.py prefix frame,frame,... Each dump holds a finished picture and the
position it was made for (kept in SHOWN by the program)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import world; from build import screen, OX, COLS, ROWS
here = os.path.dirname(os.path.abspath(__file__)); OPA = 1 + next(int(l.split()[1], 16) for l in open(here + '/../../build/inside.lbl') if l.split()[2] == '.opA')      # the screen now shown
bad = n = 0
L = {l.split()[2][1:]: int(l.split()[1], 16) for l in open(here + '/../../build/inside.lbl')}
for f in sys.argv[2].split(','):
    r = open(f'{sys.argv[1]}_d{int(f):05d}_ram.bin', 'rb').read(); b = int(r[OPA] == 0x24); p = 0x370 + 8 * b; px, py, pa = (r[p + 2 * i] | r[p + 2 * i + 1] << 8 for i in range(3))
    if r[L['loading']] or r[L['dim']] == 7: print(f, 'dark: another room is being built'); continue
    world.MAP[:] = list(r[L['MAP']:L['MAP'] + 256]); world.JUMP[:] = list(r[L['JUMP']:L['JUMP'] + 80]); pics = list(r[L['texnow']:L['texnow'] + 3])
    S = screen(px, py, pa, pics); G = np.array([[r[0xC000 + b * 0x800 + (y & 1) * 0x400 + (y >> 1) * 40 + OX + x] for x in range(COLS)] for y in range(ROWS)])
    d = (S != G); n += 1; bad += d.any(); print(f, 'position %.2f %.2f angle %d' % (px / 256, py / 256, pa), 'figure' if r[L['figure']] else '', 'different:', int(d.sum()), 'columns', sorted(set(np.nonzero(d.any(0))[0].tolist())))
print(n, 'pictures,', bad, 'wrong')
