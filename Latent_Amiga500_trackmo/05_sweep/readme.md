# SWEEP / Latent

[Boot disk](sweep.adf) | [Contact sheet](media/contact_sheet.jpg) | [Credits](sweep.nfo) | [Plan](source/plan.md)

![SWEEP](media/hero_sweep.png)

*Move a point: a line. Move a line: a plane. Move a plane: a solid. Move a solid: time.*

A caretaker with a broom sweeps a dot through the dimensions. Every effect does the same thing in
its own way: it moves something small and keeps the trail.

Boot DF0 on a PAL Amiga 500 (OCS, Kickstart 1.3, 512 KB chip and 512 KB slow RAM). The first dot
falls about ten seconds after power-on. The show runs 104 bars (3:20) and ends on black. The disk
uses 369,664 of 901,120 bytes. The review video `media/sweep.mp4` is local (gitignored).

## Running order

One bar is 96 fields (125 BPM). Times count from the first dot.

| Bar | Time | Part |
|---|---|---|
| 0 | 0:00 | a dot bounces on the beat while the disk loads |
| 4 | 0:08 | picture: **point**, then the title with the sweeper walking under it |
| 10 | 0:19 | a dot lattice grows into a line, a plane, a cube and a tesseract |
| 18 | 0:35 | solid things made of dots: a torus, two linked rings, a planet |
| 24 | 0:46 | the LATENT logo rises from the sea |
| 26 | 0:50 | picture: **line** |
| 29 | 0:56 | kefrens bars |
| 37 | 1:11 | a line tunnel with three echoes |
| 43 | 1:23 | picture: **plane** |
| 46 | 1:28 | flight through five chequered planes |
| 54 | 1:44 | chequerboards in perspective, with three echoes |
| 62 | 1:59 | picture: **solid** |
| 65 | 2:05 | a glass solid with 32 faces |
| 75 | 2:24 | picture: **time** |
| 78 | 2:30 | a cube that shows another moment on every raster line |
| 90 | 2:53 | picture: **good night** |
| 93 | 2:59 | the lattice folds back into one dot, with the credits |

## The tricks

- **The broom.** A picture is swept out of one raster line: modulo -40 repeats a row for as long as
  the Copper likes. The fold that passes over the pictures holds one row for 14 lines, then jumps.
- **Dots by addition, in perspective.** Each field turns the object's three axes into three small
  tables. A dot is one entry of each, added: two ADDs, no multiplication. The sum holds depth and place
  in one word, and a 128 KB table set gives the pixel for every place at every depth, so there is no
  division either. The torus and the planet are symmetrical, so every sum gives two dots.
- **The logo in the sea.** Below the horizon the Copper shows the same rows again, backwards and every
  second one (modulo -120), with a darker palette and a wave in the scroll register on each line.
- **Bars.** There is one line of bitmap memory. The CPU follows the beam and draws one more bar
  into it behind the beam on each of the 256 lines.
- **Echoes.** Tunnel and boards draw one bitplane per field. The four planes on the screen are four
  different moments, and the palette does the rest.
- **Five planes of chequers.** Each is two rows of memory. The Copper picks one of them per line.
- **Glass.** Front faces, back faces and outline are three planes of lines filled by the blitter.
  The solid turns at 25 Hz over two fields; the Copper moves it across the screen at 50 Hz.
- **Time.** 24 frames of a solid lie in memory. Each raster line is fetched from another one.

![Bars](media/hero_bars.png)

## Checks

Everything here comes from the published ADF, played to the end in LatentCap (vAmiga core, OCS Agnus) and in
WinUAE 6.0.3 (A500, Kickstart 1.3), December 2026. The ticks are from LatentCap.

- No missed fields in the whole show. The busiest field took 13,846 of 14,188 CIA ticks, at
  the start of the tunnel: 2-4% to spare in several scenes, so they are the first thing to look at if a real machine disagrees.
- No disk retries, and every file was loaded and unpacked before its part.
- `audio_analyze.py --check` passes. The first version sounded
  odd to its first listener: chords with a semitone inside and an unwritten melody. This is the second.
- `motion.py`: repeated frames only in picture holds, in the opening and ending, and in the glass
  part, where the solid itself turns at 25 Hz.
- **Not tested**: real hardware.

## Build

Needs the shared tools, plus Python with NumPy, SciPy and Pillow, and the Cooper Black font.

```powershell
python 05_sweep/source/song/song.py
python 05_sweep/source/gen.py          # --art converts the pictures again
node tools/build.mjs 05_sweep --release
$env:CAP_SET='AGNUS.REVISION=OCS'
node ../Latent_Amiga500_40k/tools/capture.mjs 05_sweep video 212 380 --release
```

## Credits

Code, music and direction of the pictures: Claude Opus 5.6 in Claude Code, for Latent. The pictures,
the two logos and the sweeper's walk were made with GPT Image and converted to Amiga
palettes by [gen.py](source/gen.py). Prompts are in
[gen.sh](source/art/codex/gen.sh) and [style.txt](source/art/codex/style.txt). Latent boot and MFM
loader, LZ4-style packing after Yann Collet, amiga-debug by Bartman / Abyss, vAmiga by Dirk W.
Hoffmann under LatentCap. The effects are classics of the Amiga scene.
