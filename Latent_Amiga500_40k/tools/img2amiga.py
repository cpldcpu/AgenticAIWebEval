#!/usr/bin/env python3
"""
img2amiga.py — Convert PNG/JPG images to Amiga OCS 12-bit RGB444 data + C header + preview PNG.

Supports:
  - standard: 1..5 bitplanes (2..32 colors)
  - ehb:      6 bitplanes Extra Half-Brite (32 base colors + 32 half-brightness colors = 64)
  - dpf:      3 bitplanes Dual Playfield layer (index 0 transparent --bg, 7 opaque colors)
  - sprite:   16 px wide, 2 bitplanes (index 0 transparent, 3 colors)
  - ham:      6 bitplanes Hold-And-Modify (lowres): 16 base colors, every other pixel modifies one
              channel of its left neighbour; 4096 colors on screen with colour fringes

Resolution: --res lores|hires (hires: 640 wide, at most 4 planes, no HAM on OCS) and --lace
(interlace: twice the lines). Pixels are fitted at their true display aspect.
Quality options (opt-in, defaults keep the old output): --space oklab (perceptual palette and
matching), --refine N (dither-aware palette refinement + 12-bit grid search), dithers fs-serp (serpentine
Floyd-Steinberg; plain fs keeps the old raster order), atkinson, sierra.

Outputs planar (non-interleaved plane-by-plane), chunky, or nibble-packed data as a C header,
plus an exact 12-bit OCS preview PNG and optional raw binary + Shrinkler compression test.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

import numpy as np
from PIL import Image


BAYER2 = np.array([[0, 2], [3, 1]], dtype=np.float32) / 4.0 - 0.375
BAYER4 = (
    np.array(
        [
            [0, 8, 2, 10],
            [12, 4, 14, 6],
            [3, 11, 1, 9],
            [15, 7, 13, 5],
        ],
        dtype=np.float32,
    )
    / 16.0
    - 0.46875
)


def parse_rgb12(s: str) -> tuple[int, int, int]:
    s = s.strip()
    if s.lower().startswith("0x"):
        v = int(s, 16)
        r = (v >> 8) & 0xF
        g = (v >> 4) & 0xF
        b = v & 0xF
        return r * 17, g * 17, b * 17
    if s.startswith("#"):
        s = s[1:]
    if len(s) == 3:
        r, g, b = int(s[0], 16), int(s[1], 16), int(s[2], 16)
        return r * 17, g * 17, b * 17
    if len(s) == 6:
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        return (r >> 4) * 17, (g >> 4) * 17, (b >> 4) * 17
    raise ValueError(f"Invalid color format: {s!r} (expected RRGGBB or 0xRGB)")


def to_rgb444_u16(rgb: tuple[int, int, int] | np.ndarray) -> int:
    r = int(rgb[0]) >> 4
    g = int(rgb[1]) >> 4
    b = int(rgb[2]) >> 4
    return (r << 8) | (g << 4) | b


def quantize_rgb444_arr(arr: np.ndarray) -> np.ndarray:
    q = np.clip(np.round(arr / 17.0), 0, 15).astype(np.uint8)
    return q * 17


# ---- perceptual colour space (Oklab, Bjorn Ottosson 2020)
SPACE = "rgb"                       # set from --space in main()
RGB_W = np.array([1.2, 1.5, 0.9], dtype=np.float32)


def srgb_to_oklab(rgb: np.ndarray) -> np.ndarray:
    """(..., 3) 0..255 sRGB -> (..., 3) Oklab, scaled x100 so distances are comparable to RGB units / 2.5."""
    c = np.clip(np.asarray(rgb, dtype=np.float32) / 255.0, 0.0, 1.0)
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                   [0.2119034982, 0.6806995451, 0.1073969566],
                   [0.0883024619, 0.2817188376, 0.6299787005]], dtype=np.float32)
    m2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                   [1.9779984951, -2.4285922050, 0.4505937099],
                   [0.0259040371, 0.7827717662, -0.8086757660]], dtype=np.float32)
    lms = np.cbrt(lin @ m1.T)
    return (lms @ m2.T) * 100.0


def to_space(rgb: np.ndarray) -> np.ndarray:
    """Colours into the space used for distances: Oklab, or RGB weighted by eye sensitivity."""
    if SPACE == "oklab":
        return srgb_to_oklab(rgb)
    return np.asarray(rgb, dtype=np.float32) * RGB_W


def importance(rgb: np.ndarray) -> np.ndarray:
    """Sampling probabilities: 1 + (chroma / 6)^2 in Oklab units (x100)."""
    lab = srgb_to_oklab(rgb)
    w = 1.0 + (np.hypot(lab[:, 1], lab[:, 2]) / 6.0) ** 2
    return w / w.sum()


def nearest(pts_s: np.ndarray, pal_s: np.ndarray, chunk: int = 4096) -> tuple[np.ndarray, np.ndarray]:
    """Index of and squared distance to the nearest palette entry, both in the distance space."""
    n = len(pts_s)
    lab = np.empty(n, dtype=np.int32)
    dist = np.empty(n, dtype=np.float32)
    for i in range(0, n, chunk):
        d = pts_s[i:i + chunk, None, :] - pal_s[None, :, :]
        d2 = np.sum(d * d, axis=2)
        lab[i:i + chunk] = np.argmin(d2, axis=1)
        dist[i:i + chunk] = np.min(d2, axis=1)
    return lab, dist


def grid_refine(pal: np.ndarray, pts: np.ndarray, fixed: set[int], rounds: int = 2) -> np.ndarray:
    """Local search on the 12-bit grid: move each entry by +-1 step per channel while the total
    nearest-colour error of the (subsampled) pixels drops."""
    pal = pal.copy().astype(np.int32)
    pts_s = to_space(pts)
    def err(p):
        return float(nearest(pts_s, to_space(p.astype(np.float32)))[1].sum())
    best = err(pal)
    for _ in range(rounds):
        improved = False
        for i in range(len(pal)):
            if i in fixed:
                continue
            for ch in range(3):
                for step in (-17, 17):
                    trial = pal.copy()
                    trial[i, ch] = min(255, max(0, trial[i, ch] + step))
                    if trial[i, ch] == pal[i, ch]:
                        continue
                    e = err(trial)
                    if e < best:
                        best, pal, improved = e, trial, True
        if not improved:
            break
    return pal.astype(np.uint8)


def refine_palette(img_f: np.ndarray, pal: np.ndarray, dither: str, strength: float, fixed: set[int],
                   rounds: int) -> np.ndarray:
    """Dither-aware refinement: map with the real dither, move every entry to the mean of the
    original colours it was used for, snap to 12 bits; then a grid search on a pixel sample."""
    pts = img_f.reshape(-1, 3)
    for _ in range(rounds):
        idx = map_pixels(img_f, pal, dither, strength, None).reshape(-1)
        new = pal.astype(np.float32).copy()
        for c in range(len(pal)):
            if c in fixed:
                continue
            m = idx == c
            if np.any(m):
                new[c] = pts[m].mean(axis=0)
        pal = quantize_rgb444_arr(new)
    rng = np.random.default_rng(3)
    p = importance(pts) if SPACE == "oklab" else None
    sample = pts[rng.choice(len(pts), size=min(6000, len(pts)), replace=p is not None, p=p)]
    return grid_refine(pal, sample, fixed)


def fit_image(im: Image.Image, w: int, h: int, mode: str) -> Image.Image:
    im = im.convert("RGB")
    if mode == "stretch":
        return im.resize((w, h), Image.Resampling.LANCZOS)
    iw, ih = im.size
    if mode == "cover":
        scale = max(w / iw, h / ih)
        nw, nh = max(1, int(round(iw * scale))), max(1, int(round(ih * scale)))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        x0 = (nw - w) // 2
        y0 = (nh - h) // 2
        return resized.crop((x0, y0, x0 + w, y0 + h))
    if mode == "contain":
        scale = min(w / iw, h / ih)
        nw, nh = max(1, int(round(iw * scale))), max(1, int(round(ih * scale)))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (w, h), (0, 0, 0))
        canvas.paste(resized, ((w - nw) // 2, (h - nh) // 2))
        return canvas
    raise ValueError(f"Unknown fit mode: {mode}")


def weighted_kmeans_palette(pixels: np.ndarray, k: int, iters: int = 24, seed: int = 42) -> np.ndarray:
    """Quantize pixels (N, 3) float32 into k OCS-snapped RGB centers."""
    if len(pixels) == 0:
        return np.zeros((k, 3), dtype=np.uint8)
    # Deduplicate/subsample for speed
    rng = np.random.default_rng(seed)
    if SPACE == "oklab":
        # accents: sample with extra weight for saturated pixels, so small bright details (a lamp,
        # a sign, a character) get their colours and are not outvoted by large dark areas
        pts = pixels[rng.choice(len(pixels), size=min(20000, 4 * len(pixels)), p=importance(pixels))]
    elif len(pixels) > 20000:
        idx = rng.choice(len(pixels), size=20000, replace=False)
        pts = pixels[idx]
    else:
        pts = pixels

    # K-means++ initialization in the distance space (weighted RGB, or Oklab with --space oklab);
    # clusters are kept in that space and their means converted back through the pixels' RGB means
    spts = to_space(pts)

    centers = np.zeros((k, 3), dtype=np.float32)     # RGB
    scent = np.zeros((k, 3), dtype=np.float32)       # same, in the distance space
    i0 = rng.integers(len(pts))
    centers[0], scent[0] = pts[i0], spts[i0]
    min_d2 = np.sum((spts - scent[0]) ** 2, axis=1)
    for c in range(1, k):
        s = float(min_d2.sum())
        i = rng.integers(len(pts)) if s <= 1e-6 else rng.choice(len(pts), p=min_d2 / s)
        centers[c], scent[c] = pts[i], spts[i]
        min_d2 = np.minimum(min_d2, np.sum((spts - scent[c]) ** 2, axis=1))

    for _ in range(iters):
        labels, d2min = nearest(spts, scent)
        new_centers = centers.copy()
        for c in range(k):
            mask = labels == c
            if np.any(mask):
                new_centers[c] = pts[mask].mean(axis=0)
            else:
                # Re-seed dead cluster to worst-represented pixel
                new_centers[c] = pts[int(np.argmax(d2min))]
        done = np.allclose(new_centers, centers, atol=0.5)
        centers = new_centers
        scent = to_space(centers)
        if done:
            break

    return quantize_rgb444_arr(centers)


def build_ehb_palette(pixels: np.ndarray, bg_rgb: tuple[int, int, int] | None, bg_mask: np.ndarray) -> np.ndarray:
    """
    Build 32 base RGB444 colors so that base[0..31] + (base[0..31] >> 1) covers the image.
    """
    pts = pixels[~bg_mask] if bg_rgb is not None else pixels
    if len(pts) == 0:
        pts = pixels
    # Start with 48 clusters, keep bright/distinct colors as base candidates,
    # then greedily refine 32 base colors accounting for half-brite pairs.
    rng = np.random.default_rng(7)
    if len(pts) > 16000:
        pts = pts[rng.choice(len(pts), size=16000, replace=False)]

    # Use brightest pixels (scaled up if dark) to propose base colors
    n_base = 31 if bg_rgb is not None else 32
    base = weighted_kmeans_palette(np.maximum(pts, pts * 1.15), n_base, iters=20, seed=7)
    # Ensure at least a good dark/mid/bright coverage by also considering 2x dark pixels
    weights = np.array([1.2, 1.5, 0.9], dtype=np.float32)

    for _ in range(12):
        if bg_rgb is not None:
            base_full = np.vstack([np.array([bg_rgb], dtype=np.uint8), base])
        else:
            base_full = base
        half = ((base_full >> 4) >> 1) * 17
        pal64 = np.vstack([base_full, half]).astype(np.float32)

        diff = (pts[:, None, :] - pal64[None, :, :]) * weights[None, None, :]
        d2 = np.sum(diff * diff, axis=2)
        labels = np.argmin(d2, axis=1)

        # Update each base color from pixels assigned to i (weight 1) and i+32 (weight 2, doubled)
        start_idx = 1 if bg_rgb is not None else 0
        new_base_full = base_full.astype(np.float32).copy()
        for i in range(start_idx, 32):
            m_hi = labels == i
            m_lo = labels == (i + 32)
            num = np.zeros(3, dtype=np.float32)
            den = 0.0
            if np.any(m_hi):
                num += pts[m_hi].sum(axis=0)
                den += float(np.sum(m_hi))
            if np.any(m_lo):
                # Half-brite pixel contributes at 2x toward the base color (with EHB penalty)
                num += (pts[m_lo] * 2.0).sum(axis=0) * 0.5
                den += float(np.sum(m_lo)) * 0.25
            if den > 0:
                new_base_full[i] = num / den
        snapped = quantize_rgb444_arr(new_base_full)
        if np.array_equal(snapped, base_full):
            break
        base = snapped[1:] if bg_rgb is not None else snapped

    if bg_rgb is not None:
        base_full = np.vstack([np.array([bg_rgb], dtype=np.uint8), base])
    else:
        base_full = base
    # Deduplicate base entries gently while preserving index 0
    half = ((base_full >> 4) >> 1) * 17
    return np.vstack([base_full, half]).astype(np.uint8)


def sort_palette_for_compression(pal: np.ndarray, fix_zero: bool, is_ehb: bool) -> np.ndarray:
    """Sort palette entries by luminance to minimize bitplane entropy for Shrinkler."""
    if is_ehb:
        base = pal[:32]
        start = 1 if fix_zero else 0
        sub = base[start:]
        lum = 0.299 * sub[:, 0] + 0.587 * sub[:, 1] + 0.114 * sub[:, 2]
        order = np.argsort(lum)
        sorted_base = np.vstack([base[:start], sub[order]]) if start else sub[order]
        half = ((sorted_base >> 4) >> 1) * 17
        return np.vstack([sorted_base, half]).astype(np.uint8)
    start = 1 if fix_zero else 0
    sub = pal[start:]
    lum = 0.299 * sub[:, 0] + 0.587 * sub[:, 1] + 0.114 * sub[:, 2]
    order = np.argsort(lum)
    return np.vstack([pal[:start], sub[order]]) if start else sub[order]


def map_pixels(
    img_f: np.ndarray,
    pal: np.ndarray,
    dither: str,
    strength: float,
    bg_mask: np.ndarray | None,
) -> np.ndarray:
    h, w, _ = img_f.shape
    pal_f = pal.astype(np.float32)
    pal_s = to_space(pal_f)

    if dither in ("none", "bayer2", "bayer4"):
        work = img_f.copy()
        if dither != "none" and strength > 0:
            mat = BAYER2 if dither == "bayer2" else BAYER4
            mh, mw = mat.shape
            tiled = np.tile(mat, (h // mh + 1, w // mw + 1))[:h, :w]
            # Scale dither amplitude relative to color spacing (~34 for 4-bit)
            work = np.clip(work + tiled[:, :, None] * (48.0 * strength), 0.0, 255.0)
        idx = nearest(to_space(work.reshape(-1, 3)), pal_s)[0].astype(np.uint8).reshape(h, w)
        if bg_mask is not None:
            idx[bg_mask] = 0
        return idx

    if dither in DIFFUSION:
        # error diffusion, serpentine (every other row right to left); the error is spread in RGB,
        # the nearest colour is chosen in the distance space
        kernel = DIFFUSION[dither]
        work = img_f.copy()
        idx = np.zeros((h, w), dtype=np.uint8)
        for y in range(h):
            rev = (y & 1) == 1 and dither != "fs"          # fs: the old raster order
            xs = range(w - 1, -1, -1) if rev else range(w)
            for x in xs:
                if bg_mask is not None and bg_mask[y, x]:
                    idx[y, x] = 0
                    continue
                old = np.clip(work[y, x], 0.0, 255.0)
                d = pal_s - to_space(old)[None, :]
                c = int(np.argmin(np.sum(d * d, axis=1)))
                idx[y, x] = c
                err = (old - pal_f[c]) * strength
                for dx, dy, wt in kernel:
                    xx = x - dx if rev else x + dx
                    yy = y + dy
                    if 0 <= xx < w and yy < h:
                        work[yy, xx] += err * wt
        return idx

    raise ValueError(f"Unknown dither mode: {dither}")


DIFFUSION = {      # (dx, dy, weight); dx mirrored on right-to-left rows
    "fs": [(1, 0, 7 / 16), (-1, 1, 3 / 16), (0, 1, 5 / 16), (1, 1, 1 / 16)],
    "fs-serp": [(1, 0, 7 / 16), (-1, 1, 3 / 16), (0, 1, 5 / 16), (1, 1, 1 / 16)],
    "atkinson": [(1, 0, 1 / 8), (2, 0, 1 / 8), (-1, 1, 1 / 8), (0, 1, 1 / 8), (1, 1, 1 / 8), (0, 2, 1 / 8)],
    "sierra": [(1, 0, 2 / 4), (-1, 1, 1 / 4), (0, 1, 1 / 4)],
}


# ---- HAM6: 16 base colours; control bits 00 = palette, 01 = modify blue, 10 = red, 11 = green
def ham_encode(img_f: np.ndarray, pal: np.ndarray, dither: str, strength: float,
               border: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Greedy HAM6 encoding with optional error diffusion. Returns 6-bit pixel values and the
    decoded RGB picture. Each line starts from the border colour (COLOR00)."""
    h, w, _ = img_f.shape
    pal_f = pal.astype(np.float32)
    pal_s = to_space(pal_f)
    kernel = DIFFUSION.get(dither)
    work = img_f.copy()
    out = np.zeros((h, w), dtype=np.uint8)
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    levels = np.arange(16, dtype=np.float32) * 17.0
    for y in range(h):
        prev = border.astype(np.float32).copy()
        for x in range(w):
            t = np.clip(work[y, x], 0.0, 255.0)
            ts = to_space(t)
            # candidates: the 16 palette colours, and the left pixel with one channel changed to
            # the level nearest the target (and its two neighbours)
            cands = [pal_f]
            codes = [np.arange(16)]
            for ch, ctl in ((2, 1), (0, 2), (1, 3)):
                lv = int(np.clip(np.round(t[ch] / 17.0), 0, 15))
                for v in (lv - 1, lv, lv + 1):
                    if 0 <= v <= 15:
                        c = prev.copy(); c[ch] = levels[v]
                        cands.append(c[None, :]); codes.append(np.array([(ctl << 4) | v]))
            cand = np.vstack(cands)
            code = np.concatenate(codes)
            d = to_space(cand) - ts[None, :]
            k = int(np.argmin(np.sum(d * d, axis=1)))
            out[y, x] = code[k]
            prev = cand[k]
            rgb[y, x] = prev
            if kernel and strength > 0:
                err = (t - prev) * strength
                for dx, dy, wt in kernel:
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w and yy < h:
                        work[yy, xx] += err * wt
    return out, rgb


