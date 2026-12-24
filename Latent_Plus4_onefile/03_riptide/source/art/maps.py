"""The maps for 64 x 40 blocks -> gen/<part>.bin, as they lie at STAGE: colours (1280), places in the texture (left blocks, right blocks), shades,
texture 16 x 8, table of shades, movement. Also the water and the words. python maps.py shows them in gen/maps.png"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'gen'); sys.path.insert(0, HERE)
from ted import PAL, LUM
import font
W, H, SH = 64, 40, 8; LV = (LUM - LUM[0]) / (LUM[7] - LUM[0]); lev = lambda v: np.interp(v, LV, np.arange(8))
y, x = np.mgrid[0:H, 0:W].astype(float); X, Y = x - 31.5, y - 19.5; R = np.random.default_rng(4); pv = []


def noise(s, seed): a = np.random.default_rng(seed).random((8, 16)); a = ndi.gaussian_filter(a, s, mode='wrap'); return (a - a.min()) / (a.max() - a.min())


def scales():                                                              # rows of scales, each with a bright rim and a dark gap
    t = np.zeros((8, 16)); yy, xx = np.mgrid[0:8, 0:16]
    for k, (r0, c0) in enumerate(((-4, 0), (0, 4), (4, 0))):
        for c in range(c0 - 8, 25, 8):
            u, v = (xx - c - 3.5) / 4.2, (yy - r0) / 5.6; m = (v >= 0) & (np.abs(u) < 1) & (v < 1.02 - u ** 2 * .75); e = 1.02 - u ** 2 * .75 - v
            t = np.where(m, np.where(e < .24, .16, np.where(e < .48, 1., .42 + .3 * v)), t)
    return t


def land(): a = noise(1.15, 9); return np.where(a > .52, .72 + (a - .52) * .6, .10 + a * .2)
def tiles(): t = np.where((np.add.outer(np.arange(8) // 4, np.arange(16) // 8) % 2) > 0, .95, .22); return np.clip(t + (noise(.7, 3) - .5) * .14, 0, 1)
def foam(): a = noise(.75, 5) * .55 + .45 * (.5 + .5 * np.sin((np.arange(16) + np.arange(8)[:, None] * 2) * 2 * np.pi / 16)); return np.clip((a - .15) * 1.25, 0, 1)


def plates():                                                              # metal plates with a bright and a dark edge, a rivet
    t = np.full((8, 16), .58) + (noise(.8, 1) - .5) * .16; t[0] = .95; t[7] = .12
    for c in (0, 8): t[:7, c] = 1.; t[:, c + 7] = .12; t[3, c + 3] = t[3, c + 4] = 1.; t[4, c + 3] = t[4, c + 4] = .3
    return t


def checks(): t = np.where((np.add.outer(np.arange(8) // 4, np.arange(16) // 4) % 2) > 0, 1., .2); return t


zone = lambda v, tab: np.array(tab)[np.clip(np.floor(v).astype(int), 0, len(tab) - 1)]


def tunnel():
    cx = X + 0; r = np.hypot(cx, Y); a = np.arctan2(Y, cx); v = 74 / (r + 1.); u = a / (2 * np.pi) * 32 + v * .5; sh = np.clip((r - 2.5) / 25, 0, 1) ** .8
    hue = zone(r / 5.2, [6, 13, 4, 11, 2, 8, 7]); hue[r < 2.6] = 0; return plates(), u, v, sh, hue, (0, .5)


def pearl():
    q = 18.6; r2 = (X ** 2 + Y ** 2) / q ** 2; m = r2 < 1; z = np.sqrt(np.maximum(0, 1 - r2)); px, py = X / q, Y / q; t = .4; py2, z2 = py * np.cos(t) - z * np.sin(t), py * np.sin(t) + z * np.cos(t)
    u = np.arctan2(px, z2) / (2 * np.pi) * 48; v = (np.arcsin(np.clip(py2, -1, 1)) / np.pi + .5) * 8; l = np.clip(px * -.55 + py * -.5 + z * .67, 0, 1); hue = np.select([l < .16, l < .30, l < .5, l < .74], [4, 13, 6, 3], 5); hue[~m] = 0
    st = (R.random((H, W)) > .975) & ~m & (r2 > 1.15); hue[st] = 1; return land(), np.where(st, 0, u), np.where(st, 0, v), np.where(st, R.random((H, W)), .2 + .8 * l), hue, (.25, 0)


def planes():
    d = np.abs(Y) + .5; v = 52 / (d + .6); u = X * 9 / (d + .6); sh = np.clip((d - .5) / 14, 0, 1) ** .7
    hue = np.where(Y < 0, zone(d / 2.5, [6, 6, 13, 13, 3, 3, 3, 3]), zone(d / 2.5, [4, 4, 11, 2, 2, 8, 8, 7])); return tiles(), u, v, sh, hue, (0, .25)


def whirl():                                                               # a funnel in the sea, seen from above at an angle; the texture turns and falls in
    yy = (Y + 5) * 1.75; r = np.hypot(X, yy); a = np.arctan2(yy, X); dep = 1 / (1 + r / 6); u = a / (2 * np.pi) * 32 + 26 * np.log(r + 3); v = np.log(r + 2) * 5.5
    sh = np.clip(.12 + (r - 3) / 30, 0, 1) ** .75 * np.clip(1.06 - .22 * np.cos(a + 2.4) - (r > 34) * (r - 34) / 60, 0, 1)
    hue = zone(r / 5.2, [4, 4, 14, 6, 6, 13, 13, 3, 3, 10]); hue[r < 2.4] = 0; return foam(), u, v, sh, hue, (.25, 0)


def mirror():                                                              # a mirror ball above a floor, ray by ray; everything it shows moves with the floor
    ex, ey, ez = 0., 2.35, -7.2; c = np.array([0., 2.1, 0.]); q = 2.05; dx, dy, dz = X / 31.5 * .74, -Y / 31.5 * .74 - .10, np.ones_like(X); n = np.sqrt(dx ** 2 + dy ** 2 + dz ** 2); dx, dy, dz = dx / n, dy / n, dz / n
    ox, oy, oz = ex - c[0], ey - c[1], ez - c[2]; b = dx * ox + dy * oy + dz * oz; disc = b * b - (ox ** 2 + oy ** 2 + oz ** 2 - q * q); hit = disc > 0; t = -b - np.sqrt(np.maximum(disc, 0))
    px, py, pz = ex + dx * t, ey + dy * t, ez + dz * t; nx, ny, nz = (px - c[0]) / q, (py - c[1]) / q, (pz - c[2]) / q; k = 2 * (dx * nx + dy * ny + dz * nz); rx, ry, rz = dx - k * nx, dy - k * ny, dz - k * nz
    sx, sy, sz, vx, vy, vz = [np.where(hit, g, h) for g, h in ((px, ex), (py, ey), (pz, ez), (rx, dx), (ry, dy), (rz, dz))]; fl = vy < -.012; w = np.where(fl, sy / np.maximum(1e-3, -vy), 0); gx, gz = sx + vx * w, sz + vz * w; far = w
    shadow = np.exp(-((gx - .5) ** 2 + (gz - .2) ** 2) / 1.6); s = np.clip(1.08 - far / 34, .0, 1) ** 1.1 * (1 - .75 * shadow * ~hit); fres = np.where(hit, .55 + .45 * np.clip(-(dx * nx + dy * ny + dz * nz), 0, 1), 1)
    hue = np.where(hit, zone(far / 5., [3, 3, 13, 6, 6, 4, 4, 4]), zone(far / 5.2, [7, 7, 8, 2, 11, 4, 4, 4])); u, v = gx * 2.6, gz * 2.6
    sky = ~fl | (far > 40); hs = hit & sky; k = np.clip(np.floor(s * fres * 5), 0, 4).astype(int) + 3; spot = ny * .75 - nx * .55 - nz * .3        # shades 0-2 are flat: sky in the ball, stars
    k = np.where(hs, np.where(spot > .93, 2, np.where(ny > .62, 1, 0)), k); hue = np.where(sky, 0, hue); hue = np.where(hs, np.where(spot > .93, 1, np.where(ny > .3, 13, 6)), hue)
    st = (np.random.default_rng(6).random((H, W)) > .972) & sky & ~hit; hue = np.where(st, 1, hue); k = np.where(st, (x + y) % 3, k).astype(int); return checks(), u, v, k, hue, (0, .25)


def part(name, fn, gain=1.25):
    t, u, v, sh, hue, (du, dv) = fn(); lut = np.zeros((SH, 32), np.uint8)
    for s in range(SH): lut[s] = np.clip(np.floor(lev((.42 + ((np.arange(32) / 31) ** 1.2 - .42) * (.3 + .7 * s / (SH - 1))) * ((s + 1) / SH) ** gain) + .5), 0, 7)
    if sh.dtype.kind == 'i':
        lut[3:] = lut[[2, 3, 4, 6, 7]]; lut[:3] = np.array([[2], [4], [7]])
    ti = np.round(np.clip(t, 0, 1) * 31).astype(np.uint8).ravel(); s = sh if sh.dtype.kind == 'i' else np.clip(np.floor(sh * SH), 0, SH - 1).astype(int); w = v - (np.floor(u / 16) if dv else u / 16)                                       # sideways, the texture goes on one row lower
    # Movement by half a step per frame: some blocks change in every frame, all rows alike. By a quarter (planes): every two rows have places of their own.
    quarter = max(du, dv) < .5; on = w if dv else u; p0 = (np.arange(H)[:, None] // 2 % 2) * .25 * quarter; hi = (on - p0) % 1 >= .5; p = p0 + .5 * hi
    on = np.round(on - p).astype(int); ix = (np.floor(u).astype(int) + 16 * on if dv else on + 16 * np.floor(w).astype(int)) & 127 | np.where(hi, 128, 0)      # bit 7: the second place of its row
    ph = np.array([0, .25 * quarter, .5, .5 + .25 * quarter]); ph = (np.array([0 * ph, ph] if dv else [ph, 0 * ph]) * 256).astype(np.uint8)
    off = hue == 0; ix[off] = 0; s[off] = 0; h2 = hue.reshape(H, 32, 2); s2 = s.reshape(H, 32, 2); mv = np.round(np.array([du, dv]) * 256).astype('<i2')
    b = (h2[..., 1] << 4 | h2[..., 0]).astype(np.uint8).tobytes() + ix[:, ::2].astype(np.uint8).tobytes() + ix[:, 1::2].astype(np.uint8).tobytes() + (s2[..., 0] << 4 | s2[..., 1]).astype(np.uint8).tobytes() + lut.tobytes() + ti.tobytes() + mv.tobytes() + ph.tobytes()
    assert len(b) == 0x158c; open(os.path.join(OUT, name + '.bin'), 'wb').write(b)
    b = bytearray(b); open(os.path.join(OUT, name + '.bin'), 'wb').write(b)
    pv.append(np.hstack([PAL[np.where(off, 0, lut[s, ti[((ix & 127) + p) & 127]].astype(int) << 4 | hue)] for p in (0, 37)]))


def water():
    """4 depths of light rays, 128 blocks round, stored at two offsets; foam; how the rays sway"""
    r = np.random.default_rng(8); f = np.fft.rfftfreq(128, 1 / 128); q = np.fft.irfft(np.exp(1j * r.random(65) * 6.28) * np.where((f > 0) & (f < 14), 1 / (1 + (f / 6) ** 2), 0), 128); q = (q - q.min()) / (q.max() - q.min())
    out = np.zeros((6, 256), np.uint8)
    for p in range(5):
        lo, hi = [(2.0, 6.2), (1.2, 5.0), (.6, 3.7), (0, 2.6), (5.2, 8.4)][p]; l = np.clip(np.floor(lo + (hi - lo) * q ** (1.6 if p < 4 else 1)), 0, 7).astype(int)
        for k in (0, 1): c = np.roll(l, -k); two = c[::2] << 4 | c[1::2]; out[p, k * 128:k * 128 + 128] = np.tile(two, 2)
    t = np.arange(128) * 2 * np.pi / 128; out[5, :128] = np.round(24 + 13 * np.sin(t) + 7 * np.sin(2 * t + 1)).astype(np.uint8); open(os.path.join(OUT, 'water.bin'), 'wb').write(out[:5].tobytes() + out[5, :128].tobytes()); return out


WORDS = ['RIPTIDE', 'SURFACE', 'TWO SKIES', 'PEARL', 'EYES', 'MAELSTROM', 'TWISTED', 'MIRROR']
def words():
    b = b''
    for w in WORDS:
        g = [[(r + '.' * 7)[:7] for r in ([*font.G[c].split('|')] + [''] * 7)[:7]] if c != ' ' else ['...'] * 7 for c in w]
        while sum(len(k[0]) + 1 for k in g) - 1 > 64: i = max(range(len(g)), key=lambda i: len(g[i][0])); g = [narrow(k) for k in g]; break
        rows = ['.'.join(k[i] for k in g) for i in (0, 0, 1, 2, 3, 3, 4, 5, 6, 6)]; n = len(rows[0]); assert n <= 64, (w, n); a = np.zeros((10, 64), np.uint8)
        for i, r_ in enumerate(rows): a[i, (64 - n) // 2:(64 - n) // 2 + n] = [c == '#' for c in r_]
        b += np.packbits(a, axis=1).tobytes()
    open(os.path.join(OUT, 'words.bin'), 'wb').write(b)


def narrow(k): return [r[:3] + r[4:] if len(r) == 7 else r for r in k]


if __name__ == '__main__':
    for n, f in (('tunnel', tunnel), ('planes', planes), ('pearl', pearl), ('whirl', whirl), ('mirror', mirror)): part(n, f)
    water(); words(); im = np.vstack(pv); Image.fromarray(im).resize((im.shape[1] * 8, im.shape[0] * 8), 0).save(os.path.join(OUT, 'maps.png'))
