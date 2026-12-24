# CLASH: plan

**Idea:** two people take on each other's colour when they touch. In the end each keeps their own, and one cell of the other.

The limit of the machine is the story. First it is a problem that everybody can see, then it is explained in four short lines, then it is solved with the second screen.

## Rules for this demo

- Only red, cyan and black for the figures. White is for text, blue for the grid of the close-up.
- One line of text at a time, plain words, nothing where the pictures are enough.
- Move fast, then stand still. Poses land on the beat.
- No fast flashing of the whole figures: the switch between the screens goes from beats to bands and lines instead of getting faster and faster.

## Bars, picture rates, memory

A bar is 4 beats of 24 frames. 125 beats per minute.

| Bars | Scene | Screens | Pictures per second | Bytes |
|---|---|---|---|---|
| 0-3 | title | one | 8.3 | 2,833 |
| 4-7 | red alone, 2 bars twice | one | 12.5 | 4,561 |
| 8-11 | cyan alone, 2 bars twice | one | 12.5 | 4,540 |
| 12-15 | the touch | one | 12.5 | 7,575 |
| 16-21 | close-up | one | 8.3 | 6,751 |
| 22-29 | dance, 4 bars twice | one | 12.5 | 12,672 |
| 30-33 | they part | one | 12.5 | 6,412 |
| 34-41 | two screens | two | on the beat | 3,675 |
| 42-45 | embrace | two | 8.3, then 12.5 | 6,933 |
| 46-49 | turn | two | 12.5 | 13,455 |
| 50-53 | kicks, 2 bars twice | two | 12.5 | 8,705 |
| 54-57 | dip | two | 12.5 | 11,143 |
| 58-67 | end and credits | two | 12.5 | 6,554 |

## Memory

| Place | |
|---|---|
| `$4000` | first screen |
| `$6000`-`$7FEF` | the first pictures, later the second ring buffer |
| `$8000`-`$97FF` | first ring buffer |
| `$9800`-`$9EBF` | routines of the lists, edge patterns, program |
| `$A000`-`$A933` | 32 line routines of 64 bytes, the table of lines |
| `$A934`-`$B9EF` | unpacker, music |
| `$BE00`, `$BFBF` | interrupt table and jump, stack below |
| banks 0, 1, 3, 4, 6 | pictures |
| bank 7 | second screen, from `$DB00` pictures |

## Tried and changed

- A prototype of the embrace came first. It showed that 16-dot steps for the switch are fine enough.
- The clean version of the first dance was planned for bars 46-49. It would have needed 31 KB. The turn under his arm took its place.
- With four buffers of equal size the last dance came 300 frames late in total. Lists of their real length, the second buffer, faster code and a raster that ends 15 lines earlier brought this to zero, with 12.5 pictures per second throughout.
