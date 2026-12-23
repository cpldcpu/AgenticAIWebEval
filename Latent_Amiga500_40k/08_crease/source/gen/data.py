"""Writes src/data.c and src/data.h: letters, vector movies and the dragon strip's path."""
import math
import sys
from pathlib import Path
from geom import STROKES, ribbon, crane, kaleido, visible_planes, dart, dart_visible
from shapely.geometry import Polygon

SRC = Path(__file__).resolve().parents[1] / 'src'
TEXT_BIG = 'LATENTCREASE'
C, H = [], []


def s8(v):
    v = round(v)
    assert -128 <= v <= 127, v
    return v & 255


def emit(name, data, typ='u8'):
    H.append(f'extern const {typ} {name}[{len(data)}];')
    body = ','.join(str(v) for v in data)
    C.append(f'const {typ} {name}[{len(data)}] = {{{body}}};')
    print(f'{name}: {len(data) * (1 if typ == "u8" else 2)} bytes')


# letters: for each a segment count, then per segment its step and side (step | side << 7),
# the final quad and the quad folded back over the crease, as signed bytes
def letters(prefix, chars, ux, uy, h):
    chars = ''.join(sorted(set(chars)))
    out, at = [], []
    for ch in chars:
        at.append(len(out))
        segs = ribbon(ch, ux, uy, h)
        out.append(len(segs))
        for quad, back, side, step in segs:
            out.append(step | (step & 1) << 7)
            for x, y in quad + back:
                out += [s8(x), s8(y)]
    H.append(f'#define {prefix.upper()}_CHARS "{chars}"')
    emit(prefix + '_seg', out)
    emit(prefix + '_at', at, 'u16')


letters('big', TEXT_BIG, 9.2, 9.2, 5)
letters('small', ''.join(c for c in STROKES), 2.5, 2.4, 1.75)


def movie(name, frames):
    out = []
    for planes in frames:
        for loops in planes:
            out.append(len(loops))
            for l in loops:
                assert len(l) < 60, len(l)
                out.append(len(l))
                for x, y in l:
                    out += [s8(x), s8(y)]
    H.append(f'#define {name.upper()}_FRAMES {len(frames)}')
    emit(name, out)


# the crane: one loop of two wing beats while it banks and turns a little
N = 48
fr = []
for i in range(N):
    p = i / N
    f = crane(2 * p, -.62 + .30 * math.sin(2 * math.pi * p), .44 + .08 * math.cos(2 * math.pi * p),
              .16 * math.sin(2 * math.pi * p + .8), 58)
    fr.append(visible_planes(f, 3)[0])
