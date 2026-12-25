# Carousel

A music box with five small worlds. Each stands on a turntable in the dark: a chapel in the snow, a lighthouse in a storm, a city in the rain, a forest and its four seasons, and a desk with a Plus/4 whose monitor shows this demo. While the table stands still and a lantern goes round it, the disk brings the next world.

**Latent Plus/4 trackmo 02 · one disk side, 1541 or 1551 · length 2:35, then the end card stays · Plus/4, PAL, 64 KB · `LOAD"*",8,1` and `RUN`**

[Disk image](carousel.d64) · [Contact sheet](media/contact_sheet.jpg) · [Credits](carousel.nfo)

![The title](media/hero_title.png)

| Chapel | Lighthouse |
|---|---|
| ![](media/hero_chapel.png) | ![](media/hero_lighthouse.png) |

| Lightning | City |
|---|---|
| ![](media/hero_storm.png) | ![](media/hero_city.png) |

| Winter | Spring |
|---|---|
| ![](media/hero_winter.png) | ![](media/hero_spring.png) |

| Summer | Autumn |
|---|---|
| ![](media/hero_summer.png) | ![](media/hero_autumn.png) |

| Desk | Into the monitor |
|---|---|
| ![](media/hero_desk.png) | ![](media/hero_flight.png) |

## The worlds

Times are with a 1541, counted from the first picture.

| Time | World | |
|---|---|---|
| 0:00 | **Title** | A lantern passes the letters. |
| 0:19 | **Chapel** | From night to day and back, in the snow. |
| 0:47 | **Lighthouse** | Rain, lightning, thunder. |
| 1:16 | **City** | Windows and the sign on the roof change all the time. |
| 1:45 | **Forest** | Winter, spring, summer, autumn, winter in three turns. |
| 2:09 | **Desk** | The monitor shows the title. |
| 2:30 | **Flight** | Into the monitor. Its picture is, dot for dot, the end card. |

## How it is done

**The shapes are ready-made, the light is not.** A world is stored as 25 pictures of 320 x 200 dots, one for each step of 7.5 degrees through half a turn. A cell of 8 x 8 dots does not hold colours but the numbers of the one or two faces in it. For every picture the program computes the colour of each face from its direction and the light's, about 30 faces, and only then colours the cells. So the sun can rise, and a lantern can go round, over the same stored picture.

- **Half of the turn is free.** Most worlds are mirror-symmetric. The other half of the turn is the stored pictures from right to left. Each of the 256 patterns has its mirror image 256 places further on, so this costs no time.
- **Nothing has to be erased.** In a cell with one face both colours are the same, and what the bitmap holds there does not matter.
- **Hires bitmap mode, two colours per cell.** The models have few and large faces, so most cells need no more. Where three faces meet in a cell, small dents remain.
- **12.5 pictures per second.** One picture takes a little more than three frames of computing; the flight falls to 10 in places.

**Loading without a pause.** While the table stands still, only one of the 25 pictures is needed. For it the program lays out lists that say in which cells each pair of faces appears; then changing the light means writing only the cells whose colour changes, usually 40 to 90. The next world is unpacked over the other pictures meanwhile, in 6 to 14 seconds. Between two worlds it is dark for about half a second.

**The weather** falls only in cells that no picture of the world uses, so it is always behind the table.

**The music** is one waltz and variations of it, with a new song block for each world. The TED has one volume for both voices; here it is the decay of the music box.

## The disk

Eight pieces, one for each world, title and end card, 102,400 bytes with the filling of the last sector: 400 of 643 sectors, and a starter of 5,233 bytes. The [loader](../readme.md#the-loader) is the section's.

| Memory | |
|---|---|
| `$0002-$007B` | loader, unpacker, player |
| `$0120-$01BB` | debug block, weather |
| `$0200-$07FF` | loader's buffer, tables |
| `$0800-$0FFF` | colours of picture 0 |
| `$1000-$1739` | player |
| `$173A-$1FFF` | the world: faces, pairs, light |
| `$2000-$3F3F`, `$4000-$5F3F` | two bitmaps; the hidden one holds the lists while the table stands still |
| `$6000-$67FF` | colours of picture 1 |
| `$6800-$70FF` | the unrolled loop for a row of cells |
| `$7100-$F3FF` | patterns, pictures and, at the end, the next world's tables and song |
| `$F400-$FCFF` | unpacker, music, weather, song and script |

## Checks

- `source/check.py` computes every picture a second time and compares: 9,308 frames of the whole show, no wrong dot in the worlds. The weather is not compared, only counted.
- The whole show with the original ROMs in plus4emu's core, started with `LOAD` and `RUN`: with a 1541-II and with a 1551.
- VICE's xplus4, original ROMs: thirteen pictures across the show. Ten are the same as our own in every dot, with one palette for all of them; three were taken in the middle of a frame and are two pictures of ours, one above and one below a line.
- The website's player in Chrome shows the same as the capture tool in 61 of 61 frames across the show, nine or ten frames later.
- **Not tested on a real Plus/4.**
- The music was only measured, not judged by ear.

## Credits

Concept, models, code, music: Claude Opus 5.6 in Claude Code. Prompts: Azure. The idea to store a world as ready-made directions comes from [BX3D](https://www.bxfoundry.com/bx3d/), Benj Edwards' engine for the NES; nothing of it is used here. Loader and drive programs: the section's, made for [Gallery](../01_gallery/readme.md). Made on the core of [plus4emu](https://github.com/istvan-v/plus4emu) by Istvan Varga, checked with [VICE](https://vice-emu.sourceforge.io/), packed with [Exomizer](https://bitbucket.org/magli143/exomizer) 3 by Magnus Lind, assembled with [cc65](https://cc65.github.io/).

## Build

```
bash source/make.sh --release          # worlds, player, disk
python source/check.py 9500            # plays the disk and compares every frame
```

Needs the tools of the [one-file section](../../Latent_Plus4_onefile/tools/readme.md) and Python with numpy, scipy and Pillow. A build in an empty copy of the folder gives exactly this disk.

| File | |
|---|---|
| `scenes.py`, `geo.py` | the models, the renderer |
| `lights.py` | the light of each world, 28 steps |
| `show.py` | scripts and songs |
| `convert.py` | a world as data for the Plus/4 |
| `main.s` | the player |
