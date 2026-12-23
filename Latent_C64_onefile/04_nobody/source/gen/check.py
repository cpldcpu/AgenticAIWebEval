"""Compares the C64 with the integer model: levels and picture sums of every resting face. Usage: check.py LatentCap64 nobody.prg"""
import subprocess, sys, tempfile
import numpy as np
from net6502 import *
cap, prg = sys.argv[1:3]; tmp = tempfile.mkdtemp() + '/n'; run = lambda *a: subprocess.run([cap, '--prg', prg, '--out', tmp, *map(str, a)], check=True, capture_output=True)
run('--frames', 6000, '--watch', '0344:6'); at = [0]; last = 0
for l in open(tmp + '_watch.csv'):
    f, *b = l.split(',')
    if not f.isdigit(): continue
    if int(b[2]) == last + 1 and int(f) > 300: at.append(int(f) + 30); last += 1
at[0] = at[1] - 520; at = at[:8]; run('--frames', max(at) + 1, '--dump', ','.join(map(str, sorted(at)))); bad = 0
for k, f in enumerate(at):
    m = np.fromfile(f'{tmp}_d{f:05d}_ram.bin', np.uint8).astype(int); r = forward(FACES[k]); im = np.zeros((48, 48), int); im[:, 0::2] = m[0xF700:0xFB80].reshape(48, 24); im[:, 1::2] = m[0xCA00:0xCE80].reshape(48, 24)
    q = np.zeros((12, 12), int); q[:, 0::2] = m[0x370:0x3B8].reshape(12, 6); q[:, 1::2] = m[0x3B8:0x400].reshape(12, 6); c = np.stack([m[0x700:0x768], m[0x768:0x7D0]], 1).ravel()[:207]
    d = [(c != r['a']).sum(), (im != (r['im'] + 40 & 255)).sum(), (q != (r['q'] & 255)).sum()]; bad += sum(d); print(f'face {k} (frame {f}): different levels {d[0]}, fine sums {d[1]}, coarse sums {d[2]}')
print('ALL IDENTICAL' if not bad else f'{bad} NUMBERS DIFFER'); sys.exit(bool(bad))
