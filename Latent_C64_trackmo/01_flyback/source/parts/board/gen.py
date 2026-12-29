"""The circuit board: components drawn in eight sizes as multicolour sprites, the ground in perspective as characters, tables for the flight."""
import cairocffi as cairo, numpy as np, os, math
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gen'); W = lambda n, b: open(os.path.join(OUT, n), 'wb').write(bytes(int(v) & 255 for v in b))
K, L, C = (0, 0, 0), (1, 1, 1), (.5, .5, .5)                 # black, light, the sprite's own colour
SPEED = .042; SIZES = 8; RATIO = 1.34
# ---- components: draw(ctx) in a box of width w and height h, y down, standing on y = h
def rect(c, x, y, w, h, col): c.set_source_rgb(*col); c.rectangle(x, y, w, h); c.fill()
def poly(c, pts, col): c.set_source_rgb(*col); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); c.fill()
def ell(c, x, y, rx, ry, col): c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(*col); c.fill()
def cap(c, w, h):                                            # an electrolytic capacitor
    e = w * .16; rect(c, 0, e, w, h - 2 * e, C); ell(c, w / 2, h - e, w / 2, e, C)
    rect(c, w * .12, e, w * .14, h - 2 * e, L); rect(c, w * .74, e, w * .26, h - 1.7 * e, K)
    ell(c, w / 2, e, w / 2, e, K); ell(c, w / 2, e * 1.02, w * .42, e * .74, L); rect(c, w * .46, e * .3, w * .08, e * 1.4, K)
def chip(c, w, h):                                           # a chip with legs, seen from the front, a little from above
    b = h * .30; n = 7
    for i in range(n): x = w * (.07 + .86 * i / (n - 1)); rect(c, x - w * .022, h * .62, w * .05, h * .38, L)
    poly(c, [(w * .10, 0), (w * .90, 0), (w, h * .42), (0, h * .42)], C); rect(c, 0, h * .42, w, b, K)
    poly(c, [(w * .22, h * .12), (w * .60, h * .12), (w * .62, h * .20), (w * .21, h * .20)], L); ell(c, w * .84, h * .30, w * .03, h * .05, K)
def can(c, w, h):                                            # a crystal in its metal can
    r = h * .30; c.set_source_rgb(*C); c.new_path(); c.arc(r, r, r, math.pi, 1.5 * math.pi); c.arc(w - r, r, r, -.5 * math.pi, 0); c.line_to(w, h * .86); c.line_to(0, h * .86); c.close_path(); c.fill()
    rect(c, 0, h * .80, w, h * .12, K); rect(c, w * .16, h * .16, w * .1, h * .56, L); rect(c, w * .30, h * .16, w * .04, h * .56, L); rect(c, w * .86, h * .2, w * .14, h * .6, K)
    rect(c, w * .2, h * .9, w * .1, h * .1, L); rect(c, w * .7, h * .9, w * .1, h * .1, L)
def res(c, w, h):                                            # a resistor on its wires
    rect(c, 0, h * .30, w, h * .10, L); rect(c, 0, h * .30, w * .05, h * .70, L); rect(c, w * .95, h * .30, w * .05, h * .70, L)
    c.set_source_rgb(*C); c.new_path(); r = h * .34; c.arc(w * .16 + r, r, r, .5 * math.pi, 1.5 * math.pi); c.arc(w * .84 - r, r, r, -.5 * math.pi, .5 * math.pi); c.close_path(); c.fill()
    for x, col in ((.30, K), (.42, L), (.54, K), (.70, L)): rect(c, w * x, 0, w * .055, h * .68, col)
KINDS = [(cap, 34, 60, 14), (chip, 92, 38, 11), (can, 54, 40, 12), (res, 70, 30, 8), (cap, 26, 42, 2)]    # drawing, width and height at full size, colour
sprites = []; index = {}; first = []; count = []; ent = []
def raster(f, w, h):
    cols, rows = math.ceil(w / 24), math.ceil(h / 21); S = 4; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, cols * 12 * S, rows * 21 * S); c = cairo.Context(sf); c.set_antialias(cairo.ANTIALIAS_NONE)
    c.scale(S / 2, S); c.translate((cols * 24 - w) / 2, rows * 21 - h); f(c, w, h); a = np.frombuffer(bytes(sf.get_data()), np.uint8).reshape(rows * 21 * S, cols * 12 * S, 4).astype(int)
    a = a.reshape(rows * 21, S, cols * 12, S, 4).transpose(0, 2, 1, 3, 4).reshape(rows * 21, cols * 12, S * S, 4); v = np.where(a[..., 3] < 128, 0, np.where(a[..., 0] < 64, 1, np.where(a[..., 0] > 200, 3, 2)))
    n = np.stack([(v == k).sum(-1) for k in range(4)], -1); return n.argmax(-1), cols, rows      # 0 clear, 1 $D025 black, 2 own colour, 3 $D026 light
for f, w0, h0, col in KINDS:
    for s in range(SIZES):                                   # size 0 is the smallest
        q = RATIO ** (s - SIZES + 1); w, h = max(5, w0 * q), max(5, h0 * q); im, cols, rows = raster(f, w, h); first.append(len(ent)); n = 0
        for r in range(rows):
            for c in range(cols):
                b = im[r * 21:r * 21 + 21, c * 12:c * 12 + 12]
                if not b.any(): continue
                d = tuple(int(sum(int(b[y, x * 4 + k]) << (6 - 2 * k) for k in range(4))) for y in range(21) for x in range(3))
                if d not in index: index[d] = len(sprites); sprites.append(d)
                ent.append((c * 24 - cols * 12, (r - rows) * 21, index[d])); n += 1
        count.append(n)
