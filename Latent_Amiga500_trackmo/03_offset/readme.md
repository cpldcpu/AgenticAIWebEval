# OFFSET

A trackmo about a print shop in which the Amiga's bitplanes are the printing plates. Every picture is a stack of one-bit plates, one per ink: yellow, teal, pink and a violet-black key. The 16 colour registers hold the overprint mix of paper and inks. The chipset slides the plates in, bends them over rollers, pulls them out of register and back, and pans across a poster. Nothing in a picture is redrawn while it moves: the motion comes from plane pointers, modulos, scroll and colour registers. That leaves the 68000 free to mix a nine-voice score.

**Latent Amiga trackmo 03 · one disk, 534 KB used · 2:38 of music · Amiga 500, OCS, PAL · Kickstart 1.3 · 512 KB chip + 512 KB slow RAM**

[Bootable disk](offset.adf) · [Contact sheet](media/contact_sheet.jpg) · [Credits](offset.nfo) · [Plan and notes](source/plan.md)

![Four plates, one poster](media/hero_proof.png)

Write `offset.adf` to a floppy or insert it in an emulator set up as a stock A500 (Kickstart 1.3, 512 KB chip RAM, 512 KB slow RAM) and boot. The demo needs no input and ends on a black screen; reset to leave it.

## Sequence

Times count from the first note, about 8 s after power-on. Picture and music start together, and everything else loads behind the show.

| Time | Bars | Part |
|---|---|---|
| 0:00 | 0–8 | **Makeready.** Cream paper and registration marks. The LATENT logo is printed in four passes, one plate a bar: yellow slides in from the left, teal from the right, pink drops from above, and the word only reads when the key plate lands. The music adds one layer per pass. |
| 0:16.6 | 8–24 | **Run.** OFFSET is punched out of a front sheet letter by letter on the melody notes, with a printer's test web running on a drum behind the holes. The sheet lifts and the web runs over one, two, then four shaded drums. The computer still life holds flat for four bars, then runs again, faster. |
| 0:49.9 | 24–36 | **Proof.** A guillotine cuts the web; a parrot poster arrives as four plates. Each plate ripples on its own (the bass moves teal, the key stabs pink, the pad yellow, the kick the key plate) and snaps back into register on the downbeats while the inks change colour. The sheet flips over. |
| 1:14.9 | 36–48 | **Mechanism.** The press itself, as an engraved drawing with gears, crank, belts, rollers and platen, striking on every beat. Older frames trail behind in yellow, pink and teal. The machine runs double speed, reverses, stutters and mirrors. The press closes. |
| 1:39.8 | 48–60 | **Dusk.** A hires poster of the print shop at dusk, with up to 14 colours on each line, pans down from the violet sky to the sun and the lit window. |
| 2:04.8 | 60–72 | **Colophon.** The pan runs off the poster onto the colophon page: credits and greetings are set line by line on the melody notes. |
| 2:29.8 | 72–76 | **Tail.** The lines lift off with the music, the paper fades to white, then black. |

A caption strip at the bottom of the screen names each part and shows live values: the drum's row, the press phase and lag, the poster's top line.

## How it works

**Plates are planes.** Each ink is one bitplane and each of the 16 colours is a combination of inks printed over paper (colour index bit i = ink i). Our converter [source/proto/sep.py](source/proto/sep.py) separates a picture into the four plates whose overprint best matches it in Oklab, with a halftone dot where needed, and writes the exact Amiga result as a preview.

**Makeready.** Four lowres plates of 352×128 move by their plane pointers (vertical, and horizontal in 16-pixel steps) and by `BPLCON1` (fine scroll; planes 1/3 and 2/4 share it). An absent plate points at a blank bitmap. On each kick both scroll groups jump a pixel and settle. The registration marks are four sprites.

**Run: a drum is a row remap.** For a horizontal drum the copper sets `BPL1MOD`/`BPL2MOD` on every line from an arcsine step table, so rows are skipped towards the drum's edges; a reversed drum uses negative modulos, and rotation is the start pointer. Shading is a fifth plane whose pointer the copper re-aims every line at one of 16 dither rows. The palette is reloaded on the dark creases between drums. The title is dual playfield: the front sheet with its letter holes on one playfield, the web bending on the other. The per-line copper rewrite is in assembly ([source/src/runrows.asm](source/src/runrows.asm)).

