"""The glass of the last photograph comes from the vector glass: guide.py draws the whole glass of glass.py into close1.jpg, at the place where the
splinters start -> check/m/guide.png (whole picture), crop.png (the part that is painted over)"""
import os, sys, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import glass as g
os.chdir(HERE); A = 'art/agy/'; Z, SX, SY = 1.355, -160, -100                       # screen pixels -> the island picture -> close1 (journey.py)
def place(q): X = (q[..., 0] + SX) * Z + 625 - .5; Y = (q[..., 1] + SY) * Z + 373 - .5; return np.stack([(X - 325) / .4808, (Y - 172.9) / .4808], -1)
TINT = .45
def corners(tilt=.27):
    """the splinters on the screen, whole; the foot is tilted towards us, because the photograph sees the table from above"""
    e, R = g.eye(0); o = []
    for s in g.SHARD:
        c = (s - e) @ R.T; q = np.c_[c[:, 0] / c[:, 2] * g.FOCAL + g.CX, c[:, 1] / c[:, 2] * g.FOCAL + g.CY]; low = np.clip(1 - s[:, 2] / 1.0, 0, 1); q[:, 1] += (6.6 - c[:, 2]) * g.FOCAL / 6.6 * tilt * low; o.append((c[:, 2].mean(), q, s))
    return o
def shade():                                                     # the facets' colours at the start, as in the demo
    F = g.scene(0); return [f[2] for f in F]
def empty(im):
    """close1 without its round glass and the glass's mirror picture: each row carried across from both sides"""
    o = im.copy(); rng = np.random.default_rng(3); x0, x1 = 540, 706
    for y in range(222, 725):
        a, b = im[y, x0 - 24:x0].mean(0), im[y, x1:x1 + 24].mean(0); t = np.linspace(0, 1, x1 - x0)[:, None]; o[y, x0:x1] = a + (b - a) * t
    calm = np.ones((503, 1, 1)); calm[205:262] = 0; calm[455:] = 0                # not at the edges of the table
    n = (im - cv2.GaussianBlur(im, (0, 0), 3))[222:725, 370:370 + x1 - x0]; o[222:725, x0:x1] = cv2.GaussianBlur(o, (0, 0), 1.5)[222:725, x0:x1] + n * calm; return o
def draw(im, q, c, k, a):
    q = (q * k).round().astype(np.int32); m = np.zeros(im.shape[:2], np.uint8); cv2.fillConvexPoly(m, q, 255, cv2.LINE_AA); im += (np.array(c, float) - im) * (m[..., None] / 255 * a)
def paint(im, k=4):
    im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); keep = im.copy(); P = corners(); col = shade(); order = np.argsort([-p[0] for p in P]); low = place(np.array([0., 140.]))[1] + 10
    for i in order: q = place(P[i][1]); q[:, 1] = 2 * low - q[:, 1]; draw(im, q, np.array(g.COL[col[i]][::-1]) * 8, k, .6)
    im[709 * k:] = keep[709 * k:]                                 # the table ends there
    for i in order:
        q = place(P[i][1]); draw(im, q, np.array(g.COL[col[i]][::-1]) * 17, k, .96); cv2.polylines(im, [(q * k).round().astype(np.int32)], True, (235, 225, 215), 2, cv2.LINE_AA)
    return cv2.resize(im, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    if sys.argv[1:] == ['tint']:                                 # agy's glass (art/agy/facet.jpg), a little of the splinters' colours over it -> art/facet.png
        im = cv2.imread(A + 'facet.jpg').astype(np.float32); k = 4; b = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); P = corners(); col = shade(); full = b.copy(); m = np.zeros(b.shape[:2], np.uint8)
        for i in np.argsort([-p[0] for p in P]): q = place(P[i][1]); draw(full, q, np.array(g.COL[col[i]][::-1]) * 17, k, 1); cv2.fillConvexPoly(m, (q * k).round().astype(np.int32), 255, cv2.LINE_AA)
        l = b.mean(2, keepdims=True) / 128; full = full * .55 + full * l * .45; b += (full - b) * (m[..., None] / 255 * TINT); cv2.imwrite('art/facet.png', cv2.resize(b, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA).clip(0, 255).astype(np.uint8)); sys.exit()
    os.makedirs('../check/m', exist_ok=True); im = cv2.imread(A + 'close1.jpg').astype(np.float32); e = empty(im); cv2.imwrite('../check/m/empty.png', e.clip(0, 255).astype(np.uint8)); cv2.imwrite('../check/m/guide.jpg', paint(e).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
