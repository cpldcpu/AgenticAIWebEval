#!/usr/bin/env python3
"""
audio_analyze.py — Inspect 48 kHz 16-bit stereo Paula WAV output from LatentCap.

Reports active music window, peak/RMS dBFS, crest factor, DC offset, clipping,
stereo separation (side/total), 5-band spectral distribution, and 5-second timeline.
Optionally renders a stereo waveform + log-frequency spectrogram PNG via --plot.
"""
import argparse
import sys
import wave
from pathlib import Path

import numpy as np


def db(x: float, floor: float = -120.0) -> float:
    if x <= 1e-12:
        return floor
    return float(20.0 * np.log10(x))


def render_plot(out_path: Path, sr: int, l: np.ndarray, r: np.ndarray, active_start: float, active_end: float) -> None:
    from PIL import Image, ImageDraw

    W, H = 1200, 640
    img = Image.new("RGB", (W, H), (14, 16, 22))
    draw = ImageDraw.Draw(img)

    # Top panel: waveform (0..220)
    mono = 0.5 * (l + r)
    n = len(mono)
    cols = W - 80
    x0, y_mid = 60, 115
    draw.rectangle([x0, 20, x0 + cols, 210], outline=(45, 52, 68))
    step = max(1, n // cols)
    peak_norm = max(float(np.max(np.abs(l))), float(np.max(np.abs(r))), 1e-4)
    for x in range(cols):
        s = x * step
        e = min(n, s + step)
        if s >= e:
            break
        lo_l = float(np.min(l[s:e])) / peak_norm
        hi_l = float(np.max(l[s:e])) / peak_norm
        lo_r = float(np.min(r[s:e])) / peak_norm
        hi_r = float(np.max(r[s:e])) / peak_norm
        draw.line([(x0 + x, y_mid - int(hi_l * 85)), (x0 + x, y_mid - int(lo_l * 85))], fill=(72, 180, 240))
        draw.line([(x0 + x, y_mid - int(hi_r * 65)), (x0 + x, y_mid - int(lo_r * 65))], fill=(245, 160, 75))

    # Bottom panel: log-frequency spectrogram (240..610)
    spec_h = 360
    y_top = 240
    nfft = 2048
    hop = max(256, n // cols)
    win = np.hanning(nfft).astype(np.float32)
    freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
    f_min, f_max = 40.0, 12000.0
    # Map y rows to log frequency
    row_freqs = f_max * (f_min / f_max) ** (np.arange(spec_h) / max(1, spec_h - 1))
    bin_idx = np.clip(np.round(row_freqs / (sr / nfft)).astype(int), 1, nfft // 2)

    spec_img = np.zeros((spec_h, cols, 3), dtype=np.uint8)
    mags = np.zeros((spec_h, cols), dtype=np.float32)
    for x in range(cols):
        s = x * hop
        if s + nfft > n:
            break
        seg = mono[s : s + nfft] * win
        sp = np.abs(np.fft.rfft(seg))
        mags[:, x] = np.log10(sp[bin_idx] + 1e-6)

    vmax = float(np.percentile(mags, 99.5))
    vmin = vmax - 4.0
    norm = np.clip((mags - vmin) / max(0.1, vmax - vmin), 0.0, 1.0)
    # Inferno-like ramp
    spec_img[:, :, 0] = np.clip(norm * 1.4, 0, 1) * 255
    spec_img[:, :, 1] = np.clip((norm - 0.35) * 1.5, 0, 1) * 235
    spec_img[:, :, 2] = np.clip(np.sin(norm * np.pi) * 0.8 + norm * 0.4, 0, 1) * 220

    pil_spec = Image.fromarray(spec_img, mode="RGB")
    img.paste(pil_spec, (x0, y_top))
    draw.rectangle([x0, y_top, x0 + cols, y_top + spec_h], outline=(45, 52, 68))

    # Markers for active start/end and time ticks
    dur = n / sr
    for t in range(0, int(dur) + 1, 10):
        px = x0 + int((t / dur) * cols)
        draw.line([(px, y_top + spec_h), (px, y_top + spec_h + 5)], fill=(150, 160, 180))
        draw.text((px - 8, y_top + spec_h + 8), f"{t}s", fill=(180, 190, 210))
    for label, fx in [("12k", 12000), ("4k", 4000), ("1k", 1000), ("300", 300), ("60Hz", 60)]:
        ry = int(np.log(fx / f_max) / np.log(f_min / f_max) * (spec_h - 1))
        draw.text((12, y_top + ry - 5), label, fill=(180, 190, 210))
    draw.text((x0, 4), f"Audio Analysis | active {active_start:.1f}s .. {active_end:.1f}s | L=cyan R=orange", fill=(220, 225, 235))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def main() -> int:
    ap = argparse.ArgumentParser(description="Analyze LatentCap WAV audio output")
    ap.add_argument("wav", help="Path to WAV file")
    ap.add_argument("--plot", default=None, help="Optional output PNG for waveform + spectrogram")
    args = ap.parse_args()

    p = Path(args.wav)
    with wave.open(str(p), "rb") as w:
        ch = w.getnchannels()
        sw = w.getsampwidth()
        sr = w.getframerate()
        nf = w.getnframes()
        raw = w.readframes(nf)

    if sw != 2:
        raise ValueError(f"Expected 16-bit PCM WAV, got {sw * 8}-bit")
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch == 2:
        l = data[0::2]
        r = data[1::2]
    else:
        l = data
        r = data
    mono = 0.5 * (l + r)
    dur = len(mono) / sr

    # Active window detection in 0.25s blocks (RMS > -60 dBFS)
    blk = max(1, sr // 4)
    nblk = len(mono) // blk
    active_blocks = []
    for i in range(nblk):
        seg = mono[i * blk : (i + 1) * blk]
        rms_b = float(np.sqrt(np.mean(seg * seg)))
        if db(rms_b) > -60.0:
            active_blocks.append(i)

    if active_blocks:
        act_s = active_blocks[0] * 0.25
        act_e = (active_blocks[-1] + 1) * 0.25
        i0 = active_blocks[0] * blk
        i1 = min(len(mono), (active_blocks[-1] + 1) * blk)
    else:
        act_s, act_e, i0, i1 = 0.0, 0.0, 0, len(mono)

    al, ar, am = l[i0:i1], r[i0:i1], mono[i0:i1]
    peak = max(float(np.max(np.abs(al))), float(np.max(np.abs(ar)))) if len(am) else 0.0
    rms_l = float(np.sqrt(np.mean(al * al))) if len(al) else 0.0
    rms_r = float(np.sqrt(np.mean(ar * ar))) if len(ar) else 0.0
    rms_m = float(np.sqrt(np.mean(am * am))) if len(am) else 0.0
    crest = db(peak) - db(rms_m) if rms_m > 0 else 0.0
    dc_l = float(np.mean(al)) if len(al) else 0.0
    dc_r = float(np.mean(ar)) if len(ar) else 0.0
    clips = int(np.sum((np.abs(l) >= 0.999) | (np.abs(r) >= 0.999)))

    mid = 0.5 * (al + ar)
    side = 0.5 * (al - ar)
    side_ratio = float(np.sqrt(np.mean(side * side)) / max(1e-9, np.sqrt(np.mean(mid * mid + side * side)))) if len(am) else 0.0

    # 5-band spectral energy on active window
    bands = [("<150 Hz", 0, 150), ("150-500 Hz", 150, 500), ("0.5-2 kHz", 500, 2000), ("2-6 kHz", 2000, 6000), (">6 kHz", 6000, sr // 2)]
    band_e = {name: 0.0 for name, _, _ in bands}
    if len(am) >= 4096:
        nfft = 4096
        win = np.hanning(nfft).astype(np.float32)
        freqs = np.fft.rfftfreq(nfft, 1.0 / sr)
        power = np.zeros(len(freqs), dtype=np.float64)
        for s in range(0, len(am) - nfft + 1, nfft // 2):
            sp = np.abs(np.fft.rfft(am[s : s + nfft] * win)) ** 2
            power += sp
        tot_p = max(1e-12, float(np.sum(power)))
        for name, f0, f1 in bands:
            m = (freqs >= f0) & (freqs < f1)
            band_e[name] = 100.0 * float(np.sum(power[m])) / tot_p

    print(f"File: {p.name} | {sr} Hz, {ch} ch, {dur:.2f} s ({len(mono)} samples)")
    print(f"Active audio: {act_s:.2f} s .. {act_e:.2f} s (duration {act_e - act_s:.2f} s)")
    print(f"Peak: {db(peak):.1f} dBFS | RMS: {db(rms_m):.1f} dBFS (L {db(rms_l):.1f}, R {db(rms_r):.1f}) | Crest: {crest:.1f} dB")
    print(f"Stereo side/total: {side_ratio:.2f} | DC offset: L={dc_l:+.4f} R={dc_r:+.4f} | Clipped samples: {clips}")
    print("Bands: " + " | ".join(f"{k}: {v:.1f}%" for k, v in band_e.items()))

    print("\n5-second timeline:")
    step5 = 5 * sr
    win_spec = np.hanning(2048).astype(np.float32)
    freqs2 = np.fft.rfftfreq(2048, 1.0 / sr)
    for t0 in range(0, len(mono), step5):
        seg = mono[t0 : min(len(mono), t0 + step5)]
        rms_seg = float(np.sqrt(np.mean(seg * seg)))
        pk_seg = float(np.max(np.abs(seg)))
        cent = 0.0
        if len(seg) >= 2048 and rms_seg > 1e-4:
            sp = np.abs(np.fft.rfft(seg[:2048] * win_spec))
            sp_sum = float(np.sum(sp))
            if sp_sum > 1e-9:
                cent = float(np.sum(freqs2 * sp) / sp_sum)
        print(f"  {t0/sr:5.1f}s - {min(len(mono), t0+step5)/sr:5.1f}s : RMS {db(rms_seg):6.1f} dBFS | Peak {db(pk_seg):6.1f} dBFS | Centroid {cent:6.0f} Hz")

    if args.plot:
        render_plot(Path(args.plot), sr, l, r, act_s, act_e)
        print(f"\nPlot written: {args.plot}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
