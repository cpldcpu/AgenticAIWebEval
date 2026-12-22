"""Tribar's vector movies, made with scene.py. Writes ../data/<name>.bin and prints sizes.

Timing: 125 BPM, 6 frames a row, 16 rows a bar: a bar is 96 frames (see plan.md, Timeline).
  (logo, stairs and zoom hold every other frame: they play at 25 fps)
  logo    bars 0-8    768 frames   LATENT in block letters: the blocks fall in, it sways, it drops
  tribar  bars 8-24  1536 frames   the bars fly in and join; it turns, breaks at 16, closes at 20,
                                   flies apart at the end (the figure stays above the mirror line)
  stairs  bars 24-40  288 frames   the endless staircase rises step by step (2 bars); the part holds
                                   the last of those frames, then plays the last bar: the steps drop
  zoom    loop        192 frames   a tribar in a tribar in a tribar..., one level per loop
Usage: python scenes.py [name ...] [--check N] [--png DIR]
"""
import math, sys, os
import numpy as np
import scene as S

BAR = 96
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'data')

def ease(x):                                # smoothstep on 0..1
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)

def fall(x):                                # 0..1 -> 0..1, accelerating like a drop, a small bounce
    x = min(1.0, max(0.0, x))
    if x < 0.8: return (x / 0.8) ** 2
    u = (x - 0.8) / 0.2
    return 1 - 0.06 * math.sin(u * math.pi)

# ---- logo: LATENT in 3x5 / 4x5 block letters, standing in the x-z plane, extruded along y
GLYPHS = {
    'L': ['X..', 'X..', 'X..', 'X..', 'XXX'],
    'A': ['XXX', 'X.X', 'XXX', 'X.X', 'X.X'],
    'T': ['XXX', '.X.', '.X.', '.X.', '.X.'],
    'E': ['XXX', 'X..', 'XX.', 'X..', 'XXX'],
    'N': ['X..X', 'XX.X', 'XXXX', 'X.XX', 'X..X'],
}

def glyph_boxes(g):
    """cells -> boxes: whole columns first, then the rest of each row as runs"""
    rows = GLYPHS[g]
    h, w = len(rows), len(rows[0])
    used = [[False] * w for _ in range(h)]
    out = []
    for c in range(w):                      # full-height columns
        if all(rows[r][c] == 'X' for r in range(h)):
            out.append((c, 0, 1, h))
            for r in range(h): used[r][c] = True
    for r in range(h):
        c = 0
        while c < w:
            if rows[r][c] == 'X' and not used[r][c]:
                e = c
                while e < w and rows[r][e] == 'X' and not used[r][e]: e += 1
                out.append((c, r, e - c, 1))
                for k in range(c, e): used[r][k] = True
                c = e
            else:
                c += 1
    return w, out                            # (col, row from top, width, height) in cells

CELL, DEPTH = 12, 12
LOGO_VIEW = (-0.45, 0.38, 0.0)

def logo_boxes(t):
    """boxes of the logo at frame t (0..767)"""
    word = 'LATENT'
    x = 0
    items = []
    for li, g in enumerate(word):
        w, bx = glyph_boxes(g)
        for (c, r, bw, bh) in bx:
            items.append((li, x + c, r, bw, bh))
        x += w + 1
    total = x - 1
    boxes = []
    # land bottom-up, letter by letter left to right, a beat apart in pairs
    order = sorted(range(len(items)), key=lambda i: (items[i][0], -(items[i][2] + items[i][4])))
    start = {}
    for k, i in enumerate(order): start[i] = 12 + k * 14
    drop_all = 7 * BAR + 24                  # the whole word falls away at bar 7.25
    for i, (li, c, r, bw, bh) in enumerate(items):
        x0 = (c - total / 2) * CELL
        z0 = (5 - r - bh) * CELL - 2.5 * CELL
        s = start[i]
        f = fall((t - s) / 40.0)
        z = z0 + (1 - f) * 260
        if t >= drop_all:
            u = (t - drop_all) / 60.0
            z -= 330 * u * u
        boxes.append(((x0, -DEPTH / 2, z), (bw * CELL, DEPTH, bh * CELL)))
    return boxes

