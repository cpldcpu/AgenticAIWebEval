# 38911: plan

A machine knows a town by heart. Then it forgets it. The number of the power-on screen, 38911 BASIC BYTES FREE, is the last line.

## The rule
Everything the viewer sees of the town is made again and again from the bytes in $0801-$9FFF. Forgetting is done by writing zeros there,
and by nothing else: no fade, no second set of pictures. A zeroed tile is a hole in every wall that used it; a zeroed person is gone.
The strip below the text is a live scan of the same memory (38 characters, 2 dots per page, 32 bytes per dot row), the number counts the
empty pieces.

## Memory
| from | what | colour in the strip |
|---|---|---|
| $0810 | map: 3 x 3360 bytes (tile address low, high, colour set) | light green |
| $2F70 | the tune | cyan |
| $3210, $8000 | 1,246 tiles, in the order in which the camera meets them | yellow |
| $4000, $6000 | the two pictures (bitmap, screen, people) | light blue |
| $9900 | 28 pictures of people | light red |
| $A000 | program, player, colour sets, order of the forgetting (not counted) | |
| $CC00, $E000, $E800 | text screen, the machine's own letters, colours of the hidden picture (not counted) | |

## Engine
- Bitmap, 21 rows, half a dot per frame. The hidden picture is always drawn completely from map and tiles (about 135,000 cycles); at each
  new column it is shown and 840 colours are copied, the upper six rows first, so that the beam never overtakes the copy.
- One interrupt per frame at line 216. Line 218 is black (an illegal mode) and hides the change to the text screen. The three text rows
  have gaps because their bad lines are delayed.
- Eight sprites; every frame one of them gets its picture again from the memory.

## Story
Frames count from the start; 50 per second.

1. **The town (0-2454):** it comes back to mind cell by cell; the walk; everybody has a name; the band plays.
2. **A little room (2520-3170):** the clouds, then the tuba player and his voice. "See? It is still a town."
3. **The way back (3170-4890):** half a dot per frame to the left, with two stops. Every line of the first walk comes back with something missing:
   Otto without name and rod, a window without a cat, a Sunday without cake, a balloon without Lina, books without text.
4. **Anna (4890-5710):** she is the only one who is kept. When everything else is gone the name comes back. Then she is erased from the feet up,
   and the waving hand is the last thing to go.
5. **38911 (5710-6120):** the last sweep through the memory, the number, a cold start.

Forgetting has four hands: single places on the map (clouds, books, bread), people, notes, and two random orders for everything else.
