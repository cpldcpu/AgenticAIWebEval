"""The two pictures of ONE PORT. dark(): the ship sails, light(): the wreck. Each is 192 x 256 colour numbers of the Spectrum (0-7, +8 bright), then
two colours per cell of 8 x 8. Drawn with cairo four times larger."""
import cairocffi as cairo, numpy as np
W, H, Z = 256, 192, 4
K, B, R, M, G, C, Y, WH = range(8); BR = 8
LAMP = (96, 44); HORIZON = 112
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
yy, xx = np.mgrid[0:H, 0:W]


class Mask:
    """shapes that are united; .m is True where at least half of a dot is covered"""
    def __init__(self):
        self.s = cairo.ImageSurface(cairo.FORMAT_A8, W * Z, H * Z); self.c = c = cairo.Context(self.s); c.scale(Z, Z); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def poly(self, *p): self.c.move_to(*p[0]); [self.c.line_to(*q) for q in p[1:]]; self.c.close_path(); self.c.fill(); return self
    def line(self, w, *p): self.c.set_line_width(w); self.c.move_to(*p[0]); [self.c.line_to(*q) for q in p[1:]]; self.c.stroke(); return self
    def curve(self, w, a, b, c, d): self.c.set_line_width(w); self.c.move_to(*a); self.c.curve_to(*b, *c, *d); self.c.stroke(); return self
    def path(self, start, *seg, fill=True, w=1):
        """segments of two numbers are lines, of six are curves"""
        self.c.move_to(*start)
        for s in seg: self.c.line_to(*s) if len(s) == 2 else self.c.curve_to(*s)
        if fill: self.c.close_path(); self.c.fill()
        else: self.c.set_line_width(w); self.c.stroke()
        return self
    def disc(self, x, y, r): self.c.arc(x, y, r, 0, 7); self.c.fill(); return self
    @property
    def m(self):
        a = np.frombuffer(self.s.get_data(), np.uint8).reshape(H * Z, -1)[:, :W * Z].astype(float); return a.reshape(H, Z, W, Z).mean((1, 3)) > 110


def dither(v): return v > np.tile(BAYER, (H // 4, W // 4))
def edge(m):                                             # the outline of a mask, one dot wide, inside
    p = np.pad(m, 1); return m & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])


def cells(img):
    """two colours of the same brightness per cell: bitmap (True: ink), attributes, and the picture as it will look"""
    rgb = np.array([[(i >> 1 & 1), (i >> 2 & 1), (i & 1)] for i in range(8)], float); out = np.zeros_like(img); bits = np.zeros((H, W), bool); att = np.zeros((24, 32), np.uint8); lost = 0
    weight = np.array([.45, .75, .25])
    def dist(a, b): return (((rgb[a % 8] * (1 if a > 7 else .82) - rgb[b % 8] * (1 if b > 7 else .82)) * weight) ** 2).sum()
    D = np.array([[dist(a, b) for b in range(16)] for a in range(16)])
    for r in range(24):
        for c in range(32):
            t = img[r * 8:r * 8 + 8, c * 8:c * 8 + 8]; n = np.bincount(t.ravel(), minlength=16); best = None
            for br in (0, 8):
                for p in range(8):
                    for i in range(p + 1, 8):
                        e = (n * np.minimum(D[:, p + br], D[:, i + br])).sum() + (0 if n[p + br] and n[i + br] else 1e-4)
                        if best is None or e < best[0] - 1e-9: best = (e, p + br, i + br, br)
            e, p, i, br = best; lost += e > .01; k = D[t, i] < D[t, p]; bits[r * 8:r * 8 + 8, c * 8:c * 8 + 8] = k; out[r * 8:r * 8 + 8, c * 8:c * 8 + 8] = np.where(k, i, p); att[r, c] = (br << 3) | (p % 8) << 3 | i % 8
    return bits, att, out, lost


