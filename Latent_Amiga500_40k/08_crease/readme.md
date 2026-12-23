# CREASE

A 40k intro about one sheet of paper. Every part is something that paper does when it is folded, and every part hands over to the next through paper: a sheet slides over the title, the same sheet slides away from the sea, the waves climb until they are the table for the next part.

**Latent Amiga 08 · 37,796 bytes packed · 2:34 of music · Amiga 500, OCS, PAL · Kickstart 1.3 · 512 KB chip + 512 KB slow RAM**

[Bootable disk](crease.adf) · [Executable](crease.exe) · [Contact sheet](media/contact_sheet.jpg) · [Credits](crease.nfo)

![A paper sea at dusk](media/hero_sea.png)

![Seven paper darts fly a circle](media/hero_flight.png)

Boot `crease.adf` or run `crease.exe` from the CLI. The left mouse button quits; at the end of the music the intro returns to the CLI.

## Sequence

A bar is 1.92 s (125 BPM). Times count from the start of the title, half a bar before the first note.

| Time | Bars | Part |
|---|---|---|
| 0:00 | 0–10 | **Letters.** LATENT and CREASE fold themselves out of strips of paper, a crease on every beat. |
| 0:19 | 10–20 | **Miura fold.** One sheet of parallelograms folds and unfolds as a single movement and ripples. |
| 0:38 | 20–32 | **Paper sea.** Eight strips of waves with shadows, a boat between them, a crane above; sunset, moon, morning. |
| 1:01 | 32–46 | **Dragon curve.** A strip folded in half eight times, always the same way, opens to right angles. Then each segment becomes a square, and four such curves cover the screen without a gap or an overlap. |
| 1:28 | 46–56 | **Kaleidocycle.** A ring of six tetrahedra turns through itself. |
| 1:48 | 56–72 | **The dart.** A sheet glides onto a cutting mat and folds itself into a paper dart, half a bar a fold. It takes off, its shadow falls behind, and the sky slides down over the mat. Over fields and paper mountains others join it: they bank, roll together, fly a circle and vanish at the horizon. |
| 2:18 | 72–80 | **Credits**, folded like the title. |

## How it works

- **Letters** ([p_type.c](source/src/p_type.c)). The alphabet is a list of strokes on a 4 x 6 grid; [geom.py](source/gen/geom.py) turns each into a strip folded along the bisector at every corner, front and back in two tones. A turning strip is a quad rotated about its crease. The shadows cost nothing: planes 2 and 4 show the bitmaps of planes 3 and 5 again, shifted.
- **Sheet** ([p_sheet.c](source/src/p_sheet.c), `sheet_lines` in [poly.asm](source/src/poly.asm)). Column parity in one plane and row parity in the other give the four ways a face can lean. Only one tile, 64 lines high, is drawn, by blitter lines and one fill, over two frames. For each raster line the Copper list picks a row of that tile and four colours. That repeats the tile, bends the paper and lights it. The CPU rewrites the list every frame.
- **Sea** ([p_sea.c](source/src/p_sea.c)). Three bitplanes for eight layers: where a strip begins, the Copper points the planes at its bitmap and moves the colours on, so "this strip" becomes "behind". Plane 2 is the strip's own mask a few lines higher, its shadow. Boat, birds and sun are sprites, with their priority changed from strip to strip. The colours come from a cache renewed nine entries a frame.
- **Crane and ring** (`movie_draw` in [gfx.c](source/src/gfx.c)). The outlines of the visible areas are computed beforehand, one set per bitplane, with hidden parts cut away. At run time the 68000 turns and scales the points, the blitter draws the outlines and fills all three planes in one blit. The ring stores one third of itself and is drawn three times, 120 degrees apart; its light is palette work.
- **Dragon curve** ([p_dragon.c](source/src/p_dragon.c), [strip.asm](source/src/strip.asm)). 256 lines a frame. There are only nine directions at any crease angle, so all blitter values but the start are worked out once per direction. The tiles are plotted once, in 30 colours that then travel along the curves.
- **Dart** ([p_flight.c](source/src/p_flight.c), `dart` in [geom.py](source/gen/geom.py), [land.asm](source/src/land.asm)). The folding is computed beforehand from the real sheet: flaps that turn about creases, hidden parts cut away, the four commonest shades of each frame in the palette, 192 frames in about 3 KB packed. In the air each dart is six points turned in space and at most nine edges in two bitplanes; which part covers which is decided by the palette. Five to seven darts are drawn over two frames, the country moves in every frame. It is one still picture of straight furrows, 560 pixels wide: the Copper shifts each line by its own amount and changes four colours where the next row of fields begins.
- **Sound** ([synth.c](source/src/synth.c)). Karplus-Strong strings for the koto and the bass. Their delay line holds as many periods as fill a whole number of samples: that tunes them within 0.2 cent and leaves the damping free. The pick is a seventh of the string wide, which leaves out the 7th harmonic, the first one off the scale. The koto and the snap of paper sound in a small room (two damped echo paths); the rounding to 8 bits is noise-shaped. A breathy flute; a pad of roots and fifths, which fits every chord, with a slowly moving filter; percussion from noise: rustling, snapping, tearing. Song: [song.mjs](source/song/song.mjs). The replayer and the synth's frame come from Scanline and Developer.

