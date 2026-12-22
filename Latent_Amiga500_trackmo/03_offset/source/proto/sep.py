"""sep.py: separates a picture into four 1-bit ink plates for OFFSET's plate engine.

Plane order (colour index bit 0..3): yellow, teal, pink, key (violet-black). Colour index n shows the
paper under every ink whose bit is set: colour = paper * prod(T_ink), a multiplicative (subtractive)
mix in linear RGB. The transmittance of the four inks is fitted to the picture (log-linear least
squares, damped; optional, off by default, the fixed ink values below are used), then every pixel is matched to the nearest of the
16 mixes in Oklab, with an optional ordered 4x4 dither (bayer or clustered 'dot' halftone).

Usage: python sep.py NAME SRC.png W H [--fit WxH-margin] [--dither none|bayer|dot] [--strength S]
                     [--fitinks] [--ss N] [--median N] [--sat F]
Writes (in ../data/): art_NAME_plates.bin  4 plates, non-interleaved, in plane order, each H rows of
                      W/8 bytes (W multiple of 16), MSB = leftmost pixel
                      art_NAME_pal.bin     16 big-endian RGB4 words (nibbles >= 3: LatentCap maps
                                           nibbles 0-2 to black)
and (in ../check/offline/): art_NAME.png (exact Amiga result, 2x), art_NAME_plates.png (each plate
alone through its ink on paper, then the plate bits).
"""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
CHECK = os.path.join(HERE, '..', '..', 'check', 'offline')

INK_NAMES = ['yellow', 'teal', 'pink', 'key']
# starting transmittances (linear RGB)
INK0 = np.array([[1.00, 0.80, 0.04],    # yellow
                 [0.06, 0.62, 0.62],    # teal
                 [1.00, 0.10, 0.34],    # pink
                 [0.06, 0.035, 0.08]])  # key