# ---- shapes that both pictures share
def tower(): return (xx >= 88) & (xx < 104) & (yy >= 58) & (yy < 128)      # exactly two cells wide
def gallery(): return Mask().poly((84, 58), (84, 55), (108, 55), (108, 58)).m
def lantern(): return Mask().poly((90, 55), (90, 38), (102, 38), (102, 55)).m
def dome(): return Mask().path((88, 38), (88, 31, 92, 28, 96, 27), (100, 28, 104, 31, 104, 38)).line(1.2, (96, 28), (96, 21)).disc(96, 23, 1.6).m
def rock():
    return Mask().path((0, 150), (10, 143), (22, 146), (34, 136), (48, 138), (58, 128), (70, 130), (80, 122), (92, 126), (108, 122), (118, 131), (128, 133), (136, 143), (150, 148), (158, 158), (172, 164), (176, 172), (150, 176), (120, 182), (90, 180), (60, 186), (30, 184), (0, 192)).m
def facets(m, seed, n=70):
    """cracks and planes of the rock"""
    rs = np.random.RandomState(seed); k = Mask()
    for _ in range(n):
        x, y = rs.uniform(0, 175), rs.uniform(124, 188); l = rs.uniform(4, 15); a = rs.uniform(.5, 1.4) * rs.choice([-1, 1]); k.line(rs.choice([.9, 1.3]), (x, y), (x + l * np.cos(a), y + abs(l * np.sin(a))))
    return k.m & m
