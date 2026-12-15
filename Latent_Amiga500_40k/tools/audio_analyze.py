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


def analyze_tuning(l: np.ndarray, r: np.ndarray, sr: int, i0: int, i1: float) -> list[tuple[float, str, float, str, float, float]]:
    """Detect pitched tonal peaks in 0.5 s slices (65..2200 Hz) with quadratic interpolation."""
    nfft = 16384
    if i1 - i0 < nfft:
        return []
    win = np.hanning(nfft).astype(np.float32)
    df = sr / nfft
    b_lo = max(2, int(65.0 / df))
    b_hi = min(nfft // 2 - 2, int(2200.0 / df))
    hop = max(1, sr // 2)
    names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    peaks: list[tuple[float, str, float, str, float, float]] = []

    for s in range(i0, i1 - nfft + 1, hop):
        t_s = s / sr
        for ch_lbl, sig in (("L", l), ("R", r)):
            seg = sig[s : s + nfft]
            if float(np.sqrt(np.mean(seg * seg))) < 1e-3:
                continue
            mag = np.abs(np.fft.rfft(seg * win))
            log_p = 20.0 * np.log10(mag + 1e-9)
            sub = log_p[b_lo:b_hi]
            loc = np.where((sub > log_p[b_lo - 1 : b_hi - 1]) & (sub >= log_p[b_lo + 1 : b_hi + 1]))[0] + b_lo
            if not len(loc):
                continue
            max_p = float(np.max(log_p[loc]))
            slice_peaks = []
            for idx in loc:
                p_val = float(log_p[idx])
                if p_val < max_p - 24.0:
                    continue
                med = float(np.median(log_p[max(1, idx - 25) : min(len(log_p), idx + 26)]))
                prom = p_val - med
                if prom < 14.0:
                    continue
                y0, y1, y2 = float(log_p[idx - 1]), p_val, float(log_p[idx + 1])
                den = y0 - 2.0 * y1 + y2
                delta = 0.5 * (y0 - y2) / den if den < -1e-9 else 0.0
                delta = max(-0.5, min(0.5, delta))
                f_hz = (idx + delta) * df
                midi_f = 69.0 + 12.0 * float(np.log2(f_hz / 440.0))
                midi = int(round(midi_f))
                cents = (midi_f - midi) * 100.0
                note = f"{names[midi % 12]}{midi // 12 - 1}"
                slice_peaks.append((p_val, (t_s, ch_lbl, f_hz, note, cents, prom)))
            slice_peaks.sort(key=lambda item: item[0], reverse=True)
            for _, pk in slice_peaks[:5]:
                peaks.append(pk)
    return peaks


def main() -> int:
    ap = argparse.ArgumentParser(description="Analyze LatentCap WAV audio output")
    ap.add_argument("wav", help="Path to WAV file")
    ap.add_argument("--plot", default=None, help="Optional output PNG for waveform + spectrogram")
    ap.add_argument("--tuning", action="store_true", help="Print per-5s tonal peak tuning breakdown")
    ap.add_argument("--check", action="store_true", help="Run automated QA gates and exit nonzero on failure")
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

    peaks = analyze_tuning(l, r, sr, i0, i1) if act_e > act_s else []
    bal_db = db(rms_r) - db(rms_l)
    print(f"File: {p.name} | {sr} Hz, {ch} ch, {dur:.2f} s ({len(mono)} samples)")
    print(f"Active audio: {act_s:.2f} s .. {act_e:.2f} s (duration {act_e - act_s:.2f} s)")
    print(f"Peak: {db(peak):.1f} dBFS | RMS: {db(rms_m):.1f} dBFS (L {db(rms_l):.1f}, R {db(rms_r):.1f}, R-L {bal_db:+.1f} dB) | Crest: {crest:.1f} dB")
    print(f"Stereo side/total: {side_ratio:.2f} | DC offset: L={dc_l:+.4f} R={dc_r:+.4f} | Clipped samples: {clips}")
    print("Bands: " + " | ".join(f"{k}: {v:.1f}%" for k, v in band_e.items()))
    if peaks:
        c_arr = np.array([pk[4] for pk in peaks], dtype=np.float64)
        mean_c = float(np.mean(c_arr))
        med_abs_c = float(np.median(np.abs(c_arr)))
        pct_out = 100.0 * float(np.mean(np.abs(c_arr) > 20.0))
        print(f"Tuning: {len(peaks)} tonal peaks | bias {mean_c:+.1f} cents | median |err| {med_abs_c:.1f} cents | >20c: {pct_out:.1f}%")
    else:
        mean_c, med_abs_c = 0.0, 0.0
        print("Tuning: 0 tonal peaks detected")

    print("\n5-second timeline:")
    step5 = 5 * sr
    win_spec = np.hanning(2048).astype(np.float32)
    freqs2 = np.fft.rfftfreq(2048, 1.0 / sr)
    for t0 in range(0, len(mono), step5):
        t1 = min(len(mono), t0 + step5)
        seg = mono[t0:t1]
        seg_l, seg_r = l[t0:t1], r[t0:t1]
        rms_seg = float(np.sqrt(np.mean(seg * seg)))
        rms_sl = float(np.sqrt(np.mean(seg_l * seg_l)))
        rms_sr = float(np.sqrt(np.mean(seg_r * seg_r)))
        pk_seg = float(np.max(np.abs(seg)))
        cent = 0.0
        if len(seg) >= 2048 and rms_seg > 1e-4:
            sp = np.abs(np.fft.rfft(seg[:2048] * win_spec))
            sp_sum = float(np.sum(sp))
            if sp_sum > 1e-9:
                cent = float(np.sum(freqs2 * sp) / sp_sum)
        lr_note = f"(L {db(rms_sl):5.1f} R {db(rms_sr):5.1f}, R-L {db(rms_sr)-db(rms_sl):+4.1f})" if rms_seg > 1e-4 else "(silent)"
        print(f"  {t0/sr:5.1f}s - {t1/sr:5.1f}s : RMS {db(rms_seg):6.1f} dBFS {lr_note:29s} | Peak {db(pk_seg):6.1f} dBFS | Centroid {cent:6.0f} Hz")
        if args.tuning and peaks:
            win_pks = [pk for pk in peaks if (t0 / sr) <= pk[0] < (t1 / sr)]
            if win_pks:
                win_pks.sort(key=lambda pk: pk[5], reverse=True)
                shown = []
                seen = set()
                for _, ch_lbl, f_hz, note, cents, _ in win_pks:
                    if (ch_lbl, note) in seen:
                        continue
                    seen.add((ch_lbl, note))
                    shown.append(f"{ch_lbl}:{note}({f_hz:.1f}Hz,{cents:+.1f}c)")
                    if len(shown) >= 6:
                        break
                print("    tuning: " + "  ".join(shown))

    if args.plot:
        render_plot(Path(args.plot), sr, l, r, act_s, act_e)
        print(f"\nPlot written: {args.plot}")

    if args.check:
        fails = []
        if act_e - act_s < 1.0:
            fails.append(f"active audio duration too short ({act_e - act_s:.2f} s < 1.0 s)")
        if clips > 0:
            fails.append(f"clipped samples detected ({clips})")
        if max(abs(dc_l), abs(dc_r)) > 0.02:
            fails.append(f"excessive DC offset (L={dc_l:+.4f}, R={dc_r:+.4f})")
        if abs(bal_db) > 4.5:
            fails.append(f"L/R RMS imbalance {bal_db:+.1f} dB exceeds +/-4.5 dB")
        if len(peaks) >= 20 and (abs(mean_c) > 15.0 or med_abs_c > 18.0):
            fails.append(f"out-of-tune tonal bias ({mean_c:+.1f}c mean, {med_abs_c:.1f}c median |err|)")
        if fails:
            for f in fails:
                print(f"[FAIL] {f}")
            return 1
        print("[PASS] Audio QA checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
