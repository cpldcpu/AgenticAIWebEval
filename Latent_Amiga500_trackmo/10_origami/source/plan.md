# ORIGAMI: plan

One sheet of paper that never stops folding. Final draft built December 2026; the [readme](../readme.md) has running order, tricks and checks.

## From source to disk

1. `crane.py` crease pattern and folding -> `data/crane.npz`.
2. `show.py [scenes to render again]` runs `title, fold, city, sea, miura, ring, unfold` -> `data/*.scene` -> `data/show.bin`, `src/show.h`.
3. `stills.py` logo and three credit pages -> `data/still0..3.bin`. `song/song.py` -> `data/snd0.bin`, `snd1.bin`, `src/song.h`.
4. `node tools/build.mjs 10_origami --release`.

`vec.py` is the engine: visible areas as named edges, corner tracking, packer, colours. `kit.py`: page turn, shading, normals.
`src/play.asm` moves the corners, draws the lines and fills; `src/main.c` has the streaming, the Copper lists and the stills.

Checks: `tools/try.sh frames` (build and look), `tools/sheet.py scene frames` (preview without the Amiga),
`tools/stray.py scene step` (pixels that do not belong there), `tools/holes.py scene frames` (edges that do not add up), `tools/seams.py video from to` (flashes),
`tools/accept.py scene` (finished scenes against the true pictures).

## Lessons

- Faces must be exactly flat (triangles, or move whole bodies). Faces that cross need their crossing line as an edge.
- An edge that ends in the wrong place draws a line across the screen. How far an end had to be moved says little: fill the picture as
  the blitter does and count the wrong pixels, then render again with the camera moved by a hair.
- The blitter changes BLTCON0/1 while it draws a line: write both again for every plane, and give the blitter priority.
- Dither by line gives stripes. A bitplane with a fixed pixel checkerboard gives an even mix and costs one plane of DMA, no drawing.
- Paper that runs off the left side has no line there, but the fill still has to reach the border.
- A picture may only be drawn over when the one after it is on the screen, otherwise it tears.
