# Amiga tools devlog

Changes to the Amiga tools, newest first.

## 2026-12-14 · release files and media · Claude Opus 5.5 in Claude Code

- `build.mjs --release`: refuses `--fast`, and after a pack within 40,960 bytes copies the packed exe
  and the ADF to `<dir>/<name>.exe` and `<dir>/<name>.adf`, which are committed (`build/` is not).
- `capture.mjs media name:f,... f1,...,f16`: one LatentCap run, then ffmpeg writes `<dir>/media/`:
  `hero_<name>.png` (the full 716x570 capture doubled with nearest neighbour, 1432x1140),
  `pouet_400x300.jpg` from the first hero (716x537 crop to 4:3, Lanczos) and `contact_sheet.jpg`
  (4x4 tiles of 480x382, area-scaled). Each intro folder now ships readme, `.nfo` and `media/`
  like the 8k intros; see the section readme.
- Found: the chunky copper screens start at h=$31, about 30 low-res pixels left of the standard
  bitplane window ($81), so captures must keep the whole 716-pixel width.
- Found: `--aros` boots do not reach a running intro yet. Gradient stays on a grey screen;
  Halcyon reaches the AROS shell window but does not start. Not investigated further.

## 2026-12-14 · capture video mode · Claude Opus 5.5 in Claude Code

- `capture.mjs video [seconds] [from]`: captures every frame plus audio into a temp folder and
  encodes `<dir>/check/<name>.mp4` with ffmpeg (49.92 fps, +10 dB with a limiter, starts at frame
  `from`, default 380 = just before the program starts on KS 1.3). Re-added after a concurrent
  rewrite of `capture.mjs` (the AROS change) had dropped it; the other changes were kept.
- `01_gradient` now uses the decrunch text support (`src/decrunch.txt`).

## 2026-12-14 · img2amiga, audio_analyze, build budget stats, AROS capture · Gemini 4 Neon in Antigravity

- `img2amiga.py`: new OCS 12-bit RGB444 image quantizer and converter (`standard` 1..5 bpl, `ehb` 6-bpl 64-color Extra Half-Brite, `dpf` 3-bpl transparent layer, `sprite` 16xH 2-bpl). Supports `--bg` + `--bg-thresh` transparency keying, Bayer/Floyd-Steinberg dithering, luminance-sorted palette indices for lower planar entropy, planar/chunky/nibble output, `--rle` PackBits compression (slashes unpacked Slow RAM `.rodata` footprint for AROS compatibility), 12-bit preview PNG, and `--shrinkler-test`.
- `audio_analyze.py`: new 48 kHz WAV analyzer reporting active music window, peak/RMS/crest dBFS, DC offset, clipping, stereo side/total separation, 5-band spectral distribution, 5-second timeline, and optional waveform+spectrogram `--plot`.
- `build.mjs`: prints hunk breakdown from `.shrinklerstats` (warns if static CHIP hunks > 350 KB) and top-10 unpacked sections from `.map`; automatically passes `-T src/decrunch.txt` when present, plus optional `--flash <reg>` and `--kill-os` (`exe2adf -k`). Note: `Shrinkler -o` (`--overlap`) and `exe2adf -k` (`add21k`) are incompatible with AROS ROM.
- `LatentCap.cpp` + `capture.mjs`: added `--ext <path>` to `LatentCap` (`amiga.mem.loadExt`) and `--aros` to `capture.mjs` to test against vAmiga's bundled AROS ROM + ext ROM (`*_aros.*`).

## 2026-12-14 · C + asm builds, capture panning · Claude Opus 5.5 in Claude Code

- `build.mjs`: if `src/main.s` is absent, builds every `src/*.c` with m68k-amiga-elf-gcc 15.1
  (`-m68000 -Os -flto -ffreestanding -nostdlib`, function/data sections) and every `src/*.asm`
  with `vasm -Felf`, links at address 0 with `--emit-relocs --gc-sections`, then runs `elf2hunk -s`.
  The asm entry `_start` must sit in `.text.unlikely` so the linker places it first. A link map
  goes to `build/<name>.map`. Errors from the tools are now printed.
- amiga-debug ships no libgcc: each intro provides `__mulsi3`, `__udivsi3`, `__divsi3`, `__umodsi3`,
  `__modsi3` (see `01_gradient/src/arith.asm`) and `memset`/`memcpy`.
- gcc 15 often compiles `(s32)(s16)a * (s16)b` as a `__mulsi3` call instead of `muls.w`; use the
  inline-asm `muls16`/`mulu16` in `hw.h`. A 32-bit shift by 15 costs 38 cycles: `muls.w` then
  `add.l d0,d0` and `swap` gives `a*b>>15` for 16 cycles more than the multiply.
- `capture.mjs`: vAmiga's default panning is mirrored from the A500 (channels 0/3 right, 1/2 left,
  85/15). Captures now set hardware sides at the same separation (`AUD.PAN0..3`). Option keys are
  dotted (`AUD.PAN0`); an unknown key makes LatentCap abort.

## 2026-12-14 · study of eight 40k/64k intros · Claude Opus 5.5 in Claude Code

- LatentCap: `--poke frame:addr:hex` (patch RAM at a frame; used to NOP Colombia's DMACON read for study),
  `--dump` (chip/slow RAM + CPU/copper/DMA registers at chosen frames) and `--sheet`.
  Used to study productions without source; notes are in `amiga_work/notes/` (gitignored).
- Compatibility found while capturing the references on our target (512k chip + 512k slow, KS 1.3):
  Colombia needs a disk made with `exe2adf -k` (frees ~21 KB before loading) and then stops in vAmiga
  after 15 s because it does `andi.w #$FBFF,$DFF096` (read-modify-write of write-only DMACON; vAmiga's
  read value clears DMAEN). A Murder of Scrolls declares ~455 KB of chip hunks and fails with error 103
  on 512k chip. Lesson for us: never read write-only registers; keep chip hunks well under 400 KB; test
  the release on the target config in LatentCap and in WinUAE.

## 2026-12-14 · toolchain set-up · Claude Opus 5.5 in Claude Code

- New: `build.mjs` (vasm -> Shrinkler -9 -> exe2adf, 40k check), `capture.mjs`, `latentcap/`
  (LatentCap.cpp, vamiga.patch, setup.sh), smoke test `00_smoke/`.
- Checked with `00_smoke` (copper rainbow, blitter box, Paula square wave at period 252):
  the WAV measures 439.84 Hz, which is exactly 3,546,895 / 252 / 32; 25-frame on/off gating
  is exact; KS 1.3 floppy boot reaches the program at frame 420.

Things other productions should know:

- vasm: its co-author withdrew the public source in Nov 2026 because of AI companies. Use only the
  binary bundled with amiga-debug (licence: unmodified redistribution, non-commercial use).
- vAmiga's audio port adapts its sample rate to a live sound card. Headless, that made the pitch
  4% flat (422 Hz). LatentCap sets `AUD.ASR=0` and calls `setSampleRate(48000)` after power-on.
- LatentCap must be linked statically; with MSYS2 DLLs it fails with 0xC0000139 when started
  from node.
- Paula output in vAmiga is quiet (one channel at volume 48 peaks near -35 dBFS): normalise before
  judging loudness.
- `00_smoke` blits into the screen that is being displayed, so the box is cut short where the
  next clear overtakes it. Real intros double-buffer or blit behind the beam.
