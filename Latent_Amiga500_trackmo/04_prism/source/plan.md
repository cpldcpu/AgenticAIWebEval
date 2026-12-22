# PRISM / texture mapping experiment

Prove 80 x 64 RGB indexed chunky at 25 frames per second on PAL OCS before
planning any show. Four hardware planes, no HAM fringing. Every texel becomes
a 4 x 4 square. Copper repeats rows. The 68000 should only visit groups of four
pixels touching a projected face. Pair two samples by OR of pre-expanded nibbles.
Use MOVEP.L to scatter the pair into alternating bytes of four plane words.
Four strided blitter copies transpose the words into display order.

Ray/box intersections on the host generate perspective-correct UVs for a
quarter-turn. Only addresses and span lengths go on disk. The 68000 fetches
every colour from replaceable texture pages. Compare numbered test cards to
a reference, then change the material on the same path. Count CIA ticks,
missed fields and check emulated output headlessly. No music until measured.

## Full production

The cube passed at 50 Hz. Spend the second field on the 80 x 96 knot,
then split the camera and mapper clocks. The four effects share memory.

| Song fields | Display | Main task |
|---|---|---|
| 0-767 | Mirror | Load helix, rings and the first slow bank |
| 768-1919 | Helix | Finish title and second slow bank |
| 1920-3455 | Interference | Reuse helix RAM for UV bank A |
| 3456-4223 | Title and beam | Reuse ring RAM for B, prepare textures, clear buffers |
| 4224-5375 | Knot | Map and scatter 576 frames |
| 5376-5759 | Mirror | Load road, skyline and credits |
| 5760-7679 | Highway | Stop disk motor, leave VBL in charge |
