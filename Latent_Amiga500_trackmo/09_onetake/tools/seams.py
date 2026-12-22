# Loudest jumps of the picture from one field to the next: cuts and glitches show up here. seams.py video from to
import subprocess, sys, numpy as np
v, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); W, H = 180, 144
r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', v, '-vf', f'scale={W}:{H}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
f = np.frombuffer(r, np.uint8).reshape(-1, H, W).astype(float); d = np.abs(np.diff(f, axis=0)).mean((1, 2)); s = np.abs(f[2:] - f[:-2]).mean((1, 2))
print('biggest changes', [(400 + round(a * 50) + int(i) + 1, round(float(d[i]), 1)) for i in np.argsort(-d)[:12]])
g = np.minimum(d[:-1], d[1:]) - s                       # there and back again within two fields: a flash
print('flashes', [(400 + round(a * 50) + int(i) + 1, round(float(g[i]), 1)) for i in np.argsort(-g)[:8]])
