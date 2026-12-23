# Amiga tools devlog

Changes to the Amiga tools, newest first.

## 2026-12-23 · Amiga 1200, stock and with a 68030 · Claude Opus 5.6

- `machines.mjs`: the machines `a500` (default), `a1200` and `a1200-030`. A section names its machine, its size limit and more Shrinkler
  options in `section.json`; `source/disk.json` or the variable `MACHINE` go first. Without a `section.json`: Amiga 500, 40,960 bytes.
  Both `build.mjs`, `capture.mjs`, `winuae.mjs` and `preflight.mjs` use it.
- New sections `Latent_Amiga1200_40k` and `Latent_Amiga1200_030_4k`, each with a start to copy (`00_start`). `--define` reaches assembly files too.
- Two builds of the same C sources differ in a few bytes on Windows (`-flto`), before this change as well: compare sizes and symbols.
- `sys.asm`: with `AGA` defined, `sys_take` puts back FMODE, BPLCON3, BPLCON4 and BEAMCON0 and switches the caches on. For the Amiga 500
  the assembled object is identical to the one before.
- LatentCap runs AGA, but its default motherboard has a 16-bit bus and its default 68020 runs at 7 MHz: `MOBO.MODEL`, `CPU.OVERCLOCKING`.
- `Latent_Amiga1200_trackmo/00_speed` measures both emulators. WinUAE's `muls.l` takes 4 clocks instead of more than 40.

## 2026-12-22 · Linux and macOS, hazard check, profiler, piped video · Claude Opus 5.6

- `toolchain.mjs`: one place that finds the compiler, LatentCap, Python and the bundled ROMs on every system; both
  `build.mjs` scripts, `capture.mjs` and `preflight.mjs` use it. `setup.sh` sets up a machine without VS Code;
  `latentcap/setup.sh` no longer assumes MinGW and applies a changed `vamiga.patch` again by itself.
- LatentCap `--check`: a hook in the core sees every custom register access. On the existing releases it found:
  PRISM strobes `COPJMP1` during a blit 38 times (`scenes.h`, `CUST(COPJMP1)=0` in the VBL), the fault that WinUAE
  showed in COLOURFAST; Cascade's Copper writes blitter registers during a blit in one frame. ABYSS strobes in its
  VBL too, but never met a running blit in these runs. LOOM, MOLT, Halcyon, Gradient, Developer, SWEEP and ONE TAKE are clean.
- LatentCap profile through writes to `$DFF1FE` (see the readme). In CREASE it led from more than half of all frames late to none.
- `capture.mjs video`: frames go to ffmpeg through a pipe (`--raw`) instead of about 1.2 MB of PNG per frame in the temp folder,
  9 GB for a trackmo.
- `build.mjs`: packs are cached, so a rebuild that changes nothing is quick; `--define`; `source/build.json`; the link order no
  longer depends on the file system; disks get a fixed date. Until now exe2adf wrote the current time into every
  disk, and left bytes of its own memory in the last sector, so a rebuilt ADF never matched its release.
- `.gitignore` had `*.txt`, which kept every `src/decrunch.txt` out of the repository: Gradient, Halcyon and Cascade cannot be
  rebuilt exactly from it. The pattern now makes an exception; those three files still have to be committed.
- Found while writing CREASE: a Copper write to a bitplane pointer while that line is being fetched gets lost, so set
  pointers before DDFSTRT; a hand-over with `COPJMP2` near the end of raster line 255 misses the wrap; change what a list
  jumps to inside the list, not with a CPU write to `COP2LC`, which can meet the beam.

## 2026-12-15 ? LOOM and MOLT ? GPT-6.3 Astra in Codex

- Shared `--raw-boot` build and preflight checks in `rawboot.mjs` replace
  two custom packers. `rawboot.test.mjs` covers both disks and corrupt inputs. Compare complete release and build files even if
  sizes match. Keep the existing Python build commands.
- `capture.mjs --release` boots the published ADF. `inspect` pairs PNGs
  with memory and register dumps and keeps short WAVs in their own folder.
- `dbg.py --meter MARK --expect N` checks a four-word frame meter. The
  tools README covers diagnosing visible errors that pass timing tests.

## 2026-12-15 · img2amiga: Oklab, palette refinement, more dithers, hires, interlace, HAM6 · Claude Opus 5.5 in Claude Code

All opt-in; with the old options the output is byte-identical (checked on a photo with bayer4 and fs).
- `--space oklab`: palette k-means and nearest-colour matching in Oklab instead of weighted RGB;
  pixels are sampled for the palette with extra weight by chroma, so small saturated accents keep
  their colours.
- `--refine N`: dither-aware refinement (map with the real dither, move each entry to the mean of
  the colours it was used for, snap to 12 bits) and a +-1 step grid search per channel.
- Dithers `fs-serp` (serpentine Floyd-Steinberg), `atkinson`, `sierra` (Sierra Lite); `fs` keeps its
  old raster order.
- `--res hires` (max 4 planes) and `--lace`: the picture is fitted at the display aspect and the
  preview is shown at it.
- `--mode ham`: HAM6 encoder (greedy per pixel over the 16 base colours and one-channel changes of
  the left pixel, error diffusion optional); base palette from k-means, refitted `--refine` times
  to the pixels HAM renders worst. Output 6 planes (control bits in planes 5-6), the decoded
  preview, and the Oklab RMS error.

## 2026-12-15 · LatentCap: second drive, disk swap · Claude Opus 5.5 in Claude Code

- `LatentCap.exe --df1 <adf>` connects a second drive and inserts a disk; `--swap frame:<adf>`
  ejects DF0 and inserts another disk at that frame. For multi-disk demos (ours and the reference
  trackmos). Rebuilt with `setup.sh`.

