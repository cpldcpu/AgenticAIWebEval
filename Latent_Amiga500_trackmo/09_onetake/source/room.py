"""The room behind the ball: a HAM painting with 16 colours for the whole picture, and what the ball sees: the same 16 colours,
half size, upside down later in the code that draws it. -> data/room.raw, roommap.raw, src/room.h, src/ball.asm"""
import numpy as np, math
from PIL import Image, ImageEnhance
import ham
from show import *
im = Image.open('art/codex/room.png').convert('RGB').resize((320, 256), Image.LANCZOS); im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.1)).enhance(1.12); a = np.asarray(im, float)
rng = np.random.default_rng(2); px = a.reshape(-1, 3) / 17; s = px[rng.choice(len(px), 12000)]
W = np.array([.55, .7, .45]); P = [np.zeros(3), np.array([15, 15, 13.]), np.array([4, 5, 9.])]
while len(P) < 16: d = np.min([((s - p) * W)**2 for p in P], 0).sum(1) if False else np.min([(((s - p) * W)**2).sum(1) for p in P], 0); P.append(s[rng.choice(len(s), p=d / d.sum())])
P = np.array(P)
for _ in range(40):
    k = np.argmin([(((s - p) * W)**2).sum(1) for p in P], 0)
    for j in range(3, 16):
        if (k == j).any(): P[j] = s[k == j].mean(0)
P = np.clip(np.rint(P), 0, 15)
# every pixel may be one of the 16 colours or change one channel
T = ham.target(a, .5); F = np.broadcast_to(P, (256, 16, 3)).copy(); out = np.zeros((256, 320), np.uint8); show_ = np.zeros((256, 320, 3)); no = np.zeros(320, np.int64)
for y in range(256): o, e = ham._line(T[y], no, P, np.ones(16, bool), ham.W, 24); out[y] = o; show_[y] = ham._show(o, P)
print('HAM error', np.sqrt(((show_ * 17 - a)**2).mean()))
pl = [np.packbits((out >> p) & 1, axis=1) for p in range(6)]; np.stack(pl, 1).astype(np.uint8).tofile('data/room.raw')               # a line of each plane in turn
m = np.asarray(im.resize((160, 128), Image.LANCZOS), float) / 17; bay = (ham.BAY[np.arange(128)[:, None] % 4, np.arange(160)[None] % 4]) * 2.6
near = np.argmin([(((np.clip(m * 1.12 + bay[..., None], 0, 15) - p) * W)**2).sum(2) for p in P], 0).astype(np.uint8)
(near * 4).astype(np.uint8).tofile('data/roommap.raw')
# ---- the ball: 64 x 64. The glass turns the room upside down. The map has 160 bytes a row; the ball looks half way to the middle of the room.
R = 32; HEAD = ['\tmovem.l\td2-d3/a2-a5,-(sp)', '\tmove.l\t28(sp),a0',
     '\tmove.l\t32(sp),a1', '\tmove.l\t36(sp),a2', '\tlea\t128(a2),a3', '\tlea\t256(a2),a4', '\tlea\t384(a2),a5', '\tmoveq\t#0,d0']
TAIL = ['\tmovem.l\t(sp)+,d2-d3/a2-a5', '\trts']
asm = ['; the ball: made by source/room.py, even and odd lines apart. void ball_draw0/1(const u8 *map, u8 *planes, const u32 *bits)', '\txdef\tball_draw0,ball_draw1', '\tsection\t.text,code', 'ball_draw0:'] + HEAD; mask = np.zeros((64, 64), np.uint8); used = 0; ext = [None] * 64
for y in [*range(0, 64, 2), *range(1, 64, 2)]:
    if y == 1: asm += TAIL + ['ball_draw1:'] + HEAD
    xs = [x for x in range(64) if (x - 31.5)**2 + (y - 31.5)**2 < 31.7**2]; mask[y, xs] = 1; ext[y] = (xs[0], xs[-1])
    for c in range(8):
        px_ = [x for x in range(c * 8, c * 8 + 8) if mask[y, x]]
        if not px_: continue
        const = 0; code = []
        for x in px_:
            u, v = (x - 31.5) / R, (y - 31.5) / R; r = math.hypot(u, v); j = x & 7; col = None
            hl = math.hypot(x - 21, y - 19)
            if hl < 4.2 or (hl < 5.6 and (x + y) & 1): col = 1
            elif math.hypot(x - 43, y - 46) < 3.4 and (x + y) & 1: col = 1
            elif r > .965: col = 2 if v > -.2 else 0
            elif r > .9 and (x ^ y) & 1: col = 2
            if col is not None:
                for p in range(4): const |= ((col >> p) & 1) << (8 * (3 - p) + 7 - j)
                continue
            k = math.sin(min(1.5, r * 1.35)) / max(r, 1e-3) * (.62 + .5 * r**3); dx, dy = -u * k * 64, -v * k * 60          # in map cells of two pixels
            dx = int(round(max(-48, min(48, dx)))); dy = int(round(max(-31, min(31, dy)))); code.append((dy * 160 + dx, j)); used += 1
        asm.append(f'\tmove.l\t#${const:08x},d1' if const else '\tmoveq\t#0,d1')
        for ofs, j in code: asm += [f'\tmove.b\t{ofs}(a0),d0', f'\tor.l\t{(j & 1) * 64}(a{2 + (j >> 1)},d0.w),d1']
        b = y * 48 + c                          # six planes of 8 bytes a line; the byte of plane 0 is the highest
        asm += [f'\tmove.b\td1,{b + 24}(a1)', '\tmove.w\td1,-(sp)', f'\tmove.b\t(sp)+,{b + 16}(a1)', '\tswap\td1', f'\tmove.b\td1,{b + 8}(a1)', '\tmove.w\td1,-(sp)', f'\tmove.b\t(sp)+,{b}(a1)']
