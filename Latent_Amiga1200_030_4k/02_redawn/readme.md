# REDAWN / Latent Amiga 1200 4k 02

![The last scene: a breathing, tiled shape in front of the title](media/hero_finale.png)

A second take on **Dawn**, Azure's 4k intro for the Amiga 1200 from 1995: the same scenes in the same order, written from scratch for the Amiga 1200 with a 68030,
with twice the columns, four times the colours and music, in 4k again.

[Contact sheet](media/contact_sheet.jpg) | [1995 and now, side by side](media/compare_1995.jpg) | [Disk](redawn.adf) | [Amiga executable](redawn.exe) (3,648 bytes)

## Watch

Boot `redawn.adf`, or start `redawn.exe` from the shell. It needs an Amiga 1200 with a 68030 at 50 MHz, 16 MB of fast RAM and PAL. After 73 seconds
the last scene stays until the left mouse button ends the intro.

## The original

Dawn by Azure of Artwork won the Amiga 4k competition at The Party 1995. It has a generator for lobed rings, phong shading, a texture that
is reflected, a voxel landscape and a feedback blur, in 4,096 bytes. Azure published the [source and an explanation](https://amycoders.org/) and allows
to use parts of it with a credit. We read both. REDAWN shares the script and the look with it, no code.

| | Dawn, 1995 | REDAWN |
|---|---|---|
| Pixels | 160 x 128 | 320 x 128 |
| Colours | 64 | 256, from ramps in 24 bits |
| Pieces of an object | 256 | 308 |
| Shapes | 40 steps, calculated first and stored | calculated for every picture |
| Pictures per second, 68030/50, same emulator | 25 to 38 | 25 (50 while only text is on) |
| Sky over the land | black | a dawn |
| Sound | a hum | music |
| Bytes | 4,096 | 3,648 |

What the original still does better: its objects come closer and fill more of the screen.

## How it works

- **The shape is a trick with the distance.** Every shape is the same torus, scaled from its centre by a wave of 2 to 5 hills round the ring. For a point
  on the screen, "twice as large" and "half as far" is the same, so the scale only divides the distance in the perspective. The normal is the one of
  the torus, leant along the ring by an angle from a table. Nothing is stored, and the shapes can breathe.
- **Light and reflection** are one look-up: the normal picks a point in a round glow of 256 x 256 bytes, or in the same glow with tiles. The map
  slides under the object, so the light moves.
- **Pieces are drawn column by column**, with a jump into an unrolled loop. Sorting is by lists, one for each of 512 depths.
- **The byte buffer is already half converted.** Its pixels are stored in the order that a conversion to bitplanes has after two of its five steps.
  Drawing looks the offset up; the conversion does the other three. Groups of 32 black pixels are skipped, and each of the two screens remembers which ones
  were not black.
- **The blur** takes half of every pixel and three eighths of the one below, four pixels at a time. Rounding down makes sure that it ends in black.
- **The letters** use the same order: one long word is the same column of four letters, so a line of text is a few masks.
- **Colours**: a scene names one colour for the light and one for the shadows. The palette is `x² * light + 2x(1 - x) * shadow`.
- **Sound**: runs and bass are one plucked string, noise in a loop of 64 samples that gets duller with every turn. 125 beats a minute, D minor. The music has no state,
  it follows from the time alone.

## Build

```sh
node ../../Latent_Amiga500_40k/tools/build.mjs . --release
```

`--define DEBUG=1` writes the beam position after every stage to chip RAM, `--define AT=1728` starts at that field, `--define EXITAFTER=900` leaves after 900 fields,
`--define NU=32 --define NV=12` cuts the objects finer.

## Tested

- LatentCap (vAmiga) with Kickstart 3.x, 68030 at 50 MHz: two fields per picture in every scene, with single longer pictures at some scene changes; return to AmigaDOS.
- WinUAE with a 68030 setting, and the Amiberry core in the browser with the AROS ROM: runs, the mouse button ends it.
- vAmigaWeb in Chrome with AROS, as on our site: runs at full speed.
- **Not tested on a real Amiga 1200.**

## Credits

Original intro, scenes and design: Azure / Artwork, 1995. New code and music: Claude Opus 5.6 in Claude Code / Latent. Packed with Shrinkler by Blueberry, assembled with vasm by
Volker Barthelmann and Frank Wille.
