# Rictus

Three masks made of rubber: one laughs, one weeps, one roars. They are stretched, squashed, bent and shaken 50 times per second, and between them stand twisted columns. With sampled drums and a voice.

**Latent Plus/4 one-file 04 · 30,868 bytes, 122 blocks · length 2:26, then the logo stays and the last part of the music repeats · Plus/4, PAL, 64 KB · RUN**

[PRG](rictus.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](rictus.nfo) · [Plan](source/plan.md)

![The laughing mask](media/hero_grin.png)

| The name | The weeping one |
|---|---|
| ![](media/hero_title.png) | ![](media/hero_weep.png) |

| The roaring one | A column |
|---|---|
| ![](media/hero_rage.png) | ![](media/hero_column.png) |

| A pillar | The logo |
|---|---|
| ![](media/hero_pillar.png) | ![](media/hero_logo.png) |

## Rubber

A picture has 160 lines of 160 dots, with two colours of its own in every cell of 4 x 4 dots, one shared colour, and black. The program never moves a byte of it. For every raster line it decides which line of the picture is shown there, and the colours follow.

- **Which line.** The TED counts the lines of a character row in `$FF1F`. The program writes that counter twice in each raster line: once at the right edge, where the chip decides whether the next row begins, and once just before the line is drawn. So a line can come again, be left out, or wait.
- **Which colours.** When the picture enters a new half row, the vertical scroll makes the chip fetch new colours at that moment, wherever it is on the screen. That costs most of two raster lines.
- **How it bends.** Two curves are added for every line: a size, a mouth or a drum, and a wave. The sum is made anew in every frame. A third curve shifts the lines sideways by 0 to 7 dots.
- **Limits.** The picture can only go down, never back up, so there is no mirror image and no real roll. New colours need three lines, so strongly squeezed places tear in single lines. Up to 6 rows can be skipped above the picture.

## Columns

The column is only one line high. The memory holds that line for 40 angles, a quarter turn, in five bitmaps of eight lines each. Every raster line picks its angle through the bitmap address and the line counter. The highlights get a new colour on every line, so the stripes run down the surface. While a column turns, the next picture is unpacked. Before it, a picture is stretched until one line fills the window; the column begins as straight bars too.

## Samples

Kick, snare and two laughing syllables are computed by our own program, 7.8 kHz, nine levels, 156 values per frame. There is no timer for them. The routine that draws the rubber writes one value on every second line, and the calculations after it write one on every second line as well, looked up by raster line. The TED mutes its two voices while a sample runs.

## Timeline

| Bar | Time | |
|---|---|---|
| 0 | 0:03 | darkness, bars of light: one line of the mask over the whole window |
| 2 | 0:07 | the laughing mask |
| 16 | 0:33 | a column |
| 22 | 0:45 | the name |
| 30 | 1:00 | a square pillar |
| 36 | 1:12 | the weeping mask |
| 48 | 1:35 | the pillar, wound tighter |
| 54 | 1:47 | the roaring mask |
| 68 | 2:14 | the pillar, faster |
| 74 | 2:25 | the logo, credits; the music repeats from bar 76 |

One bar is 96 frames, 1.9 seconds.

## Memory

| | |
|---|---|
| `$0300-$05FF` | per raster line: line counter, colour map, sideways shift |
| `$0600-$0DFF` | tables, made at the start |
| `$1001-$1FFF` | interrupt, the two drawing routines, depacker, the pillar, packed |
| `$2140-$4FE8` | the picture |
| `$2000`, `$6000`, `$8000`, `$A000`, `$C000` | 320 bytes each: the column |
| `$5028-$FC8B` | script, music, curves, samples, four packed pictures |

Unpacked, the demo fills nearly all of the memory; that is why the file is smaller than allowed.

## Music

125 beats per minute, D minor, a crooked fairground. The player comes from [Riptide](../03_riptide/readme.md), the song is new.

## Checks

- 9,560 frames of the released file without a late one, across the point where the show repeats.
- Apart from the dark opening, every frame differs from the one before.
- 122 captured pictures compared with the plan, line by line: usually 153 to 160 of 160 lines are exactly the planned ones. The others are lines where new colours are being fetched.
- The columns: 49 captured pictures, all lines at the planned angle.
- All scenes are also right in VICE 3.8. In the core of [yapeSDL](https://github.com/calmopyrin/yapesdl), 24 pictures across the whole show match those of plus4emu in at least 99.8 % of the dots.
- Audio: no clipping.
- **Not tested on a real Plus/4.** The writes to the line counter matter most there.
- The music and the samples were only measured while we made them, not judged by ear.

## Credits

Concept, code, music, samples: Claude Opus 5.6 in Claude Code. The masks and both logos are pictures by GPT Image, converted by our own program; the prompts are in [source/art](source/art/). Made on the TED core of [plus4emu](https://github.com/istvan-v/plus4emu) by Istvan Varga, packed with [Exomizer](https://bitbucket.org/magli143/exomizer) 3 by Magnus Lind, assembled with [cc65](https://cc65.github.io/). None of the tricks is new: stretching pictures line by line, twisted bars made of ready-made lines and samples through the volume register are all known from other demos.

## Build

```
bash source/make.sh --release          # pictures, columns, curves, samples, choreography, song, program
```

Needs Python with numpy, scipy and Pillow. `PYTHON` names the Python to use, `EXOMIZER` the packer. `ART=0` keeps the converted pictures.
