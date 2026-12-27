# Amiga tools

Tools shared by Latent's Amiga productions: Amiga 500 (40k, trackmos) and Amiga 1200 (40k, trackmos, 4k with a 68030). Machine and size
limit come from the section's `section.json` ([machines.mjs](machines.mjs)); without one it is an Amiga 500 and 40k.
Every change to this folder gets an entry in [devlog.md](devlog.md), newest first.

## Setup

**Linux, macOS, a cloud agent or CI:** `bash tools/setup.sh` fetches the amiga-debug binaries for the
system (gcc, vasm, Shrinkler, elf2hunk, exe2adf; about 190 MB, at a pinned commit) into
`amiga_work/tools/amiga-debug` and builds LatentCap. It needs git, Node, Python with NumPy, CMake, a
C++20 compiler and, for videos, ffmpeg. The scripts find everything themselves ([toolchain.mjs](toolchain.mjs));
Developer, LOOM and ONE TAKE were built on Linux this way, and ONE TAKE's disk is byte-identical to the release.

**Windows:**

1. VS Code extension **amiga-debug** by Bartman/Abyss (`code --install-extension BartmanAbyss.amiga-debug`).
   It supplies gcc 15 for m68k, vasm, Shrinkler, exe2adf, elf2hunk and a WinUAE build with a gdb server.
   The scripts find it under `~/.vscode/extensions/` (override with `AMIGA_BIN`).
2. **LatentCap**, our headless capture tool on the vAmiga core:
   `bash tools/latentcap/setup.sh <path-to-cmake>=3.20+>`. It clones vAmiga at a pinned commit into
   `amiga_work/tools/vAmiga` (gitignored), applies `vamiga.patch` and builds `LatentCap.exe`
   (static, so it runs without MSYS2 on the PATH).
3. A Kickstart 1.3 ROM. Default path `D:/Emulators/WinUAE/ROMs/KICK13.ROM`, override with `AMIGA_ROM`.
   ROMs are copyrighted (Amiga Forever): never commit or publish them. Without one, captures use
   KickSlopStart, a free 1.3 replacement that comes with vAmiga (`--slop` chooses it on purpose). It boots
   our disks, but its boot time and free memory differ: check a release on 1.3.

## Commands

```
node tools/build.mjs <dir> [--raw-boot] [--fast] [--release] [--flash DFF180] [--kill-os]
                                              assemble/compile, Shrinkler (auto -T src/decrunch.txt), bootable ADF, hunk/map budget;
                                              sources from <dir>/source/src if it exists, else <dir>/src;
                                              --fast packs in seconds but about 1.3 KB worse than the full pack;
                                              --define K=V passes -DK=V to the C files (test builds only);
                                              source/build.json {"opt": "-O2"} sets the compiler level (default -Os);
                                              --release (full -9 pack, ~20 s) copies <name>.exe and <name>.adf into <dir>
node tools/capture.mjs <dir> sheet [s] [cols] [--aros]
                                              contact sheet of s seconds + WAV -> <dir>/check/ (`AROS_VER` default `aros-20250219`;
                                              stock A500 AROS leaves ~174 KB fragmented Chip, 0 KB Slow)
node tools/capture.mjs <dir> shots f1,f2,... [--aros]
                                              full-size PNG frames + WAV
node tools/capture.mjs <dir> audio [s] [--aros]
                                              WAV only
node tools/capture.mjs <dir> video [s] [from=380]
                                              MP4 of every frame with sound at 49.92 fps -> <dir>/check/<name>.mp4 (needs ffmpeg);
                                              s counts from power-on, not from <from>
node tools/capture.mjs <dir> check [s]        register hazards, a profile and repeated frames, without a video
node tools/capture.mjs <dir> inspect f1,f2,... [--release] [--aros]
                                              PNG, RAM and registers from the same run under check/inspect/
node tools/capture.mjs <dir> dump f1,f2,...
                                              chip/slow RAM + registers at these frames -> <dir>/check/
python tools/dbg.py <dir>/check/<name> f1 ...  print the production's debug block from those dumps
python tools/motion.py <video.mp4> [--from S] [--to S] [--strip S out.png]
                                              repeated frames per second (a part below 50 fps, a stall);
                                              --strip: 40 consecutive frames as a grid, to check animation
node tools/capture.mjs <dir> media name:f,name:f,... f1,...,f16
                                              release media -> <dir>/media/: hero_<name>.png (2x nearest),
                                              pouet_400x300.jpg (first hero, 4:3 crop), contact_sheet.jpg (4x4)
node tools/winuae.mjs <dir> [--release] [--print]
                                              open the ADF in amiga-debug's WinUAE as a stock A500, to check by eye
node tools/preflight.mjs <dir> [--aros] [--raw-boot]       verify 40k/ADF size, AROS static load, .nfo/media, and audio --check
python tools/img2amiga.py <img> -o <out.h>    quantize PNG/JPG to 12-bit OCS planar/interleaved/EHB/DPF/sprite/HAM6
                                              (--palette, --mask cookie-cut, --tile WxH BOBs, --cycle, --rle);
                                              --res hires, --lace (fitted and previewed at the true pixel aspect);
                                              quality: --space oklab, --refine N, --dither fs-serp|atkinson|sierra
python tools/audio_analyze.py <wav> [--tuning] [--check] [--plot out.png]
                                              measure peak/RMS/crest/L-R balance/tuning cents, gate QA checks, plot
```

