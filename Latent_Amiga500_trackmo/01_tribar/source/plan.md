# Tribar: plan

Latent's first Amiga trackmo. One disk, stock A500 (512 KB chip + 512 KB slow, Kickstart 1.3),
2:03 of music. This file was the working plan; the sections marked "as built" say what the demo became.

## Concept: impossible figures

Every Amiga demo shows things the machine cannot do. Tribar shows things that cannot exist: the
impossible triangle, a staircase that climbs forever, a pattern that zooms forever. Each figure is
made by one hardware trick or software shortcut, so the demo is impossible twice: as a picture and
as a program. The three figures are one family: the triangle's three shaded faces (top, left,
right) are the colours of the staircase's steps, and the staircase is built from the same
isometric cubes that tile the whole screen in the last part.

Three palettes of the same three shades (light top, mid left, dark right) carry the show, one hue
family per part: warm stone, cold blue, then a full spectrum for the end. One typeface: an
isometric block letter (the logo's), used for captions and credits.

## The three showpieces

### 1. The tribar: smooth-shaded vectors at 50 fps

The viewer sees: a large impossible triangle turning in space, its faces smoothly lit like a
render, closing into the impossible figure at the one angle where it works, then breaking into
three separate bars (the real object) and closing again.

The machine: flat polygons, but only three colour indices (one per face orientation, as in an
isometric drawing), so the whole object needs 2 bitplanes. The shading is the copper: down the
screen it rewrites the three colours from a ramp set per frame from each orientation's normal and
the light, so every face is shaded across Y at no drawing cost. A hardware sprite may add a
specular glint along the edges (not built). The object is the real three-bar geometry; the
impossible closure is the projection lining two bar ends up exactly.

M1 result (the first generator, since folded into `proto/scene.py`; LatentCap, OCS Agnus, CIA-timed): **50 fps,
about 7,000-7,700 of the frame's 14,188 CIA ticks**, no late or overrun frames. Correct occlusion,
no seams; it closes at the magic view and breaks apart when it tumbles.

How it draws: the animation is precomputed. For every frame of the 41-second path (2048 frames,
then it repeats) the generator works out the visible picture as a flat map of colour regions (each
box's three faces tile its hexagon; boxes are cut where the ones in front cover them, in an order
given by separating planes) and keeps each boundary once, tagged with the bitplanes where its two
colours differ. The Amiga draws those segments with the blitter (one XOR dot per row) and fills
the figure's box once (exclusive fill): no scratch planes, no cookie-cut, nothing drawn twice.
Points are shared by value, so every point has an even number of segments in each plane and the
fill cannot leak; the generator also simulates the dots and the fill for every 16th frame and
compares with a painter's render. Data: keyframes plus 4-bit point steps, 94 KB (39 KB packed)
for the 41 seconds, 25 points and 30 segments at most.

| Work per frame | Ticks |
|---|---|
| clear of the frame before last (blitter, beside the decode) | about 1,200 |
| decode (key frame / step frame) | 1,200 / 400 |
| about 30 edge lines | about 3,000 |
| fill, with the copper colour list built beside it | about 3,500 |

Lessons: the first versions drew box by box (XOR the faces into scratch planes, fill, cookie-cut
into the screen in bands) and ran at 25 fps; that painter's approach also left seams where two
faces share an edge. Working out the visible regions first and drawing each boundary once fixed
both. Computing that at run time in C cost a whole frame on its own (68000 C with 32-bit values is
slow: about 2,500 cycles per clipped segment), which is why it moved offline; the runtime version
was dropped.

### 2. The endless staircase: 16 climbers on 8 sprites (as built)

Built differently from the first plan (a pre-rendered picture and 128 walkers): the staircase is a
vector movie like the tribar. Four flights of 5, 5, 3 and 3 steps, each step an eighth of a cell
higher, seen along (1,1,1): after 16 steps the real stair is (2,2,2) cells from where it began,
which that view cannot tell from the start. The steps rise into place one by one (2 bars at
25 fps), the picture holds (no redraw), and 16 climbers hop one step a beat, forever up. They are
hardware sprites (16x16, 3 colours, 4 walking frames each way), sorted by height every frame and
multiplexed over the 8 sprite channels (`climb.c`; paths precomputed in `proto/gen_gfx.py`, which
also checks that no climber is ever left without a channel). At the end the steps drop away. The
music climbs with it: an arpeggio that rises a whole tone every bar through six minor chords and
arrives where it began (a Shepard-like cycle, not an octave-voice riser).

### 3. The endless zoom (as built)

Also a vector movie instead of the tile-and-copper tiling: thin tribars nested in each other's
opening, each 0.22 times the one around it and turned by 0.6 rad, inside a window; after 192
frames everything is one level bigger, so the movie loops seamlessly. 25 fps.

## Around them (as built)

- **Loading**: one thin grey line grows on a black screen while the logo movie (60 KB, stored)
  loads and the first instruments render (about 10 s from the takeover). Everything else loads
  behind the show and is in memory long before its part.
- **Logo**: LATENT in block letters made of boxes, the same renderer and copper shading; the blocks
  fall in bottom-up, letter by letter, hold, and the word drops away at bar 7.25.
- **Captions**: one typed line per idea, in our own proportional font (10 rows, 2-pixel stems) on a
  third bitplane; "THREE BARS. THREE COLOURS. ONE LIGHT.", "16 CLIMBERS ON 8 SPRITES.", ...
- **Mirror floor** under the tribar: below line 196 the copper sets the plane modulos to -120 (each
  line shows the row above the last), rewrites the colours darker, and ripples BPLCON1.
- **End**: the logo movie again, with credits and greetings typed above and below it; fade out.

## Transitions (as built)

| From | To | How |
|---|---|---|
| boot | logo | the loading line goes; the logo fades in from black as its blocks start to fall |
| logo | tribar | the word drops out of the screen; the three bars fly in along their own axes and join |
| tribar | staircase | the bars fly apart; the steps rise from below, one a beat-eighth after the other |
| staircase | zoom | the steps drop away top step first; the zoom fades in |
| zoom | end | fade out, fade in (a plain fade: the planned hand-over through a tile was not built) |

## Timeline (as built)

125 BPM, 6 frames a row, 16 rows a bar: a bar is 96 frames (1.92 s); 64 bars = 2:03 of music.

| Bars | Part | Rate | Music |
|---|---|---|---|
| 0-8 | logo | 25 fps | pad and pluck, hats at 2, kick at 4, a drop at 7 |
| 8-24 | tribar over the mirror floor (break 16-20) | 50 fps | groove and theme; break: hats, glass bell |
| 24-26 | the steps rise | 25 fps | heartbeat kick, the ascent begins |
| 26-39 | the climbers | 50 fps | half-time groove under the endless ascent |
| 39 | the steps drop | 25 fps | build, noise riser |
| 40-56 | the endless zoom | 25 fps | busy drums, octave bass, chip arpeggios, theme |
| 56-64 | end: logo, credits, greetings, fade | 25 fps | the theme thins out, a last bell |

## Music (as built)

First built like the 40k intros: four Paula channels, one instrument each. It sounded thin, and the
user asked for better use of the four voices, CPU mixing or streaming. The rebuild:

- Paula 0/1 play a stereo stream from two 16 KB rings at period 313: 227 samples a frame exactly,
  so the play position is the frame counter times 227. `mixer.c` fills the rings 40 frames ahead
  from a level-1 software interrupt (requested by the VBL; below the render, above the synth and
  the loader). It reads the drums, bass and pad channels of the song itself and runs the
  replayer's voice code a second time for the lead's echo, three rows behind.
- Layers are unsigned bytes with offsets that add up to 128 per side (pad 26, bass 34, drums 48,
  echo 20), so `add.l` mixes four samples with no carries; one `eor.l` makes them signed. Pads are
  copied (one-beat loops per chord, pre-rendered at their pitch), bass notes and drums added
  (pre-rendered per pitch), only the echo is resampled. Measured: 1,250 CIA ticks a frame, 1,970
  with the echo.
- Paula 2 plays hats, shaker and the snare's crack; Paula 3 the lead.
- The synth renders 37 sounds in the order the song needs them (`song.mjs` writes the plan). The
  first attempt was three times too slow: multiplies in C. Lowpasses became shifts, the bass sweep
  steps every 454 samples, the pluck became a one-table oscillator, the bell's loop went to asm.
  The staircase pads are plain (the lead carries the motion there). Sounds for bars 0-4 render
  before the start (the loading line grew by about a second); every other one is ready at least a
  bar early.
- Kept from the first version: the melodies, the chord plan, the endless ascent.

## How a frame is drawn (as built)

All four movies come from `proto/scenes.py` through `proto/scene.py` (format in its notes): per
frame the boundary segments of the visible picture, the row bands to fill (each with its own word
range), and the three colour ramp positions. The runtime (`movie.c`, `decode.asm`) decodes a frame,
the blitter clears the bands the screen showed before, draws one XOR dot per row of each segment
(`lines.asm`) and fills the bands (`rblit.asm`); the copper list (`show.c`, `shade.asm`) is built
while the clear runs. A held picture is not redrawn. The VBL interrupt plays the music first and
lets the next VBL in while it renders, so the music never waits on a picture.

Measured (LatentCap, OCS Agnus, whole show): no render late; the longest render is 13.5k of the
14,188 ticks a 50 fps frame has, and 25.6k of the 28,376 a 25 fps frame has. What it took: the
68000 runs gcc's code at roughly 500-1,000 cycles for each small loop step, so the decoder, the
copper shading and the line setup are in assembly; fill bands instead of one box cut the clear and
the fill by about 3x (and the clear's bus load slowed the decode); the 25 fps stretches store only
the frames they show.

## Disk and memory (as built)

- Boot block, stage 2 and the packed main program as in M0; then our own trackloader reads the
  movies, stored unpacked (load time matters more than disk space): logo 60 KB, tribar 71 KB,
  stairs 35 KB, zoom 19 KB. 201 KB of the disk is used (36 tracks).
- Slow RAM: the movies (186 KB), the synth's scratch (162 KB), the faded colour ramps (9 KB).
- Chip RAM: two screens of two interleaved planes with margins (48 KB), the text plane (20 KB),
  sprite lists (35 KB), copper lists (6 KB), Paula instruments (41 KB), the stream's rings (32 KB),
  the track buffer (14 KB).
- Either: the stream's sounds (266 KB; only the CPU reads them), wherever AllocMem finds room.

## Tools to build (in `../../tools/`, reused by later demos)

1. Done in M0: `boot/boot.asm` (boot block), `boot/stage2.asm` (decrunch and hunk relocation),
   `runtime/loader.c` (MFM trackloader), `build.mjs` (compile, pack, ADF, disk map).
2. Later: a load queue that runs during precalc gaps, if blocking loads in `main()` get awkward.
3. Offline synth and song tools for sample-based music (renders WAVs and 8-bit samples).
4. Isometric geometry tool: cube/stair/letter models to polygons and pre-rendered pictures.

## Milestones

- **M0 tools** (done in LatentCap, OCS Agnus; WinUAE not checked yet): bootblock, loader, disk
  builder; a two-part test (`source/src/main.c`, `source/test/`) that loads three files behind a
  progress screen and checks their byte sums.
- **M1 tribar prototype** (done in LatentCap, OCS Agnus): shaded faces and rotation at 50 fps,
  precomputed; see the M1 result above. Open: WinUAE check, the glint sprite, the choreography
  (set with the music in M3).
- **M2-M4** (done, changed from the plan: see "as built" above): the zoom and the staircase as
  vector movies, the runtime synth and the song, logo, captions, climbers, mirror floor, end.
- **M5 release** (done in LatentCap): checks, media, readme, `.nfo`. Open: a WinUAE check.

## Open questions

- Title: "Tribar" is a working title.
- Logo and captions: our own block font from geometry, or a Codex-drawn logo converted (labelled
  as generated)?
- Whether the zoom's colour hand-offs use HAM for a final full-spectrum frame (a still only).
