"""pltsim.py: expected pictures of the plate engine parts (Makeready, Run, Proof) from the parameter records of the debug block
(src/plates.c: 'PLT!' block, 4 records of 32 words) and the capture comparison used by verify_plt.py."""
import os, struct, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
sys.path.insert(0, HERE)

MAP = np.array([0, 0, 0, 28, 43, 56, 72, 89, 106, 123, 141, 159, 178, 197, 216, 236], np.int16)   # LatentCap: nibbles 0-2 all black
TOL = 6

PAL_LOGO = [0xfec, 0xfd3, 0x4ba, 0x4a3, 0xf57, 0xf43, 0x446, 0x433, 0x434, 0x433, 0x333, 0x333, 0x433, 0x433, 0x333, 0x333]
PAL_WEB = [0xfec, 0xfc3, 0x4ba, 0x4a3, 0xf57, 0xf43, 0x446, 0x433, 0x434, 0x433, 0x333, 0x333, 0x433, 0x433, 0x333, 0x333]
PAL_HERO = PAL_WEB
MARK_COL = [0, 0x434, 0xf57, 0x434]


def rgb(w):
    return np.array([MAP[(w >> 8) & 15], MAP[(w >> 4) & 15], MAP[w & 15]], np.uint8)


def read_pdbg(prefix, frame):
    """the live 'PLT!' block (256 words) from the dumps of capture frame `frame`"""
    best = None
    for bank in ('slow', 'chip'):
        p = f"{prefix}_d{frame:05d}_{bank}.bin"
        if not os.path.exists(p):
            continue
        d = open(p, 'rb').read()
        i = 0
        while True:
            i = d.find(b'PLT!', i - 2 if i else 0) if False else d.find(b'\x50\x4c\x54\x21', i)
            if i < 0:
                break
            if i + 512 <= len(d):
                w = struct.unpack_from('>256H', d, i)
                if best is None or w[3] >= best[3]:
                    best = w
            i += 4
    if best is None:
        raise ValueError(f'no PLT! block for frame {frame}')
    return best


def records(w):
    return {w[32 + k * 32]: w[32 + k * 32:32 + k * 32 + 32] for k in range(4)}


def s16(v):
    return v - 65536 if v >= 32768 else v


# ------------------------------------------------------------------ marks (sprites)
def marks_overlay(img_rgb, x_off):
    """draw the four registration marks into an RGB image whose column 0 is absolute lowres x = 0x81 - x_off"""
    mx = [6, 298, 6, 298]; my = [6, 6, 202, 202]
    for n in range(4):
        for y in range(16):
            for x in range(16):
                dx, dy = 2 * x - 15, 2 * y - 15
                d2 = dx * dx + dy * dy
                v = (1 if (y == 7 or x == 7) else 0) | (2 if 121 <= d2 <= 169 else 0)
                if v:
                    img_rgb[my[n] + y, mx[n] + x + x_off] = rgb(MARK_COL[v])
    return img_rgb


# ------------------------------------------------------------------ Makeready
def load_logo():
    d = open(os.path.join(DATA, 'art_logo_plates.bin'), 'rb').read()
    return [np.unpackbits(np.frombuffer(d[i * 5632:(i + 1) * 5632], np.uint8).reshape(128, 44), axis=1) for i in range(4)]


_LOGO = None


def expected_mk(rec):
    """352 x 224 RGB image of Makeready from a record [t, xA, xB, y0..y3]"""
    global _LOGO
    if _LOGO is None:
        _LOGO = load_logo()
    g = [s16(rec[1]), s16(rec[2])]
    y = [s16(rec[3 + i]) for i in range(4)]
    idx = np.zeros((224, 352), np.int32)
    for i in range(4):
        gi = g[i & 1]
        for yy in range(224):
            row = yy - y[i]
            if 0 <= row < 128:
                xs = np.arange(352) - gi
                ok = (xs >= 0) & (xs < 352)
                bits = np.zeros(352, np.int32)
                bits[ok] = _LOGO[i][row][xs[ok]]
                idx[yy] |= bits << i
    pal = np.array([rgb(w) for w in PAL_LOGO], np.uint8)
    img = pal[idx]
    return marks_overlay(img, 17)



# ------------------------------------------------------------------ Run
_RUN = {}


def _run_data():
    if not _RUN:
        import cyl
        _RUN['cyl'] = cyl
        _RUN['tab'] = cyl.Tab()
        _RUN['mr'] = [cyl.ring_plane(p) for p in cyl.mr_planes()]
        _RUN['art'] = [cyl.ring_plane(p) for p in cyl.art_planes()]
    return _RUN


