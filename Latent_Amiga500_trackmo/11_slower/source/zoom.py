# The zoom's data: one big picture -> stored pictures a third of a doubling apart, plans for the shifts, pieces for the blitter
# zoom.py                        (the pictures come from journey.py)
import sys, os, json, numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R = 2 ** (1 / 15); N = 9; SW, SH, PL = 432, 256, 5         # a step of the zoom; stored pictures; their size
def plans():
    """for k lost pixels: the first shift and the shift written in each of 30 slots. A change d -> d-1 loses the pixel at the next place = d-1 mod 16"""
    G = [32 * (s // 3) + (10, 22, 34)[s % 3] for s in range(30)]; GD = [(10, 6, 2)[s % 3] for s in range(30)]; out = []
    lost = lambda s, d: None if d == GD[s] else G[s] + (d - 1 - G[s]) % 16
    for k in range(16):
        first = 8 + k // 2; state = {(-1, -99): (0, ())}                                                                # (slot, place) -> cost, choices
        for i in range(k):
            d = first - i; want = 320 * (i + .5) / k; new = {}
            for (at, last), (c, ch) in state.items():
                for s in range(at + 1, 30):
                    x = lost(s, d)
                    if x is None or x > 319 or x - last < 15: continue
                    e = c + (x - want) ** 2
                    if (s, x) not in new or e < new[s, x][0]: new[s, x] = (e, ch + ((s, x),))
            state = new
        ch = min(state.values())[1]; seq = [first] * 30
        for s, x in ch: seq[s:] = [seq[s] - 1] * (30 - s)
        out.append((first, seq, [x for s, x in ch]))
    return out
def columns(k, plan):                                      # source column of each of the 320 pixels, counted from the first fetched one
    d = 16 - plan[k][0]; o = []
    for x in range(320):
        if x in plan[k][2]: d += 1
        o.append(x + d)
    return o
def pieces(m):
    """stored picture -> 336 columns, R^m narrower: runs of columns that stay together, cut at the words of both"""
    x = np.arange(336); s = np.floor(216 + (x - 167.5) * R ** m).astype(int); o = []; a = 0
    for i in range(1, 337):
        if i == 336 or s[i] != s[i - 1] + 1 or i % 16 == 0 or s[i] % 16 == 0:
            p, q = s[a] & 15, a & 15; n = i - a; o.append((s[a] >> 4, a >> 4, (0xffff >> p) & (0xffff << (16 - p - n)) & 0xffff, q - p, q == 0)); a = i       # the mask counts in the source: it comes before the shift
    return o, s
def quant(ims):                                            # 32 colours of 4096 for all pictures, then random-free error diffusion
    from PIL import ImageFilter
    px = np.concatenate([i.reshape(-1, 3)[::7] for i in ims]); rng = np.random.default_rng(1); w = np.array([.6, 1., .45]) ** .5
    c = px[rng.choice(len(px), 32, False)]
    for _ in range(40):
        l = (((px[:, None] - c) * w) ** 2).sum(2).argmin(1)
        for j in range(32): c[j] = px[l == j].mean(0) if (l == j).any() else px[rng.integers(len(px))]
    c = np.round(c / 17).clip(0, 15); c = np.unique(c, axis=0)
    while len(c) < 32: c = np.unique(np.r_[c, [rng.integers(0, 16, 3)]], axis=0)
    c = c[np.argsort(c @ [.3, .6, .1])]
    at = [17, 21, 25, 19, 23, 27, 18, 22, 26]; hi = sorted(range(20, 32), key=lambda i: np.ptp(c[i]))[:6]; hi = sorted(hi, key=lambda i: -c[i].sum()); src = [0, 1, 2] + hi          # the title's sprites: dark, brighter, brightest at 17-19, 21-23, 25-27
    c[0] = 0; o = np.zeros((32, 3)); o[at] = c[src]; o[[i for i in range(32) if i not in at]] = c[[i for i in range(32) if i not in src]]; o[17] = o[1]; o[1] = o[29]; o[0] = o[29] = 0; b = min(range(1, 29), key=lambda i: o[i].sum()); o[[17, b]] = o[[b, 17]]; return o     # 17, the darkest, hides the slit of the closed eye
GLASS = [3, 5, 8]
def within(i):                                             # where the glass is in picture i, from the splinters themselves
    import cv2, guide; m = np.zeros((SH, SW), np.uint8); k = R ** (5 * (N - 1 - i))
    for _, q, _ in guide.corners(): cv2.fillConvexPoly(m, ((q - (160, 100)) / k + (SW / 2, SH / 2)).round().astype(np.int32), 1)
    return m > 0
def dither(im, pal, inside):
    P = pal * 17.; far = np.zeros(32); far[GLASS] = 1e9; h, w, _ = im.shape; e = im.astype(float).copy(); o = np.zeros((h, w), np.uint8); W = np.array([.6, 1., .45])
    for y in range(h):
        r = range(w) if y & 1 else range(w - 1, -1, -1); s = 1 if y & 1 else -1; row = e[y]
        for x in r:
            v = row[x]; d = (((v - P) ** 2) * W).sum(1); j = int((d if inside[y, x] else d + far).argmin()); o[y, x] = j; q = (v - P[j]) * .9
            if 0 <= x + s < w: row[x + s] += q * (7 / 16)
            if y + 1 < h:
                n = e[y + 1]; n[x] += q * (5 / 16)
                if 0 <= x + s < w: n[x + s] += q * (1 / 16)
                if 0 <= x - s < w: n[x - s] += q * (3 / 16)
    return o
def planar(o):
    b = np.stack([np.packbits(o >> p & 1, axis=1) for p in range(PL)], 1); return b.tobytes()
def job(a): o = dither(*a); o[o == 0] = 29; return o       # both are black; 0 is also the border, which must not flash
if __name__ == '__main__':
    from multiprocessing import Pool
    import journey; ims = [journey.view(1.355 * R ** (5 * (N - 1 - i)), SW, SH).astype(float) for i in range(N)]
    # found by quant() for the pictures with a round glass; three of the almost equal greys made way for white (3), wine (5) and crystal (8), which only the glass may use
    pal = np.array([[int(d, 16) for d in c] for c in '000 c74 124 fff 321 511 421 234 57a 433 532 444 446 643 742 557 655 111 877 ccb 753 221 767 aaa 963 112 765 888 975 000 a88 d97'.split()], float)
    with Pool(9) as p: o = p.map(job, [(x, pal, within(i)) for i, x in enumerate(ims)])
    # other numbers for the same colours, found by tools/order.py: the bitplanes repeat more often, the packed pictures shrink by a sixth
    order = np.array([0, 6, 5, 20, 13, 4, 28, 1, 16, 9, 24, 11, 3, 8, 12, 2, 10, 17, 22, 23, 30, 25, 18, 19, 14, 21, 26, 27, 15, 29, 31, 7], np.uint8); o = [order[x] for x in o]; pal[order] = pal.copy()
    open('data/zoom.bin', 'wb').write(b''.join(planar(x) for x in o)); np.savez_compressed('data/zoom.npz', o=np.array(o), pal=pal)
    import wpack
    with Pool(9) as p: z = p.map(wpack.encode, [planar(x) for x in o])
    for i, x in enumerate(z): open('data/p%d.lz' % i, 'wb').write(x)
    print('packed', [len(x) for x in z], sum(map(len, z)))
    pl = plans(); t = ['// generated by zoom.py', '#define SRCS %d' % N, 'static const u16 pal32[32]={%s};' % ','.join('0x%x%x%x' % tuple(int(v) for v in c) for c in pal)]
    t.append('static const u8 first[16]={%s};' % ','.join(str(p[0]) for p in pl)); t.append('static const u8 slots[16][30]={%s};' % ',\n'.join('{%s}' % ','.join(map(str, p[1])) for p in pl))
    sub = 32; z = [R ** (m + 1 - f / sub) for m in range(5) for f in range(sub)]                                         # within a step the view gets narrower
    t.append('#define SUB %d\nstatic const u32 vz[]={%s};' % (sub, ','.join(str(int(round(v * 65536))) for v in z))); t.append('static const u8 lose[]={%s};' % ','.join(str(min(15, round(320 * (R ** (1 - f / sub) - 1)))) for f in range(sub)))
    t.append('typedef struct{u8 src,dst;u16 mask,con0,con1;}Piece;')
    for m in range(1, 5):
        q, _ = pieces(m); t.append('static const Piece p%d[]={%s};' % (m, ','.join('{%d,%d,0x%04x,0x%04x,%d}' % (a, b, c, abs(s) << 12 | (0x9f0 if new else 0xbfa), 0 if s >= 0 else 2) for a, b, c, s, new in q)))
    t.append('static const Piece*const pieces[5]={0,p1,p2,p3,p4};static const u16 npieces[5]={0,%s};' % ','.join(str(len(pieces(m)[0])) for m in range(1, 5)))
    t.append('static const u16 rows[5]={%s};' % ','.join(str(min(256, int(np.ceil(200 * R ** (m + 1) / 2 + 2)) * 2)) for m in range(5)))
    open('src/zoom.h', 'w').write('\n'.join(t) + '\n'); print([len(pieces(m)[0]) for m in range(1, 5)], [p[2] for p in pl][15])
    # what it will look like, unscaled
    S = Image.new('RGB', (SW * 3, SH * 3)); [S.paste(Image.fromarray((pal[x] * 17).astype(np.uint8)), (i % 3 * SW, i // 3 * SH)) for i, x in enumerate(o)]; S.save('../check/sources.png')
