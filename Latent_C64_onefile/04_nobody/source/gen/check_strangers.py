"""Lets the joystick bring many strangers and pushes them into all corners. Are the numbers legal, the pictures exact, and every sum inside its range?"""
import re, subprocess, sys, tempfile
import numpy as np
from net6502 import *
cap, prg = sys.argv[1:3]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 12; tmp = tempfile.mkdtemp() + '/n'; joy = ['5900:f', '5906:0']; at = []; f = 6500
for k in range(N):
    if k: joy += [f'{f}:f', f'{f + 60}:0']; f += 620
    at.append(f - 5)
    for d in ('ur', 'dl', 'ur')[k % 3], : joy += [f'{f}:{d[0]}', f'{f + 420}:0', f'{f + 430}:{d[1]}', f'{f + 850}:0']; f += 960
    at.append(f - 5)
subprocess.run([cap, '--prg', prg, '--out', tmp, '--frames', str(f + 1), '--joy', ','.join(joy), '--dump', ','.join(map(str, at)), '--shots', ','.join(map(str, at))], check=True, capture_output=True); wrong = far = 0; near = []
for t in at:
    m = np.fromfile(f'{tmp}_d{t:05d}_ram.bin', np.uint8).astype(int); z = m[2:34].astype(np.uint8).astype(np.int8).astype(int); r = forward(z); im = np.zeros((48, 48), int); im[:, 0::2] = m[0xF700:0xFB80].reshape(48, 24); im[:, 1::2] = m[0xCA00:0xCE80].reshape(48, 24)
    wrong += (im != (r['im'] + 40 & 255)).sum(); far += ((r['out'] < -40) | (r['out'] > 215)).sum(); F = (FACES >> 1) + (FACES >> 4); near.append(min(np.abs(np.clip(F[a] + F[b] + F[c], -127, 127) - z).max() for a in range(8) for b in range(a) for c in range(b)) if t in at[::2] else 0)
print(f'{len(at)} faces: {wrong} sums differ from the model, {far} values out of range, strangers are at most {max(near)} away from a mixture of three'); print(tmp); sys.exit(bool(wrong or far or max(near) > 9))
