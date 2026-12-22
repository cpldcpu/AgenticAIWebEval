# ORIGAMI / Latent

[Boot disk](origami.adf) | [Contact sheet](media/contact_sheet.jpg) | [Credits](origami.nfo) | [Plan](source/plan.md)

![A paper crane over a paper village](media/hero_city.png)

*One sheet of paper.*

A red square folds itself into a crane. The crane tries its wings, flies through a paper village and over a paper sea, and meets a whale.
At the end the sheet is flat again and shows what was folded into it.

Boot DF0 on a PAL Amiga 500 (OCS, Kickstart 1.3, 512 KB chip and 512 KB slow RAM). The show starts about nine seconds after
power-on and runs 63 bars (2:01). The disk uses 625,664 of 901,120 bytes. The review video `media/origami.mp4` is local (gitignored).

## Running order

One bar is 96 fields (125 BPM). Times count from the first field.

| Bar | Time | Scene | Pictures a second |
|---|---|---|---|
| 0 | 0:00 | strips of paper fold into the title | 25 |
| 3 | 0:06 | a square folds into a crane | 50 |
| 11 | 0:21 | the village | 25 |
| 23 | 0:44 | the sea, a boat, a whale | 50 |
| 33 | 1:03 | a Miura fold opens and closes | 25 |
| 38 | 1:13 | a ring of paper turns inside out | 50 |
| 45 | 1:26 | the crane unfolds | 50 |
| 48 | 1:32 | LATENT, pressed into the paper | |
| 54 | 1:44 | credits | |

Between the scenes a page turns. While paper covers the whole screen, the pictures change 25 times a second everywhere.

## The tricks

- **The folding is real.** The crane comes from its actual crease pattern, and a solver on the PC folds the sheet without stretching a
  single triangle until it stands there. The red side and the white side are two sides of the same paper.
- **The Amiga does not calculate 3D.** For every picture a PC worked out which piece of every face is visible. What remains is a flat map:
  edges, each with the difference between the colours to its left and right. The blitter draws those edges into three bitplanes and one
  fill makes all the areas at once, however many faces there are. No area is painted twice.
- **The stream.** Corners keep their names from picture to picture, so a corner usually costs one byte: how its speed changed.
  All the vector scenes together, 3,544 pictures, are 405 KB, read from the disk while they play.
- **Dither for nothing.** A fourth bitplane holds a fixed checkerboard that is never redrawn. It turns each of the eight colours into a pair of
  neighbouring shades, so every area is a mix of two of the Amiga's 4,096 colours. The Copper changes the pair behind the paper on each line:
  the skies, tables and water are dithered gradients, and the shadows on them are too.
- **The water** is the upper picture shown again upside down, with a darker palette and a ripple on each line. It costs no drawing.
- **The logo** and the credits are still pictures in which a colour is a direction of the paper. Only the 16 colours change, and the light moves.

![A paper whale](media/hero_sea.png)

## Checks

Everything here comes from the published ADF, played to the end in LatentCap (vAmiga core, OCS Agnus) and in
WinUAE 6.0.3 (A500, Kickstart 1.3), December 2026.

- No late pictures and no disk retries in the whole show, in both emulators. Busiest picture in CIA ticks. A field has 14,188;
  a picture that stays for two fields has 28,376, and three screens absorb single peaks:

  | | title | fold | village | sea | Miura | ring | unfold |
  |---|---|---|---|---|---|---|---|
  | time for one picture | 28,376 | 14,188 | 28,376 | 14,188 | 28,376 | 14,188 | 14,188 |
  | LatentCap, busiest | 20,107 | 16,728 | 27,214 | 17,273 | 21,290 | 19,352 | 19,196 |
  | LatentCap, mean | 10,640 | 8,688 | 21,648 | 10,944 | 17,712 | 11,088 | 8,576 |
  | WinUAE, busiest | 19,595 | 16,733 | 27,199 | 17,273 | 21,104 | 19,347 | 19,196 |

- The stream's buffer never held less than 19 KB before the end of the file.
- It also runs to the end with KickSlopStart in place of Kickstart, with no late pictures and no disk retries.
- No flash in the video. `audio_analyze.py --check` passes.
- Every filled picture was compared with the true one on the PC (`tools/accept.py`). What differs are hairlines, one pixel wide, on
  faces seen almost edge-on; some of them flicker for a picture or two, mostly in the village.
- **Not tested**: real hardware, and machines with other memory layouts.

## Build

Needs the shared tools, plus Python with NumPy, SciPy and Pillow. [plan.md](source/plan.md) has the order of the generators.

```powershell
python show.py                          # in 10_origami/source, after the generators
node tools/build.mjs 10_origami --release
```

## Credits

Code, folding, pictures and music ("One Sheet"): Claude Opus 5.6 in Claude Code, for Latent. The crane, the Miura fold and the ring
are well-known paper folds. Latent boot and MFM loader, LZ4-style packing after Yann Collet, amiga-debug by Bartman / Abyss, vAmiga by
Dirk W. Hoffmann under LatentCap. Precomputed vector movies drawn as edges and filled by the blitter have a long history in the demo scene.
