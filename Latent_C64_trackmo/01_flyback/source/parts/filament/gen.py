"""The cathode of the gun: a coiled wire between two posts, drawn in three brightnesses."""
import numpy as np, os, cairocffi as cairo, math
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gen'); W = lambda n, b: open(os.path.join(OUT, n), 'wb').write(bytes(int(v) & 255 for v in b))
S = 4; H = 112; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 320 * S, H * S); c = cairo.Context(sf); c.scale(S, S); c.set_operator(cairo.OPERATOR_LIGHTEN if hasattr(cairo, 'OPERATOR_LIGHTEN') else cairo.OPERATOR_OVER)
P = 24; N = 8; x0 = 64; yc = 52; R = 25
def wire(front):                                             # a helix from the side: the front halves lie over the back ones
    out = []
    for n in range(N):
        pts = [(x0 + P * n + P * (t + (.5 if not front else 0)) * 1.0, yc + (R if front else -R) * math.cos(math.pi * t) * -1) for t in np.linspace(0, .5, 9)] if False else None
        a0 = 2 * math.pi * n + (0 if front else math.pi); out.append([(x0 + P * (a0 + a) / (2 * math.pi), yc - R * math.cos(a0 + a)) for a in np.linspace(0, math.pi, 24)])
    return out
def stroke(pts, w, col): c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(col, col, col); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.stroke()
lead = [[(x0, yc - R), (x0 - 16, yc - R - 2), (x0 - 24, yc), (x0 - 24, H)], [(x0 + P * N, yc - R), (x0 + P * N + 16, yc - R - 2), (x0 + P * N + 24, yc), (x0 + P * N + 24, H)]]
for w, col, ps in ((17, .3, wire(0) + wire(1) + lead), (6, .3, wire(0)), (8, .3, wire(1) + lead), (7, .65, wire(0)), (9, .65, wire(1)), (6, .65, lead), (3.4, 1, wire(1)), (2, 1, wire(0))):
    for p in ps: stroke(p, w, col)
a = np.frombuffer(bytes(sf.get_data()), np.uint8).reshape(H * S, 320 * S, 4)[..., 0].astype(float).reshape(H, S, 160, 2 * S).mean((1, 3)) / 255
v = np.where(a < .15, 0, np.where(a < .47, 1, np.where(a < .82, 2, 3)))
v[(v == 1) & ((np.add.outer(np.arange(H), np.arange(160))) % 2 == 1)] = 0      # a loose halo
ch = {(0,) * 8: 0}; codes = []
for r in range(H // 8):
    for q in range(40): b = v[r * 8:r * 8 + 8, q * 4:q * 4 + 4]; t = tuple(int(sum(int(b[y, k]) << (6 - 2 * k) for k in range(4))) for y in range(8)); ch.setdefault(t, len(ch)); codes.append(ch[t])
print('filament:', len(ch), 'characters'); assert len(ch) <= 226
W('fi_scr.bin', codes); W('fi_ch.bin', sum(map(list, ch), []) + [0] * (8 * (227 - len(ch))))