`build.mjs` also prints the unpacked bytes per name prefix (`.text.land_frame` counts for `land`):
name each part's functions and tables `<part>_...` and it doubles as the per-part budget.
`audio_analyze.py` reports when the sound starts ("Active audio"), which is the startup time
from power-on when run on a capture WAV (subtract about 8.4 s for the KS 1.3 floppy boot).

**Hazards and profile** (`check`, and with every `video`; also in `check/<name>_check.txt`). LatentCap watches every
custom register access of the program and reports what vAmiga forgives and hardware or WinUAE may not:
a blitter register written during a blit, `COPJMP` strobed by the CPU during a blit, a write-only register
read, a read-only, ECS or AGA register written, each with PC, frames and raster line. For the profile,
write tags to the no-op register `$DFF1FE`: 0 at the start of the frame's work, 100 + n when part n starts,
1-99 wherever a stretch ends. The report gives the mean and the worst time from tag 0 to each tag in raster
lines, and how often it went over a frame. Leaving the writes in a release is harmless.

**Debug block.** A production can keep 16 words in memory starting with the marker `DBG!`
(Scanline: `dbg[]` in `main.c`): [2] precalc stage, [3] synth steps, [4..11] last raster line of
each part (or other values), [12..15] free probes; Scanline writes its VBL frame counter to [15].
`dbg.py` finds the block in the dumps. Two dumps 500 frames apart whose counter also differs by
500 confirm the VBL counter advanced as expected. Check completed draws separately.

**Debug block, frame budget** (Developer, `main.c`): after each part's frame the VBL writes the raster
line where the work ended into [4 + part], skipping the part's first frame (its setup), and counts
[12] when that line is below 20, meaning the work ran past the end of the frame. [13] song bar,
[14] part, [15] frame counter. Read it with `capture.mjs dump` and `dbg.py` at frames across the
whole intro; `motion.py` on a video then shows where a lost frame or a too-slow part is visible.

**Data headers.** `song/gfx.mjs`-style generators should emit `extern` declarations plus a
definition under `#ifdef <NAME>_DEFINE`, compiled once in a single `.c` file: a `static const`
array in a header is duplicated in every file that includes it.

