# COLOURFAST: plan as built

**Concept.** HAM is "hold and modify", and so is a chameleon. One animal, one butterfly to follow, one display
mode for everything. Pictures and effects alternate, and each picture announces the effect after it.

**Timing.** 107 BPM, swung rows of 8 and 6 fields, 112 fields per bar, 103 bars. `scene(t)` builds the
display for field t; music and scene run in the vertical blank, `main()` loads and unpacks behind the
show ([schedule.h](src/schedule.h)). Budget: 14,188 CIA ticks per field. The canyon, the cube and the solid spread
a picture over three fields: a queue of small jobs, each field takes jobs until its time is up.

**Memory.** Chip: `arena` (122 KB, shared by the effects), `pic` (69 KB, the next picture), samples
(137 KB), Copper lists. Slow: `pool` (208 KB: tables, textures, written code), one packed picture.

**Disk.** 26 files in the order of use, 99.0% full. The opener's sounds load before the start.

**Traps.**
- Never let a texture read run past the end of the slow RAM. The chip registers are mirrored behind it, and
  reading a write-only register writes junk into it. `pool` is allocated first so that other memory follows.
- `move.w d16(An)` has a signed offset. A map larger than 32 KB needs its base in the middle.
- Clear only the buffer half that is drawn next: a list built now is shown one field later.
- Two borders on the same pixel mix their colour numbers. Keep them apart.
- With all four colour planes in use, the plane that chooses the kept component has to be really empty.
  Five planes instead of six give the world without blue.
- Terrain made of holds has to grow from the left. A first version of the canyon did, and looked
  sideways because it was.
