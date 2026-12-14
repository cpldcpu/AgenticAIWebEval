#!/usr/bin/env python3
"""
img2amiga.py — Convert PNG/JPG images to Amiga OCS 12-bit RGB444 data + C header + preview PNG.

Supports:
  - standard: 1..5 bitplanes (2..32 colors)
  - ehb:      6 bitplanes Extra Half-Brite (32 base colors + 32 half-brightness colors = 64)
  - dpf:      3 bitplanes Dual Playfield layer (index 0 transparent --bg, 7 opaque colors)
  - sprite:   16 px wide, 2 bitplanes (index 0 transparent, 3 colors)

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
    if len(pixels) > 20000:
        idx = rng.choice(len(pixels), size=20000, replace=False)
        pts = pixels[idx]
    else:
        pts = pixels

    # K-means++ initialization in perceptually weighted space
    weights = np.array([1.2, 1.5, 0.9], dtype=np.float32)
    wpts = pts * weights

    centers = np.zeros((k, 3), dtype=np.float32)
    # Pick first center furthest from mean or median
    centers[0] = pts[rng.integers(len(pts))]
    min_d2 = np.sum(((pts - centers[0]) * weights) ** 2, axis=1)
    for c in range(1, k):
        s = float(min_d2.sum())
        if s <= 1e-6:
            centers[c] = pts[rng.integers(len(pts))]
        else:
            probs = min_d2 / s
            centers[c] = pts[rng.choice(len(pts), p=probs)]
        d2 = np.sum(((pts - centers[c]) * weights) ** 2, axis=1)
        min_d2 = np.minimum(min_d2, d2)

    for _ in range(iters):
        # Assign
        diff = wpts[:, None, :] - (centers[None, :, :] * weights[None, None, :])
        d2 = np.sum(diff * diff, axis=2)
        labels = np.argmin(d2, axis=1)
        new_centers = centers.copy()
        for c in range(k):
            mask = labels == c
            if np.any(mask):
                new_centers[c] = pts[mask].mean(axis=0)
            else:
                # Re-seed dead cluster to worst-represented pixel
                worst = int(np.argmax(np.min(d2, axis=1)))
                new_centers[c] = pts[worst]
        if np.allclose(new_centers, centers, atol=0.5):
            centers = new_centers
            break
        centers = new_centers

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
    weights = np.array([1.2, 1.5, 0.9], dtype=np.float32)
    pal_w = pal_f * weights[None, :]

    if dither in ("none", "bayer2", "bayer4"):
        work = img_f.copy()
        if dither != "none" and strength > 0:
            mat = BAYER2 if dither == "bayer2" else BAYER4
            mh, mw = mat.shape
            tiled = np.tile(mat, (h // mh + 1, w // mw + 1))[:h, :w]
            # Scale dither amplitude relative to color spacing (~34 for 4-bit)
            work = np.clip(work + tiled[:, :, None] * (48.0 * strength), 0.0, 255.0)
        flat_w = (work.reshape(-1, 3)) * weights[None, :]
        # Vectorized nearest-neighbor in chunks to avoid high memory usage
        out = np.empty(h * w, dtype=np.uint8)
        chunk = 4096
        for i in range(0, h * w, chunk):
            sub = flat_w[i : i + chunk]
            diff = sub[:, None, :] - pal_w[None, :, :]
            d2 = np.sum(diff * diff, axis=2)
            if bg_mask is not None:
                # For non-bg pixels, avoid picking index 0 if index 0 is reserved bg? No, allow if exact, or only force bg_mask
                pass
            out[i : i + chunk] = np.argmin(d2, axis=1)
        idx = out.reshape(h, w)
        if bg_mask is not None:
            idx[bg_mask] = 0
        return idx

    if dither == "fs":
        work = img_f.copy()
        idx = np.zeros((h, w), dtype=np.uint8)
        for y in range(h):
            for x in range(w):
                if bg_mask is not None and bg_mask[y, x]:
                    idx[y, x] = 0
                    continue
                old = np.clip(work[y, x], 0.0, 255.0)
                diff = (pal_f - old[None, :]) * weights[None, :]
                c = int(np.argmin(np.sum(diff * diff, axis=1)))
                idx[y, x] = c
                err = (old - pal_f[c]) * strength
                if x + 1 < w:
                    work[y, x + 1] += err * (7.0 / 16.0)
                if y + 1 < h:
                    if x > 0:
                        work[y + 1, x - 1] += err * (3.0 / 16.0)
                    work[y + 1, x] += err * (5.0 / 16.0)
                    if x + 1 < w:
                        work[y + 1, x + 1] += err * (1.0 / 16.0)
        return idx

    raise ValueError(f"Unknown dither mode: {dither}")


def pack_planar(idx: np.ndarray, planes: int) -> bytes:
    """Non-interleaved bitplanes: plane 0 (all rows), plane 1 (all rows), ..."""
    h, w = idx.shape
    out = bytearray()
    # Reshape width into bytes of 8 pixels
    bits = idx.reshape(h, w // 8, 8)
    weights = np.array([128, 64, 32, 16, 8, 4, 2, 1], dtype=np.uint8)
    for p in range(planes):
        plane_bits = (bits >> p) & 1
        packed = np.sum(plane_bits * weights[None, None, :], axis=2).astype(np.uint8)
        out.extend(packed.tobytes())
    return bytes(out)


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
    ap.add_argument("--mode", choices=["standard", "ehb", "dpf", "sprite"], default="standard")
    ap.add_argument("--planes", type=int, default=4, help="Bitplanes for standard mode (1..5, default 4)")
    ap.add_argument("--bg", default=None, help="Lock color 0 to hex color (RRGGBB or 0xRGB)")
    ap.add_argument("--bg-thresh", type=float, default=0.0, help="Distance threshold to snap pixels to bg color 0")
    ap.add_argument("--dither", choices=["none", "bayer2", "bayer4", "fs"], default="bayer4")
    ap.add_argument("--dither-strength", type=float, default=0.35, help="Dither strength (default 0.35)")
    ap.add_argument("--format", choices=["planar", "chunky", "nibble"], default="planar")
    ap.add_argument("--name", default=None, help="C symbol prefix (default derived from output filename)")
    ap.add_argument("--preview", default=None, help="Write 12-bit OCS preview PNG to this path")
    ap.add_argument("--bin", action="store_true", help="Also write raw binary .bin alongside .h")
    ap.add_argument("--rle", action="store_true", help="Encode output bytes with PackBits byte-RLE")
    ap.add_argument("--shrinkler-test", action="store_true", help="Measure exact Shrinkler -d -9 size")
    args = ap.parse_args()

    if args.mode == "sprite":
        args.width = 16
        planes = 2
    elif args.mode == "dpf":
        planes = 3
    elif args.mode == "ehb":
        planes = 6
    else:
        planes = args.planes
        if not 1 <= planes <= 5:
            ap.error("--planes must be 1..5 in standard mode")

    if args.width % 16 != 0:
        ap.error("--width must be a multiple of 16")
    if args.format == "nibble" and planes > 4:
        ap.error("--format nibble supports at most 4 planes (16 colors)")

    bg_rgb = parse_rgb12(args.bg) if args.bg else None
    if args.mode in ("dpf", "sprite") and bg_rgb is None:
        bg_rgb = (0, 0, 0)

    im = fit_image(Image.open(args.input), args.width, args.height, args.fit)
    img_f = np.asarray(im, dtype=np.float32)
    h, w, _ = img_f.shape

    bg_mask = np.zeros((h, w), dtype=bool)
    if bg_rgb is not None and args.bg_thresh > 0:
        bg_arr = np.array(bg_rgb, dtype=np.float32)
        dist = np.sqrt(np.sum((img_f - bg_arr[None, None, :]) ** 2, axis=2))
        bg_mask = dist <= args.bg_thresh

    pixels = img_f.reshape(-1, 3)
    flat_bg = bg_mask.reshape(-1)

    if args.mode == "ehb":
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

    idx = map_pixels(img_f, pal, args.dither, args.dither_strength, bg_mask if args.bg_thresh > 0 else None)

    if args.format == "planar":
        raw = pack_planar(idx, planes)
    elif args.format == "nibble":
        raw = pack_nibble(idx)
    else:
        raw = idx.astype(np.uint8).tobytes()

    uncompressed_len = len(raw)
    if args.rle:
        raw = encode_packbits_rle(raw)

    out_path = Path(args.out)
    h_path = out_path if out_path.suffix.lower() == ".h" else out_path.with_suffix(".h")
    h_path.parent.mkdir(parents=True, exist_ok=True)
    sym = args.name or "".join(c if c.isalnum() or c == "_" else "_" for c in h_path.stem)

    pal_count = 32 if args.mode == "ehb" else (1 << planes)
    pal_words = [to_rgb444_u16(pal[i]) for i in range(pal_count)]

    lines = [
        f"// Generated by img2amiga.py from {Path(args.input).name}",
        f"// Mode: {args.mode}, {w}x{h}, {planes} planes, format={args.format}, rle={args.rle}, dither={args.dither}({args.dither_strength})",
        "#pragma once",
        f"#define {sym.upper()}_W {w}",
        f"#define {sym.upper()}_H {h}",
        f"#define {sym.upper()}_PLANES {planes}",
        f"#define {sym.upper()}_PAL_COUNT {pal_count}",
        f"#define {sym.upper()}_UNCOMP_SIZE {uncompressed_len}",
        f"#define {sym.upper()}_SIZE {len(raw)}",
        f"static const unsigned short {sym}_pal[{pal_count}] = {{",
    ]
    for i in range(0, len(pal_words), 8):
        chunk = ", ".join(f"0x{c:03x}" for c in pal_words[i : i + 8])
        lines.append(f"    {chunk},")
    lines.append("};")
    lines.append(f"static const unsigned char {sym}_data[{len(raw)}] = {{")
    for i in range(0, len(raw), 16):
        chunk = ", ".join(f"0x{b:02x}" for b in raw[i : i + 16])
        lines.append(f"    {chunk},")
    lines.append("};")
    h_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if args.bin:
        h_path.with_suffix(".bin").write_bytes(raw)

    if args.preview:
        prev_arr = pal[idx]
        prev_path = Path(args.preview)
        prev_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(prev_arr, mode="RGB").save(prev_path)

    chip_planar = planes * (w // 8) * h
    z_size = len(zlib.compress(raw, 9))
    msg = (
        f"{h_path.name}: {w}x{h} {args.mode} ({planes} bpl, {args.format}{'+rle' if args.rle else ''}) | "
        f"uncomp={uncompressed_len} B | raw={len(raw)} B | chip_planar={chip_planar} B | zlib9={z_size} B"
    )
    if args.shrinkler_test:
        shr = shrinkler_data_size(raw)
        if shr is not None:
            msg += f" | shrinkler9={shr} B"
    print(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
