"""The last picture: a dark living room, a television, a cat. Drawn here with cairo in grey, then every 8 x 8 cell gets two of four light levels.
What the levels look like is decided while the demo runs, so the light in the room can follow the television."""
import cairocffi as C, numpy as np, os, math
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gen'); W = lambda n, b: open(os.path.join(OUT, n), 'wb').write(bytes(int(v) & 255 for v in b))
S = 4; TX, TY, TW, TH = 9, 4, 22, 13                         # the tube in cells
def new(): s = C.ImageSurface(C.FORMAT_RGB24, 320 * S, 200 * S); c = C.Context(s); c.scale(S, S); return s, c
def arr(s): a = np.frombuffer(s.get_data(), np.uint8).reshape(200 * S, 320 * S, 4)[:, :, 1].astype(float) / 255; return a.reshape(200, S, 320, S).mean((1, 3))
def g(c, v): c.set_source_rgb(v, v, v)
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def rad(c, x, y, sx, sy, stops):
    c.save(); c.translate(x, y); c.scale(sx, sy); p = C.RadialGradient(0, 0, 0, 0, 0, 1)
    for t, v in stops: p.add_color_stop_rgb(t, v, v, v)
    c.set_source(p); c.paint(); c.restore()
def cat(c, grow=0):
    """seen from behind: ears, head, back, haunches"""
    c.new_path(); x = 214
    c.move_to(x - 25, 197); c.curve_to(x - 30, 180, x - 22, 160, x - 12, 147); c.curve_to(x - 17, 141, x - 18, 133, x - 15, 126); c.line_to(x - 15, 110); c.line_to(x - 5, 119)
    c.curve_to(x - 2, 118, x + 2, 118, x + 5, 119); c.line_to(x + 15, 110); c.line_to(x + 15, 126); c.curve_to(x + 18, 133, x + 17, 141, x + 12, 147); c.curve_to(x + 22, 160, x + 30, 180, x + 25, 197); c.close_path()
s, c = new()
rad(c, 160, 84, 215, 150, [(0, .62), (.35, .56), (.6, .33), (.85, .13), (1, .05)])     # light on the wall
# the window: night, a moon, a few stars
g(c, .30); c.rectangle(6, 14, 50, 78); c.fill(); g(c, 0); c.rectangle(9, 17, 44, 72); c.fill()
g(c, .95); c.arc(38, 34, 9, 0, 7); c.fill(); g(c, 0); c.arc(34, 31.5, 8, 0, 7); c.fill()
g(c, .9)
for x, y in ((15, 24), (22, 45), (14, 62), (44, 58), (26, 74), (47, 78), (24, 21)): c.rectangle(x, y, 1, 1); c.fill()
g(c, .30); c.rectangle(29.5, 14, 3, 78); c.fill(); c.rectangle(6, 51, 50, 3); c.fill(); g(c, .6); c.rectangle(3, 92, 56, 2); c.fill(); g(c, .02); c.rectangle(3, 94, 56, 2); c.fill()
# curtain at the left edge
g(c, .02); c.rectangle(0, 8, 8, 122); c.fill(); g(c, .3)
for x in (2.5, 6): c.rectangle(x, 9, 1, 120); c.fill()
# shelf with books at the right
g(c, .02); c.rectangle(276, 34, 44, 116); c.fill(); rng = np.random.RandomState(5)
for y in (36, 74, 112):
    x = 280
    while x < 318:
        w = rng.randint(3, 8); h = rng.randint(20, 32); v = rng.uniform(.12, .42) * (1.15 - (x - 276) / 80); g(c, v); c.rectangle(x, y + 34 - h, w - 1, h); c.fill(); g(c, min(.95, v * 2)); c.rectangle(x, y + 34 - h, 1, h); c.fill(); x += w
    g(c, .5); c.rectangle(276, y + 34, 44, 1.5); c.fill()
g(c, .6); c.rectangle(276, 34, 1.2, 116); c.fill()
# a plant on the shelf
g(c, .03); c.move_to(290, 34); c.line_to(287, 22); c.line_to(305, 22); c.line_to(302, 34); c.fill(); c.set_line_width(2.2); c.set_line_cap(C.LINE_CAP_ROUND)
for dx, dy in ((-17, -10), (-13, -17), (-4, -20), (6, -19), (14, -14), (18, -5), (-18, -1)):
    g(c, .04); c.move_to(296, 22); c.curve_to(296 + dx * .3, 22 + dy * 1.2, 296 + dx * .8, 22 + dy * 1.1, 296 + dx, 22 + dy + 4); c.stroke()
