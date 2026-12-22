"""cyl.py: data and simulator for OFFSET's plate-engine parts (Makeready, Run, Proof).

python cyl.py            writes (in ../data/)
  cyl_strip_{y,t,p,k}.bin  the art web, one plate each: 192 rows x 40 bytes (the ring planes of the art web; ring period 192 rows)
  cyl_tab.bin              CYT2: drum tables (signed row offsets, shade pointers), the OFFSET hole masks, sin table
  plt_logo_yt.bin / plt_logo_pk.bin   the logo plates split in two files (yellow+teal, pink+key), 352x128 each plate
  plt_hero_{y,t,p,k}.bin   the hero plates (352x288), one plate per file
The make-ready web is drawn by code on the Amiga (src/run.c, run_draw_web) and by mr_planes() here.

Run geometry (all integers, mirrored by src/run.c and src/run.asm):
  ring: 192 rows of 40 bytes per plane (period 192), row 192 = all ones, row 193 = zeros. A drum has centre line c (multiple of 4),
  radius R, half height H (multiple of 4), direction d = +-1, rotation rc (8.8 rows, 0..192*256-1). For k = -H..H-1 (line y = c + k):
    S[k] = round(256 R asin((k + 0.5) / R))  (R = 0: 256 k + 128; S[-k-1] = -S[k] exactly)
    row = (rc + S[k]) >> 8       (d = +1)       row = (rc + S[2H-1-i]) >> 8 for line i = k + H (d = -1)
    ring row = row mod 192, byte offset 40 * ring row; the modulo after line y is off[y+1] - off[y] - 40.
  Lines with no drum are creases: row 192 (ones) and the shade plane on its ones row: palette index 31.
  shade: pointer row L * 4 + (y & 3) of 64 pattern rows, bit(x, y) = BAYER4[y & 3][x & 3] < L; row 64 = ones, row 65 = zeros.
"""
import os, struct, sys, math
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
CHECK = os.path.join(HERE, '..', '..', 'check', 'offline')

RING = 192
ONE = 192
ZERO = 193
BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
LEVEL_MASK = [0, 1, 5, 7, 15]          # inks printed after n print units: yellow, pink, teal, key
LIGHT = -0.45                          # radians: the light comes from above
RADII = [(112, 100), (56, 48), (28, 24), (0, 96)]      # (R, H): R = 0 is the flat drum of the poster hold


def s_table(R, H):
    out = []
    for k in range(-H, H):
        if R == 0:
            out.append(256 * k + 128)
        else:
            kk = k if k >= 0 else -k - 1
            t = int(round(256 * R * math.asin((kk + 0.5) / R)))
            out.append(t if k >= 0 else -t)
    return out


def shp_table(R, H):
    out = []
    for i, k in enumerate(range(-H, H)):
        if R == 0:
            L = 0
        else:
            th = math.asin((k + 0.5) / R)
            L = int(round(15 * (1 - max(0.0, math.cos(th - LIGHT)))))
        out.append((L * 4 + (i & 3)) * 40)
    return out


def sin256():
    return [int(round(32767 * math.sin(2 * math.pi * i / 256))) for i in range(256)]


