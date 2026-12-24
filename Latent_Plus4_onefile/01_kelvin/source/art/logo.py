"""The LATENT logo as a mould in a steel plate: letters and channels as grooves. Drawn with polygons, no font.
-> height map, groove mask, and for every cell the moment the metal arrives."""
import heapq
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from ted import W, H, CW, CH

S = 4                                                                  # drawn four times as large
TOP, BOT, T = 62, 142, 15                                              # letters from line 62 to 142, strokes 15 wide


def letters():
    im = Image.new('L', (W * S, H * S))
    d = ImageDraw.Draw(im)

    def poly(*p):
        d.polygon([(x * S, y * S) for x, y in p], fill=255)

    def bar(x0, y0, x1, y1, c=3):                                      # a stroke with cut corners
        poly((x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c))

    w, x = 42, 17
    step = 49
    mid = (TOP + BOT) // 2
    # L
    bar(x, TOP, x + T, BOT); bar(x, BOT - T, x + w, BOT)
    x += step - 2
    # A: slanted
    poly((x, BOT), (x + 13, TOP), (x + w - 13, TOP), (x + w, BOT), (x + w - T, BOT), (x + w - T - 3, BOT - 20), (x + T + 3, BOT - 20), (x + T, BOT))
    d.polygon([((x + 18) * S, (BOT - 32) * S), ((x + w / 2) * S, (TOP + 16) * S), ((x + w - 18) * S, (BOT - 32) * S)], fill=0)
    x += step - 2
    # T
    bar(x, TOP, x + w, TOP + T); bar(x + (w - T) // 2, TOP, x + (w + T) // 2, BOT)
    x += step
    # E
    bar(x, TOP, x + T, BOT); bar(x, TOP, x + w, TOP + T); bar(x, mid - 7, x + w - 6, mid + 7); bar(x, BOT - T, x + w, BOT)
    x += step
    # N
    bar(x, TOP, x + T, BOT); bar(x + w - T, TOP, x + w, BOT); poly((x + 2, TOP), (x + T + 2, TOP), (x + w - 2, BOT), (x + w - T - 2, BOT))
    x += step
    # T
    bar(x, TOP, x + w, TOP + T); bar(x + (w - T) // 2, TOP, x + (w + T) // 2, BOT)
    xs = [17 + 7, 64 + 21, 111 + 21, 160 + 7, 209 + 7, 258 + 21]       # where the feeding channels come down
    return im, d, xs


def build():
    im, d, xs = letters()
    let = np.asarray(im).copy()
    ch = Image.new('L', im.size)
    d = ImageDraw.Draw(ch)
    y = 34                                                             # the runner above the letters, fed from the left edge
    d.line([(0, y * S), (xs[-1] * S, y * S)], fill=255, width=7 * S)
    for x in xs:
        d.line([(x * S, y * S), (x * S, (TOP + 4) * S)], fill=255, width=6 * S)
        d.ellipse([((x - 6) * S), (y - 6) * S, (x + 6) * S, (y + 6) * S], fill=255)
    both = np.maximum(let, np.asarray(ch))
    down = lambda a: np.asarray(Image.fromarray(a).resize((W, H), Image.LANCZOS)).astype(float) / 255
    dist = lambda a: nd.zoom(nd.distance_transform_edt(a > 127), 1 / S, order=1) / S
    groove = down(both) > 0.5
    # walls 5 pixels wide, going down
    depth = np.minimum(dist(both), 5) / 5
    depth = depth ** 1.2
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[:H, :W]
    plate = np.zeros((H, W))
    for _ in range(420):                                               # hammer marks: shallow dents
        cx, cy, r = rng.uniform(-10, W + 10), rng.uniform(-10, H + 10), rng.uniform(7, 15)
        q = np.clip(1 - ((xx - cx) ** 2 + (yy - cy) ** 2) / r ** 2, 0, 1)
        plate -= q * q * rng.uniform(0.5, 1.4)
    plate -= nd.gaussian_filter(plate, 12)
    rivets = np.zeros((H, W))
    for cx in (12, 65, 118, 171, 224, 277, 308):
        for cy in (10, 170):
            q = np.clip(1 - ((xx - cx) ** 2 + (yy - cy) ** 2) / 49.0, 0, 1)
            rivets = np.maximum(rivets, np.sqrt(q))
    rim = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy + 0, H - 1 - yy))
    z = np.where(groove, 0, plate * 1.0) - depth * 9 + rivets * 5 + np.clip(rim, 0, 5) * 1.2
    return z, groove, let, xs


def arrival(groove, x0=0, y0=34):
    """time for the metal to reach each pixel of the groove, walking from the inlet; down is faster than sideways"""
    t = np.full(groove.shape, np.inf)
    q = [(0.0, y, 0) for y in range(y0 - 3, y0 + 4)]
    for c, y, x in q:
        t[y, x] = 0
    heapq.heapify(q)
    while q:
        c, y, x = heapq.heappop(q)
        if c > t[y, x]:
            continue
        for dy, dx, w in ((1, 0, .7), (-1, 0, 1.5), (0, 1, 1), (0, -1, 1), (1, 1, 1.2), (1, -1, 1.2), (-1, 1, 1.9), (-1, -1, 1.9)):
            v, u = y + dy, x + dx
            if 0 <= v < H and 0 <= u < W and groove[v, u] and c + w < t[v, u]:
                t[v, u] = c + w
                heapq.heappush(q, (c + w, v, u))
    return t