open('src/ball.asm', 'w').write('\n'.join(asm + TAIL) + '\n')
w = lambda n, v, ty: f'static const {ty} {n}[] = {{' + ','.join(str(int(x)) for x in v) + '};\n'
# ---- the way of the ball: centre, every second field: it waits, falls on the cloth, bounces, rolls, jumps, flies a loop and comes back
N = (T_CRED - T_ROOM) // 2; X = np.zeros(N); Y = np.zeros(N); fl = 208 - 32
t = np.arange(N) * 2.
def seg(a, b, f): i = (t >= a) & (t < b); X[i], Y[i] = f((t[i] - a) / (b - a))
def hop(x0, x1, y0, y1, h): return lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - 4 * h * u * (1 - u))
fl = 206; BT = 24
seg(0, 72, lambda u: (160 + 0 * u, 128 + 0 * u)); seg(72, 96, lambda u: (160 + 8 * u, 128 + (fl - 128) * u * u)); seg(96, 144, hop(168, 200, fl, fl, 58)); seg(144, 192, hop(200, 232, fl, fl, 40)); seg(192, 216, hop(232, 248, fl, fl, 12))
ro = lambda x0, x1: lambda u: (x0 + (x1 - x0) * (.5 - .5 * np.cos(np.pi * u)), fl + 0 * u)
seg(216, 240, hop(248, 262, fl, fl, 4)); seg(240, 480, ro(262, 58)); seg(480, 528, hop(58, 90, fl, fl, 72)); seg(528, 576, hop(90, 150, fl, fl, 72)); seg(576, 624, hop(150, 210, fl, fl, 72)); seg(624, 672, hop(210, 262, fl, fl, 72))
# into the air: a big lying eight that starts and ends slowly
seg(672, 768, lambda u: (262 + (160 - 262) * u - 26 * np.sin(np.pi * u), fl + (120 - fl) * (.5 - .5 * np.cos(np.pi * u))))
seg(768, 1152, lambda u: (160 - 106 * np.sin(2 * np.pi * (u + .0)), 120 - 66 * np.sin(4 * np.pi * u) * (.35 + .65 * np.sin(np.pi * u))))
seg(1152, 1248, lambda u: (160 + 0 * u, 120 + 8 * (.5 - .5 * np.cos(np.pi * np.minimum(1, u * 2)))))
from scipy.ndimage import gaussian_filter1d
sm = gaussian_filter1d(X, 3, mode='nearest'); X = np.where(t > 660, sm, X); X = np.clip(X, 34, 280); Y = np.clip(Y, 34, 218)
h = '// made by source/room.py\n' + w('roomcol', [int(p[0]) << 8 | int(p[1]) << 4 | int(p[2]) for p in P], 'u16') + w('ballx', np.rint(X) - 32, 'u16') + w('bally', np.rint(Y) - 32, 'u8') + w('ballend', [e[1] for e in ext], 'u8') + w('ballmask', np.packbits(mask, axis=1).reshape(-1), 'u8')
open('src/room.h', 'w').write(h); print('pixels looked up', used, 'biggest step', np.abs(np.diff(X)).max(), np.abs(np.diff(Y)).max())
b = show_.copy() * 17; bx, by = 200, 206                                                                                              # a look at it
pal = P * 17; big = near
for y in range(64):
    for x in range(64):
        if not mask[y, x]: continue
        u, v = (x - 31.5) / R, (y - 31.5) / R; r = math.hypot(u, v); k = math.sin(min(1.5, r * 1.35)) / max(r, 1e-3) * (.62 + .5 * r**3)
        c = big[50 + (by - 110) // 4 + int(round(max(-31, min(31, -v * k * 60)))), 80 + (bx - 160) // 4 + int(round(max(-48, min(48, -u * k * 64))))]; b[by - 32 + y, bx - 32 + x] = pal[c]
Image.fromarray(np.concatenate([a, b], 1).clip(0, 255).astype(np.uint8)).save('data/room.png')
print('lines that do not begin with one of the 16 colours', int((out[:, 0] > 15).sum()))
