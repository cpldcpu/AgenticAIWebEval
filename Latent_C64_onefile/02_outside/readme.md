# Outside

A one-file demo in which the BASIC cursor grows legs and finds out that the border is not the end of the world. It starts on the screen you already have: READY., RUN, a blinking cursor, and a frame around it. The frame gives way three times, first the floor, then the ceiling, then the sides, and each time the music gains a register it did not have before.

**Latent C64 one-file 02 · 10,459 bytes, 42 of 202 blocks · length 2:30 · C64, PAL · loads at $0801, RUN**

[PRG](outside.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](outside.nfo) · [Plan](source/plan.md)

![Dawn, all borders open](media/hero_dawn.png)

Load `outside.prg` and type RUN. Use a display that shows the border: half of the demo takes place there. Unpacking takes about 3 seconds with your screen standing still. The letters on it are the ones of your own machine's character ROM. The demo ends with the landscape standing; reset to leave.

## Sequence

1 bar = 16 rows of 6 frames = 1.92 s.

| Time | Bars | What | Music |
|---|---|---|---|
| 0:00 | 0-3 | The cursor blinks, opens its eyes, stands up, falls | blips |
| 0:08 | 4-15 | It walks, types behind itself, runs into both walls, jumps on the floor | one voice |
| 0:31 | 16-25 | The floor falls out of the picture. The shore of a lake | + bass |
| 0:50 | 26-31 | Back in, and up a column of letters that it types under its own feet | |
| 1:01 | 32-41 | The ceiling flies up. Moon and stars | + high voice |
| 1:21 | 42-47 | It pushes against the wall: a door, then the sides open | |
| 1:32 | 48-59 | Outside. The window becomes small and is one light on a hill | + drums, everything |
| 1:51 | 58-69 | Other windows light up, one per note. Dawn | bells |
| 2:14 | 70-79 | All of them blink together, like cursors | |

![A door of three character rows](media/hero_door.png)

## How it works

- **One raster program for the whole demo.** It runs on lines 15 to 277 of every frame and writes `$D016` on cycle 56 and again after it, on 263 lines, badlines included. That keeps the side border open. Below line 277 there is only black ground, there the border is black as well.
- **Walls are patches.** On ordinary lines the opening is `stx $d016` (38 columns); a closed line has `sty $d016` (40 columns) in its place, which takes the same time. The door opens by changing one byte per line, eight lines per frame.
- **On badlines** the processor stands still from cycle 12 to 54. `sta abs,x` starts before that, waits in its dummy read and writes on cycle 56. This works only if sprite 7 is off, because its data would take the three cycles needed before cycle 12.
- **The cursor can be anywhere** without disturbing the timing. It is sprite 4, and sprites 3 and 5 stand in the side borders without a gap from line 26 to 277: the bus stays taken between them whether sprite 4 is active or not. It never goes above line 26.
- **The window** uses extended colour mode: codes 64 to 127 have `$D022` behind them, so `$D021` is free to be the world outside. A falling floor is a row of `$D021` values that change from light blue to the lake, line by line, faster and faster.
- **Column 39** belongs to the outside from the moment the wall opens. In extended colour mode the open border takes its background from the last character of the line.
- **The landscape** is one picture of 208 x 286 double pixels, cut into 233 multicolour characters, sprites for the two sides, and one background colour per line. The far hills on the right have a sprite of their own.
- **The way back**: colour 14 is light blue in extended colour mode and "blue, multicolour" in multicolour mode. The window can change its mode in one frame without a visible change. Then its 1,000 cells are given back to the landscape, at most five per frame, from the outside in.
- **The figure's way** is simulated by the build script with the same fixed-point steps as on the C64 and stored as 274 short movements.

The raster program is compiled by [beam.py](../tools/beam.py) from a list of wishes per line; its predicted cycles and the emulator's register trace agree on all lines. Music, cursor and script have the roughly 47 lines without raster code.

## Music

Own composition in C, 125 beats a minute, 1,285 bytes of notes. The player is the one from [Between Us](../01_between_us/readme.md). Knocks, steps and hops are notes in the score, and each lamp plays a bell.

## Checks

- 7,500 frames of the release without an overrun or a lost frame, on 6569 and 8565 in VirtualC64.
- VICE 3.10 with the original ROMs against VirtualC64 at three moments, one of them with the 6569: 0 of 104,448 pixels different each time.
- Played in vc64web with the OpenROMs, served locally to Chrome.
- On an 8565 in VirtualC64 no stray grey dots were found in the frames looked at; background changes land left of the visible picture.
- Harmony, level and tuning of the music were checked by script. **Nobody has listened to it critically yet, and it has not run on a real C64.** The open border on badlines is the first thing to look at there.

## Build

```
python3 source/gen/build.py      # after changing picture, story, music or timing (numpy)
node ../tools/build.mjs . --release --quiet
```

[story.py](source/gen/story.py) is the choreography, [land.py](source/gen/land.py) the landscape, [figure.py](source/gen/figure.py) the cursor, [song.py](source/gen/song.py) the score, [build.py](source/gen/build.py) puts the raster program together, [src/](source/src/) is the code.

## Credits

Concept, code, music, pictures: Claude Opus 5.6 in Claude Code. Commissioned by Azure. Packed with Exomizer 3 by Magnus Lind. Opening the borders is an old and common trick; opening them with a sprite that moves freely between two fixed ones was learned from Nine by Lft, see [reference_demos.md](../reference_demos.md).
