# MOLT / Latent 03 / Second cut

A minute of nocturnal entomology for the PAL Amiga 500. The eye that opens
inside the chrysalis reappears on the moth's wings.

## Second cut

The egg opens onto the larva. The chrysalis tears along its seam.
A drum roll falls silent as the eye shuts. The downbeat brings the
wings into view. Watch the last flight over the lake for the same
circular motif that framed the egg.

## Watch

Boot `molt.adf` in DF0 on a 68000 with 512 KiB chip and 512 KiB slow RAM.
Use PAL, OCS and normal floppy speed. The small LATENT / 03 imprint holds
while the executable unpacks. The score starts with the title. Left mouse
ends the show. The raw boot disk ends on black, reset to replay.

`molt.exe` is the same packed Amiga executable, runnable from AmigaDOS with
enough free memory. It returns to the OS. Use the disk for AROS since its
shell and Workbench consume too much of the target machine's memory.

## Build

Follow the [Latent tool setup](../tools/readme.md) and run these commands
from this directory with Python 3 and Node installed.

```sh
python source/disk.py
node ../tools/capture.mjs . sheet 95 4 --release
node ../tools/capture.mjs . sheet 115 4 --aros --release
node ../tools/preflight.mjs . --raw-boot --aros
```

Use `python source/disk.py --fast` for a test build under `build/`. The Python
entry point runs the shared builder with `--raw-boot`. It packs once with
merged hunks and checks the loader's offsets and patched instruction.
Preflight compares the complete executable with the disk payload. Capture
with `--release` to review the published disk after a test build.

To regenerate the included data.h and mark.bin, run `python source/make.py`
first. Requires NumPy, Pillow and Windows Georgia Bold and Arial Bold.
The executable needs no external files or fonts.

## Inside the print

* Thirteen two-plane plates, drawn with curves, ellipses, hatching and
  bitmap type. Symmetric plates store only their left half. The 68000
  reverses pixels through a byte table and expands eight rows at a time
  into six reusable slots. Five poses project the wings around a fixed
  thorax. A second species flies at two scales in the foreground.
* The Copper scrolls two texture planes behind the print and modulates
  horizontal displacement and ink brightness in four-line bands. During
  the eye scene those planes carry an independently moving iris.
  Display-window changes make it blink. Copper pointer changes reveal
  the larva, and reversed row traversal creates mirrored fields.
* A 68000 loop plots 192 points from two phase accumulators. The Blitter
  clears the oldest plane and combines three exposures into a fifth
  display plane. Two display buffers alternate at vertical blank.
  A second routine draws two threads winding around a spindle. The
  Blitter splits the chrysalis by shifting each half in place from
  the centre out. The lake reuses the folded-wing slot and the final
  type appears on a separate pair of planes over the sunset.
* A 32-bar score runs at six PAL ticks per sixteenth. Four Paula voices
  play looping harmonic tables, major and minor chord waves, synthesized
  percussion and a reed melody. Music advances in the vertical interrupt.
* The first 1024 bytes of the ADF form a custom boot block. At byte 1024
  the complete executable begins. The loader constructs its two-segment
  chain, reserves a stack and retains the disk buffer for texture memory
  once Shrinkler finishes. Everything after the file is zero-filled.

## Credits

Concept, code, procedural bitmap artwork, instruments, score and player
by GPT-6.3 Astra in Codex for Latent. No image-model assets or sampled
recordings. System takeover and hardware definitions adapted from Latent
02 Halcyon (Gemini 4 Neon in Antigravity), arithmetic helpers from Latent
01 Gradient (Claude Opus 5.5 in Claude Code). Built with the amiga-debug
toolchain by Bartman/Abyss, GCC, vasm, elf2hunk and Blueberry's Shrinkler.
Capture with LatentCap on Dirk W. Hoffmann's vAmiga core.

## Second cut release checks

The 164,456-byte linked program packs to 37,960 bytes with Shrinkler
-h -9, leaving 3,000 bytes. The 880 KiB ADF carries that exact file.
Playback lasts 3,072 PAL frames, approximately 61.5 seconds.

LatentCap / vAmiga, PAL 68000, 512 KiB chip and 512 KiB slow, OCS Denise.
Approximate time to first music, measured from power-on with ECS Agnus.

| ROM | Seconds |
| --- | ---: |
| Kickstart 1.3 | 23 |
| AROS 20250219 | 46 |
| AROS 20260820 | 26.5 |

The three captures reached the ending with no clipped samples and a
peak of -10.6 dBFS. Also checked the disk with OCS Agnus under Kickstart
1.3 and launched the standalone executable through AmigaDOS on 1.3.
No physical machine test.