print(len(sprites), 'sprites,', len(ent), 'entries, most for one object', max(count)); assert len(sprites) <= 96
W('bd_spr.bin', sum((list(s) + [0] for s in sprites), []))
# ---- the flight: z runs from 0 (far) to 255 (behind us)
HOR = 88; zf, zn = 7.6, .62; Z = 1 / np.linspace(1 / zf, 1 / zn, 256)                                   # equal steps in 1/z would stand still far away: see STEP
Z = zf * (zn / zf) ** (np.arange(256) / 255.)                                                            # equal steps in log z
y = HOR + 112 / Z; sc = 1 / Z
W('bd_y.bin', np.clip(np.round(y) + 50, 0, 255)); size = np.clip(np.round(np.log(sc * .92) / np.log(RATIO)) + SIZES - 1, 0, SIZES - 1); W('bd_size.bin', size)
lanes = [0, 62, 104, 150]; lo = []; hi = []
for X in lanes: v = np.round(X * sc).astype(int); W(f'bd_l{lanes.index(X)}.bin', np.clip(v, 0, 255))
# speed in real space is constant, so the step in log z grows as 1/z: z' = -v  ->  index' = v / z * 255 / ln(zf/zn)
G = 255 / np.log(zf / zn); W('bd_step_lo.bin', np.round(SPEED * G / Z * 256).astype(int) & 255); W('bd_step_hi.bin', np.round(SPEED * G / Z * 256).astype(int) >> 8)
# ---- the ground, rows 11 to 24: bars across in three turning colours, in two phases; traces along the board in the fourth
D = 1.15; ROWS = 14
def ground(ph):
    im = np.zeros((ROWS * 8, 160), int); X = (np.arange(160) - 79.5) * 2
    for yy in range(ROWS * 8):
        zz = 112 / (yy + .8); k = zz / D * 3 + ph * .5; im[yy] = int(math.floor(k)) % 3
        wx = X * zz / 112                                    # across, in units of the camera's height
        for t in (-3.4, -2.6, -2.45, -1.15, -.32, .32, .47, 1.9, 2.05, 3.0):
            wd = .045 if t not in (-1.15, 1.9) else .10; hit = np.abs(wx - t) < max(wd / 2, zz / 112 * 1.0)
            if yy > 5: im[yy][hit] = 3
        if yy <= 5: im[yy] = 3 if yy < 3 else 0
        pads = ((zz / D * 3 + 0) % 9) < 1.2                   # solder pads beside the traces stand still in the pattern of the bars
    return im
def tochars(ims):
    scr = []; sets = []
    for im in ims:
        ch = {}; codes = []
        for r in range(ROWS):
            for c in range(40):
                b = im[r * 8:r * 8 + 8, c * 4:c * 4 + 4]; d = tuple(int(sum(int(b[y, k]) << (6 - 2 * k) for k in range(4))) for y in range(8))
                if d not in ch: ch[d] = len(ch)
                codes.append(ch[d])
        print('ground:', len(ch), 'characters'); assert len(ch) <= 256; sets.append(sum((list(d) for d in ch), []) + [0] * (2048 - 8 * len(ch))); scr.append(codes)
    return scr, sets
scr, sets = tochars([ground(0), ground(1)])
for i in (0, 1): W(f'bd_scr{i}.bin', scr[i]); W(f'bd_ch{i}.bin', sets[i])
# phase of the bars per frame: v / D * 6 steps
open(os.path.join(OUT, 'bd.inc'), 'w').write(f'BARSTEP = {round(SPEED / D * 6 * 256)}\nNSIZES = {SIZES}\nNSPR = {len(sprites)}\nbd_first: .byte {",".join(map(str, first))}\nbd_count: .byte {",".join(map(str, count))}\n'
  + 'bd_dx:  .byte ' + ','.join(str(e[0] & 255) for e in ent) + '\nbd_dy:  .byte ' + ','.join(str(e[1] & 255) for e in ent) + '\nbd_ptr: .byte ' + ','.join(str(e[2]) for e in ent) + '\nbd_col: .byte ' + ','.join(str(k[3]) for k in KINDS) + '\n')
if __name__ == '__main__' and os.path.isdir('/tmp/fb'):
    from PIL import Image
    PAL = [(0x2e, 0x2c, 0x9b), (0, 0, 0), (0x70, 0x6d, 0xeb), (0xb2, 0xb2, 0xb2)]; T = np.zeros((9 * 24, 12 * 26, 3), np.uint8)
    for i, s in enumerate(sprites[:108]):
        a = np.array([[s[yy * 3 + x // 4] >> (6 - 2 * (x % 4)) & 3 for x in range(12)] for yy in range(21)]); T[i // 12 * 24:i // 12 * 24 + 21, i % 12 * 26:i % 12 * 26 + 24] = np.array(PAL, np.uint8)[a].repeat(2, 1)
    G4 = np.array([(0x2e, 0x2c, 0x9b), (0x2e, 0x2c, 0x9b), (0x4a, 0x4a, 0x4a), (0xed, 0xf1, 0x71)], np.uint8)[ground(0)].repeat(2, 1); T = np.pad(T, ((0, 0), (0, 320 - T.shape[1], ), (0, 0))) if T.shape[1] < 320 else T
    Image.fromarray(np.vstack([T, G4])).resize((960, 984), 0).save('/tmp/fb/bd.png')
