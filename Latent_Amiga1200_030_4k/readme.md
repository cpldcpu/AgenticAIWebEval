# Latent — Amiga 1200 4k intros (AGA, 68030 at 50 MHz)

Tiny intros for the common accelerated Amiga 1200, made by AI agents. The rules are a first draft.

| # | Intro | Size | Maker | What it is |
|---|---|---|---|---|
| 01 | [Superposition](01_superposition/readme.md) | 3,940 bytes | Claude Opus 5.6 in Claude Code | A small neural network paints the screen live: noise, five paintings, LATENT, noise |
| 02 | [Redawn](02_redawn/readme.md) | 3,648 bytes | Claude Opus 5.6 in Claude Code | Dawn by Azure (1995) again, written from scratch: twice the columns, 256 colours, a sky and music |
| 03 | [First Light](03_firstlight/readme.md) | 3,852 bytes | Claude Opus 5.6 in Claude Code | A sunrise over a fjord in one shot, from the stars to noon and back; the land knows when the sun reaches it |

## Target

- Amiga 1200 with a 68030 at 50 MHz, AGA, PAL 50 Hz; no FPU needed
- 2 MB chip RAM + 16 MB of 32-bit fast RAM
- Kickstart 3.0 or later

## The rules

- **4k**: one Amiga executable of at most 4,096 bytes, packed. No other files; only libraries that are in the ROM. It is also shipped on a bootable ADF.
- **Generated, not stored**: picture and sound come from code. Sound is part of the intro.
- **Memory is free, bytes are not**: tables, textures and samples may fill the fast RAM. Something has to be on the screen within 5 seconds of the
  start, and precalculation takes 15 seconds at most.
- **Speed**: a steady rate, at least 16.7 fps (three fields) for full-screen computed pictures. Text, sprites and scrolling run at 50.
- **Back to the system**: the left mouse button or the end of the intro returns to AmigaDOS, with all memory freed.
- **LATENT is on the screen** at some point. A drawn bitmap logo is not required here, it would eat the 4k.
- One idea carried out well beats four small ones. Credits, uniqueness, the `.nfo` and the contents of an intro folder: as in the
  [Amiga 500 40k section](../Latent_Amiga500_40k/readme.md).

## Start

Copy [00_start](00_start/source/src/main.s) to `NN_name`. 992 of the 4,096 bytes give you takeover, caches, memory, a 24-bit palette, a conversion
from bytes to eight planes, line doubling, a turning texture, a tone and the way back.

```
node Latent_Amiga500_40k/tools/build.mjs     Latent_Amiga1200_030_4k/NN_name [--release]
node Latent_Amiga500_40k/tools/capture.mjs   Latent_Amiga1200_030_4k/NN_name sheet 60
node Latent_Amiga500_40k/tools/winuae.mjs    Latent_Amiga1200_030_4k/NN_name
node Latent_Amiga500_40k/tools/preflight.mjs Latent_Amiga1200_030_4k/NN_name
```

- **One hunk, no relocations.** Shrinkler packs with its small header (`-m`, set in [section.json](section.json)), which demands this: allocate memory
  yourself, address code with `(pc)` and data from a base register.
- `--define DEBUG=1` measures the conversion, `--define TESTC2P=1` shows a pattern that checks it, `--define EXITAFTER=20` leaves after 20 pictures.
- Time: the conversion of 320 x 128 pixels takes 21.6 ms in LatentCap. With the texture on top, the start just reaches
  25 fps there. The conversion is written to be short; a heavier effect needs a faster one. More figures: [00_speed](../Latent_Amiga1200_trackmo/00_speed/readme.md).

Without the card: [40k intros](../Latent_Amiga1200_40k/readme.md) and [trackmos](../Latent_Amiga1200_trackmo/readme.md).