def waves(seed, n, y0=HORIZON + 2, y1=H, x0=0, x1=W, long=1.):
    """short horizontal strokes, longer and further apart near the viewer"""
    rs = np.random.RandomState(seed); m = np.zeros((H, W), bool)
    for _ in range(n):
        u = rs.uniform() ** 1.3; y = int(y0 + (y1 - y0 - 1) * u); l = int((3 + 20 * (y - HORIZON) / 80 * rs.uniform(.4, 1.)) * long); x = int(rs.uniform(x0 - l, x1)); m[y, max(x, 0):max(x + l, 0)] = True
        if l > 9: m[min(y + 1, H - 1), max(x + 2, 0):max(x + l // 2, 0)] = True
    return m


# ---- the ship: the hull stands at the same place in both pictures, bow to the right
WL = 132
def hull(): return Mask().path((146, 104), (150, 112), (170, 115), (200, 115), (226, 108), (240, 101), (234, 116, 226, 128, 214, WL), (160, WL), (150, 128, 146, 118, 146, 104)).m
MASTS = [(164, 113, 46), (192, 114, 34), (217, 111, 48)]
def rig():
    k = Mask()
    for x, y, top in MASTS: k.line(1.7, (x, y), (x + 1, top))
    k.line(1.5, (236, 104), (253, 92)); return k.m
def sail(x0, x1, y0, y1, belly=5): return Mask().path((x0 + 1.5, y0), (x1 - 1.5, y0), (x1 + belly, (y0 + y1) / 2, x1 + belly - 1, y1 - 3, x1, y1), (x1 - 4, y1 - 3, x0 + 6, y1 - 3, x0, y1), (x0 + belly, y1 - 6, x0 + belly, y0 + 6, x0 + 1.5, y0)).m
SAILS = [(154, 174, 88, 107), (156, 173, 69, 85), (158, 172, 53, 66), (180, 205, 84, 108), (182, 203, 63, 81), (185, 201, 43, 60), (208, 227, 87, 104), (209, 226, 69, 84), (211, 224, 54, 66)]
def jibs(): return [Mask().path((251, 92), (238, 86, 228, 70, 221, 56), (226, 74, 229, 86, 231, 98)).m, Mask().path((146, 101), (147, 92, 156, 78, 162, 70), (162, 102)).m]


def dark():
    img = np.zeros((H, W), int); sky = yy < HORIZON
    # a little blue above the sea, stars
    far = Mask(); [far.disc(192, 74, 62)]; img[sky & dither(np.clip((yy - 70) / 42, 0, 1) ** 2 * .55) & ~far.m] = B
    rs = np.random.RandomState(8)
    for i in range(75):
        x, y = rs.randint(2, 254), int(rs.uniform(6, 92)); img[y, x] = WH + BR if i % 3 or 140 < x else C
        if 140 < x < 252 and y > 34: img[y, x] = K; continue
        if i % 19 == 0: img[y - 1:y + 2, x] = WH + BR; img[y, x - 1:x + 2] = WH + BR
    img[~sky] = K; img[HORIZON] = B
    img[waves(3, 210)] = B
    # the ship and its light on the water
    h = hull(); S = np.zeros_like(h)
    for q in SAILS:
        m = sail(*q); S |= m; u = np.clip((xx - q[0]) / (q[1] - q[0]), 0, 1); img[m] = np.where(dither(.25 + .85 * u), C + BR, K)[m]; img[edge(m)] = C + BR
    for m in jibs(): S |= m; img[m] = np.where(dither(np.full((H, W), .55)), C + BR, K)[m]; img[edge(m)] = C + BR
    r = rig() & ~S; img[r] = C + BR
    img[h] = K; img[edge(h)] = C + BR; low = h & (yy >= 120); img[low] = B + BR; img[h & (yy >= 117) & (yy < 119)] = C + BR
    for x in range(160, 217, 8): img[121:126, x + 2:x + 6] = Y + BR
    gl = waves(11, 90, WL + 2, WL + 34, 150, 222, .7) & (abs((xx - 150) % 24 - 10) < 9); img[gl] = Y + BR
    # rock, keeper's house, tower
    k = rock(); img[k] = K; img[facets(k, 5)] = B; img[edge(k)] = B + BR
    house = Mask().poly((34, 140), (34, 118), (46, 107), (62, 118), (62, 134)).m; img[house] = K; img[edge(house)] = B + BR; img[122:130, 48:56] = Y + BR; img[122:130, 51] = K; img[125, 48:56] = K; img[Mask().poly((52, 110), (52, 102), (56, 102), (56, 113)).m] = B + BR
    t = tower(); img[t] = np.where((yy // 16 % 2 == 1) & dither(.2 + (xx - 88) / 20) | (xx > 101) | (xx == 88), B + BR, K)[t]
    img[gallery()] = B + BR; img[dome()] = B + BR; l = lantern(); img[l] = Y + BR; img[Mask().disc(*(LAMP[0], 46.5), 4.6).m] = WH + BR; img[l & (abs(xx - 95.5) > 5)] = Y + BR
    img[Mask().poly((93, 126), (93, 119), (99, 119), (99, 126)).m] = Y + BR
    return img


def light():
    d = np.hypot(xx - LAMP[0], (yy - LAMP[1]) * 1.15); sky = yy < HORIZON
    img = np.where(dither(np.clip(1.25 - d / 95, 0, 1)), WH + BR, Y + BR)
    # far coast and clouds: lighter and darker yellow does not exist, so they are lines
    far = Mask().path((0, 112), (0, 101), (18, 97), (40, 103), (60, 100), (90, 108), (120, 112)).m | Mask().path((256, 112), (256, 96), (240, 100), (228, 106), (206, 109), (190, 112)).m
    cl = Mask()
    for x, y, l in ((132, 22, 40), (150, 27, 60), (206, 18, 34)): cl.line(1.4, (x, y), (x + l, y)).line(1.2, (x + l * .3, y + 3), (x + l * .8, y + 3))
    img[cl.m & sky] = WH + BR; img[far & dither(np.full((H, W), .5))] = K; img[edge(far)] = K
    img[~sky] = C + BR; img[waves(3, 210)] = WH + BR; img[waves(21, 120)] = B + BR; img[HORIZON] = K
    # the wreck: hull broken in two, ribs, stumps of the masts
    h = hull(); gap = Mask().poly((182, 90), (187, 118), (183, 124), (190, 140), (208, 140), (204, 126), (207, 119), (201, 90)).m
    broken = h & ~gap & ~Mask().poly((140, 90), (146, 110), (155, 108), (160, 116), (168, 112), (175, 119), (184, 116), (184, 90)).m & ~Mask().poly((206, 90), (210, 113), (218, 111), (222, 118), (229, 108), (244, 112), (244, 90)).m
    holes = Mask().poly((156, 121), (163, 119), (166, 125), (158, 127)).poly((213, 118), (220, 117), (218, 124), (212, 125)).m; k = Mask()
    for i, x in enumerate(range(150, 232, 7)): k.curve(1.6, (x + 3, WL - 2), (x - 1, 124), (x - 2, 116), (x + (i % 3 - 1), 104 + (i * 5) % 7 + 4 * (185 < x < 203)))
    k.line(2.4, (165, 116), (158, 78)).line(1.6, (150, 90), (171, 84)).line(2.6, (192, 126), (199, 88)).line(2.2, (199, 88), (226, 104)).line(1.4, (199, 90), (214, 124)).line(2.2, (219, 114), (229, 74)).line(1.4, (218, 90), (239, 84)).line(1.6, (236, 106), (250, 101))
    rag = Mask().path((152, 90), (169, 85), (167, 92), (165, 90), (163, 99), (160, 93), (157, 103), (155, 95)).path((220, 90), (237, 85), (235, 95), (232, 91), (229, 103), (226, 94), (223, 99)).m
    img[broken] = K; img[holes & broken] = C + BR; img[k.m & (yy < WL)] = K; img[rag] = np.where(dither(np.full((H, W), .75)), K, Y + BR)[rag]
    reef = Mask().path((138, WL + 3), (146, 128), (154, 131), (166, 127), (180, 132), (196, 128), (212, 132), (226, 127), (236, 133), (244, 135), (238, 140), (206, 138), (190, 142), (160, 139), (146, 141)).m; img[reef] = K; img[np.roll(edge(reef), 1, 0) & (yy > WL + 4)] = WH + BR
    for x, y in ((206, 40), (222, 33), (186, 58), (28, 60), (52, 44)): img[Mask().curve(1.3, (x - 6, y - 1), (x - 4, y - 4), (x - 1, y - 3), (x, y)).curve(1.3, (x, y), (x + 1, y - 3), (x + 4, y - 4), (x + 6, y - 1)).m] = K
    # rock, the house without its roof, the tower in red and white
    q = rock(); img[q] = K; img[facets(q, 5)] = Y + BR; img[edge(q)] = Y + BR
    img[Mask().poly((34, 140), (34, 119), (39, 122), (42, 118), (47, 126), (54, 121), (58, 126), (62, 119), (62, 134)).m] = K; img[122:130, 49:55] = Y + BR
    t = tower(); band = yy // 16 % 2 == 1; img[t] = np.where(band, R + BR, WH + BR)[t]; img[t & (xx > 95) & dither((xx - 95) / 14)] = K
    img[gallery()] = K; img[dome()] = R + BR; l = lantern(); img[l] = WH + BR; img[l & (edge(l) | (xx == 96))] = K
    img[Mask().poly((93, 126), (93, 119), (99, 119), (99, 126)).m] = K
    return img


# ---- letters: 5 x 7 dots, each row of dots on every second line, so that two texts share the same place on the lit picture
F = {
 'A': '01110 10001 10001 11111 10001 10001 10001', 'B': '11110 10001 10001 11110 10001 10001 11110', 'C': '01110 10001 10000 10000 10000 10001 01110', 'D': '11110 10001 10001 10001 10001 10001 11110',
 'E': '11111 10000 10000 11110 10000 10000 11111', 'F': '11111 10000 10000 11110 10000 10000 10000', 'G': '01110 10001 10000 10011 10001 10001 01110', 'H': '10001 10001 10001 11111 10001 10001 10001',
 'I': '01110 00100 00100 00100 00100 00100 01110', 'J': '00111 00010 00010 00010 00010 10010 01100', 'K': '10001 10010 10100 11000 10100 10010 10001', 'L': '10000 10000 10000 10000 10000 10000 11111',
 'M': '10001 11011 10101 10101 10001 10001 10001', 'N': '10001 11001 10101 10101 10011 10001 10001', 'O': '01110 10001 10001 10001 10001 10001 01110', 'P': '11110 10001 10001 11110 10000 10000 10000',
 'Q': '01110 10001 10001 10001 10101 10010 01101', 'R': '11110 10001 10001 11110 10100 10010 10001', 'S': '01111 10000 10000 01110 00001 00001 11110', 'T': '11111 00100 00100 00100 00100 00100 00100',
 'U': '10001 10001 10001 10001 10001 10001 01110', 'V': '10001 10001 10001 10001 01010 01010 00100', 'W': '10001 10001 10001 10101 10101 11011 10001', 'X': '10001 01010 00100 00100 00100 01010 10001',
 'Y': '10001 10001 01010 00100 00100 00100 00100', 'Z': '11111 00001 00010 00100 01000 10000 11111', '0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110',
 '2': '01110 10001 00001 00110 01000 10000 11111', '5': '11111 10000 11110 00001 00001 10001 01110', '6': '01110 10000 10000 11110 10001 10001 01110', '8': '01110 10001 10001 01110 10001 10001 01110',
 '.': '00000 00000 00000 00000 00000 00000 00100', ',': '00000 00000 00000 00000 00000 00100 01000', ' ': '00000 00000 00000 00000 00000 00000 00000', ':': '00000 00000 00100 00000 00000 00100 00000', '+': '00000 00100 00100 11111 00100 00100 00000'}
F['7'] = '11111 00001 00010 00100 01000 01000 01000'
TEXTS = {'upper0': (162, '  THESE ARE TWO STILL PICTURES  ', WH + BR), 'upper1': (163, '  NOT ONE BYTE OF THEM CHANGES  ', WH + BR), 'lower0': (177, '  CHECKSUM 7FFD STILL THE SAME  ', Y + BR), 'lower1': (178, '  ONE PORT  BY CLAUDE OPUS 5.6  ', Y + BR)}
SUM = 0x7FFD                                             # all bytes of both screens add up to the number that the lit picture shows


def screens():
    """both pictures as they lie in the machine (6,912 bytes each) and as they look: 8 lines higher than painted, black from line 158 on, then the texts"""
    out = []
    for f in (dark, light):
        img = np.roll(f(), -8, 0); img[158:] = K
        if f is light:
            for y, t, col in TEXTS.values():
                assert len(t) == 32, t
                for c, ch in enumerate(t):
                    for i, r in enumerate(F[ch].split()):
                        for x, b in enumerate(r):
                            if b == '1': img[y + 2 * i, c * 8 + 1 + x] = col
        b, a, look, lost = cells(img); s = bytearray(6912); p = np.packbits(b, axis=1)
        for y in range(192): q = (y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2; s[q:q + 32] = p[y].tobytes()
        s[6144:] = a.tobytes(); out.append([s, look])
    # the first row of cells of the lit picture is never seen: it makes the sum right
    s = out[1][0]; hidden = [y << 8 | c for y in range(8) for c in range(32)]
    for q in hidden: s[q] = 0
    miss = (SUM - sum(out[0][0]) - sum(s)) % 65536
    for q in hidden: d = min(255, miss); s[q] = d; miss -= d
    assert miss == 0 and (sum(out[0][0]) + sum(s)) % 65536 == SUM; out[1][1][:8] = 0
    return [(bytes(s), look) for s, look in out]


if __name__ == '__main__':
    from PIL import Image
    pal = np.array([[(i >> 1 & 1), (i >> 2 & 1), i & 1] for i in range(8)]); pal = np.vstack([pal * 215, pal * 255]).astype(np.uint8)
    s = np.hstack([pal[q[1]] for q in screens()]); Image.fromarray(s).resize((s.shape[1] * 3, s.shape[0] * 3), 0).save('/tmp/zx/two.png')