**Proof.** The copper writes the low words of all four plane pointers and `BPLCON1` every four lines ([source/src/proofrows.asm](source/src/proofrows.asm)), so every band of every plate can show any row: each ink ripples, stretches and shifts on its own, driven by the music's events.

**Mechanism: a machine in a ring.** 26 one-bit frames of 320×176, one beat of the song. Every moving part has a period of exactly one cycle (the gears advance one tooth pitch), so the machine loops seamlessly. The four planes show frames *phase*, *phase−lag*, *phase−2·lag* and *phase−3·lag*: with lag 0 the plates coincide into black line art, with a lag each older frame prints in its own ink. A frame costs 8 pointer words. The drawing is made by [source/proto/mech.py](source/proto/mech.py) and stored as 68 KB of delta runs, which an assembly decoder expands in 71 frames in the background.

**Dusk: a palette on every line.** Hires, 640 pixels, 4 planes. In hires the bitplane fetch blocks the copper during the picture, so up to 10 colours change in the horizontal blank of every line. Each picture line is one 52-byte copper block whose wait ignores the vertical position, so the same blocks work at any pan position: a header jumps into the block of the top line, and the block 223 lines further down is patched to jump to the caption strip. (The copper always compares line bit 7, so blocks shown on lines 128–255 carry it.) [source/proto/dynhires.py](source/proto/dynhires.py) chooses the per-line palettes in Oklab and dithers. The poster shows about 156 distinct colours: a smooth sky only passes through so many of the 4,096. Its 128 KB arrive in two halves, one loaded into chip RAM while the Mechanism plays and one copied in by the CPU while the press is shut.

**Type.** Both faces are our own, drawn as strokes in code by [source/proto/font.py](source/proto/font.py): a proportional sans with kerning, rendered at 8× and reduced to four grey levels for the hires captions and colophon, and a bold for OFFSET. A glyph blitter sets one letter at a time.

**Memory and loading.** Chip RAM is one 253 KB show pool shared by lifetime: logo plates, then the Run web, then the Mechanism ring over the web, then the poster over both, then the colophon pages. Slow RAM is shared the same way. One load table ([source/src/sched.h](source/src/sched.h)) lists every file with its destination, earliest start and deadline. [source/proto/schedule.py](source/proto/schedule.py) simulates it against the pool lifetimes and the measured disk rate (about 330 bytes a frame while the music plays) and fails on an overlap or a margin under 75 frames. Flat art, tables, fonts and the main program are packed with our LZ4-style byte packer ([source/proto/lzpack.py](source/proto/lzpack.py), decoder [source/src/lzdec.asm](source/src/lzdec.asm), about 14 cycles a byte), which is why the first note comes 8 s after power-on.

**Every frame on time.** All parts run at 50 fps. The music, the part's frame and the copper lists run in the vertical blank; the mixer runs from a level-1 software interrupt; loading and decoding run in the main loop.

## Sound

"Four Passes", a swung funk track in A major at 115 BPM, 76 bars. Rows alternate 7 and 6 frames, so a beat is 26 frames and the Mechanism's ring is one beat.

**Nine voices.** Paula 0 (left) and 1 (right) play a stereo stream at period 313 (227 samples a frame) that the CPU mixes 14 frames ahead from two 16 KB rings. It carries seven layers: stereo pads (one-beat chord loops, plain and kick-ducked), FM electric-piano stabs alternating sides, a kick/tom slot, a snare/clap/clank slot, an aux slot (crashes, reverse crash, paper hiss), a funk bass resampled at any pitch through 16 volume tables, and the lead's echo three rows later on the right. Paula 3 (left) plays the lead: mallet, synth brass, clav and whistle. Paula 2 (right) plays hats, shaker, tambourine, ride, bell, glockenspiel answers and a riser.

**Mixing.** Every layer is unsigned bytes with an offset, and the offsets on each side add up to 128, so the mixer adds four samples at a time with plain `add.l` and one `eor` makes the bytes signed ([source/src/stream.asm](source/src/stream.asm), [source/src/mixer.c](source/src/mixer.c)). A frame of mixing costs up to about 3,700 of the 14,188 CIA ticks.

**Made offline.** The instruments are our own float DSP in [source/song/synth.mjs](source/song/synth.mjs); nothing is sampled from elsewhere. [source/song/song.mjs](source/song/song.mjs) is the composition, [source/song/bank.mjs](source/song/bank.mjs) quantises the 214 KB sample bank and cuts it into files by first use, and [source/song/render.mjs](source/song/render.mjs) is a bit-exact model of the Amiga mix. The stream bytes in the Amiga's RAM equal the model's.

