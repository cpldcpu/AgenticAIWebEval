# SHADOWPLAY: plan as built

**Concept.** Every shadow is a window. The bright side is a Mediterranean noon, the inside of a shadow is a
night city that scrolls on its own. A man's shadow gets up, walks off, and has a life of its own; his whole
adventure is one moving outline. In the night street the trick is turned round: the shadows have daylight inside.

**Timing.** 125 BPM, swung rows of 7 and 5 fields, 96 fields per bar, 87 bars. `scene(t)` builds the display
for field t; music and scene run in the vertical blank, `main()` loads and unpacks behind the show
([schedule.h](src/schedule.h)). Budget: 14,188 CIA ticks per field.

**Display.** Five bitplanes: 1 and 3 the bright picture, 2 and 4 the night, 5 the outline. A pixel's colour number
has both worlds in it, and plane 5 chooses which half of the palette is seen. The Copper line is 36 words long:
border black, night colours or bitplane pointers, two new day colours (each written to four registers),
border colour back, modulo.

**Outlines.** [scenes.py](scenes.py) draws every pose, traces it and writes edges. A record holds the rows that are
full from edge to edge, two boxes to clear and fill, and the edges, cut into fields so that none is too full.

**Memory.** Chip: samples (148 KB), a painting (68 KB), the day picture, the city twice, two Copper lists.
Slow: the man's poses (137 KB), two outline pools (91 and 76 KB), one packed file (55 KB). About 20 KB of chip
and 38 KB of slow memory stay free after the start.

**Disk.** 28 files in the order of use, 87.5% full.

**Traps.**
- Slow memory is in pieces after boot: allocate the largest block first, and store the paintings in halves.
- `copy_longs` counts long words, not bytes.
- The border shows colour 0, which is also a colour of the bright picture. The Copper makes it black at the end of each
  line. It starts four pixels early, so colour 0 is not used in the last five columns, and the
  palette search knows that.
- A display window cannot begin right of 255. The paintings' doors close to that point.
- A curtain of night over the whole screen is not an outline: it is a number of full rows.
- A scene that switches off per-line registers must not do it when the next scene still needs them: the water
  stood wrong for two scenes because of that.
