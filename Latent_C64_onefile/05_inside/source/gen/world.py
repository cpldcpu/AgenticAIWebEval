"""INSIDE: the house and the ray caster in integers, exactly as the 6502 computes it (src/cast.inc)."""
import math
import numpy as np
COLS = 34; ROWS = 50; OX = 3                                 # the view: 34 characters of two fat pixels, 50 rows of 4 lines
# ---- maps of 16 x 16 squares: 0 floor, 1-3 wall, 4 wall between two rooms, $80+n / $C0+n doorway n, felt when entered heading east / west.
# A doorway adds JUMP[value & $7F] to the map position (row * 16 + column). The program may change the jumps while nobody looks.
ROOMS = [(0, 0), (8, 0), (8, 8), (0, 8)]                     # map 0: four rooms, each a corridor around a pillar; eastwards leads from each into the next
WALLS = [(1, 2), (2, 1), (3, 2), (1, 3)]                     # texture of the outer wall, of the pillar
slot = lambda p: (p >> 6 & 2) | (p >> 3 & 1); JUMP = np.zeros(80, np.uint8); ROOMTEX = np.zeros(4, np.uint8)
def ring():
    m = np.zeros((16, 16), np.uint8)
    for (x, y), (a, b) in zip(ROOMS, WALLS):
        for j in range(8):
            for i in range(8): m[y + j, x + i] = 4 if i == 0 or j == 0 else a if (i, j) == (4, 7) else b if 3 <= i <= 5 and 3 <= j <= 5 else 0
        r = slot(y * 16 + x); m[y + 6, x + 4] = 0x80 | r; m[y + 6, x + 3] = 0xC0 | r; ROOMTEX[r] = a
    for i in range(4): (x, y), (X, Y) = ROOMS[i], ROOMS[(i + 1) % 4]; JUMP[slot(y * 16 + x)] = ((Y - y) * 16 + X - x) & 255; JUMP[64 + slot(Y * 16 + X)] = ((y - Y) * 16 + x - X) & 255
    return m
LOOP = 2                                                     # squares until the corridor with the figure repeats
def corridors():
    m = np.ones((16, 16), np.uint8); m[1:7, 1:5] = 0; m[1:7, 10:15] = 0; m[3:5, 5:10] = 0; m[11:13, 1:15] = 0; m[14:16, 2:14] = 0; m[9, 1:14] = 0
    m[3, 0] = m[0, 2] = m[7, 3] = 2; m[3, 15] = m[4, 15] = 3; m[7, 12] = 2; m[2, 7] = m[5, 7] = 3
    for x in range(1, 15): m[10, x] = [1, 2, 1, 1][x % 4]; m[13, x] = m[0, x] = 1 + x % 2
    for x in range(1, 14): m[8, x] = 1 + (x % 3 == 0)
    m[9, 14] = 3; m[3:5, 9] = 0xC4; JUMP[68] = (8 * 16 + 5) & 255    # out of the second room, heading west: into the long corridor
    m[11:13, 1] = 0xC5; JUMP[69] = 13                        # its end is its beginning, until the program relents: then the first room
    m[14:16, 13] = 0x86; JUMP[6] = -8 & 255; m[14:16, 2] = 0xC6; JUMP[70] = 8        # repeats every two squares, jumps every eight
    return m
