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
