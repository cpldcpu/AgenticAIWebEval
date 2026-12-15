# Developer: converts the Codex art in ../art/codex into Amiga data (../src/art.h, ../src/art.c).
# Photos: crop to 3:2, median filter (the intro adds its own moving grain), 288x192, 8 greys, as runs.
# Logos: crop to the lettering, 8 greys. Font: glyphs cut from the specimen sheet, scaled to a
# 16-pixel and an 8-pixel cap height, 1 plane, proportional widths. Marks: 1-plane shapes.
# Usage: python song/art.py   (writes previews to ../art/preview/)
import os, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'art', 'codex')
OUT = os.path.join(HERE, '..', 'src')
PREV = os.path.join(HERE, '..', 'art', 'preview')
os.makedirs(PREV, exist_ok=True)

out_h, out_c = [], []

def emit(name, data, comment):
    data = bytes(data)
    out_h.append(f'extern const unsigned char {name}[{len(data)}];   // {comment}')
    rows = [', '.join(str(b) for b in data[i:i + 32]) for i in range(0, len(data), 32)]
    out_c.append(f'const unsigned char {name}[{len(data)}] = {{\n' + ',\n'.join(rows) + '\n};')

def planar(q, nplanes):
    """q: HxW ints -> planes concatenated, rows of W/8 bytes (W multiple of 8)"""
    return b''.join(np.packbits(((q >> k) & 1).astype(np.uint8), axis=1).tobytes() for k in range(nplanes))