def logo_cam(t):
    sway = 0.0
    return S.Cam(S.view_front(LOGO_VIEW[0] + sway, LOGO_VIEW[1], LOGO_VIEW[2]), 0.92, 160, 128)

def logo(t):
    return S.Frame(logo_cam(t), [b for b in logo_boxes(t) if -400 < b[0][2] < 400])

# ---- tribar: x, y and z bars, an open path whose ends line up when seen along (1,1,1)
L, H = 88, 14
TRI = [((-H, -H, -H), (L + 2 * H, 2 * H, 2 * H)),
       ((L - H, H, -H), (2 * H, L, 2 * H)),
       ((L - H, L - H, H), (2 * H, 2 * H, L))]
TRI_CENTRE = (2 * L / 3, 2 * L / 3, L / 3)
TRI_CY = 100                                # above the mirror line (screen row 196)

def tribar_boxes(t, total):
    """the bars fly in along their own axes (first bar), apart at the end (last bar)"""
    out = []
    for k, (lo, ext) in enumerate(TRI):
        a = ease((t - 8 * k) / 70.0)                    # in, a little apart from each other
        b = ease((t - (total - 90) - 8 * k) / 70.0)      # out
        d = (1 - a) * 320 + b * 320
        lo = list(lo)
        lo[k] += -d if k == 0 else d
        out.append((tuple(lo), ext))
    return out

def tribar_view(t):
    spin = t * 2 * math.pi / 1100                        # in the screen plane: keeps the illusion
    # the break: bars 16-20 of the show (frames 768-1152 of the part): out of the magic view and back
    br = math.sin(math.pi * min(1.0, max(0.0, (t - 768) / 384.0))) ** 2
    wob = 0.05 * math.sin(t * 2 * math.pi / 384) * (1 - br)
    yaw = br * 0.9 * math.sin(t * 2 * math.pi / 300) + wob
    pitch = br * 0.55 * math.sin(t * 2 * math.pi / 210 + 1.0)
    return S.view(yaw, pitch, spin)

def tribar(t, total=16 * BAR):
    return S.Frame(S.Cam(tribar_view(t), 1.0, 160, TRI_CY, TRI_CENTRE), tribar_boxes(t, total))

# ---- the endless staircase: four flights of 5, 5, 3, 3 steps, each step an eighth of a cell
# higher; after 16 steps the real stair is (2, 2, 2) cells from where it began, which the view
# along (1,1,1) cannot tell from the start
SC, SW, SH = 16, 1, 0.125                   # cell size, stair width in cells, rise per step in cells
FLIGHTS = [((1, 0), 5), ((0, 1), 5), ((-1, 0), 3), ((0, -1), 3)]
STAIR_T = 0.6                               # slab thickness in cells
STAIR_SCALE, STAIR_CY = 2.6, 128

def stair_steps():
    """-> each step: (x, y, z) of its corner in cells, and the flight direction"""
    steps = []
    x, y, z = 0.0, 0.0, 0.0
    for (dx, dy), n in FLIGHTS:
        for i in range(n):
            steps.append((x, y, z, dx, dy))
            x += dx; y += dy; z += SH
    return steps

def stair_boxes(t=None):
    out = []
    for k, (x, y, z, dx, dy) in enumerate(stair_steps()):
        # one cell along the flight, SW cells across, toward the outside of the ring
        if dx: lo = (x, y - (SW - 1) if dx > 0 else y, z); ext = (1, SW)
        else: lo = (x if dy > 0 else x - (SW - 1), y, z); ext = (SW, 1)
        rise = 0.0
        if t is not None and t < 2 * BAR: rise = (1 - ease((t - 8 * k) / 48.0)) * 300
        elif t is not None:                         # the exit: top step first, dropping away
            u = min(1.0, max(0.0, (t - 2 * BAR - 4 * (15 - k)) / 30.0))
            rise = 340 * u * u
        out.append(((lo[0] * SC, lo[1] * SC, (lo[2] - STAIR_T) * SC - rise),
                    (ext[0] * SC, ext[1] * SC, STAIR_T * SC)))
    return out

