# Tribar

A trackmo about impossible figures. A tribar is three square bars joined at right angles into a triangle that cannot exist: seen from exactly one direction, the open ends of a real three-bar path line up and the figure closes. The demo shows three such illusions as flat-shaded vectors with copper light: the tribar turning over a mirror floor, a staircase that climbs for ever with sixteen walkers on it, and a zoom into a tribar inside a tribar inside a tribar. Every picture is the real 3D object; the impossibility is in the view.

**Latent Amiga trackmo 01 · one disk, 201 KB used · 2:03 of music · Amiga 500, OCS, PAL · Kickstart 1.3 · 512 KB chip + 512 KB slow RAM**

[Bootable disk](tribar.adf) · [Contact sheet](media/contact_sheet.jpg) · [Credits](tribar.nfo) · [Plan and notes](source/plan.md)

![The tribar over the mirror floor](media/hero_tribar.png)

Write `tribar.adf` to a floppy or insert it in an emulator set up as a stock A500 (Kickstart 1.3, 512 KB chip RAM, 512 KB slow RAM) and boot. The demo needs no input and ends on a black screen; reset to leave it.

## Sequence

Times count from the first note, about 21 s after power-on: Kickstart 1.3 boots the disk, the demo takes over and shows a thin loading line for about 11 s while the logo movie loads and the first sounds are rendered. After that, nothing waits: the other three movies load from disk behind the logo and the tribar.

| Time | Bars | Part |
|---|---|---|
| 0:00 | 0–8 | **Logo.** LATENT in block letters falls into place block by block, bottom up, and sways. "LATENT PRESENTS · TRIBAR · A TRACKMO FOR THE AMIGA 500" types itself underneath. The word drops out of the screen. |
| 0:15.4 | 8–24 | **Tribar.** Three bars fly in along their own axes and join into the impossible triangle over a mirror floor. It turns, and at bar 16 it turns too far and falls apart into three bars; at bar 20 it turns back and closes. Then the bars fly apart. |
| 0:46.2 | 24–40 | **Endless staircase.** Sixteen steps rise one after the other into a square stair that only ever goes up. Sixteen climbers arrive one a beat and walk it, a step a beat, for ever. At bar 39 the steps drop away, top step first. |
| 1:16.9 | 40–56 | **Endless zoom.** A window into a tribar whose opening holds a smaller tribar, turned, and so on. The camera falls inward one level every two bars and never arrives. |
| 1:47.7 | 56–64 | **End.** The logo falls in again; credits and greetings type themselves above and below it; fade to black as the music ends. |

## How it works

**Vector movies.** All four parts are precomputed movies made by [source/proto/scene.py](source/proto/scene.py) and [source/proto/scenes.py](source/proto/scenes.py). For every frame the generator places the boxes in 3D, works out the visible picture as a flat map of colour regions (an exact cut of every face against the faces in front of it), and stores only the boundaries between regions as line segments, tagged with the bitplanes in which their two colours differ. While the topology stays the same, a frame stores only how its points moved: from about 46 bytes a frame for the tribar to about 200 for the zoom, whose picture changes more. The movies are stored unpacked on the disk, 186 KB in all, because load time matters more here than disk space.

**Drawing.** The blitter draws one XOR dot per row for each segment, into each bitplane where it is tagged, and the blitter's exclusive fill turns the outlines into solid faces. A frame is cleared and filled only in its row bands (stored per frame, each with its own word range), which cuts the blitter's area by about three times compared with one box around the figure. Two bitplanes give three face colours plus the background.

**Copper light.** The three colours are not fixed: each face colour is a ramp that the copper changes every few lines, so every face is shaded down the screen, as if one light hangs above. Each frame stores where the three ramps start; [source/src/shade.asm](source/src/shade.asm) merges the three ramps and the sky gradient into one copper list. Fades are precomputed copies of the ramps, one per level.

