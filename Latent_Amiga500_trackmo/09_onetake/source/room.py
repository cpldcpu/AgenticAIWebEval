"""The room behind the ball: a HAM painting with 16 colours for the whole picture, and what the ball sees: the same 16 colours,
worked out on the Amiga with a table. -> data/room.raw, roomnear.raw, src/room.h, src/ball.asm"""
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
# ---- what the ball shows: the painting in the 16 colours. The Amiga works it out from the HAM lines with this table: for each colour
# (four bits of blue, red, green mixed, as rgb_make has them) the nearest of the 16, times 4, a little darker and a little brighter
near = lambda c: np.argmin([(((c - p) * W)**2).sum(-1) for p in P], 0).astype(np.uint8)
code = np.arange(4096); true = np.stack([sum(((code >> (3 * i + b)) & 1) << i for i in range(4)) for b in (1, 0, 2)], 1).astype(float)
table = np.stack([near(np.clip(true * 1.02 + d, 0, 15)) * 4 for d in (-1, 1)], 1).reshape(-1).astype(np.uint8); table.tofile('data/roomnear.raw')
yy, xx = np.mgrid[:256, :320]; room16 = near(np.clip(show_ * 1.02 + (((xx + yy) & 1) * 2. - 1)[..., None], 0, 15))
# ---- the ball: 64 x 64, a clear glass that makes what is right behind it 1.8 times larger. At its edge it shows what is there. The map
# has 320 bytes a row and is in two pieces, because the free memory is: lines an even and an odd way from the middle. Two pixels next to each other that see the same spot are set in one go, and eight that
# see the same as those above them are stored twice. Near the edge the pixels go in pairs, to save time.
R = 32; ZOOM = 1.8; SPLIT = 43; HEAD = ['\tmovem.l\ta2-a6,-(sp)', '\tmove.l\t24(sp),a0', '\tmove.l\t28(sp),a6',
     '\tmove.l\t32(sp),a1', '\tmove.l\t36(sp),a2', '\tlea\t128(a2),a2', '\tlea\t256(a2),a3', '\tlea\t256(a3),a4', '\tlea\t256(a4),a5', '\tmoveq\t#0,d0']
TAIL = ['\tmovem.l\t(sp)+,a2-a6', '\trts']
def glass(x, y):
    """a fixed colour, or the offset (dx, dy) of what is seen"""
    u, v = (x - 31.5) / R, (y - 31.5) / R; r = math.hypot(u, v); hl = math.hypot(x - 21, y - 17); s = u * .5 + v * .85; odd = (x + y) & 1
    if hl < 3.4 or (hl < 4.8 and odd): return 1
    if .86 < r < .93 and s > .84 and odd: return 1
    if r > .955 or (r > .89 and odd): return 2 if v > -.2 else 0
    if r > .7: x = x // 2 * 2 + .5; r = math.hypot((x - 31.5) / R, v)
    k = (1 / ZOOM + (1 - 1 / ZOOM) * r**5) * .985; return math.floor((x - 31.5) * k), math.floor((y - 31.5) * k)
asm = ['; the ball: made by source/room.py, the upper lines and the lower ones. void ball_draw0/1(const u8 *even, const u8 *odd, u8 *planes, const u32 *bits)', '\txdef\tball_draw0,ball_draw1', '\tsection\t.text,code', 'ball_draw0:'] + HEAD; mask = np.zeros((64, 64), np.uint8); used = sets = 0; ext = [None] * 64
at = lambda n: f'{n % 4 * 64 - 128}(a{2 + n // 4},d0.w)'              # table n: 0-7 one pixel, 8-14 two
for y in range(64):
    xs = [x for x in range(64) if (x - 31.5)**2 + (y - 31.5)**2 < 31.7**2]; mask[y, xs] = 1; ext[y] = (xs[0], xs[-1])
seen = [[tuple(glass(x, y) if mask[y, x] else None for x in range(c * 8, c * 8 + 8)) for c in range(8)] for y in range(64)]; twice = set()
for y in range(64):
    if y == SPLIT: asm += TAIL + ['ball_draw1:'] + HEAD
    for c in range(8):
        if not any(g is not None for g in seen[y][c]) or (y, c) in twice: continue
        const = 0; code = []
        for j, g in enumerate(seen[y][c]):
            if g is None: continue
            if isinstance(g, int):
                for p in range(4): const |= ((g >> p) & 1) << (8 * (3 - p) + 7 - j)
                continue
            used += 1; o = f'{(g[1] >> 1) * 320 + g[0]}(a{6 if g[1] & 1 else 0})'
            if code and code[-1][0] == o and code[-1][1] == j - 1 and code[-1][2] == 1: code[-1][2] = 2
            else: code.append([o, j, 1])
        sets += len(code); two = y < 63 and y + 1 != SPLIT and seen[y + 1][c] == seen[y][c]
        if two: twice.add((y + 1, c))
        asm.append(f'\tmove.l\t#${const:08x},d1' if const else '\tmoveq\t#0,d1')
        for o, j, n in code: asm += [f'\tmove.b\t{o},d0', f'\tor.l\t{at(j + (n - 1) * 8)},d1']
        b = y * 48 + c                          # six planes of 8 bytes a line; the byte of plane 0 is the highest
        for p in (2, 0):
            if p == 0: asm.append('\tswap\td1')
            asm.append(f'\tmove.b\td1,{b + p * 8 + 8}(a1)')
            if two: asm.append(f'\tmove.b\td1,{b + p * 8 + 56}(a1)')
            asm.append('\tmove.w\td1,-(sp)')
            if two: asm.append(f'\tmove.b\t(sp),{b + p * 8 + 48}(a1)')
            asm.append(f'\tmove.b\t(sp)+,{b + p * 8}(a1)')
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
dy = [g[1] for l in seen for q in l for g in q if isinstance(g, tuple)]; cy = np.rint(Y); top = int(cy.min() + min(dy)) & ~1; rows = (int(cy.max() + max(dy)) - top) // 2 + 1
assert top >= 0 and top + 2 * rows <= 256; print('lines the ball can see', top, 'to', top + 2 * rows - 1)
h = f'// made by source/room.py\n#define MAPTOP {top}\n#define MAPROWS {rows}\n' + w('roomcol', [int(p[0]) << 8 | int(p[1]) << 4 | int(p[2]) for p in P], 'u16') + w('ballx', np.rint(X) - 32, 'u16') + w('bally', np.rint(Y) - 32, 'u8') + w('ballend', [e[1] for e in ext], 'u8') + w('ballmask', np.packbits(mask, axis=1).reshape(-1), 'u8')
open('src/room.h', 'w').write(h); print('pixels looked up', used, 'in steps', sets, 'biggest step', np.abs(np.diff(X)).max(), np.abs(np.diff(Y)).max())
b = show_.copy() * 17; pal = P * 17                                                                                                   # a look at it
for bx, by in ((60, 90), (160, 128), (262, 206), (250, 80)):
    for y in range(64):
        for x in range(64):
            if mask[y, x]: g = glass(x, y); b[by - 32 + y, bx - 32 + x] = pal[g if isinstance(g, int) else room16[by + g[1], bx + g[0]]]
Image.fromarray(np.concatenate([a, b], 1).clip(0, 255).astype(np.uint8)).save('data/room.png')
print('lines that do not begin with one of the 16 colours', int((out[:, 0] > 15).sum()))