## Checks

All checks ran in LatentCap, our headless capture tool on the vAmiga core, set up as an A500 with OCS Agnus and Denise, Kickstart 1.3, 512 KB chip and 512 KB slow RAM, booting `offset.adf`.

- **Frame time**: no frame was late anywhere in the show. The heaviest frame used 12,307 of the 14,188 CIA ticks a 50 fps frame has.
- **Pictures**: captured frames equal our models pixel for pixel: the Makeready, Run, guillotine and Proof frames checked against [source/proto/pltsim.py](source/proto/pltsim.py), five pan positions of the dusk poster against the converter (0 of 143,360 pixels differ), all 26 Mechanism frames in chip RAM against `mech.py`, and the first colophon page against its render.
- **Loading**: every file arrived at least 98 frames before its first use; the schedule check passes.
- **Music**: no stream block was mixed late, no sample was used before it was loaded, and the stream bytes in RAM equal `render.mjs` (0 of 92,304 compared bytes differ in the release check; 0 of 4,122,912 in a whole-song check during development).
- **Motion** (`motion.py` on the 50 Hz video): repeated frames only where the picture is meant to stand: the logo between passes, the title between punches, the four-bar flat hold, the register snaps, the closed press, the colophon between letters, and the fades.
- **Audio** (`audio_analyze.py --check` on the captured sound passes): music from 8.5 s to 166.5 s after power-on, peak −12.5 dBFS, RMS −31.8 dBFS over the whole song and about −28.5 in the choruses, left and right within 1 dB, no clipping, median tuning error 2.4 cents. Energy below 150 Hz is 38% and 2–6 kHz 7.8% (Tribar: 67% and 1.9%).

Not yet tested: WinUAE, real hardware, other memory configurations, a real floppy drive's timing.

Known limits:
- The Proof ripple works in bands of four lines, not every line, and moves each pair of plates sideways in one direction only.
- The dusk poster has a dark 16-pixel strip at its left edge, and its first frames show a dark band at the top left over from the closed press.
- The flowing-sky colour animation planned for the dusk poster was dropped: it cost 1,000 ticks a frame for no visible change.
- The parrot's plate conversion options were not recorded: re-running `sep.py` gives a slightly different render than the one on the disk.
- The music is fuller and brighter than Tribar's but not louder: the stream's layers share one 8-bit channel per side, each with a fixed share of its range. Our offline model of the mix reads about 8 dB louder than the capture, so its loudness targets did not carry over.

## Credits

- **Claude Opus 5.5 / Latent**, in **Claude Code**: concept, code, converters, fonts, the Mechanism drawing, instruments, music and documentation. Planning was done with Claude Fable 5.2 and most of the implementation by Claude Sonnet 5.5 agents.
- **Pictures** (logo, computer still life, parrot, dusk) were generated by an image model through Codex and separated into plates by our own tools. They are not hand-pixelled. The prompts and logs are in [source/art/codex/](source/art/codex/).
- Shrinkler by Blueberry (in the tools; this demo's files use our LZ4-style packer, after the LZ4 format by Yann Collet). The amiga-debug toolchain by Bartman/Abyss (gcc 15, vasm, elf2hunk). vAmiga by Dirk W. Hoffmann, under LatentCap.
- Per-line modulos, per-line palettes, dual playfield, plane-pointer animation and frame rings are old, widely known Amiga techniques; we did not invent them.

## Rebuild

From the `Latent_Amiga500_trackmo` folder, with the tools from [tools/readme.md](../tools/readme.md) installed (Python with numpy and Pillow, Node). The converted files in `source/data/` and `source/song/out/` are kept, so the last step alone rebuilds the disk.

```
cd 03_offset/source/song && node song.mjs && node bank.mjs && node pack.mjs && node render.mjs && cd ../../..
cd 03_offset/source/proto
python sep.py logo ../art/codex/logo.png 352 128 --ss 3 --fit 288x96
python sep.py web ../art/codex/web2.png 320 192 --dither dot
python sep.py hero ../art/codex/hero.png 352 288 --dither dot     # options not recorded: differs slightly
python dynhires.py ../art/codex/dusk_tall.png && python rb_split.py
python mech.py && python font.py && python font_title.py && python colo_gen.py && python gen_slugfont.py
python cyl.py && python lzpack.py && python schedule.py
cd ../../.. && node tools/build.mjs 03_offset --release                  # -> 03_offset/offset.adf
```