**Converting pictures** (`img2amiga.py`). The defaults reproduce the old output exactly; for new
work try `--space oklab --refine 2 --dither fs-serp` and compare previews (`--preview`), the
printed Oklab error helps only between undithered results. Oklab weights saturated pixels up, so
small bright accents keep their colours; at 16 colours a picture with many hues may still lose
one, so check the preview. Choose the mode by the picture: 32 colours (or EHB) for most stills;
HAM6 (`--mode ham`, 4096 colours, lowres only, about 15-20 s to convert) for photographic or
painted stills that stay still, since HAM fringes when drawn over; hires (`--res hires`, at
most 4 planes, 16 colours) for fine line art and text; `--lace` only for stills, as interlace
flickers.

## Intro folder

```
NN_name/
  name.exe  name.adf  name.nfo  readme.md      the release
  media/                                       hero_*.png, contact_sheet.jpg, pouet_400x300.jpg
                                               (and name.mp4, a review copy: gitignored)
  src/  or  source/src/                        sources; source/ can also hold art/, song/ and notes
  build/  check/                               build output and captures (gitignored)
```

`build/` and `check/` are gitignored, and so is every `.mp4`. The release files (`<name>.exe`,
`<name>.adf`) and the rest of `media/` are committed. A smaller copy of the capture video for review:

```
ffmpeg -i <dir>/check/<name>.mp4 -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart <dir>/media/<name>.mp4
```

## Working loop

1. `build.mjs <dir> --fast`, then `capture.mjs <dir> shots ...` at the frames you changed, and look.
2. `capture.mjs <dir> dump ...` + `dbg.py`: no overruns, end lines well below 312, every part
   ready in time (stage [2]).
3. `capture.mjs <dir> video <s>` + `motion.py`: no stalls; every repeated second should be a hold
   you meant. `audio_analyze.py --check` on the WAV.
4. Build the release and use `capture.mjs <dir> media ... --release` for screenshots.
   Refresh the full sheet and audio before preflight. Preflight compares the build
   and release bytes and checks the files on disk. A saved sheet alone cannot
   establish which binary ran or whether the animation finished.

## Raw boot disks

MOLT and LOOM use a pre-DOS loader in `source/src/boot.s`. Their Python
entry points call the following shared commands. Use this flag only for
intros that implement the same loader contract. Standard builds use exe2adf.

```sh
node tools/build.mjs 05_loom --raw-boot --fast
node tools/build.mjs 05_loom --raw-boot --release
node tools/capture.mjs 05_loom sheet 93 4 --release
node tools/capture.mjs 05_loom sheet 117 4 --release --aros
node tools/preflight.mjs 05_loom --raw-boot --aros
```

The builder packs once with Shrinkler `-h`. A fast pack can exceed 40,960
bytes even when a full pack fits. Try the full pack without `--fast` or
`--release` to measure it in `build/`. The raw loader supplies its own
startup display. Keep the default decrunch stub, since the loader copies
seven longs from the first CODE hunk and patches FreeMem at offset $d0.
The shared check validates those assumptions, the boot checksum, the
exact executable at byte 1024 and all trailing zeroes. A changed stub
needs a loader review. Test shell return separately from disk boot.
Run `node --test tools/rawboot.test.mjs` to rebuild both disks in memory
from their released components and check rejection of corrupted copies.

The static AROS estimate assumes a DOS launch. A pre-DOS disk can finish
despite that warning. Check actual completion on each ROM you report.

## Investigating a visible glitch

All capture modes accept `--release` to read `<dir>/<name>.adf`. The
default is `<dir>/build/<name>.adf`. Frames count from power-on. Repacking
or changing ROMs can shift the music start. Use the current run's frame
counter to locate a scene. For example, LOOM's music frame 809 appeared
at 1211 + 809 on the 39,444-byte Kickstart 1.3 release.

```powershell
$env:CAP_SET = "AGNUS.REVISION=OCS"
node tools/capture.mjs 05_loom inspect 2019,2020,2021,4431 --release
python tools/dbg.py 05_loom/check/inspect/loom_release 2019 2020 2021 4431 --meter LOOM5F --expect 3200
python 05_loom/source/verify.py
```

