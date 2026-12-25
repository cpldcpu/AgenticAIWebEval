# PILOT TONE

The red and cyan stripes that every Spectrum shows while it loads a tape leave the border and become the material of everything in 3D: a cylinder, a cube, a twisting tower, a ribbon, a ring, a tunnel. When the data comes, the stripes turn blue and yellow, lie down as the ground of a landscape, and draw a cassette. At the end they go back to where they came from.

**Latent Spectrum 128 one-file 03 · 23,773 bytes · length 2:40 · Sinclair ZX Spectrum 128, PAL · Tape Loader**

[TAP](pilottone.tap) · [Contact sheet](media/contact_sheet.jpg) · [Credits](pilottone.nfo) · [Plan](source/plan.md)

![The cube made of stripes](media/hero_cube.png)

Choose Tape Loader in the menu of the 128. A real tape takes about three minutes. The loading picture is made of red and cyan stripes too, and the demo begins with them. It ends with a still picture; reset to leave.

## Sequence

A bar has 96 frames, 1.92 s.

| Time | Bars | What | New pictures per second |
|---|---|---|---|
| 0:00 | 0-4 | The stripes fill picture and border. The title is cut out of them. The border closes again. | 50 |
| 0:08 | 4-7 | The band gets narrower and rolls up. | 50 |
| 0:13 | 7-11 | Cylinder, with its end | 12.5, live |
| 0:21 | 11-12 | It flattens into a square. | 50 |
| 0:23 | 12-20 | The square is the front of a cube. | 16.7, live |
| 0:38 | 20-28 | Tower that twists | 16.7, live |
| 0:54 | 28-36 | Ribbon | 16.7, live |
| 1:09 | 36-42 | Ring | 12.5, live |
| 1:21 | 42-50 | Tunnel | 12.5, live |
| 1:36 | 50-54 | Data: blue and yellow, long and short stripes, first in the border. They lie down. | 50 |
| 1:44 | 54-62 | Flight over hills | 16.7, live |
| 1:59 | 62-70 | Cassette | 12.5, live |
| 2:14 | 70-74 | The cube again | 16.7, live |
| 2:22 | 74-78 | It opens into the band. | 50 |
| 2:30 | 78-83 | The border opens, the names appear, the stripes slow down and stop. | 50 |

![The tower](media/hero_tower.png)

## How it works

**The stripes** in the opening, the data part, the changes and the ending are not drawn. One screen of the 128 is all red, the other all cyan. On every line the program chooses a screen, and in the opening also a border colour, with the same byte: `$12` is red for the border and screen 5 for the paging port, `$1D` is cyan and screen 7. Where both screens have no dots there is black, and that makes the outlines and the letters.

**The solids** are calculated on the Z80 for every picture: rotation, perspective, stripes, colours.

- Every edge of a stripe is one dot per column in a buffer of 256 x 128. Adding up the dots with XOR from top to bottom fills the stripes, so a filled surface costs no more than its edges and one pass over the buffer.
- A cell of the Spectrum has two colours, and here there are three: red, cyan and black. Inside the outline a cell has red paper and cyan ink. On the outline a whole cell is red or cyan, whichever covers more of its two middle lines, on black. The outline itself is exact to the dot.
- Faces that point away are left out. A row of hills only draws what is above all rows in front of it.
- The tower is a square bar that is twisted. Every line is a copy of one of 64 prepared rows, chosen by the angle at that height.

**Between lines and solids** there is no cut. A film ends in the shape in which the solid begins, and the solid's first picture is drawn on the screen where only the lines of the other colour are being shown.

**The films** for the changes were calculated beforehand: 836 pictures of 32 bytes, with the lengths of the stripes and a few changes of the outline. For the parts that fill the whole television picture there is no time left for the music player. There the 11 registers of the sound chip come from a recording, 16 bytes per frame together with the position of the stripes.

![Hills made of data](media/hero_hills.png)

## Music

C sharp minor, 125 beats per minute, 83 bars, with the player of CLASH: 3,700 bytes of notes and instruments. It uses one long tone and short patterns, like the pilot tone and the data after it. It is composed as a list of notes by [song.py](source/song/song.py).

## Checks

- **Every frame of the release was compared with the calculated picture, dot for dot:** 8,099 in a row in LatentCapZX, from the start to after the end. 8,048 are the same. The other 51 differ by at most 98 dots: just before and just after the cylinder and just before the cube, where film and solid do not have quite the same corners.
- **No picture of a solid comes late** within its scene; the program counts late pictures itself.
- JSSpeccy 3 shows the same in 128 frames from 32 places, picture and border.
- The registers of the sound chip are the same as in one uninterrupted run of the music, so there is no gap at any change between player and recording. Tuning, level and clipping were checked by script.
- At most 5.1 % of the picture flashes more than three times within a second.
- **Not checked: a real Spectrum, and the music by ear.** The colours of the border and the screens are switched beside the picture. A machine with other timing would show steps there.

## Known limits

- Solids run at 12.5 or 16.7 pictures per second, not 25. The cylinder needs up to 254,000 cycles for one picture, the cube 194,000; a frame has 70,908.
- Everything live except the tower has a window of 128 lines. Cube, ring and cassette are at most about 128 dots wide as well, so half of the screen stays black around them.
- Where a stripe ends on the outline, its colour changes in steps of 8 dots.
- The hills are seven rows of 16 pieces. In the distance single pieces are only a few dots high.
- Made for the timing of the 128 and the grey +2. On a +2A, a +3 or a clone the full-width stripes are at the wrong place.

![Tunnel](media/hero_tunnel.png)

## Build

```
python3 source/gen/tables.py     # points, sine, order of drawing (numpy)
python3 source/song/song.py      # notes
python3 source/gen/records.py    # films and recordings, after the two others
node ../tools/build.mjs . --release
```

The first three are only needed after a change; their output is in the repository.

## Credits

Concept, code, music, pictures: Claude Opus 5.6. Harness: Claude Code. Commissioned by Azure. ZX0 and its unpacker by Einar Saukas and introspec, sjasmplus by its authors, SpectREM by Mike Daley, JSSpeccy 3 by Matt Westcott.

No image model was used.