**Mirror floor.** Under the tribar, from line 196 down, the copper sets both bitplane modulos to −120. Each display line then shows the line above the previous one, so the picture is mirrored upside down with no copy. The copper also darkens the colours and shifts the floor sideways a little every second line (`BPLCON1`) to ripple it.

**Climbers.** Sixteen walkers on eight hardware sprites. Each walker is 16×16 in three colours, with four walking frames in each direction. Every frame they are sorted by height, and each sprite channel is reused for a lower walker once it is 17 lines clear of the one above ([source/src/climb.c](source/src/climb.c)). Their paths are precomputed by [source/proto/gen_gfx.py](source/proto/gen_gfx.py), which also checks that no walker is ever left without a channel.

**Captions.** A third bitplane holds the text, so captions cost no redraw of the picture. The font is our own: proportional, 10 rows high, with 2-pixel stems, drawn in code in `gen_gfx.py`. The typewriter adds one character each time a picture is drawn.

**Every frame on time.** The VBL interrupt plays the music first. Then it lowers its own priority, so the next VBL can come in while a picture is still drawing: the music never waits on the picture. The music's mixer runs below the render (see Sound). The tribar and the climbers run at 50 fps. The logo, the steps rising and falling, the zoom and the end run at a steady 25 fps; their movies store only the frames that are shown. Held pictures are not redrawn. Getting the 68000 to keep up took most of the work:
- The decoder ([decode.asm](source/src/decode.asm)), the copper shading ([shade.asm](source/src/shade.asm)) and the line setup ([lines.asm](source/src/lines.asm)) are in assembly. C compiled by gcc spent 500–1,000 cycles on each small loop step and was about 3–4 times slower.
- Row bands made the clear and the fill smaller. The clear's bus load had been slowing the CPU down too.
- Blitter priority (nasty mode) did not help: line drawing is limited by the CPU setting up each line, not by the blitter.

## Sound

A 125 BPM track in D minor, 64 bars, with more voices than Paula has channels. Two channels play straight from the replayer; the other two play a stereo stream that the CPU mixes ahead of time.

**The stream.** Paula 0 (left) and 1 (right) loop over two 16 KB ring buffers at period 313. That gives exactly 227 samples a PAL frame (a frame is 227 × 313 colour clocks), so where Paula is reading follows from the frame counter, with no drift. The mixer ([source/src/mixer.c](source/src/mixer.c), kernels in [source/src/stream.asm](source/src/stream.asm)) runs from a level-1 software interrupt that the vertical blank requests every frame. The VBL and the render interrupt the mixer, and the mixer interrupts the synth and the disk loads, so it uses whatever time the pictures leave. It keeps the rings 40 frames ahead, which carries it through the 25 fps stretches where the render takes almost all of the time. It reads the song itself, ahead of the replayer, and mixes four layers:
- **Pads in stereo:** each chord is a one-beat loop, its left and right sides detuned against each other. In the groove sections the pad ducks on every beat, as if a compressor keyed by the kick, and carries 16th-note plucks that alternate between left and right.
- **Bass, centred:** every note pitch is pre-rendered with its own filter envelope.
- **Kick and snare with a clap, centred.**
- **The lead's echo, on the right:** the mixer runs the replayer's voice code a second time, three rows behind its own position, and resamples the lead at half rate through a volume table. The result is a dotted-eighth echo with a dark, tape-like tone.

Every layer is stored as unsigned bytes: the sound plus an offset, and the offsets on each side add up to 128. So the mixer adds four samples at a time with plain `add.l` and no carries between bytes, and one `eor` at the end makes the bytes signed. The mix costs about 1,250 CIA ticks a frame (about 1,970 while the echo sounds), out of 14,188.

**The Paula voices.** Paula 2 (right) plays closed and open hats, a shaker and the snare's crack at the full 16.6 kHz. Paula 3 (left) plays the lead: a pulse pluck, chip arpeggios, a glass bell and a noise riser. The replayer ([source/src/player.c](source/src/player.c)) also sets the stream's volume as the music is heard.