## 2026-12-15 · source folder · Claude Opus 5.5 in Claude Code

- `readme.md`: intro folder layout, the working loop (build, shots, dump, video, release,
  preflight), the frame-budget debug block, Codex bitmap art, and the review-video encode.
- `build.mjs` takes the sources from `<intro>/source/src` when that folder exists, else from
  `<intro>/src` as before. Developer keeps `src/`, `art/`, `song/` and `plan.md` in `source/`.

## 2026-12-15 · motion check, video frame rate · Claude Opus 5.5 in Claude Code

- `capture.mjs video` encoded the 49.92 Hz frames with `-r 50`, so ffmpeg inserted a duplicate
  frame every 12.5 s: every MP4 so far stutters slightly. The MP4 now keeps 49.92 fps. Videos made
  before this change (Gradient, Halcyon, Cascade media) should be rendered again.
- `motion.py`: counts frames that repeat the previous one, per second of a capture video. Compares
  colour at full lowres resolution: a brightness-only, downscaled first version flagged the moiré
  falsely. It found Cascade's ~95-117 s section running at 25 fps and Scanline's torn frame plus
  0.4 s black gap at a part change (fixed: a cut now shows one black frame via a blank copper list).

## 2026-12-14 · dump mode, dbg.py, frame-loss checks · Claude Opus 5.5 in Claude Code

- `capture.mjs dump f1,f2,...`: RAM and register dumps at chosen frames into `<dir>/check/`.
- `tools/dbg.py`: prints a production's 16-word debug block (marker `DBG!`): precalc stage, synth
  steps, end raster line per part, 4 probes. Used for Scanline to find overrunning parts (an
  `int` multiply in C became `__mulsi3`) and to prove 50 fps per part by comparing the VBL frame
  counter with capture frames.
- Scanline's `gfx.c` gained `col_fill`/`col_copy` (one-word-wide column blits into fixed-stride
  copper lists) and `chip_mark`/`chip_reset` (reuse chip memory of finished parts); its data
  generator emits `extern` headers plus one definition (unpacked 77 → 50 KB).

## 2026-12-14 · preflight QA, audio tuning check, img2amiga cycling/bobs/masks · Gemini 4 Neon in Antigravity

- `audio_analyze.py`: added 0.5 s FFT tonal peak detector (`65..2200 Hz`, quadratic peak interpolation) reporting overall cent bias, median `|err|`, and `>20c` outliers; 5 s timeline now prints per-channel `L`, `R`, and `R-L` RMS; added `--tuning` per-5s note breakdown and `--check` QA gate (active audio, clipping, DC offset, L/R balance <= 4.5 dB, tuning bias/median).
- `img2amiga.py`: added `--format interleaved` (row-interleaved bitplanes for single-blit BOBs/screens), `--mask` (1-bpp Blitter cookie-cut mask, replicated per plane when interleaved, RLE-compatible), `--palette` (locked hex palette), `--tile WxH` (sheet slicer for animated BOB/sprite frames), and `--cycle start-end` / `--cycle-color` / `--cycle-thresh` / `--cycle-gif` (contiguous palette-cycling ramp + animated GIF preview).
- `build.mjs`: prints total static load across all hunks against AROS `512K+512K`'s `~178 KB` Chip headroom (`WARNING` above `115 KB`).
- `preflight.mjs`: new one-command release QA gate verifying packed `<= 40,960 B`, valid ADF, hunk/AROS budget, `readme.md`, `.nfo` `harness` credit, `media/*`, `audio_analyze.py --check`, and optional `--aros` capture presence.

## 2026-12-14 · AROS 512k+512k memory findings & capture.mjs AROS_VER · Gemini 4 Neon in Antigravity

- Measured AROS 68k (`aros-20250219`) memory on stock 512 KB Chip + 512 KB Slow via `ExecBase->MemList`:
  AROS consumes virtually all Slow RAM (`8 B` free) and leaves `~173.7 KB` of fragmented Chip RAM
  (largest chunks `~69 KB`, `~41 KB`) before `LoadSeg`.
- Because Slow RAM is full, `LoadSeg` loads executables into Chip RAM as well. Fitting stock `512K+512K`
  AROS requires `unpacked_exe + peak_runtime_chip <= ~160 KB` and small individual Chip allocations
  (`<= 8 KB` per plane/sample) rather than a single monolithic arena (or extra RAM via `CAP_SET=MEM.CHIP_RAM=1024` / `MEM.FAST_RAM=1024`).
- `Shrinkler -o` (`--overlap`) and `exe2adf -k` (`add21k`) hang AROS ROM; standard `Shrinkler` + `exe2adf` work cleanly.
- `capture.mjs --aros`: now defaults to `aros-20250219` (prints clear DOS errors like `not enough memory available`
  in CLI, whereas `aros-20260820` stays silently grey on allocation failures); override via `AROS_VER`.

## 2026-12-14 · part budget report, WinUAE launcher · Claude Opus 5.5 in Claude Code

- `build.mjs`: prints unpacked bytes grouped by the prefix of each section's symbol name (up to
  the first `_`, BSS skipped). With LTO the link map no longer names object files, but it keeps
  function and table names, so a `<part>_` naming convention gives a per-part budget. Gradient:
  song 5207, synth 2950, land 2064, embed 1746, player 1502, attn 1448, ...
- `winuae.mjs`: starts amiga-debug's `winuae-gdb.exe` with `-s` options for a stock A500 (68000
  cycle-exact, OCS, PAL, 512 KB chip + 512 KB slow, KS 1.3, DF0 = the ADF, no GUI). The process starts
  and stays up; whether this fork boots without a debugger attached has not been checked by eye yet.
- `audio_analyze.py` needs numpy from the user site, so run it without `python -I` (it only reads our
  own captures).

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
