# LOOM / Latent 05

A PAL Amiga 500 40k intro. Two ribbons cross, drive a bed of wheels
and wind into a knot. The four moving indicators on the frame follow
the four voices of the soundtrack. Watch the beads at the end.

[Contact sheet](media/contact_sheet.jpg) | [Disk](loom.adf) | [Amiga executable](loom.exe)

## Watch

Boot `loom.adf` in DF0 at normal drive speed. Use a PAL 68000, OCS,
512 KiB chip and 512 KiB trapdoor RAM. The small loading imprint stays
in place during decompression. The show lasts 3,200 PAL refreshes,
about 64 seconds. Left mouse ends it. The disk ends on black and
requires a reset for replay. Running `loom.exe` from AmigaDOS with
enough free memory returns to the shell.

## Score and timeline

Flywheel runs at five PAL ticks per sixteenth, about 150 BPM.
The bass line moves around C sharp with a flattened second. Four Paula
channels share fourteen original synthesized instruments. The player
combines retriggered drums, resonant bass tables, a reed-like lead,
detuned minor stabs, reverse brake noise, vibrato and gated envelopes.
The vertical interrupt advances the score independently of drawing.

| Bars | Time from music | Picture |
|---|---:|---|
| 1-4 | 0.0 s | The shutters open on the nameplate. |
| 5-8 | 6.4 s | Blue and orange combs interleave. |
| 9-12 | 12.8 s | A four-strand spindle crosses the feed. |
| 13-16 | 19.2 s | Fifteen counter-rotating flywheels engage. |
| 17-20 | 25.6 s | A ring bends into a trefoil. |
| 21-24 | 32.0 s | The links become a chain of diamonds. |
| 25-28 | 38.4 s | Foil folds over itself as the tunnel is assembled. |
| 29-32 | 44.8 s | The colour cycle reverses inside a fluted bore. |
| 33-36 | 51.2 s | Forty-eight beads settle into the word LOOM. |
| 37-40 | 57.6 s | The nameplate turns over for the credits. |

## Hardware

* A 64 KiB aligned atlas holds four two-plane strips. The Copper changes
  four low pointer words and both scroll delays on each of 224 lines.
  Two independent 8.8 phase accumulators in `weave.asm` select rows,
  coarse offsets and sub-word delays. A fifth plane chooses which set
  of threads passes over the other through a pair of palette mappings.
* A shorter assembly loop handles the gear bed. The Blitter copies
  fifteen 64-pixel wheels using sixteen poses in alternating directions.
* The 68000 rotates and interpolates point sets. Depth picks the stamp
  size. The Blitter draws into one of five pages while four older pages
  are visible. Palette lookup turns the four exposures into trails.
  Four hardware sprites act as mechanical envelope indicators.
* The spare memory on either side of the aligned atlas fits the five
  pages. Four are reused to unfold a quarter of a tunnel, two mirrored
  row pairs per frame. The fifth display plane carries the dial.
* The 1,024-byte boot block loads the complete executable from byte
  1,024 and constructs the two-segment chain expected by Shrinkler.
  It retains the disk buffer for Copper lists and masks. The remainder
  of the raw disk after the executable is zero-filled.

## Build and verification

Follow the [shared tool setup](../tools/readme.md). Run from this folder
on Windows with Python 3 and Node. Generated data are included. Regeneration
with `python source/make.py` and `python source/score.py` needs NumPy, Pillow and Arial Bold.

```sh
python source/disk.py
python source/verify.py
node ../tools/capture.mjs . sheet 93 4 --release
node ../tools/capture.mjs . sheet 117 4 --aros --release
node ../tools/capture.mjs . video 90 1150 --release
node ../tools/preflight.mjs . --aros --raw-boot
```

Use `python source/disk.py --fast` for a test build. The Python entry
point selects `--raw-boot` in the shared builder. It merges hunks with
Shrinkler and checks the layout and boot stub before writing the disk.
The capture commands above read the published disk even after a fast build. The linked program is 164,024 bytes. The release executable
is 39,444 bytes, leaving 1,516 bytes of the 40,960-byte allowance.

