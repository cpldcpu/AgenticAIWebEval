# ABYSS / second cut / effects first

## The three bets

1. A texture-mapped flight with zero bitplanes. Re-use the Copper instruction
   stream as a chunky display. For each of 48 rows, use COP2LC, SKIP and
   COPJMP2 to execute 38 COLOR00 writes four times. It must roll over the
   horizontal counter cleanly and cross line 128. A generated 68000 routine
   writes texture samples directly into the next list. Prove with a grid first.
   Target 1824 samples per field, 50 Hz, no chunky-to-planar conversion.
2. Hundreds of shaded moving bobs for the cost of a handful. Cycle through
   five history pages and stamp the next points on a common periodic path.
   Each page owns one time phase. When they alternate, all the old stamps
   seem to move. Vary trajectories, size, light and density with the music.
   Target five 17920 byte pages, constant blitter work even on the last beat.
3. Two intersecting translucent solids at 25 rotations per second each.
   A pair of interleaved two-bit screens feed alternating display planes.
   Every field, re-project one object, draw its edges by blitter XOR, then
   descending exclusive fill. Let the 16 colour registers mix both solids
   without depth sorting, clipping intersections or a compositing pass.
   Three pages suffice. Count actual end lines after the final blit.

## Staging

Keep the first cut in check/v1. Preserve the 72-bar cue sheet and Paula
theme. Logo, sea, reef, texture dive, cathedral, glass, encounter, swarming
lights and credits. The art frames each demonstration. Use the disk for
texture fields, graphics and sound. Measure the effect first, then tune the
transition. Verify headlessly from the release ADF. No desktop capture.