g(c, .75); c.set_line_width(.9); c.move_to(287, 22); c.line_to(290, 34); c.stroke()
# skirting board, floor with boards, the light of the screen on it
c.save(); c.rectangle(0, 138, 320, 62); c.clip(); rad(c, 160, 150, 190, 66, [(0, .80), (.4, .62), (.7, .33), (1, .06)])
c.set_line_width(.8); g(c, .05)
for k in range(-9, 10): c.move_to(160 + k * 22, 138); c.line_to(160 + k * 44, 200); c.stroke()
c.restore(); g(c, .02); c.rectangle(0, 134, 320, 4); c.fill()
# cabinet
g(c, .03); c.rectangle(50, 150, 226, 24); c.fill(); g(c, .72); c.rectangle(48, 148, 230, 2); c.fill(); g(c, .13); c.rectangle(56, 154, 66, 16); c.rectangle(127, 154, 66, 16); c.rectangle(198, 154, 72, 16); c.fill()
g(c, .02); c.rectangle(56, 174, 5, 10); c.rectangle(264, 174, 5, 10); c.fill()
# aerial and television
g(c, .02); c.set_line_width(1.6); c.move_to(150, 22); c.line_to(112, 1); c.stroke(); c.move_to(156, 22); c.line_to(204, 0); c.stroke(); c.arc(153, 23, 8, math.pi, 0); c.fill()
rr(c, 62, 22, 206, 124, 7); g(c, .03); c.fill(); rr(c, 62.8, 22.8, 204.4, 122.4, 6.5); c.set_line_width(1.3); g(c, .42); c.stroke(); rr(c, 68, 28, 184, 112, 12); g(c, .22); c.fill(); rr(c, 70, 30, 180, 108, 11); g(c, 0); c.fill()
for y in (40, 58): g(c, .45); c.arc(259.5, y, 4.2, 0, 7); c.fill(); g(c, .05); c.rectangle(259, y - 4, 1.2, 5); c.fill()
g(c, .3)
for y in range(76, 120, 4): c.rectangle(255.5, y, 8, 1.4); c.fill()
g(c, .95); c.rectangle(258, 128, 3, 2); c.fill()
# the computer on the floor, its lead to the television
g(c, .02); c.set_line_width(1.6); c.move_to(96, 178); c.curve_to(108, 166, 128, 184, 140, 173); c.stroke()
c.move_to(44, 192); c.line_to(50, 178); c.line_to(112, 178); c.line_to(118, 192); c.line_to(118, 197); c.line_to(44, 197); c.close_path(); g(c, .04); c.fill(); g(c, .9); c.rectangle(50, 177, 62, 1.4); c.fill(); g(c, .42)
for r in range(4): 
    for k in range(17 - r % 2): c.rectangle(53 - r * 1.2 + k * (3.3 + r * .13), 181 + r * 2.8, 2.3, 1.5); c.fill()
cat(c); g(c, 0); c.fill(); L = arr(s)
s, c = new(); cat(c); g(c, 1); c.set_line_width(2.4); c.save(); c.clip_preserve(); p = C.LinearGradient(0, 108, 0, 196); [p.add_color_stop_rgb(t, v, v, v) for t, v in ((0, .95), (.5, .8), (1, .35))]; c.set_source(p); c.stroke(); c.restore(); RIM = arr(s)
s, c = new(); cat(c); g(c, 1); c.fill(); CAT = arr(s) > .5
s, c = new(); rr(c, TX * 8, TY * 8, TW * 8, TH * 8, 10); g(c, 1); c.fill(); TUBE = (arr(s) > .5) & ~CAT
L = np.maximum(L, RIM)
# ---- cells
B8 = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]])
B8 = (B8 + .5) / 64; LV = [0, .30, .58, .90]; bm = []; val = []; TV = np.zeros((25, 40), int)
for cy in range(25):
    for cx in range(40):
        q = L[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]; tube = TUBE[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8]
        if tube.any(): im = ~tube; bm += [int(''.join('1' if v else '0' for v in r), 2) for r in im]; val.append(0x80 if im.any() else 0x81); TV[cy, cx] = 1; continue     # the picture shines through the zeros
        best = None
        for a in range(4):
            for b in range(a + 1, 4):
                t = np.clip((q - LV[a]) / (LV[b] - LV[a]), 0, 1); e = ((np.clip(q, LV[a], LV[b]) - q) ** 2).sum() + .012 * (t * (1 - t)).sum() * (LV[b] - LV[a])
                if best is None or e < best[0] - 1e-9: best = (e, a, b, t > B8)
        e, a, b, im = best; bm += [int(''.join('1' if v else '0' for v in r), 2) for r in im]
        if not im.any(): b = 0 if a == 0 else a
        val.append(b << 2 | a)
