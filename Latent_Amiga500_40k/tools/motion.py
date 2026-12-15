# Motion check for a capture video: finds stretches where the picture does not change between
# frames (a part below 50 fps, or a stall), at full resolution so fine patterns are not averaged away.
# Usage: python tools/motion.py <video.mp4> [--from S] [--to S] [--strip S out.png]
#   prints, per second, how many frames repeat the previous one exactly (within codec noise)
#   --strip S out.png  writes 40 consecutive frames from second S as a grid, to check animation by eye
import sys, subprocess
import numpy as np

args = sys.argv[1:]
video = args[0]
def opt(name, default=None):
    return args[args.index(name) + 1] if name in args else default
t0, t1 = float(opt('--from', 0)), opt('--to')
W, H = 358, 285      # half size, nearest neighbour: Amiga lowres pixels stay whole

if '--strip' in args:
    i = args.index('--strip')
    s, out = args[i + 1], args[i + 2]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', s, '-i', video, '-vf',
                    f'scale={W}:{H}:flags=neighbor,tile=8x5', '-frames:v', '1', out], check=True)
    print('strip ->', out)
    sys.exit()

cmd = ['ffmpeg', '-v', 'error', '-ss', str(t0)] + (['-to', str(t1)] if t1 else []) + \
      ['-i', video, '-vf', f'scale={W}:{H}:flags=neighbor', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
prev, i, per = None, 0, {}
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16)
    if prev is not None:
        same = np.count_nonzero(np.abs(f - prev).max(axis=2) > 24) < 20   # fewer than 20 changed pixels, any channel
        sec = int(t0 + i / 50)
        n, r = per.get(sec, (0, 0)); per[sec] = (n + 1, r + same)
    prev, i = f, i + 1
bad = [(s, r, n) for s, (n, r) in sorted(per.items()) if r > 1]
for s, r, n in bad: print(f'{s:5d} s  repeated {r}/{n}')
print(f'{i} frames, {len(bad)} seconds with repeats' if bad else f'{i} frames, no repeats')