def s2l(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def oklab(rgb):
    r = np.asarray(rgb, np.float64)
    l = 0.4122214708 * r[..., 0] + 0.5363325363 * r[..., 1] + 0.0514459929 * r[..., 2]
    m = 0.2119034982 * r[..., 0] + 0.6806995451 * r[..., 1] + 0.1073969566 * r[..., 2]
    s = 0.0883024619 * r[..., 0] + 0.2817188376 * r[..., 1] + 0.6299787005 * r[..., 2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def mixes(paper, T):
    """16 linear-RGB colours: index bit i = ink i printed."""
    out = np.zeros((16, 3))
    for n in range(16):
        c = paper.copy()
        for i in range(4):
            if n >> i & 1:
                c = c * T[i]
        out[n] = c
    return out


def quant(lin):
    """linear RGB (16,3) -> RGB4 nibbles (16,3), min 3."""
    return np.clip(np.round(l2s(lin) * 15), 3, 15).astype(int)


def nib_lin(nib):
    return s2l(nib / 15.0)


PEN = np.array([bin(n).count('1') for n in range(16)], np.float64) * 0.012   # prefer fewer inks on ties


def nearest(lab, pal_lab, chunk=1 << 18):
    flat = lab.reshape(-1, 3)
    out = np.empty(len(flat), np.uint8)
    for i in range(0, len(flat), chunk):
        d = np.sqrt(((flat[i:i + chunk, None, :] - pal_lab[None]) ** 2).sum(-1)) + PEN[None]
        out[i:i + chunk] = d.argmin(1)
    return out.reshape(lab.shape[:-1])


def fit_inks(lin, paper, iters=6, damp=0.6):
    flat = lin.reshape(-1, 3)
    flat = flat[::max(1, len(flat) // 60000)]
    T = INK0.copy()
    A = np.array([[n >> i & 1 for i in range(4)] for n in range(16)], np.float64)
    for _ in range(iters):
        pal = nib_lin(quant(mixes(paper, T)))
        idx = nearest(oklab(flat), oklab(pal))
        sel = np.bincount(idx, minlength=16)
        # log-linear LS over pixels: log(pix/paper) = sum bit_i log T_i
        X = A[idx]
        Y = np.log(np.maximum(flat, 1e-3) / paper)
        lt, *_ = np.linalg.lstsq(X, Y, rcond=None)
        Tn = np.clip(np.exp(lt), 0.02, 1.0)
        # keep an ink that nobody uses at its starting value
        T = np.exp((1 - damp) * np.log(T) + damp * np.log(Tn))
    return np.clip(T, 0.03, 1.0)


# 4x4 threshold matrices in [-0.5, 0.5)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16 - 0.5
DOT = (np.array([[12, 5, 6, 13], [4, 0, 1, 7], [11, 3, 2, 8], [15, 10, 9, 14]]) + 0.5) / 16 - 0.5


def load(src, W, H, fit, median, sat, ss):
    im = Image.open(src).convert('RGB')
    if median:
        im = im.filter(ImageFilter.MedianFilter(median))
    fw, fh = fit
    # cover/contain: fit inside fw x fh keeping aspect, then centred on a canvas W x H
    sc = min(fw / im.width, fh / im.height)
    nw, nh = round(im.width * sc), round(im.height * sc)
    im = im.resize((nw * ss, nh * ss), Image.LANCZOS)
    a = np.asarray(im, np.float64) / 255
    if sat != 1.0:
        g = a.mean(-1, keepdims=True)
        a = np.clip(g + (a - g) * sat, 0, 1)
    return a, nw, nh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name'); ap.add_argument('src'); ap.add_argument('w', type=int); ap.add_argument('h', type=int)
    ap.add_argument('--fit', default=None, help='box to fit the picture into, WxH (default: whole plate)')
    ap.add_argument('--dither', default='none', choices=['none', 'bayer', 'dot'])
    ap.add_argument('--strength', type=float, default=0.08, help='dither amplitude in Oklab units')
    ap.add_argument('--ss', type=int, default=1, help='supersample + block-mode (for flat logos)')
    ap.add_argument('--fitinks', action='store_true', help='fit ink colours to the picture (unstable, off by default)')
    ap.add_argument('--median', type=int, default=0)
    ap.add_argument('--sat', type=float, default=1.0)
    ap.add_argument('--crop', default=None, help='crop box of the source as l,t,r,b fractions')
    a = ap.parse_args()
    W, H = a.w, a.h
    fit = tuple(int(v) for v in a.fit.split('x')) if a.fit else (W, H)
    src = a.src
    if a.crop:
        l, t, r, b = [float(v) for v in a.crop.split(',')]
        im = Image.open(src).convert('RGB'); w0, h0 = im.size
        src = os.path.join(os.environ.get('TEMP', '.'), f'_sep_{a.name}.png')
        im.crop((int(l * w0), int(t * h0), int(r * w0), int(b * h0))).save(src)
    arr, nw, nh = load(src, W, H, fit, a.median, a.sat, a.ss)
    lin = s2l(arr)
    # paper = bright-end median colour of the picture
    lum = lin.mean(-1).ravel()
    brightest = lin.reshape(-1, 3)[lum >= np.quantile(lum, 0.93)]
    paper = np.median(brightest, 0)
    T = fit_inks(lin, paper) if a.fitinks else INK0.copy()
    nib = quant(mixes(paper, T))
    pal_lin = nib_lin(nib)
    pal_lab = oklab(pal_lin)
    lab = oklab(lin)
    if a.dither != 'none':
        M = (BAYER if a.dither == 'bayer' else DOT)
        yy, xx = np.mgrid[0:lab.shape[0], 0:lab.shape[1]]
        th = M[yy % 4, xx % 4] * a.strength
        lab = lab + np.stack([th, th * 0.5, th * 0.5], -1)
    idx = nearest(lab, pal_lab)
    if a.ss > 1:
        s = a.ss
        hh, ww = idx.shape[0] // s, idx.shape[1] // s
        idx = idx[:hh * s, :ww * s].reshape(hh, s, ww, s)
        cnt = np.stack([(idx == n).sum((1, 3)) for n in range(16)], -1)
        idx = cnt.argmax(-1).astype(np.uint8)
    canvas = np.zeros((H, W), np.uint8)
    oy, ox = (H - nh) // 2, (W - nw) // 2
    canvas[oy:oy + nh, ox:ox + nw] = idx[:nh, :nw]
    # outputs
    plates = b''.join(np.packbits((canvas >> i) & 1, axis=1).tobytes() for i in range(4))
    open(os.path.join(DATA, f'art_{a.name}_plates.bin'), 'wb').write(plates)
    pw = b''.join((int(n[0]) << 8 | int(n[1]) << 4 | int(n[2])).to_bytes(2, 'big') for n in nib)
    open(os.path.join(DATA, f'art_{a.name}_pal.bin'), 'wb').write(pw)
    os.makedirs(CHECK, exist_ok=True)
    rgb = (nib[canvas] * 17).astype(np.uint8)
    Image.fromarray(rgb).resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(CHECK, f'art_{a.name}.png'))
    # single plates alone: ink on paper
    tiles = []
    for i in range(4):
        bit = ((canvas >> i) & 1)[..., None]
        c = np.where(bit == 1, mixes(paper, T)[1 << i], mixes(paper, T)[0])
        tiles.append((nib[0] * 0 + np.clip(np.round(l2s(c) * 15), 3, 15) * 17).astype(np.uint8))
    top = np.concatenate(tiles[:2], 1); bot = np.concatenate(tiles[2:], 1)
    Image.fromarray(np.concatenate([top, bot], 0)).save(os.path.join(CHECK, f'art_{a.name}_plates.png'))
    used = np.bincount(canvas.ravel(), minlength=16)
    print(f'{a.name}: {W}x{H}, plates {len(plates)} bytes, palette:')
    for n in range(16):
        print(f'  {n:2d} {"".join(c for c, i in zip("YTPK", range(4)) if n >> i & 1) or "paper":5s} ${nib[n][0]:X}{nib[n][1]:X}{nib[n][2]:X}  {100 * used[n] / canvas.size:5.1f}%')
    print('inks T (linear):', np.round(T, 2).tolist(), 'paper', np.round(paper, 2).tolist())


if __name__ == '__main__':
    main()
