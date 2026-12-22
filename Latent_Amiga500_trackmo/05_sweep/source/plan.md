# SWEEP: plan as built

**Concept.** Sweep a point: a line. A line: a plane. A plane: a solid. A solid: time. One figure (the
sweeper), one gesture (the broom) and one flat poster style hold the parts together. Each chapter is a
picture swept out of one raster line, followed by its effects.

**Timing.** 125 BPM, 6 fields per row, 96 fields per bar, 104 bars. `scene(t)` builds the picture for
field t. Music and scene run in the vertical blank; `main()` loads and unpacks behind the show.
Budget: 14,188 CIA ticks per field, no exceptions.

**Memory.** Chip: `arena` (228 KB, shared by the effects), `pic` (50 KB, the next picture is unpacked
while an effect runs), samples (102 KB), Copper lists. Slow: code, tables, packed pictures.

**Disk.** snd0 (the opener's sounds) loads first, so the dot starts early. Then picture 0, the other
samples, the walker, the remaining pictures. All loading is over by bar 9.

**Traps.**
- Sprites only show where a bitplane is fetched: empty scenes show one blank row, repeated.
- A Copper list that rewrites only the low pointer words must not cross a 64 KB page.
- The bar kernel must stay below one raster line per line, or a late start is never made up.
- The audio low-pass filter is on after boot: set bit 1 of $bfe001.
- Fetching bitplanes from $30 for a scrolling picture switches sprite 7 off: keep captions narrow there.
- Dots as sums of projected points have no perspective, and depth flips in the eye. Packed
  depth-and-place words keep the sum and give the perspective back.
- Two curves turned at different speeds and added make a surface that deforms. It reads as a bug. One
  object, one rotation.