STAIR_CENTRE = None
def stairs(t):
    global STAIR_CENTRE
    if STAIR_CENTRE is None:
        b = np.array([[lo[0] + ext[0] / 2, lo[1] + ext[1] / 2, lo[2] + ext[2]] for lo, ext in stair_boxes()])
        STAIR_CENTRE = tuple(b.mean(0))
    return S.Frame(S.Cam(S.view(0, 0, 0), STAIR_SCALE, 160, STAIR_CY, STAIR_CENTRE), stair_boxes(t))

# ---- the endless zoom: thin tribars nested in each other's opening, each R times the size of the
# one around it and turned by PHI; after ZP frames everything is one level bigger: a seamless loop
ZH = 6
ZTRI = [((-ZH, -ZH, -ZH), (L + 2 * ZH, 2 * ZH, 2 * ZH)),
        ((L - ZH, ZH, -ZH), (2 * ZH, L, 2 * ZH)),
        ((L - ZH, L - ZH, ZH), (2 * ZH, 2 * ZH, L))]
ZHOLE = (20.6, 12.0)                        # the opening's centre on screen, from the figure's centre
R, PHI, ZP = 0.22, 0.6, 192
ZWIN = (48, 24 + 40, 271, 24 + 215)         # the window (rows include the top margin)

def zoom(t):
    faces = []
    u = t / ZP
    M0 = S.view(0, 0, 0)
    c = np.array(TRI_CENTRE) + ZHOLE[0] * M0[0] - ZHOLE[1] * M0[1]
    for k in range(-3, 6):
        sc = 1.6 * R ** (k - u)
        if sc * 50 < 3 or sc * 12 > 200: continue          # too small, or its opening fills the window
        cam = S.Cam(S.view(0, 0, PHI * (k - u)), sc, 160, 128 + (ZWIN[1] + ZWIN[3]) / 2 - 24 - 128, c)
        fs = S.box_faces(cam, ZTRI)
        faces += [(q, (pl[0], pl[1], pl[2] - 1e6 * k), col) for q, pl, col in fs]   # inner ones lie behind
    f = S.Frame.__new__(S.Frame)
    f.faces, f.window = faces, ZWIN
    f.pts, f.sg = S.quantise(S.flat_map(faces, ZWIN))
    xs = [p[0] for p in f.pts]; ys = [p[1] for p in f.pts]
    f.box = (min(xs) >> 4, max(xs) >> 4, min(ys), max(ys))
    f.ramp = S.ramps(M0)
    return f

# ---- main
# ---- main
# the frames each movie holds (the show's frame numbers within the part): the logo, the stairs'
# rise and fall and the zoom play at 25 fps, so they hold every other frame
SCENES = {'logo': (logo, range(0, 8 * BAR, 2)), 'tribar': (tribar, range(16 * BAR)),
          'stairs': (stairs, list(range(0, 2 * BAR, 2)) + list(range(2 * BAR, 3 * BAR, 2))),
          'zoom': (zoom, range(0, ZP, 2))}

def main():
    names = [a for a in sys.argv[1:] if not a.startswith('--') and not a.isdigit() and '/' not in a and '\\' not in a] or list(SCENES)
    check = int(sys.argv[sys.argv.index('--check') + 1]) if '--check' in sys.argv else 0
    png = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
    os.makedirs(OUT, exist_ok=True)
    for n in names:
        fn, times = SCENES[n]
        count = len(times)
        frames, worst = [], (0, -1)
        for t in times:
            f = fn(t)
            frames.append(f)
            if check and t % check == 0:
                bad = S.check(f.pts, f.sg, f.faces, f.window)
                if bad < 0 or bad > worst[0]: worst = (bad if bad >= 0 else 1 << 30, t)
                if png: S.preview(f).save(os.path.join(png, f'{n}_{t:04d}.png'))
        data, keys, mp, ms = S.encode(frames)
        open(os.path.join(OUT, n + '.bin'), 'wb').write(data)
        print(f'{n}: {count} frames, {keys} with new segments, max {mp} points / {ms} segments, {len(data)} bytes, '
              f'max {S.encode.stats[0]} bands, {S.encode.stats[1]} fill words a frame'
              + (f', check: worst {worst[0]} wrong pixels (frame {worst[1]})' if check else ''))

if __name__ == '__main__':
    main()
