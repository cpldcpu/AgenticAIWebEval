# OUTSIDE — plan

**Sentence:** the BASIC cursor grows legs and finds out that the border is not the end of the world.

The demo starts on the screen the viewer already has: READY., RUN, a blinking cursor. The frame around it is a wall. It gives way three
times, each time harder: the floor, the ceiling, the sides. Each opening brings the music a register it did not have before:
the floor the bass, the ceiling the high voice, the sides everything. Outside, its world is one lit window among many.

## One raster program for everything

`tools/beam.py` compiles one program that runs on lines 15 to 277 of every frame, in two variants (extended colour mode for the BASIC
window, multicolour for the landscape). It opens the side border on every line, or keeps it shut: the difference is one opcode per
line (`stx $d016` or `sty $d016`), so the door is made by patching.

- **The window** is in extended colour mode: codes 64-127 have `$D022` (blue) behind them. `$D021` is therefore free, and is the world outside.
- **The walls move** because the opened border shows `$D021`, which starts as light blue and changes line by line: the floor falls, the ceiling flies up.
- **Sprites:** 3 and 5 stand in the side borders on all lines, without a gap. Sprite 4, the cursor, lies between them in the fetch
  order, so it can be anywhere without changing the timing. 6 is the moon, the far hill on the right and grass, 1 and 2 are stars and grass.
- **The way back:** the window is a rectangle of blue cells in the multicolour screen and shrinks to one cell on the hill.

All other work (music, cursor, script) has the 47 lines without raster code.

## Storyboard

4/4, 1 bar = 16 rows x 6 frames = 96 frames = 1.92 s.

| Bars | What | Music |
|---|---|---|
| 0-3 | the real screen, the cursor blinks; it opens its eyes, stands up, falls to the floor | blips |
| 4-11 | walks, types behind itself, runs into the right and the left wall | one voice |
| 12-15 | jumps on the floor | knocks |
| 16-25 | the floor falls; the shore of a lake | + bass |
| 26-33 | back in; types itself a staircase | |
| 34-41 | the ceiling flies up; moon and stars | + high voice |
| 42-45 | pushes the right wall; a door of a few lines | |
| 46-52 | the sides open; it walks out and looks at its window from outside | + drums, everything |
| 53-56 | the window moves away, the landscape comes out behind it | |
| 58-75 | other windows light up on the hills, one per note; dawn; all of them blink together | |
| 76-79 | end | |