def _shade_row(sr, n=320):
    x = np.arange(n)
    if sr == 64:
        return np.ones(n, np.int32)
    if sr == 65:
        return np.zeros(n, np.int32)
    import cyl
    return (cyl.BAYER4[sr & 3][x & 3] < (sr >> 2)).astype(np.int32)


def expected_run(rec):
    """320 x 224 RGB image of Run from a record [t, cfg, rc0..rc3, sheet scroll, letters, colour 0]"""
    R = _run_data()
    cyl, tab = R['cyl'], R['tab']
    cfg = rec[1]
    ring, drums = cyl.CFGS[cfg]
    planes = R['art'] if ring else R['mr']
    rows, shp = cyl.line_map(tab, cfg, list(rec[2:6]))
    if cfg == cyl.CFG_TITLE:
        n = rec[7]
        s = s16(rec[6])
        c0 = rec[8]
        p1 = np.zeros((448, 320), np.uint8); p3 = np.zeros((448, 320), np.uint8)
        p1[:224] = 1; p3[224:227] = 1
        for k in range(n):
            xw, y, m, sh = tab.letters[k]
            h, w = m.shape
            x0 = xw * 16
            p1[y:y + h, x0:x0 + w] &= (1 - m)
            p3[y:y + h, x0:x0 + w] |= sh
        pal = {0: c0, 1: 0xfec, 2: 0x877, 3: 0x655}
        pf2 = {0: c0, 1: PAL_WEB[2], 2: PAL_WEB[4], 3: PAL_WEB[6]}
        img = np.zeros((224, 320, 3), np.uint8)
        for y in range(224):
            i2 = planes[1][rows[y]].astype(np.int32) | (planes[2][rows[y]].astype(np.int32) << 1)
            i1 = p1[y + s].astype(np.int32) | (p3[y + s].astype(np.int32) << 1)
            lut2 = np.array([rgb(pf2[i]) for i in range(4)], np.uint8)
            lut1 = np.array([rgb(pal[i]) for i in range(4)], np.uint8)
            line = lut2[i2]
            m = i1 > 0
            line[m] = lut1[i1[m]]
            img[y] = line
        return marks_overlay(img, 1)
    import cyl as C
    pls = C.palette_lines(cfg, PAL_WEB)
    img = np.zeros((224, 320, 3), np.uint8)
    for y in range(224):
        idx = sum(planes[i][rows[y]].astype(np.int32) << i for i in range(4)) + 16 * _shade_row(shp[y])
        lut = np.array([rgb(w) for w in pls[y]], np.uint8)
        img[y] = lut[idx]
    return img


# ------------------------------------------------------------------ Proof and the guillotine
_HERO = None


def hero_rows():
    """the four hero plates as bit arrays of the plate buffers: 320 rows (16 blank, 288 picture, 16 blank) x 352"""
    global _HERO
    if _HERO is None:
        d = open(os.path.join(DATA, 'art_hero_plates.bin'), 'rb').read()
        _HERO = []
        for q in range(4):
            pic = np.unpackbits(np.frombuffer(d[q * 12672:(q + 1) * 12672], np.uint8).reshape(288, 44), axis=1)
            buf = np.zeros((320, 352), np.uint8)
            buf[16:304] = pic
            _HERO.append(buf)
    return _HERO


INKS = [[0xfc3, 0x4ba, 0xf57, 0x434], [0xf92, 0x2ad, 0xd3a, 0x425], [0x9d4, 0x39f, 0xf6b, 0x334]]


def pmix(a, b, f):
    r = 0
    for s in (8, 4, 0):
        x, y = (a >> s) & 15, (b >> s) & 15
        r |= ((x + (((y - x) * f) >> 8)) & 15) << s
    return r


def ink_pal(sv):
    if sv == 0:
        return list(PAL_HERO)
    out = []
    for n in range(16):
        c = 0
        for s in (8, 4, 0):
            v = (PAL_HERO[0] >> s) & 15
            for i in range(4):
                if n >> i & 1:
                    v = (v * ((INKS[sv][i] >> s) & 15) + 7) // 15
            c |= v << s
        out.append(c)
    return out


def prf_palette(prev, cur, f, fd):
    b = ink_pal(cur)
    if prev != cur and f < 256:
        a = ink_pal(prev)
        pal = [pmix(a[n], b[n], f) for n in range(16)]
    else:
        pal = b
    if fd:
        pal = [pmix(c, 0x112, fd) for c in pal]
    return pal