RELENT = (-8 * 16 + 3) & 255
MAPS = [ring().ravel(), corridors().ravel()]; MAP = MAPS[0].copy()
ROOMT = np.array([ROOMTEX[slot(i & 255)] for i in range(-16, 272)], np.uint8)
# ---- tables
LU = 32; lg = lambda v: LU * math.log2(v)                    # logarithms with 32 steps per doubling; a height index counts from 1/4 square
ang = [(i + .5) * math.pi / 512 for i in range(256)]; TAN = np.array([min(0x3FFF, round(256 * math.tan(a))) for a in ang])
LCA = np.array([min(255, round(-lg(math.cos(a)))) for a in ang])
LOGS = np.array([min(255, round(lg(max(i, 1)))) for i in range(256)]); LOGB = np.array([0] * 16 + [round(lg((i + .5) / 16)) + 64 for i in range(16, 256)])
FOC = 27.; OFF = np.array([round(math.atan((c - 16.5) / FOC) * 512 / math.pi) for c in range(COLS)]); LCO = np.array([round(-lg(math.cos(o * math.pi / 512))) for o in OFF])
HS = list(range(4, 52, 2)) + [54, 58, 64, 70, 78, 88, 100, 116, 140, 180, 240]
WALL = 52.                                                   # rows of a wall at distance 1
def hidx(l): h = WALL * 4 / 2 ** (l / LU); return int(np.argmin([abs(math.log(h / x)) for x in HS]))
HT = np.array([hidx(l) for l in range(256)]); FT = np.array([min(3, max(0, int((2 ** (l / LU) / 4 - .3) / 1.7))) for l in range(256)])
FINE = [x >= 45 for x in HS]                                 # high enough that half a texel matters
REACH = 12
def cast1(px, py, a):
    a &= 1023; q = a >> 8; east = q in (0, 3); south = q in (0, 1); j = (a & 255) ^ (255 if q & 1 else 0); t = int(TAN[j]); k = int(TAN[255 - j])
    dx = (px & 255) ^ (255 if east else 0); dy = (py & 255) ^ (255 if south else 0); gy = dy ^ 255; gx = dx ^ 255
    pos = start = (py >> 8 & 15) * 16 + (px >> 8 & 15); jump = 0
    s = gy + (t >> 8) * dx + ((t & 255) * dx >> 8); n = (s >> 8) & 255; frac = s & 255; steps = reach = 0
    while True:
        side = 0
        while n:
            steps += 1; old = pos; pos = pos + (16 if south else -16) & 255; v = int(MAP[pos])
            if 0 < v < 0x80: side = 1; break
            n -= 1
        if side: break
        reach += 1
        if t < 256 and reach > REACH: return 255, 0, 0, 1, 0, steps   # a flat ray gives up in the dark
        steps += 1; old = pos; pos = pos + (1 if east else -1) & 255; v = int(MAP[pos])
        if v:
            if v < 0x80: break
            if v < 0xC0 if east else v >= 0xC0: d = int(JUMP[v & 0x7F]); pos = pos + d & 255; jump = jump + d & 255
        frac += t & 255; n = (t >> 8) + (frac >> 8); frac &= 255
    df = pos - start - jump & 255
    if not (east and south) and not (not east and not south): df = (df if south else -df & 255); nx = -df & 15; ny = (df + 15 & 255) >> 4
    else: df = df if south else -df & 255; nx = df & 15; ny = df >> 4
    if side: n1 = ny - 1; dd = dy; u = gx + (k >> 8) * dy + ((k & 255) * dy >> 8) + n1 * (k & 255) & 255; u ^= 255 if east == south else 0; ca = LCA[255 - j]
    else: n1 = nx - 1; dd = dx; u = frac ^ (255 if east != south else 0); ca = LCA[j]
    if v == 4: v = int(ROOMT[old + 16])     # the texture of the room the ray comes from
    l = min(255, int(LOGB[(n1 & 15) << 4 | dd >> 4]) + int(ca)) if n1 else min(255, max(0, int(LOGS[dd]) + int(ca) - 192)); return l, u, side, v, n1 & 15, steps
FAR = 136; FAR2 = 160                                                    # 4.75 squares
def cast(px, py, pa):
    """position in 1/256 cells, angle in 1/1024 turns -> per column: height index, half texel (0-63), fog, texture"""
    R = [None] * COLS; steps = 0
    def ray(c):
        l, u, side, v, n, s = cast1(px, py, pa + int(OFF[c])); R[c] = (max(0, l - int(LCO[c])), u, v * 8 + side, n); return s
    for c in [0] + list(range(1, COLS, 4)): steps += ray(c)
    for c, k in [(c, 2) for c in range(3, COLS, 4)] + [(c, 1) for c in range(2, COLS, 2)]:   # between two rays that met the same wall, no third ray is needed
        a, b = R[c - k], R[c + k]
        if a[2:] == b[2:] and (k == 1 or (a[0] - b[0] + 12 & 255) < 24): R[c] = ((a[0] + b[0]) >> 1, a[1] + ((b[1] - a[1] & 255) >> 1) & 255, a[2], a[3])
        elif min(a[0], b[0]) >= (FAR if k == 1 else FAR2): R[c] = a    # deep in the fog nobody sees the difference
        else: steps += ray(c)
    out = []
    for l, u, vs, n in R: h = int(HT[l]); out.append((h, u >> 2 | (0 if FINE[h] else 1), min(3, int(FT[l]) + (vs & 1)), vs >> 3))
    return out, steps