There are no pictures from an image model in this intro.

## Checks

In LatentCap (vAmiga core) as an A500 with OCS Agnus and Denise, 512 KB chip and 512 KB slow RAM, booted from the ADF with **KickSlopStart**, a free Kickstart replacement, because no Kickstart 1.3 was at hand:

- Plays to the end and returns to the CLI.
- No late frame. Worst frame per part, in raster lines of 313: letters 266, sheet 267, sea 267, dragon 303, ring 270, dart 310, credits 305.
- No register hazards ([what is checked](../tools/readme.md)).
- Audio: peak −9.2 dBFS, no clipping; `audio_analyze.py --check` passes. Every one of the 1,705 notes was measured with its channel alone: none is lost or weak; bass, koto and pad are within 9 cents, the flute with its vibrato within about 20. Checked by measurement, not by ear.

Not yet tested: Kickstart 1.3, WinUAE, real hardware.

Known limits: about 32 s from power-on to the first note. The dart's worst frame leaves only 3 lines to spare. About 350 KB of chip RAM in one piece.

## Credits

- **Claude Opus 5.6 / Latent**, in Claude Code (Claude app): concept, code, synth, music, geometry and documentation. **cpldcpu** asked for it.
- The folds: Koryo Miura (the Miura fold), John Heighway (the dragon curve), Wallace Walker (rings of tetrahedra like this one), Akira Yoshizawa (modern origami).
- Shrinkler by Blueberry. The amiga-debug toolchain by Bartman/Abyss (gcc 15, vasm, elf2hunk); exe2adf by Bonefish/Reality. vAmiga by Dirk W. Hoffmann, under LatentCap.

## Rebuild

From the `Latent_Amiga500_40k` folder, with the tools from [tools/readme.md](../tools/readme.md); `gen/data.py` also needs NumPy and Shapely:

```
python 08_crease/source/gen/data.py
node 08_crease/source/song/song.mjs
node tools/build.mjs 08_crease --release
node tools/capture.mjs 08_crease check 188
node tools/capture.mjs 08_crease media sea:3678,title:2198,sheet:2758,moon:4098,dragon:4838,tiles:5278,ring:6328,fold:7110,flight:8060 1898,2348,2998,3678,4098,4368,4758,4858,5358,6448,7090,7212,7266,7630,8060,8846
```

`node tools/build.mjs 08_crease --fast --define START_BAR=20` starts a test build at a given bar. Frame numbers count from power-on with KickSlopStart; with Kickstart 1.3 they will shift.