def plate_image(rows, fines):
    """rows[q][y]: plate buffer row of screen line y; fines[y] = (fa, fb) fine scroll of the odd and even planes -> 224 x 320 palette indices"""
    H = hero_rows()
    idx = np.zeros((224, 320), np.int32)
    x = np.arange(320)
    for y in range(224):
        for q in range(4):
            f = fines[y][q & 1] if fines else 0
            r = rows[q][y]
            if 0 <= r < 320:
                idx[y] |= H[q][r][x + 16 - f].astype(np.int32) << q
    return idx


def expected_prf(rec):
    """320 x 224 RGB image of the Proof (mode 2) and of its flip (mode 3) from a record (src/proof.c proof_frame)"""
    if rec[1] not in (2, 3):
        raise KeyError
    import prfwave as W
    prev, cur = rec[8] & 15, rec[8] >> 4
    pal = prf_palette(prev, cur, rec[30], rec[31])
    rows = [[0] * 224 for _ in range(4)]
    fines = [(0, 0)] * 224
    if rec[1] == 2:
        fines = []
        for q in range(4):
            a, k, ph, v = rec[14 + 4 * q], rec[15 + 4 * q], rec[16 + 4 * q], s16(rec[17 + 4 * q])
            for y in range(224):
                g = y // 4
                disp = W.VW[a][(ph + g * k) & 255] // 44
                rows[q][y] = 48 + v + g * 4 + disp + (y & 3)
        for y in range(224):
            g = y // 4
            fa = W.HW[rec[2]][(rec[4] + g * rec[3]) & 255]
            fb = W.HW[rec[5]][(rec[7] + g * rec[6]) & 255]
            fines.append((fa, fb))
    else:
        ng, g0 = rec[10], rec[11]
        step8 = 57344 // ng
        for y in range(224):
            g = y // 4
            r = (y & 3)
            if g0 <= g < g0 + ng:
                r += 48 + (((g - g0) * step8) >> 8)
            for q in range(4):
                rows[q][y] = r
    idx = plate_image(rows, fines)
    lut = np.array([rgb(w) for w in pal], np.uint8)
    return marks_overlay(lut[idx], 1)


def expected_gui(rec):
    """the guillotine: Run's picture of the frame before, cut in the middle, the plates in the gap"""
    if rec[1] != 5 or rec[6] == 0:
        raise KeyError
    d = rec[6]
    run = expected_run([rec[0], 5, rec[2], rec[3], rec[4], rec[5], 0, 0, 0])
    v = [s16(rec[14 + q]) for q in range(4)]
    rows = [[48 + v[q] + y for y in range(224)] for q in range(4)]
    gap = plate_image(rows, None)
    lut = np.array([rgb(w) for w in PAL_HERO], np.uint8)
    out = np.zeros((224, 320, 3), np.uint8)
    for y in range(224):
        if y < 112 - d:
            out[y] = run[y + d]
        elif y < 112 + d:
            out[y] = lut[gap[y]]
        else:
            out[y] = run[y - d]
    return out


# ------------------------------------------------------------------ comparison
def load_capture(prefix, frame):
    return np.array(Image.open(f'{prefix}_f{frame:05d}.png').convert('RGB')).astype(np.int16)


def best_align(a, exp, xr, yr):
    H, W = exp.shape[:2]
    up = np.repeat(np.repeat(exp, 2, 0), 2, 1).astype(np.int16)
    best = None
    for y0 in yr:
        for x0 in xr:
            w = min(2 * W, a.shape[1] - x0)
            seg = a[y0:y0 + 2 * H, x0:x0 + w]
            if seg.shape[0] < 2 * H:
                continue
            m = (np.abs(seg[::5, ::3] - up[::5, ::3][:, :seg.shape[1] // 3 + 1][:, :seg[::5, ::3].shape[1]]).max(axis=2) > TOL).mean()
            if best is None or m < best[0]:
                best = (m, x0, y0)
    return best


def diff(a, exp, x0, y0):
    """bad[y, x] for the lowres pixels that are in the capture (a capture shows ~358 lowres pixels across)"""
    H, W = exp.shape[:2]
    up = np.repeat(np.repeat(exp, 2, 0), 2, 1).astype(np.int16)
    w = min(2 * W, a.shape[1] - x0) // 2 * 2
    seg = a[y0:y0 + 2 * H, x0:x0 + w]
    bad = np.abs(seg - up[:, :w]).max(axis=2) > TOL
    bad = bad.reshape(H, 2, w // 2, 2).any(axis=(1, 3))
    full = np.zeros((H, W), bool)
    full[:, :w // 2] = bad
    return full