def load_plates(name, W, H):
    d = open(os.path.join(DATA, f'art_{name}_plates.bin'), 'rb').read()
    n = (W // 8) * H
    return [np.unpackbits(np.frombuffer(d[i * n:(i + 1) * n], np.uint8).reshape(H, W // 8), axis=1) for i in range(4)]


# ---------------------------------------------------------------- make-ready web (mirrored in run.c)
MR_BANDS = [1, 4, 2, 5, 6, 3, 7, 8, 1, 4, 2, 15]       # ink masks, 16 rows each: row 0 and 15 paper, rows 1 and 14 solid, halftone ramp between


def mr_ramp(x):
    return 4 + (12 * x) // 319


def mr_planes():
    pl = [np.zeros((RING, 320), np.uint8) for _ in range(4)]
    xx = np.arange(320)
    ramp = np.array([mr_ramp(x) for x in range(320)])
    for j, m in enumerate(MR_BANDS):
        for r in range(1, 15):
            y = 16 * j + r
            on = np.ones(320, np.uint8) if r in (1, 14) else (BAYER4[y & 3][xx & 3] < ramp).astype(np.uint8)
            for i in range(4):
                if m >> i & 1:
                    pl[i][y] = on
    return pl


def art_planes():
    return load_plates('web', 320, RING)


def ring_plane(p):
    """p: 192 x 320 bits -> 194 x 320 (ones row 192, zeros row 193)"""
    r = np.zeros((RING + 2, 320), np.uint8)
    r[:RING] = p
    r[ONE] = 1
    return r


# ---------------------------------------------------------------- letters
def letters():
    sys.path.insert(0, HERE)
    import font
    f = font.load(os.path.join(DATA, 'font_bold.bin'))
    g = f['g']
    S = 1.25
    word = 'OFFSET'
    adv = [g[c][0] for c in word]
    total = sum(adv) * S
    x0 = (320 - total) / 2
    out = []
    pen = 0.0
    top = (224 - int(round(44 * S))) // 2
    for c in word:
        a, xoff, yoff, w, h, bmp = g[c]
        W = int(round(w * S)); Hh = int(round(h * S))
        ys = (np.arange(Hh) + 0.5) / S
        xs = (np.arange(W) + 0.5) / S
        m = bmp[np.minimum(ys.astype(int), h - 1)][:, np.minimum(xs.astype(int), w - 1)] & 1
        x = int(round(x0 + (pen + xoff) * S))
        y = top + int(round((44 - yoff) * S))      # glyph rows start yoff rows above the baseline; cap 44 rows
        y = top
        pen += a
        out.append((x, y, m.astype(np.uint8)))
    return out


def pack_letter(x, y, m):
    """mask and shadow rows, word aligned at x: returns (xw, y, nw, rows, maskwords, shadowwords)"""
    h, w = m.shape
    sh = np.zeros_like(m)
    sh[2:, 2:] = m[:-2, :-2]
    shadow = (m & (1 - sh)).astype(np.uint8)
    xw = x // 16
    off = x - xw * 16
    nw = (off + w + 15) // 16
    def pack(a):
        full = np.zeros((h, nw * 16), np.uint8)
        full[:, off:off + w] = a
        b = np.packbits(full, axis=1)
        return b.tobytes()
    return xw, y, nw, h, pack(m), pack(shadow)


def build_tab():
    sn = sin256()
    rad_blob = b''
    ents = []
    base = 16 + 12 * len(RADII)
    for (R, H) in RADII:
        S = s_table(R, H)
        P = shp_table(R, H)
        so = base + len(rad_blob)
        rad_blob += struct.pack(f'>{2 * H}i', *[v << 8 for v in S])
        po = base + len(rad_blob)
        rad_blob += struct.pack(f'>{2 * H}H', *P)
        ents.append((R, H, so, po))
    let_blob = b''
    nlet = 0
    for (x, y, m) in letters():
        xw, y, nw, h, mw, sw = pack_letter(x, y, m)
        let_blob += struct.pack('>HHHH', xw, y, nw, h) + mw + sw
        nlet += 1
    sin_off = base + len(rad_blob)
    let_off = sin_off + 512
    b = b'CYT2' + struct.pack('>HHHHHH', len(ents), nlet, 16, sin_off, let_off, 0)
    for (R, H, so, po) in ents:
        b += struct.pack('>HHII', R, H, so, po)
    b += rad_blob + struct.pack('>256h', *sn) + let_blob
    return b


def main():
    os.makedirs(DATA, exist_ok=True)
    art = art_planes()
    for i, n in enumerate('ytpk'):
        open(os.path.join(DATA, f'cyl_strip_{n}.bin'), 'wb').write(np.packbits(art[i], axis=1).tobytes())
    tab = build_tab()
    open(os.path.join(DATA, 'cyl_tab.bin'), 'wb').write(tab)
    logo = open(os.path.join(DATA, 'art_logo_plates.bin'), 'rb').read()
    assert len(logo) == 4 * 44 * 128
    h = 2 * 44 * 128
    open(os.path.join(DATA, 'plt_logo_yt.bin'), 'wb').write(logo[:h])
    open(os.path.join(DATA, 'plt_logo_pk.bin'), 'wb').write(logo[h:])
    hero = open(os.path.join(DATA, 'art_hero_plates.bin'), 'rb').read()
    n = 44 * 288
    for i, c in enumerate('ytpk'):
        open(os.path.join(DATA, f'plt_hero_{c}.bin'), 'wb').write(hero[i * n:(i + 1) * n])
    print('cyl_tab.bin', len(tab), 'bytes; strip planes', RING * 40, 'bytes each')


# ---------------------------------------------------------------- simulator (Run)
class Tab:
    def __init__(self, path=None):
        b = open(path or os.path.join(DATA, 'cyl_tab.bin'), 'rb').read()
        assert b[:4] == b'CYT2'
        n, nl, ro, so, lo, _ = struct.unpack('>HHHHHH', b[4:16])
        self.rad = {}
        for i in range(n):
            R, H, s_o, p_o = struct.unpack('>HHII', b[ro + 12 * i:ro + 12 * i + 12])
            S = [v >> 8 for v in struct.unpack(f'>{2 * H}i', b[s_o:s_o + 8 * H])]
            P = list(struct.unpack(f'>{2 * H}H', b[p_o:p_o + 4 * H]))
            self.rad[R] = (H, S, P)
        self.sin = struct.unpack('>256h', b[so:so + 512])
        self.letters = []
        p = lo
        for _ in range(nl):
            xw, y, nw, h = struct.unpack('>HHHH', b[p:p + 8]); p += 8
            sz = nw * 2 * h
            m = np.unpackbits(np.frombuffer(b[p:p + sz], np.uint8).reshape(h, nw * 2), axis=1); p += sz
            s = np.unpackbits(np.frombuffer(b[p:p + sz], np.uint8).reshape(h, nw * 2), axis=1); p += sz
            self.letters.append((xw, y, m, s))


def dark(n):
    return max(3, (n * 10 + 8) // 16)


def pal32(pal16, level):
    """32 RGB4 words for pass level 0..4 (index 16 + n = shaded)"""
    mask = LEVEL_MASK[level]
    out = []
    for n in range(32):
        c = pal16[(n & 15) & mask]
        if n >= 16:
            c = (dark((c >> 8) & 15) << 8) | (dark((c >> 4) & 15) << 4) | dark(c & 15)
        out.append(c)
    return out


# configurations: (ring, [(R, H, c, dir, level)]); ring 0 = make-ready web, 1 = art web
CFG_TITLE, CFG_ONE, CFG_TWO, CFG_FOUR, CFG_FLAT, CFG_ACC = range(6)
CFGS = [
    (0, [(56, 48, 56, 1, 4), (56, 48, 168, -1, 4)]),
    (0, [(112, 100, 112, 1, 4)]),
    (0, [(56, 48, 56, 1, 2), (56, 48, 168, -1, 4)]),
    (0, [(28, 24, 28, 1, 1), (28, 24, 84, -1, 2), (28, 24, 140, 1, 3), (28, 24, 196, -1, 4)]),
    (1, [(0, 96, 112, 1, 4)]),
    (1, [(28, 24, 28, 1, 4), (28, 24, 84, -1, 4), (28, 24, 140, 1, 4), (28, 24, 196, -1, 4)]),
]


def line_map(tab, cfg, rcs):
    """per screen line y (0..223): (ring row 0..192, shade pattern row 0..65, level) as the Amiga builds it"""
    ring, drums = CFGS[cfg]
    rows = [ONE] * 224
    shp = [64] * 224
    for j, (R, H, c, d, lev) in enumerate(drums):
        _, S, P = tab.rad[R]
        for i in range(2 * H):
            y = c - H + i
            s = S[i] if d > 0 else S[2 * H - 1 - i]
            rows[y] = ((rcs[j] + s) >> 8) % RING
            shp[y] = P[i] // 40
    return rows, shp


def crease_moves(a, b, pal16):
    pa, pb = pal32(pal16, a), pal32(pal16, b)
    return [n for n in range(32) if pa[n] != pb[n]]


def palette_lines(cfg, pal16):
    """palette (32 words) in force on each of the 224 lines: reloads sit in the crease lines between the drums"""
    ring, drums = CFGS[cfg]
    cur = list(pal32(pal16, drums[0][4]))
    out = [None] * 224
    covered = [False] * 224
    for (R, H, c, d, lev) in drums:
        for y in range(c - H, c + H):
            covered[y] = True
    ys = 0
    pending = {}
    for j in range(len(drums) - 1):
        (R, H, c, d, lev), nxt = drums[j], drums[j + 1]
        y0, y1 = c + H, nxt[2] - nxt[1]
        mv = crease_moves(lev, nxt[4], pal16)
        n = y1 - y0
        for k in range(n):
            pending[y0 + k] = [(m, pal32(pal16, nxt[4])[m]) for m in mv[k * len(mv) // n:(k + 1) * len(mv) // n]]
    for y in range(224):
        for (m, v) in pending.get(y, []):
            cur[m] = v
        out[y] = list(cur)
    return out


MAP = np.array([0, 0, 0, 28, 43, 56, 72, 89, 106, 123, 141, 159, 178, 197, 216, 236], np.int16)


if __name__ == '__main__':
    main()