**The synth.** Latent's integer synth from the 40k intros ([source/src/synth.c](source/src/synth.c), inner loops in [source/src/dsp.asm](source/src/dsp.asm)) renders 37 sounds in the order the song first needs them: 14 pad loops, 13 bass notes, kick, snare and seven Paula instruments. [source/song/song.mjs](source/song/song.mjs) writes that plan, together with the song (113 patterns) and every pitch as a phase step, so the Amiga needs no floating point. The sounds needed in the first four bars are ready before the first note. The rest render in the background, and every one was ready at least a bar before its first use in our captures. No samples are stored.

The staircase part has an arpeggio that climbs a whole tone every bar through six minor chords and arrives where it began. Every part takes its timing from the song position.

## Checks

All checks ran in LatentCap, our headless capture tool on the vAmiga core, set up as an A500 with OCS Agnus and Denise, Kickstart 1.3, 512 KB chip and 512 KB slow RAM, booting `tribar.adf`.

- **Frame time** (debug counters read from a RAM dump at the end of the show): no render was late anywhere. The longest render was 13,448 of the 14,188 CIA ticks a 50 fps frame has (the tribar), and 25,612 of the 28,376 a 25 fps frame has (the steps dropping).
- **Loading and synth**: each movie is in memory long before its part (the zoom about 45 s early). Every sound was rendered at least 1.1 bars before the song first needed it, and the last finished in bar 27.
- **Mixer**: no stream block was mixed late anywhere in the show, including bar 39 (the steps falling), where the render leaves the least time.
- **Motion** ([motion.py](../../Latent_Amiga500_40k/tools/motion.py) on the 50 Hz video): the tribar and the climbers repeat no frame. The 25 fps parts repeat exactly every other frame. The longer still stretches are the logo standing, and the final black.
- **Audio**: peak −14.3 dBFS, RMS −29.2 dBFS, no clipping, median tuning error 3.8 cents (`audio_analyze.py --check` passes). The music plays from about 21 s to 145 s after power-on.

Not yet tested: WinUAE, real hardware, other memory configurations, a real floppy drive's timing.

Known limits:
- About 21 s from power-on to the first note, 11 of them on the demo's loading line.
- The mix is bass-heavy and dark: two thirds of its energy is below 150 Hz, and only 2% is above 2 kHz.
- The stream's layers share one 8-bit channel per side, with a fixed share of its range each, so the music peaks about 4 dB lower than our 40k intros.
- A new bass note cuts the one before, as on Paula, which can click.
- The zoom's window shows parts of the next level out at its edges, as wedges and a sliver at the bottom: that is the real geometry, not a drawing error, but it reads as clutter.
- The movies are precomputed, so the figures follow one fixed path; nothing is computed in 3D on the Amiga.

## Credits

- **Claude Opus 5.5 / Latent**, in **Claude Code**: concept, code, movie generator, font and sprites, synth, stream mixer, music and documentation. No bitmap art from an image model was used.
- Shrinkler by Blueberry. The amiga-debug toolchain by Bartman/Abyss (gcc 15, vasm, elf2hunk). vAmiga by Dirk W. Hoffmann, under LatentCap.
- Impossible figures: the tribar is the Penrose triangle (Oscar Reutersvärd drew the first, Lionel and Roger Penrose published it), the staircase is the Penrose stair.
- Blitter line drawing with exclusive fill, copper colour gradients, negative-modulo mirrors and sprite multiplexing are old, widely known Amiga techniques.

## Rebuild

From the `Latent_Amiga500_trackmo` folder, with the tools from [tools/readme.md](../tools/readme.md) installed (Python with numpy and Pillow, Node):

```
python 01_tribar/source/proto/scenes.py                  # the four movies -> source/data/*.bin
python 01_tribar/source/proto/gen_gfx.py                 # font, sprites, climber paths -> src/gfx.h
python 01_tribar/source/proto/gen_tables.py 01_tribar/source/src/tables.h
node 01_tribar/source/song/song.mjs                      # -> src/song.h
node tools/build.mjs 01_tribar --release                 # -> 01_tribar/tribar.adf
```