- Inspect keeps short-run audio separate from the full QA WAV. Its prefix
  is `check/inspect/<name>` with `_aros` or `_slop` and then `_release` when selected.
  Compare each PNG with its matching register and memory dumps.
- For a draw meter, place four big-endian unsigned words after a unique
  ASCII marker. Count submitted frames and overruns, then store the last
  zero-based frame and last overrun frame. Initialise all four to zero.
  `--expect N` checks the final requested dump for `N, 0, N-1, 0`.
  Without `--meter`, the reader uses the existing `DBG!` layout.
- Test what a pointer addresses. LOOM checked every low pointer and still
  had square cuts through curved strands. Its regression now reconstructs
  the mask from the geometry and compares actual RAM, checks both foil
  palette halves, and follows a reverse colour cycle across its wrap.
  Review neighbouring frames at native scale to catch unintended artwork.

## Bitmap art from Codex

Pictures, logos and fonts may come from an image model (see the section readme for the rules).
Developer's were made with Codex's built-in image tool, one `codex exec` call per image, run in the
intro's `source/art/codex/` folder with a prompt such as "Generate ONE image with your built-in
image generation tool and copy it to photo_street.png in the current directory. Subject: ...".
Keep each call's output as `log_<file>.txt`: it records the model and the prompt.

- Prompts describe the picture only: no names, e-mail addresses or other personal details.
- Before committing the logs, replace your Windows user name in their file paths (`C:\Users\...`).
- Convert with our own tools (`img2amiga.py`, or a per-intro converter such as Developer's
  `source/song/art.py`), never by hand, and label the art as generated in the readme and `.nfo`.
- Fonts: ask for a full alphabet sheet on a plain background, cut it into glyphs by its gaps, and
  scale with coverage (2 bits per pixel: 4 levels blended against the background), so the letters
  are antialiased instead of jagged at 8-16 pixels.
- Photos: store as 8 greys with run-length encoding and unpack them after the synth, into memory
  the synth no longer needs.

## LatentCap

Default machine: A500, PAL, ECS Agnus 8372A, OCS Denise, 512 KB chip + 512 KB slow RAM, no fast RAM,
Kickstart 1.3, DF0 with the ADF. The Agnus is ECS by default; check an intro once with
`CAP_SET=AGNUS.REVISION=OCS` for a true OCS A500. Extra options: `CAP_SET="KEY=VAL,..."` (vAmiga option names, for
example `AGNUS.REVISION=OCS` or `MEM.SLOW_RAM=0`).

The vAmiga emulator thread stays paused; LatentCap computes frames itself, one at a time, so runs are
exactly repeatable and much faster than real time (about 10x). Audio is drained after every frame
at a fixed 48 kHz (adaptive sample rate off), so pitches are exact. Frames are cropped to the
visible PAL area (716 x 570: hires horizontal resolution, lines doubled). Frame 0 is power-on;
a floppy boot under KS 1.3 reaches the program at about frame 420.

Direct use: `LatentCap.exe --rom R [--ext E] --adf D [--df1 D2] [--swap frame:D] --out prefix --frames N [--shots a,b] [--every N] [--sheet cols]
[--dump f1,f2] [--poke frame:addr:hex] [--set KEY=VAL]`. `--dump` writes `prefix_dNNNNN_chip.bin` (at $000000), `_slow.bin`
(at $C00000) and `_regs.txt` (PC, SR, D/A registers, COP1LC/COP2LC, DMACON, BPL1-6PT) at those frames,
for disassembly with `m68k-amiga-elf-objdump -b binary -m m68k:68000 --adjust-vma=0xC00000`.

Licence: `LatentCap.cpp` links the GPL-3 vAmiga core and is GPL-3.0-or-later.
vAmiga is by Dirk W. Hoffmann (https://github.com/dirkwhoffmann/vAmiga).