def ham_palette(img_f: np.ndarray, fixed0: np.ndarray | None, rounds: int, dither: str,
                strength: float) -> np.ndarray:
    """16 base colours: k-means, then rounds of re-fitting to the pixels HAM renders worst
    (sampled with probability by their error), on a downscaled copy for speed."""
    small = np.asarray(Image.fromarray(np.clip(img_f, 0, 255).astype(np.uint8)).resize(
        (max(16, img_f.shape[1] // 2), max(8, img_f.shape[0] // 2)), Image.Resampling.BOX), dtype=np.float32)
    pts = img_f.reshape(-1, 3)
    n = 15 if fixed0 is not None else 16
    pal = weighted_kmeans_palette(pts, n, iters=24)
    if fixed0 is not None:
        pal = np.vstack([fixed0[None, :], pal])
    border = pal[0]
    rng = np.random.default_rng(11)
    for _ in range(rounds):
        _, rgb = ham_encode(small, pal, "none", 0.0, border)
        e = np.sum((to_space(small) - to_space(rgb)) ** 2, axis=2).reshape(-1) + 1.0
        sp = small.reshape(-1, 3)
        pick = rng.choice(len(sp), size=min(8000, len(sp)), p=e / e.sum())
        new = weighted_kmeans_palette(np.vstack([sp[pick], pts[rng.choice(len(pts), 4000)]]), n, iters=24)
        pal = np.vstack([fixed0[None, :], new]) if fixed0 is not None else new
        border = pal[0]
    return pal


def pack_planar(idx: np.ndarray, planes: int) -> bytes:
    """Non-interleaved bitplanes: plane 0 (all rows), plane 1 (all rows), ..."""
    h, w = idx.shape
    out = bytearray()
    bits = idx.reshape(h, w // 8, 8)
    weights = np.array([128, 64, 32, 16, 8, 4, 2, 1], dtype=np.uint8)
    for p in range(planes):
        plane_bits = (bits >> p) & 1
        packed = np.sum(plane_bits * weights[None, None, :], axis=2).astype(np.uint8)
        out.extend(packed.tobytes())
    return bytes(out)


def pack_interleaved(idx: np.ndarray, planes: int) -> bytes:
    """Row-interleaved bitplanes: for each row y, plane 0 row bytes, plane 1 row bytes, ..."""
    h, w = idx.shape
    bits = idx.reshape(h, w // 8, 8)
    weights = np.array([128, 64, 32, 16, 8, 4, 2, 1], dtype=np.uint8)
    out = np.empty((h, planes, w // 8), dtype=np.uint8)
    for p in range(planes):
        plane_bits = (bits >> p) & 1
        out[:, p, :] = np.sum(plane_bits * weights[None, None, :], axis=2).astype(np.uint8)
    return out.tobytes()


def pack_pixels(idx: np.ndarray, planes: int, fmt: str) -> bytes:
    if fmt == "planar":
        return pack_planar(idx, planes)
    if fmt == "interleaved":
        return pack_interleaved(idx, planes)
    if fmt == "nibble":
        return pack_nibble(idx)
    return idx.astype(np.uint8).tobytes()


def pack_mask(idx: np.ndarray, planes: int, fmt: str) -> bytes:
    """1-bpp cookie-cut mask (index 0 -> 0, >0 -> 1), replicated per plane when interleaved."""
    h, w = idx.shape
    bits = (idx > 0).astype(np.uint8).reshape(h, w // 8, 8)
    weights = np.array([128, 64, 32, 16, 8, 4, 2, 1], dtype=np.uint8)
    row_mask = np.sum(bits * weights[None, None, :], axis=2).astype(np.uint8)
    if fmt == "interleaved":
        return np.repeat(row_mask[:, None, :], planes, axis=1).tobytes()
    return row_mask.tobytes()


def map_pixels_subset(
    img_f: np.ndarray,
    pal: np.ndarray,
    dither: str,
    strength: float,
    allowed_idx: np.ndarray,
) -> np.ndarray:
    """Map pixels restricting candidates to allowed_idx, preserving full palette indices."""
    sub_pal = pal[allowed_idx]
    local = map_pixels(img_f, sub_pal, dither, strength, None)
    return allowed_idx[local]


def parse_range(s: str) -> tuple[int, int]:
    parts = s.strip().split("-")
    if len(parts) != 2:
        raise ValueError(f"Invalid --cycle range {s!r} (expected start-end, e.g. 8-15)")
    return int(parts[0]), int(parts[1])


def parse_tile(s: str) -> tuple[int, int]:
    parts = s.lower().strip().split("x")
    if len(parts) != 2:
        raise ValueError(f"Invalid --tile size {s!r} (expected WxH, e.g. 32x32)")
    return int(parts[0]), int(parts[1])


def save_cycle_gif(out_path: Path, idx: np.ndarray, pal: np.ndarray, c0: int, c1: int, is_ehb: bool) -> None:
    """Render an animated GIF cycling palette slots [c0..c1] to preview animation."""
    steps = c1 - c0 + 1
    frames = []
    cur_pal = pal.copy()
    for _ in range(steps):
        if is_ehb:
            base = cur_pal[:32]
            half = ((base >> 4) >> 1) * 17
            rgb = np.vstack([base, half])[idx]
        else:
            rgb = cur_pal[idx]
        frames.append(Image.fromarray(rgb, mode="RGB"))
        band = cur_pal[c0 : c1 + 1].copy()
        cur_pal[c0 : c1 + 1] = np.roll(band, 1, axis=0)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(out_path, save_all=True, append_images=frames[1:], duration=80, loop=0)


def pack_nibble(idx: np.ndarray) -> bytes:
    """2 pixels per byte: high nibble even x, low nibble odd x."""
    even = idx[:, 0::2] & 0x0F
    odd = idx[:, 1::2] & 0x0F
    return ((even << 4) | odd).astype(np.uint8).tobytes()


def encode_packbits_rle(data: bytes) -> bytes:
    """PackBits byte-RLE: c < 128 -> c+1 literals; c >= 128 -> repeat next byte (257-c) times."""
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        # Check run length at i (repeat only for >= 3 identical bytes)
        run = 1
        while i + run < n and run < 129 and data[i + run] == data[i]:
            run += 1
        if run >= 3:
            out.append(257 - run)
            out.append(data[i])
            i += run
        else:
            lit_start = i
            lit_len = 0
            while i < n and lit_len < 128:
                run = 1
                while i + run < n and run < 3 and data[i + run] == data[i]:
                    run += 1
                if run >= 3:
                    break
                i += 1
                lit_len += 1
            out.append(lit_len - 1)
            out.extend(data[lit_start : lit_start + lit_len])
    return bytes(out)


def find_shrinkler() -> str | None:
    p = shutil.which("Shrinkler.exe") or shutil.which("Shrinkler")
    if p:
        return p
    ext_dir = Path.home() / ".vscode" / "extensions"
    if ext_dir.exists():
        matches = sorted(ext_dir.glob("bartmanabyss.amiga-debug-*/bin/win32/Shrinkler.exe"))
        if matches:
            return str(matches[-1])
    local = Path(__file__).resolve().parents[2] / "amiga_work" / "tools" / "shrinkler" / "Shrinkler.exe"
    if local.exists():
        return str(local)
    return None


def shrinkler_data_size(raw: bytes) -> int | None:
    exe = find_shrinkler()
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as td:
        in_p = Path(td) / "in.bin"
        out_p = Path(td) / "out.shr"
        in_p.write_bytes(raw)
        r = subprocess.run([exe, "-d", "-p", "-9", str(in_p), str(out_p)], capture_output=True)
        if r.returncode != 0 or not out_p.exists():
            return None
        return out_p.stat().st_size


def main() -> int:
    ap = argparse.ArgumentParser(description="Convert PNG/JPG to Amiga OCS 12-bit RGB444 C header + preview")
    ap.add_argument("input", help="Input image path")
    ap.add_argument("-o", "--out", required=True, help="Output .h path or prefix")
    ap.add_argument("--width", type=int, default=320, help="Output width (multiple of 16, default 320)")
    ap.add_argument("--height", type=int, default=160, help="Output height (default 160)")
    ap.add_argument("--fit", choices=["cover", "contain", "stretch"], default="cover")
    ap.add_argument("--mode", choices=["standard", "ehb", "dpf", "sprite", "ham"], default="standard")
    ap.add_argument("--res", choices=["lores", "hires"], default="lores", help="Pixel width: lores (320) or hires (640, max 4 planes)")
    ap.add_argument("--lace", action="store_true", help="Interlaced: pixels half as tall (e.g. 256 -> 512 lines)")
    ap.add_argument("--space", choices=["rgb", "oklab"], default="rgb", help="Distance space for palette and matching (oklab: perceptual)")
    ap.add_argument("--refine", type=int, default=0, help="Palette refinement rounds against the dithered result (standard mode; HAM: base palette rounds)")
    ap.add_argument("--planes", type=int, default=4, help="Bitplanes for standard mode (1..5, default 4)")
    ap.add_argument("--bg", default=None, help="Lock color 0 to hex color (RRGGBB or 0xRGB)")
    ap.add_argument("--bg-thresh", type=float, default=0.0, help="Distance threshold to snap pixels to bg color 0")
    ap.add_argument("--dither", choices=["none", "bayer2", "bayer4", "fs", "fs-serp", "atkinson", "sierra"], default="bayer4")
    ap.add_argument("--dither-strength", type=float, default=0.35, help="Dither strength (default 0.35)")
    ap.add_argument("--format", choices=["planar", "interleaved", "chunky", "nibble"], default="planar")
    ap.add_argument("--palette", default=None, help="Lock exact OCS 12-bit palette (comma-separated hex list)")
    ap.add_argument("--mask", action="store_true", help="Emit 1-bpp Blitter cookie-cut mask array (<sym>_mask)")
    ap.add_argument("--tile", default=None, help="Slice image into sequential WxH tiles/BOBs (e.g. 32x32)")
    ap.add_argument("--cycle", default=None, help="Reserve palette range start-end for zero-CPU color cycling")
    ap.add_argument("--cycle-color", default=None, help="Target hex color to assign exclusively into --cycle slots")
    ap.add_argument("--cycle-thresh", type=float, default=90.0, help="RGB distance threshold for --cycle-color")
    ap.add_argument("--cycle-gif", default=None, help="Write animated GIF preview of palette cycling")
    ap.add_argument("--name", default=None, help="C symbol prefix (default derived from output filename)")
    ap.add_argument("--preview", default=None, help="Write 12-bit OCS preview PNG to this path")
    ap.add_argument("--bin", action="store_true", help="Also write raw binary .bin alongside .h")
    ap.add_argument("--rle", action="store_true", help="Encode output bytes with PackBits byte-RLE")
    ap.add_argument("--shrinkler-test", action="store_true", help="Measure exact Shrinkler -d -9 size")
    args = ap.parse_args()
    global SPACE
    SPACE = args.space

    if args.mode == "sprite":
        args.width = 16
        planes = 2
    elif args.mode == "dpf":
        planes = 3
    elif args.mode == "ehb":
        planes = 6
    elif args.mode == "ham":
        planes = 6
        if args.res == "hires":
            ap.error("HAM is lowres only on OCS")
    else:
        planes = args.planes
        if not 1 <= planes <= 5:
            ap.error("--planes must be 1..5 in standard mode")

    if args.res == "hires" and planes > 4:
        ap.error("hires allows at most 4 bitplanes on OCS")
    if args.width % 16 != 0:
        ap.error("--width must be a multiple of 16")
    if args.format == "nibble" and planes > 4:
        ap.error("--format nibble supports at most 4 planes (16 colors)")

    tile_wh = parse_tile(args.tile) if args.tile else None
    if tile_wh:
        tw, th = tile_wh
        if tw <= 0 or th <= 0 or tw % 16 != 0:
            ap.error("--tile width must be a positive multiple of 16 and height > 0")
        if args.width % tw != 0 or args.height % th != 0:
            ap.error(f"image {args.width}x{args.height} is not evenly divisible by tile {tw}x{th}")

    bg_rgb = parse_rgb12(args.bg) if args.bg else None
    if args.mode in ("dpf", "sprite") and bg_rgb is None:
        bg_rgb = (0, 0, 0)

    pal_slots = 32 if args.mode == "ehb" else 16 if args.mode == "ham" else (1 << planes)
    cyc_range = parse_range(args.cycle) if args.cycle else None
    if cyc_range:
        c0, c1 = cyc_range
        if not (0 <= c0 < c1 < pal_slots):
            ap.error(f"--cycle {c0}-{c1} out of valid palette range 0..{pal_slots - 1}")
        if bg_rgb is not None and c0 == 0:
            ap.error("--cycle range cannot include index 0 when --bg/transparent color 0 is locked")

    # fit at the display aspect: a lores pixel is 2x2 units, hires halves the width, lace the height
    px, py = (1 if args.res == "hires" else 2), (1 if args.lace else 2)
    if px == py:
        im = fit_image(Image.open(args.input), args.width, args.height, args.fit)
    else:
        disp = fit_image(Image.open(args.input), args.width * px, args.height * py, args.fit)
        im = disp.resize((args.width, args.height), Image.Resampling.LANCZOS)
    img_f = np.asarray(im, dtype=np.float32)
    h, w, _ = img_f.shape

    bg_mask = np.zeros((h, w), dtype=bool)
    if bg_rgb is not None and args.bg_thresh > 0:
        bg_arr = np.array(bg_rgb, dtype=np.float32)
        dist = np.sqrt(np.sum((img_f - bg_arr[None, None, :]) ** 2, axis=2))
        bg_mask = dist <= args.bg_thresh

    pixels = img_f.reshape(-1, 3)
    flat_bg = bg_mask.reshape(-1)
    cyc_mask = np.zeros((h, w), dtype=bool)
    if args.cycle_color:
        cyc_arr = np.array(parse_rgb12(args.cycle_color), dtype=np.float32)
        cdist = np.sqrt(np.sum((img_f - cyc_arr[None, None, :]) ** 2, axis=2))
        cyc_mask = (cdist <= args.cycle_thresh) & (~bg_mask)

    if args.palette:
        user_cols = [parse_rgb12(x) for x in args.palette.split(",") if x.strip()]
        if len(user_cols) > pal_slots:
            ap.error(f"--palette has {len(user_cols)} colors, max for this mode is {pal_slots}")
        while len(user_cols) < pal_slots:
            user_cols.append((0, 0, 0))
        base_pal = np.array(user_cols, dtype=np.uint8)
        if args.mode == "ehb":
            half = ((base_pal >> 4) >> 1) * 17
            pal = np.vstack([base_pal, half]).astype(np.uint8)
        else:
            pal = base_pal
    elif cyc_range and args.cycle_color and args.mode != "ehb":
        c0, c1 = cyc_range
        c_len = c1 - c0 + 1
        static_slots = [i for i in range(pal_slots) if not (c0 <= i <= c1)]
        flat_cyc = cyc_mask.reshape(-1)
        cyc_pts = pixels[flat_cyc] if np.any(flat_cyc) else pixels[~flat_bg]
        if len(cyc_pts) == 0:
            cyc_pts = pixels
        cyc_pal = weighted_kmeans_palette(cyc_pts, c_len, iters=24)
        cyc_pal = sort_palette_for_compression(cyc_pal, fix_zero=False, is_ehb=False)

        stat_pts = pixels[(~flat_bg) & (~flat_cyc)] if args.cycle_color else pixels[~flat_bg]
        if len(stat_pts) == 0:
            stat_pts = pixels
        fix0 = bg_rgb is not None
        need_stat = len(static_slots) - (1 if fix0 else 0)
        stat_fg = weighted_kmeans_palette(stat_pts, max(1, need_stat), iters=24)
        stat_fg = sort_palette_for_compression(stat_fg, fix_zero=False, is_ehb=False)
        stat_list = ([np.array(bg_rgb, dtype=np.uint8)] if fix0 else []) + [stat_fg[i] for i in range(need_stat)]

        pal = np.zeros((pal_slots, 3), dtype=np.uint8)
        for j, slot in enumerate(static_slots):
            pal[slot] = stat_list[j]
        pal[c0 : c1 + 1] = cyc_pal
    elif args.mode == "ham":
        pal = ham_palette(img_f, np.array(bg_rgb, dtype=np.uint8) if bg_rgb is not None else None,
                          args.refine, args.dither, args.dither_strength)
    elif args.mode == "ehb":
        pal = build_ehb_palette(pixels, bg_rgb, flat_bg)
        pal = sort_palette_for_compression(pal, bg_rgb is not None, is_ehb=True)
    else:
        ncolors = 1 << planes
        if bg_rgb is not None:
            fg_pts = pixels[~flat_bg]
            if len(fg_pts) == 0:
                fg_pts = pixels
            fg = weighted_kmeans_palette(fg_pts, ncolors - 1, iters=24)
            pal = np.vstack([np.array([bg_rgb], dtype=np.uint8), fg])
            pal = sort_palette_for_compression(pal, fix_zero=True, is_ehb=False)
        else:
            pal = weighted_kmeans_palette(pixels, ncolors, iters=24)
            pal = sort_palette_for_compression(pal, fix_zero=False, is_ehb=False)

    if args.refine > 0 and args.mode in ("standard", "dpf") and not args.palette and not cyc_range:
        fixed = {0} if bg_rgb is not None else set()
        pal = refine_palette(img_f, pal, args.dither, args.dither_strength, fixed, args.refine)
        pal = sort_palette_for_compression(pal, fix_zero=bg_rgb is not None, is_ehb=False)

    ham_rgb = None
    if args.mode == "ham":
        idx, ham_rgb = ham_encode(img_f, pal, args.dither, args.dither_strength, pal[0])
    elif cyc_range and args.cycle_color and args.mode != "ehb" and np.any(cyc_mask):
        c0, c1 = cyc_range
        cyc_idx_list = np.arange(c0, c1 + 1, dtype=np.uint8)
        stat_idx_list = np.array([i for i in range(pal_slots) if not (c0 <= i <= c1)], dtype=np.uint8)
        idx_stat = map_pixels_subset(img_f, pal, args.dither, args.dither_strength, stat_idx_list)
        idx_cyc = map_pixels_subset(img_f, pal, args.dither, args.dither_strength, cyc_idx_list)
        idx = np.where(cyc_mask, idx_cyc, idx_stat)
        if bg_rgb is not None and args.bg_thresh > 0:
            idx[bg_mask] = 0
    else:
        idx = map_pixels(img_f, pal, args.dither, args.dither_strength, bg_mask if args.bg_thresh > 0 else None)

    n_frames = 1
    frame_bytes = 0
    if tile_wh:
        tw, th = tile_wh
        tiles = [idx[ty : ty + th, tx : tx + tw] for ty in range(0, h, th) for tx in range(0, w, tw)]
        n_frames = len(tiles)
        packed_tiles = [pack_pixels(t, planes, args.format) for t in tiles]
        frame_bytes = len(packed_tiles[0])
        raw = b"".join(packed_tiles)
        mask_raw = b"".join(pack_mask(t, planes, args.format) for t in tiles) if args.mask else b""
    else:
        raw = pack_pixels(idx, planes, args.format)
        frame_bytes = len(raw)
        mask_raw = pack_mask(idx, planes, args.format) if args.mask else b""

    uncompressed_len = len(raw)
    if args.rle:
        raw = encode_packbits_rle(raw)
        if args.mask:
            mask_raw = encode_packbits_rle(mask_raw)

    out_path = Path(args.out)
    h_path = out_path if out_path.suffix.lower() == ".h" else out_path.with_suffix(".h")
    h_path.parent.mkdir(parents=True, exist_ok=True)
    sym = args.name or "".join(c if c.isalnum() or c == "_" else "_" for c in h_path.stem)

    pal_count = 32 if args.mode == "ehb" else 16 if args.mode == "ham" else (1 << planes)
    pal_words = [to_rgb444_u16(pal[i]) for i in range(pal_count)]

    lines = [
        f"// Generated by img2amiga.py from {Path(args.input).name}",
        f"// Mode: {args.mode}, {w}x{h} {args.res}{' lace' if args.lace else ''}, {planes} planes, format={args.format}, rle={args.rle}, dither={args.dither}({args.dither_strength}), space={args.space}, refine={args.refine}",
        "#pragma once",
        f"#define {sym.upper()}_W {w}",
        f"#define {sym.upper()}_H {h}",
        f"#define {sym.upper()}_PLANES {planes}",
        f"#define {sym.upper()}_PAL_COUNT {pal_count}",
        f"#define {sym.upper()}_UNCOMP_SIZE {uncompressed_len}",
        f"#define {sym.upper()}_SIZE {len(raw)}",
    ]
    if tile_wh:
        lines.extend([
            f"#define {sym.upper()}_TILE_W {tile_wh[0]}",
            f"#define {sym.upper()}_TILE_H {tile_wh[1]}",
            f"#define {sym.upper()}_FRAMES {n_frames}",
            f"#define {sym.upper()}_FRAME_BYTES {frame_bytes}",
        ])
    if cyc_range:
        lines.extend([
            f"#define {sym.upper()}_CYCLE_START {cyc_range[0]}",
            f"#define {sym.upper()}_CYCLE_END {cyc_range[1]}",
        ])
    if args.mask:
        lines.append(f"#define {sym.upper()}_MASK_SIZE {len(mask_raw)}")

    lines.append(f"static const unsigned short {sym}_pal[{pal_count}] = {{")
    for i in range(0, len(pal_words), 8):
        chunk = ", ".join(f"0x{c:03x}" for c in pal_words[i : i + 8])
        lines.append(f"    {chunk},")
    lines.append("};")
    lines.append(f"static const unsigned char {sym}_data[{len(raw)}] = {{")
    for i in range(0, len(raw), 16):
        chunk = ", ".join(f"0x{b:02x}" for b in raw[i : i + 16])
        lines.append(f"    {chunk},")
    lines.append("};")
    if args.mask:
        lines.append(f"static const unsigned char {sym}_mask[{len(mask_raw)}] = {{")
        for i in range(0, len(mask_raw), 16):
            chunk = ", ".join(f"0x{b:02x}" for b in mask_raw[i : i + 16])
            lines.append(f"    {chunk},")
        lines.append("};")
    h_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if args.bin:
        h_path.with_suffix(".bin").write_bytes(raw)

    if args.preview:
        prev_arr = np.clip(ham_rgb, 0, 255).astype(np.uint8) if ham_rgb is not None else pal[idx]
        prev_path = Path(args.preview)
        prev_path.parent.mkdir(parents=True, exist_ok=True)
        pim = Image.fromarray(prev_arr, mode="RGB")
        # shown at the display aspect, pixel-exact: lores doubled in both directions, hires in height
        # hires: lines doubled; lace: columns doubled; lores and hires-lace: as they are
        if (px, py) in ((1, 2), (2, 1)):
            pim = pim.resize((w * px, h * py), Image.Resampling.NEAREST)
        pim.save(prev_path)

    if args.cycle_gif and cyc_range:
        save_cycle_gif(Path(args.cycle_gif), idx, pal, cyc_range[0], cyc_range[1], args.mode == "ehb")

    shown = (np.clip(ham_rgb, 0, 255) if ham_rgb is not None else pal[idx].astype(np.float32))
    err_lab = float(np.sqrt(np.mean(np.sum((srgb_to_oklab(shown) - srgb_to_oklab(img_f)) ** 2, axis=2))))
    chip_planar = planes * (w // 8) * h
    z_size = len(zlib.compress(raw, 9))
    msg = (
        f"{h_path.name}: {w}x{h} {args.mode} ({planes} bpl, {args.format}{'+rle' if args.rle else ''}) | "
        f"uncomp={uncompressed_len} B | raw={len(raw)} B | chip_planar={chip_planar} B | zlib9={z_size} B | "
        f"oklab rms err={err_lab:.2f}"
    )
    if args.shrinkler_test:
        shr = shrinkler_data_size(raw)
        if shr is not None:
            msg += f" | shrinkler9={shr} B"
    print(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