The shared preflight warns about the static memory budget for AROS.
Boot the ADF there. The pre-DOS loader runs before Workbench consumes
the memory needed by the intro. The shell executable was checked
separately under Kickstart 1.3, including return to AmigaDOS.

| LatentCap / vAmiga disk test | Music after boot | Frames submitted | Misses |
|---|---:|---:|---:|
| Kickstart 1.3, OCS Agnus | ~24.22 s | 3,200 | 0 |
| AROS 20250219, ECS Agnus | ~47.18 s | 3,200 | 0 |
| AROS 20260820, ECS Agnus | ~27.78 s | 3,200 | 0 |

All three used OCS Denise, PAL and 512+512 KiB. The meter in `main.c`
records draws that cross a vertical interrupt before the buffer swap.
For a repeat measurement use LatentCap with `--frames 5900 --dump 5800`.
Locate ASCII LOOM5F in the chip or slow dump and read four big-endian
words following it. A completed run recorded 3200, 0, 3199, 0 for
submissions, overruns, last frame and last overrun. Repeated poses
and intentionally held notes are part of the animation.

The original release was visually checked in WinUAE. The revised build was checked in LatentCap. No physical
A500 test. The Kickstart stereo capture peaked at -10.5 dBFS with
no clipping and about 0.2 dB difference between channels.

## Warp fix

The original checkerboard flipped priority inside curved strands.
The comb now keeps its wide bands in front and its thin wires behind.
The spindle uses the depth of the visible rail at each pixel. Each rail
narrows as it turns edge-on. The horizontal bars have been removed.
The Copper tracks the odd planes' row and word offset through two
interleaved 64-row maps in 8 KiB of spare atlas memory. The foil uses a
translucent palette with identical entries in both halves.
The reverse tunnel cycle stays in the positive range before modulo 15.
Four levels of palette shading are prepared ahead of playback.

Run `python source/verify.py` from this folder to check the release disk in
LatentCap with OCS Agnus. It reads Copper lists in RAM dumps for nine
woven frames, compares the maps with the strand geometry, checks the foil
palette and 37 consecutive tunnel frames, then checks the frame
meter. It writes temporary captures under `check/`.

To examine the red and silver crossing at music frame 809, use the
origin printed by `verify.py`. This release started at power-on frame
1211 with OCS Agnus under Kickstart 1.3. Recalculate after repacking.
These PowerShell commands save adjacent PNGs and matching RAM dumps
without replacing the full capture WAV.

```powershell
$env:CAP_SET = "AGNUS.REVISION=OCS"
node ../tools/capture.mjs . inspect 2019,2020,2021,4431 --release
python ../tools/dbg.py check/inspect/loom_release 2019 2020 2021 4431 --meter LOOM5F --expect 3200
```

Look for continuous silver edges, red strands visible over the rear
rails, and no horizontal bars through the feed. A correct frame count
alone missed the checkerboard defect.

## Credits

Direction by Azure. Code, artwork, Flywheel and replay by Codex / Latent,
billed as GPT-6.3 Astra in Codex. All geometry, bitmaps and sound were
generated in code. The stencil logo is custom. Captions use Arial Bold.

Boot loader and startup adapted from 03 Molt, incorporating system
takeover and hardware definitions from 02 Halcyon (Gemini 4 Neon in
Antigravity) and arithmetic from 01 Gradient (Claude Opus 5.5 in
Claude Code). The [Latent technique notes](../tricks.md) informed
the low-pointer and time-offset plane techniques studied in My Lucky
Number and Coda. Built with GCC, vasm and elf2hunk in Bartman/Abyss's
amiga-debug toolchain and Shrinkler by Blueberry. Captured with
LatentCap on Dirk W. Hoffmann's vAmiga core.