pts = [p for f in fr for pl in f for l in pl for p in l]
print('crane box', min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
movie('m_crane', fr)

# the ring: half a turn (the other half is the same with the two pairs of strips swapped); one
# third of it (two of the six tetrahedra) is stored, the copies come from turning it by 120 degrees.
# Four classes of faces (pair x odd/even) as colours 1, 2, 5, 6: light and pair change in the palette.
CODE = {1: 1, 2: 2, 0: 5, 3: 6}
N = 192
fr = []
for i in range(N):
    F = kaleido((i + .5) / N * math.pi, 84, .573)
    front, seen = None, []
    for poly, _, col, k in sorted(F, key=lambda f: -f[1]):
        p = Polygon(poly).buffer(0)
        if p.is_empty:
            continue
        v = p if front is None else p.difference(front)
        if k < 2 and v.area > 1:
            seen.append((v, CODE[col >> 2]))
        front = p if front is None else front.union(p)
    planes = []
    from shapely.ops import unary_union
    for b in range(3):
        u = unary_union([v.buffer(.02) for v, c in seen if c >> b & 1])
        loops = []
        for g in getattr(u, 'geoms', [u]):
            if g.is_empty or g.geom_type != 'Polygon' or g.area < 3:
                continue
            for r in [g.exterior, *g.interiors]:
                q = Polygon(r).simplify(.4)
                if q.area < 3:
                    continue
                pts = [(round(x), round(y)) for x, y in list(q.exterior.coords)[:-1]]
                pts = [a for j, a in enumerate(pts) if a != pts[j - 1]]
                if len(pts) >= 3:
                    loops.append(pts)
        planes.append(loops)
    fr.append(planes)
light = []
for i in range(0, N, 4):
    a = (i + 2.5) / N * math.pi
    nz = {1: 0, 2: 0, 5: 0, 6: 0}
    for q, _, col, k in kaleido(a, 100, .573):
        if k < 2:
            (x0, y0), (x1, y1), (x2, y2) = q
            nz[CODE[col >> 2]] = abs((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)) / 2
    light += [min(255, round(nz[c] / 5000 * 255)) for c in (1, 2, 5, 6)]
print('ring light', max(light))
emit('ring_light', light)
print('ring points per frame, all three copies:', 3 * sum(len(l) for f in fr for p in f for l in p) / N)
movie('m_ring', fr)

# the folded strip: direction (in fold angles) of each of its 256 segments, and for 65 fold angles
# (0 to 90 degrees) the segment length and the start point that keep it on the screen
ORDER = 8
d, dirs = 0, [0]
for i in range(1, 2 ** ORDER):
    d += 1 if ((i & -i) << 1) & i == 0 else -1
    dirs.append(d)
emit('strip_dir', dirs)
END = (128, 128)                              # where the strip starts when it has become a dragon curve
tab, boxes = [], []
for j in range(65):
    th = math.radians(90 * j / 64)
    x = y = 0
    X, Y = [0], [0]
    for k in dirs:
        x += math.cos(k * th); y += math.sin(k * th); X.append(x); Y.append(y)
    w, h = max(X) - min(X), max(Y) - min(Y)
    L = min(8, 268 / max(w, 1e-3), 200 / max(h, 1e-3))
    cx, cy = 160 - (max(X) + min(X)) / 2 * L, 128 - (max(Y) + min(Y)) / 2 * L
    t = j / 64
    if j == 64:
        L = 8
        print('dragon box', min(X) * 8 + END[0], min(Y) * 8 + END[1], max(X) * 8 + END[0], max(Y) * 8 + END[1])
    k = max(0, (t - .75) * 4) ** 2
    cx, cy = cx + (END[0] - cx) * k, cy + (END[1] - cy) * k
    cy = min(max(cy, 27 - min(Y) * L), 230 - max(Y) * L)            # clear of the captions
    bx = [cx + min(X) * L - 2, cy + min(Y) * L - 2, cx + max(X) * L + 3, cy + max(Y) * L + 3]
    boxes.append([max(0, min(255, int(v / 2))) for v in bx])
    tab += [round(L * 256), round(cx * 64) & 0xffff, round(cy * 64) & 0xffff]
emit('strip_tab', tab, 'u16')
# the box at each angle covers the next one too: the angle is interpolated
out = []
for a, b in zip(boxes, boxes[1:] + boxes[-1:]):
    out += [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
emit('strip_box', out)
H.append(f'#define DRAGON_X {END[0]}\n#define DRAGON_Y {END[1]}')

# the dart: four folds of a sheet, half a bar each. Planes: two bits of a colour, then the outline of
# everything (the shadow). At most four colours a frame: the nearest ones are merged, and each keeps the
# number that fits the last frame best
def region(shapes):
    from shapely.ops import unary_union
    u = unary_union([v.buffer(.02) for v in shapes]) if shapes else Polygon()
    loops = []
    for g in getattr(u, 'geoms', [u]):
        if g.is_empty or g.geom_type != 'Polygon' or g.area < 3:
            continue
        for r in [g.exterior, *g.interiors]:
            q = Polygon(r).simplify(.45)
            if q.area < 3:
                continue
            pts = [(round(x), round(y)) for x, y in list(q.exterior.coords)[:-1]]
            pts = [a for j, a in enumerate(pts) if a != pts[j - 1]]
            if len(pts) >= 3:
                loops.append(pts)
    return loops


TILT, SIZE, STEPS = math.radians(27), 150, 48
UP, UNDER, DARK = (15.4, 15.4, 15.2), (15.4, 4.6, 3.4), (3, 3, 6)
LIGHT = [v / math.sqrt(.55 ** 2 + .2 ** 2 + .8 ** 2) for v in (-.55, .2, .8)]
fr, pal, last = [], [], None
for i in range(4 * STEPS):
    s, k = divmod(i, STEPS)
    x = min(1, (k + 1) / (STEPS - 5)); x = x * x * (3 - 2 * x)
    F, view = dart(*[1 if j < s else x if j == s else 0 for j in range(4)], TILT, SIZE)
    groups = []                                              # [colour, area, shapes]
    for v, n, up in dart_visible(F, view, SIZE, TILT):
        l = max(0, sum(a * b for a, b in zip(n if up else -n, LIGHT)))
        l = .38 + .62 * l
        c = tuple(d + (a - d) * l for a, d in zip(UP if up else UNDER, DARK))
        groups.append([c, v.area, [v]])
    dist = lambda a, b: sum((p - q) ** 2 for p, q in zip(a, b))
    while len(groups) > 1:
        d, a, b = min((dist(g[0], h[0]) * min(g[1], h[1]), i, j) for i, g in enumerate(groups) for j, h in enumerate(groups) if i < j)
        if len(groups) <= 4 and dist(groups[a][0], groups[b][0]) > .3:
            break
        g, h = groups[a], groups.pop(b)
        w = g[1] + h[1]
        groups[a] = [tuple((p * g[1] + q * h[1]) / w for p, q in zip(g[0], h[0])), w, g[2] + h[2]]
    from itertools import permutations
    best = min(permutations(range(4), len(groups)), key=lambda o: sum(dist(g[0], last[c]) * g[1] for g, c in zip(groups, o)) if last else o)
    last = list(last or [UNDER] * 4)
    codes = {}
    for g, c in zip(groups, best):
        last[c] = g[0]; codes[c] = g[2]
    pal += [sum(min(15, max(0, round(v))) << sh for v, sh in zip(c, (8, 4, 0))) for c in last]
    fr.append([region([v for c in codes if c >> b & 1 for v in codes[c]]) for b in range(2)] + [region([v for c in codes for v in codes[c]])])
pts = [p for f in fr for pl in f for l in pl for p in l]
print('dart box', min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts), 'points', len(pts) / len(fr))
movie('m_dart', fr)
emit('dart_pal', pal, 'u16')

(SRC / 'data.h').write_text('// generated by gen/data.py\n#pragma once\n#include "hw.h"\n' + '\n'.join(H) + '\n')
(SRC / 'data.c').write_text('// generated by gen/data.py\n#include "data.h"\n' + '\n'.join(C) + '\n')