W('ro_bm.bin', bm); W('ro_val.bin', val); val = np.array(val).reshape(25, 40)
# the order in which a change of the light spreads: by distance from the tube
o = sorted((math.hypot(max(0, abs(cx + .5 - 20) - 11), max(0, abs(cy + .5 - 10.5) - 6.5)) + .2 * ((cx * 7 + cy * 13) % 5), cy * 40 + cx) for cy in range(25) for cx in range(40) if val[cy, cx] < 128 and val[cy, cx] > 0)
o = [a for _, a in o]; print('room:', len(o), 'lit cells,', TV.sum(), 'tube cells'); W('ro_lo.bin', [a & 255 for a in o]); W('ro_hi.bin', [a >> 8 for a in o]); W('ro_v.bin', [val[a // 40, a % 40] for a in o]); open(os.path.join(OUT, 'room.inc'), 'w').write(f'NLIT = {len(o)}\n')
W('ro_tube.bin', [0 if val[y, x] == 0x80 else 0x10 for y in range(TY, TY + TH) for x in range(TX, TX + TW)])
# ---- the title in 22 x 4 cells
s, c = new(); c.select_font_face('FreeSans', C.FONT_SLANT_OBLIQUE, C.FONT_WEIGHT_BOLD); c.set_font_size(33); xb, yb, w, h, _, _ = c.text_extents('FLYBACK'); c.translate(4 - 0, 3); c.scale(166 / w, 26 / h); c.move_to(-xb, -yb); g(c, 1); c.show_text('FLYBACK'); a = arr(s)[:32, :176] > .5
for y in range(32): a[y] &= (y % 4 != 3) or y < 3                # cut by raster lines
W('ro_logo.bin', [int(''.join('1' if v else '0' for v in a[cy * 8 + r, cx * 8:cx * 8 + 8]), 2) for cy in range(4) for cx in range(22) for r in range(8)])
# ---- sprites: the tail in 8 positions (2 sprites side by side), eyes in 3
def spr(w, f):
    s = C.ImageSurface(C.FORMAT_RGB24, 24 * w * S, 21 * S); c = C.Context(s); c.scale(S, S); g(c, 1); f(c); a = np.frombuffer(s.get_data(), np.uint8).reshape(21 * S, 24 * w * S, 4)[:, :, 1].astype(float).reshape(21, S, 24 * w, S).mean((1, 3)) > 120; b = []
    for k in range(w): b += [int(''.join('1' if v else '0' for v in a[y, x + 24 * k:x + 24 * k + 8]), 2) for y in range(21) for x in (0, 8, 16)] + [0]
    return b
def tail(k):
    p = -math.cos(k * math.pi / 7)
    def f(c): c.set_line_width(5); c.set_line_cap(C.LINE_CAP_ROUND); c.move_to(48, 16); c.curve_to(36, 20, 24, 18, 17, 13 + 2 * p); c.curve_to(11, 9 + 4 * p, 8, 10 + 5 * p, 5, 10.5 + 7 * p); c.stroke()
    return f
def eyes(h):
    def f(c):
        for x in (5.5, 18.5):
            c.save(); c.translate(x, 10.5); c.scale(4.6, max(.12, h)); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill()
            if h > 2: g(c, 0); c.save(); c.translate(x, 10.5); c.scale(1., h * .85); c.arc(0, 0, 1, 0, 7); c.restore(); c.fill(); g(c, 1)
    return f
W('ro_tail.bin', sum((spr(2, tail(k)) for k in range(8)), [])); W('ro_eyes.bin', sum((spr(1, eyes(h)) for h in (4, 2, .6)), []))
# ---- a look at it without the machine
if __name__ == '__main__' and os.environ.get('LOOK'):
    from PIL import Image
    PAL = [(0, 0, 0), (255, 255, 255), (129, 51, 56), (117, 206, 200), (142, 60, 151), (86, 172, 77), (46, 44, 155), (237, 241, 113), (142, 80, 41), (85, 56, 0), (196, 108, 113), (74, 74, 74), (123, 123, 123), (169, 255, 159), (112, 109, 235), (178, 178, 178)]
    b = np.unpackbits(np.array(bm, np.uint8).reshape(25, 40, 8), axis=2).reshape(25, 40, 8, 8); I = []
    for lev, tv in (((0, 6, 14, 3), 6), ((0, 9, 8, 7), 2), ((0, 11, 5, 13), 11)):
        im = np.zeros((200, 320, 3), np.uint8)
        for y in range(25):
            for x in range(40):
                v = val[y, x]; hi, lo = (0, tv) if v == 0x80 else (1, tv) if v == 0x81 else (lev[v >> 2], lev[v & 3]); im[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = np.where(b[y, x][:, :, None] > 0, PAL[hi], PAL[lo])
        I.append(im)
    Image.fromarray(np.vstack(I[:2])).resize((960, 1200), 0).save('/tmp/fb/sheet.png')
