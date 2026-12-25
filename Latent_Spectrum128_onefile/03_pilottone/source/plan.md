# PILOT TONE: plan

**Idea:** the red and cyan stripes of a loading tape leave the border and become the material of everything in 3D. The blue and yellow stripes of the data are the second half.

## Rules for this demo

- Nothing appears that does not come from the stripes: every shape is filled with them or with the two colours.
- Between two parts there is a movement, not a cut. Two exceptions: between the tunnel and the data the picture is black for 0.2 s, and small objects grow out of a point and shrink back into it.
- Two colours and black. Red and cyan are the pilot tone, blue and yellow the data, as in the real loader.
- Little text: the title, and the names at the end.

## Bars and picture rates

A bar has 96 frames. A picture takes 3 frames (16.7 per second) or 4 (12.5), so both end with the bar.

| Bars | Scene | Kind | Frames per picture | Most cycles for a picture |
|---|---|---|---|---|
| 0-4 | opening, title | lines and recording | 1 | |
| 4-7 | band rolls up | film1, 288 pictures | 1 | |
| 7-11 | cylinder | live | 4 | 254,000 |
| 11-12 | flattens | film2, 82 | 1 | |
| 12-20 | cube | live | 3 | 194,000 |
| 20-28 | tower | live | 3 | 166,000 |
| 28-36 | ribbon | live | 3 | 197,000 |
| 36-42 | ring | live | 4 | 259,000 |
| 42-50 | tunnel | live | 4 | 268,000 |
| 50-53 | data | lines and recording | 1 | |
| 53-54 | stripes lie down | film4, 96 | 1 | |
| 54-62 | hills | live | 3 | 191,000 |
| 62-70 | cassette | live | 4 | 259,000 |
| 70-74 | cube | live | 3 | 194,000 |
| 74-78 | back to the band | film3, 370 | 1 | |
| 78-83 | border, names, end | lines and recording | 1 | |

Three frames have 212,700 cycles, four 283,600. The cycles are measured without music, interrupt and waiting for memory.

## Line engine

One screen is all in the first colour, the other in the second one. For each line one byte goes to the paging port and to the border. Both writes happen while the beam is beside the picture.

- Opening, data, ending: 288 lines with border. The pattern of the stripes is a table; its start moves. Another table says which lines of the border are black.
- Films: 192 lines. A picture has 32 bytes: 16 lengths of stripes, one change of a column of cells, up to four lines that are set or cleared.
- While a film runs, the music needs most of its time when new patterns begin. The generator keeps these frames free of changes to the sides.

## Live engine

Two buffers of 32 columns x 128 lines: one for the edges of the stripes, one for the outline. Each line of an object is one dot per column in one of them. The fill goes down the columns with XOR and writes bitmap and colours.

| Routine | For |
|---|---|
| `filla` | any shape |
| `fillc` | shapes without dents: cube, ribbon |
| `fillf` | two colours without black: tunnel, hills |
| tower | copies prepared rows |

The models in [gen](gen) do the same steps with the same roundings. They were there first; the routines were written until every dot was the same.

## Memory

| Place | |
|---|---|
| `$4000` | screen 5 |
| `$5B00`-`$5FFF` | rows and edges of the tower |
| `$6000`-`$6FFF` | buffer for the outline; columns of the texts |
| `$7000`-`$7FEF` | what happens after the lines, sequence |
| `$8000`-`$9FFE` | interrupts, fill routines, tower |
| `$A000`-`$AFFF` | buffer for the stripes; pattern of the lines |
| `$B000`-`$BAFF` | tables |
| `$BB00`-`$BCBF` | lines of a film |
| `$BE00`, `$BFBF` | interrupt table and jump |
| bank 0 | films 1 and 2, letters |
| bank 1 | recording for opening and data |
| bank 3 | music |
| bank 4 | the scenes, tables |
| bank 6 | films 3 and 4 |
| bank 7 | screen 7, from `$DB00` the recording for the ending |

## Tried and changed

- The prototype had only the opening, a film of the cylinder and the cube, 8.6 KB. The cylinder is live now, because a film cannot show its end.
- The tower was in bank 5 at first. The video chip slowed it down there and pictures came late.
- The ribbon was wider and the hills had more rows. Both missed their rate and were reduced.
- Films 2 and 3 begin 14 frames after a bar. Their generator kept the wrong frames free for the music. Once a frame was lost, and everything after it came one frame late. Only the comparison of every frame showed that.
- The recording for the data part began without the volume that a voice still had from earlier. It is now cut out of a run from the first bar.