def preview(name, q, levels):
    Image.fromarray((q * (255 // (levels - 1))).astype(np.uint8)).resize(
        (q.shape[1] * 2, q.shape[0] * 2), Image.NEAREST).save(os.path.join(PREV, name + '.png'))

# ---- photos
for name in ('photo_crane', 'photo_street', 'photo_stairs'):
    im = Image.open(os.path.join(SRC, name + '.png')).convert('L')
    w, h = im.size
    ch = int(w / 1.5)
    im = im.crop((0, (h - ch) // 2, w, (h - ch) // 2 + ch)).filter(ImageFilter.MedianFilter(9))
    a = np.asarray(im.resize((288, 192), Image.LANCZOS)).astype(float) / 255
    q = np.clip(np.round(a * 7), 0, 7).astype(int)
    # runs of one grey, row after row (a run may cross a row end): byte = grey << 5 | (length - 1).
    # The median filter makes long flat runs: a third of the planar size and it packs smaller too.
    v = q.flatten(); rle = bytearray(); i = 0
    while i < len(v):
        r = 1
        while i + r < len(v) and v[i + r] == v[i] and r < 32: r += 1
        rle.append(int(v[i]) << 5 | (r - 1)); i += r
    emit(name + '_rle', rle, '288x192, 8 greys (0 black): runs, grey << 5 | (length - 1)')
    out_h.append(f'extern unsigned char *{name};   // unpacked by photos_unpack(): 3 planes of 36 x 192 bytes')
    preview(name, q, 8)

# ---- logos: crop to the lettering, scale to a width, 8 greys
def logo(name, width):
    im = Image.open(os.path.join(SRC, name + '.png')).convert('L')
    a = np.asarray(im)
    ys, xs = np.nonzero(a > 40)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    hgt = round(im.size[1] * width / im.size[0])
    a = np.asarray(im.resize((width, hgt), Image.LANCZOS)).astype(float) / 255
    q = np.clip(np.round(a * 7), 0, 7).astype(int)
    emit(name, planar(q, 3), f'{width}x{hgt}, 3 planes, 8 greys')
    out_h.append(f'#define {name.upper()}_W {width}\n#define {name.upper()}_H {hgt}')
    preview(name, q, 8)

logo('logo_developer', 288)
logo('logo_latent', 192)

# ---- font: rows by horizontal projection, glyphs by vertical gaps
CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?-:\'/'
im = Image.open(os.path.join(SRC, 'font_edge.png')).convert('L')
a = np.asarray(im) > 128
def runs(v, gap):
    """index ranges where v is true, merging gaps shorter than `gap`"""
    idx = np.nonzero(v)[0]
    if not len(idx): return []
    out, s, p = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - p > gap: out.append((s, p + 1)); s = i
        p = i
    out.append((s, p + 1))
    return out
rows = runs(a.any(axis=1), 20)
glyphs = []
for (y0, y1) in rows:
    band = a[y0:y1]
    for (x0, x1) in runs(band.any(axis=0), 25):
        g = band[:, x0:x1]
        gy = np.nonzero(g.any(axis=1))[0]
        glyphs.append((y0 + gy[0], y0 + gy[-1] + 1, x0, x1, y0, y1))
if len(glyphs) != len(CHARS):
    sys.exit(f'font: found {len(glyphs)} glyphs, expected {len(CHARS)}')
cap = np.median([g[1] - g[0] for g, c in zip(glyphs, CHARS) if c.isalnum()])

def font(px, name):
    """antialiased glyphs: cap height px, coverage 0..3 per pixel (2 planes); each glyph row is
    4 bytes: coverage bit 0 (16 pixels), then bit 1"""
    sc = px / cap
    data, widths = bytearray(), []
    hgt = px + px // 4                   # room for comma descenders
    sheet = []
    for (gy0, gy1, x0, x1, by0, by1), c in zip(glyphs, CHARS):
        row_tops = [g[0] for g, cc in zip(glyphs, CHARS) if g[4] == by0 and cc.isalnum()]
        if not row_tops:                 # a row of punctuation: align to its full-height glyphs ('/')
            row_tops = [g[0] for g in glyphs if g[4] == by0 and g[1] - g[0] >= 0.8 * cap]
        top = int(np.median(row_tops)) if row_tops else gy0
        # resample the glyph's area box-filtered from the big drawing: exact coverage per pixel
        oy = (gy0 - top) * sc
        w = max(1, int(np.ceil((x1 - x0) * sc)))
        src = a[top:top + int(hgt / sc) + 2, x0:x1].astype(float) * 255
        im = Image.fromarray(src.astype(np.uint8)).resize((w, int(round(src.shape[0] * sc))), Image.BOX)
        g = np.asarray(im).astype(float) / 255
        g = np.clip(g ** 0.8 * 3 + 0.25, 0, 3).astype(int)          # a little gamma: fuller strokes
        cell = np.zeros((hgt, 16), int)
        hh = min(hgt, g.shape[0])
        cell[:hh, :min(16, w)] = g[:hh, :16]
        for r in range(hgt):
            row = cell[r]
            data += np.packbits((row & 1).astype(np.uint8)).tobytes() + np.packbits((row >> 1).astype(np.uint8)).tobytes()
        widths.append(int(min(16, w)))
        sheet.append(cell)
    emit(name, data, f'{len(CHARS)} glyphs, {hgt} rows of 4 bytes (coverage bit 0, bit 1), order {CHARS}')
    emit(name + '_w', widths, 'glyph widths in pixels')
    out_h.append(f'#define {name.upper()}_H {hgt}')
    preview(name, np.concatenate(sheet, axis=1), 4)

font(16, 'font16')
font(11, 'font11')
out_h.append(f'#define FONT_CHARS "{CHARS}"')

# ---- marks: split the sheet into its five shapes (circle, X, arrow, OK, 12)
im = Image.open(os.path.join(SRC, 'marks.png')).convert('RGB')
r = np.asarray(im).astype(int)
m = (r[:, :, 0] > 120) & (r[:, :, 1] < 140)
def mark(name, box, width, height=None):
    x0, y0, x1, y1 = box
    sub = m[y0:y1, x0:x1]
    ys, xs = np.nonzero(sub)
    sub = sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h = height or round(sub.shape[0] * width / sub.shape[1])
    wb = (width + 15) // 16 * 16
    g = np.asarray(Image.fromarray((sub * 255).astype(np.uint8)).resize((width, h), Image.LANCZOS)) > 100
    cell = np.zeros((h, wb), bool); cell[:, :width] = g
    emit(name, np.packbits(cell.astype(np.uint8), axis=1).tobytes(), f'{wb}x{h}, 1 plane')
    out_h.append(f'#define {name.upper()}_W {wb}\n#define {name.upper()}_H {h}')
    preview(name, cell.astype(int), 2)
H, W = m.shape
mark('mark_circle', (0, 0, W // 2, H * 2 // 5), 184, 140)
mark('mark_x', (W // 2, 0, W, H * 2 // 5), 28)
mark('mark_ok', (0, H * 2 // 3, W // 2, H), 40)
mark('mark_12', (W // 2, H * 2 // 3, W, H), 40)

with open(os.path.join(OUT, 'art.h'), 'w') as f:
    f.write('// Generated by song/art.py from the Codex art in art/codex. Do not edit.\n#pragma once\n')
    f.write('\n'.join(out_h) + '\n')
with open(os.path.join(OUT, 'art.c'), 'w') as f:
    f.write('// Generated by song/art.py. Do not edit.\n#include "art.h"\n')
    f.write('\n'.join(out_c) + '\n')
total = sum(int(l.split('[')[1].split(']')[0]) for l in out_h if l.startswith('extern const'))
print(f'art: {total} bytes raw, {len(out_h)} entries')
