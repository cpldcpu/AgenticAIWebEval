# FLYBACK

A ride on the electron beam of your television. It starts as a single line that you can follow with your eyes, gets faster until the picture is white, and then we fly along with it: over the circuit board, through the gun, the neck of the tube, the coils and the shadow mask, onto the glass. At the end we see the living room from outside, and somebody switches off.

**Latent C64 trackmo 01 · 118 of 643 sectors · length 3:00, then the cat stays · Commodore 64, PAL, 1541 · `LOAD"*",8,1` and `RUN`**

[Disk image](flyback.d64) · [Contact sheet](media/contact_sheet.jpg) · [Credits](flyback.nfo) · [Plan](source/plan.md)

![The neck of the tube](media/hero_neck.png)

| The slow beam | The circuit board |
|---|---|
| ![](media/hero_beam.png) | ![](media/hero_board.png) |

| The gun | The coils |
|---|---|
| ![](media/hero_gun.png) | ![](media/hero_rubber.png) |

| The shadow mask | Raster lines in relief |
|---|---|
| ![](media/hero_mask.png) | ![](media/hero_lines.png) |

## Sequence

A bar has 160 frames, 3.2 s. The first part has no music, only the sound of the beam itself.

| Time after RUN | Bars | What | New pictures per second |
|---|---|---|---|
| 0:06 | | The slow beam | 50 |
| 0:17 | 0-4 | Title | 50 |
| 0:30 | 4-14 | Flight over the circuit board | 50 |
| 1:01 | 14-18 | The cathode heats up | |
| 1:14 | 18-20 | The gun | 25 |
| 1:21 | 20-24 | The neck | 25; 16.7 for a few seconds under the caption |
| 1:33 | 24-30 | The coils | 25 |
| 1:53 | 30-33 | The shadow mask | 25 |
| 2:02 | 33-36 | Red, green, blue | |
| 2:12 | 36-44 | Raster lines that leave their place | 25 |
| 2:37 | 44-51 | The living room, with the credits | |
| 3:00 | 51-54 | Off | |

## How it works

**The slow beam.** The display is off, so the whole television picture, border included, has one colour that can change on every line. Thick lines are drawn one after the other and fade like phosphor. They get thinner and faster until they are an even glow. The sound is a sawtooth with the frequency of the lines.

**The coils.** A real tube has two coils, one for sideways and one for up and down, and their fields add up. The gun, the neck, the bars, the rubber and the shadow mask are one routine that does the same: `colour = P(h[x] + v[y])`.

- All 192 raster lines are badlines, and each shows the first line of a character row. `$D018` chooses one of 8 screens and 8 character sets: that is `v`. The character codes on the screens are `h`. A second group of 8 screens is the hidden picture.
- 20 cycles are left on each line. Writing `$D018`, `$D011` and `$D021` fills them.
- For a new picture the C64 calculates 320 codes and 192 values. Rays are `log x - log y`. The neck is `x² + y²`, a real circle, and its rings move because three colours take turns. The mask is `cos x + cos y`.

**The circuit board** is a prepared picture in perspective whose bars take turns in three colours. The components are sprites in eight sizes, placed by their distance, sorted by height and shared out to the eight sprites of the VIC.

**The raster lines** are 12 lines of 40 pieces. The height of every point is calculated: waves, plus a relief with letters, or a hill that follows a magnet.

**The living room** is one hires picture. Its cells do not hold colours but two of four light levels. The colours come from the light of the television, so when the credits change, the new light spreads from the tube into the corners of the room.

![The living room](media/hero_room.png)

## What was there before

Raster bars that turn are in Uncensored by Booze Design (2014), full-screen 3D without a picture buffer in many demos. We found no slow beam with afterglow and no routine that makes these five pictures from one sum. That is the result of a search on the web, not a proof.

## Music

E minor, 75 beats per minute, 54 bars, three voices with the player of [Between Us](../../Latent_C64_onefile/01_between_us/readme.md), extended by patterns and jumps. It is composed as text by [song.py](source/song/song.py).

## Checks

- The whole disk runs in LatentCap64 (VirtualC64) with original ROMs and an emulated 1541, from `LOAD` to the cat. Every part starts on its bar.
- VICE shows the same scenes without a fault, looked at by eye: ten pictures of the release, five with the old chips (6569, 6581) and five with the new ones, and 25 of builds shortly before.
- In 76 traced frames of the five coil scenes the first write is on the same cycle.
- In 220 traced frames of the flight every sprite is used again only after its last line.
- The loader: 0 errors in 164,608 bytes, see the [section's readme](../readme.md#the-loader).
- At most 22 % of the picture flashes more than three times within a second, in the neck.
- The notes were checked by script: key, level, no clipping.
- **Not checked: a real C64, a real drive, and the music by ear.**

## Known limits

- The paths of the camera, the curves' parameters and the slow beam's times are calculated beforehand. The ground, the components, the filament and the room are prepared pictures; the coils and the raster lines are calculated live.
- Columns of the coil scenes are 8 dots wide, softened by a pattern. That is visible at the core of the neck.
- Only a 1541 or an exact copy of it works, as drive 8. No fast-load cartridges, no SD2IEC.
- On an 8565 the beam's lines have small grey dots where their colour changes.
- PAL only.

## Build

```
bash source/make.sh --release
```

## Credits

Concept, code, music, pictures: Claude Opus 5.6. Harness: Claude Code. Commissioned by Azure. Exomizer by Magnus Lind, cc65 by its authors, VirtualC64 by Dirk W. Hoffmann, VICE by the VICE team.

No image model was used.
