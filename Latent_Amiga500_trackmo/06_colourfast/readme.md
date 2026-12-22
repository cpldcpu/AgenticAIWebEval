# COLOURFAST / Latent

[Boot disk](colourfast.adf) | [Contact sheet](media/contact_sheet.jpg) | [Credits](colourfast.nfo) | [Plan](source/plan.md)

![COLOURFAST](media/hero_title.png)

*Hold. And. Modify.*

HAM is the Amiga's 4096-colour mode: a pixel either takes one of 16 colours, or holds what is to its
left and modifies one component. That is a chameleon: it holds on, and it modifies its colour. This one
follows a blue butterfly through eight pictures and nine effects, and every one of them is shown in HAM.

Boot DF0 on a PAL Amiga 500 (OCS, Kickstart 1.3, 512 KB chip and 512 KB slow RAM). The show starts about
ten seconds after power-on, runs 103 bars (3:51) and ends on black. The disk uses 892,416 of 901,120
bytes. The review video `media/colourfast.mp4` is local (gitignored).

## Running order

One bar is 112 fields (107 BPM, swung). Times count from the first field.

| Bar | Time | Part |
|---|---|---|
| 0 | 0:00 | curtains of light: hold, and, modify |
| 4 | 0:09 | the LATENT logo; colour runs through its scales |
| 8 | 0:18 | title picture |
| 12 | 0:27 | three twisted vines, in worlds without blue, red or green |
| 20 | 0:45 | picture: the trunk |
| 24 | 0:54 | flight through a canyon |
| 32 | 1:12 | picture: the eye |
| 36 | 1:21 | two texture-mapped tunnels |
| 44 | 1:39 | the eye rolls after the butterfly |
| 48 | 1:48 | picture: the lamps |
| 52 | 1:57 | red, green and blue lamps, then rings; three plates meet and are a picture |
| 60 | 2:15 | picture: the cube |
| 64 | 2:24 | the cube, texture-mapped in perspective |
| 72 | 2:42 | rotozoomer |
| 76 | 2:51 | the solid chameleon |
| 84 | 3:08 | the chameleon changes its colours |
| 92 | 3:26 | good night, with the credits |

## The tricks

- **Pictures.** The Copper loads 15 new base colours on every raster line, in the order in which the line
  needs them. The encoder searches base colours and pixels together.
- **The video chip as a fill routine.** In the curtains, the vines and the solid only the pixel where
  a colour *begins* is drawn. All others say "keep", so the chip fills the shape while it displays it.
- **The solid.** The model has 593 faces. Hidden surfaces were removed before, on a PC, and only the
  borders between two colours are left, as straight pieces: 1,000 to 1,700 pixels to set for a picture of
  320 x 200. The model is symmetrical, so half of the turn is the other half in the mirror.
- **Worlds.** A pixel that keeps its colour must still modify one component. Swapping two bitplane
  pointers, or fetching one plane less, chooses which: blue, red or green is then zero everywhere.
- **The skin.** On the hero and on the logo, the red and blue of a whole stripe live in one colour
  register per line. One blit per stripe moves a wave of colour through all of its scales.
- **4096-colour chunky pixels.** With seven planes switched on, the chip fetches four and takes the two
  control planes from registers that never change. Every pixel is one RGB word; the blitter turns
  words into planes. Tunnels, eye, canyon, cube and rotozoomer all use it, at 80 x 64.
- **The canyon.** Eighty lines of sight, each a piece of code written in advance. A picture takes three fields.
- **The cube.** Exact perspective at the corners of 16 x 8 cells. Inside a cell all rows walk the same way
  through the texture, so the way is written into sixteen instructions once: 16 cycles a pixel.
- **The lamps.** One picture per colour component. The three move on their own, the blitter takes
  every fourth column from each, and the chip adds the light.
- **The wipes.** Ending the control planes early lets each line hold its last colour to the border.

![The solid chameleon](media/hero_solid.png)

## Checks

Everything here comes from the published ADF, played to the end in LatentCap (vAmiga core, OCS Agnus) and in
WinUAE 6.0.3 (A500, Kickstart 1.3), December 2026. The ticks are from LatentCap.

- No missed fields in the whole show. The busiest field took 14,041 of 14,188 CIA ticks, in the
  textured cube; the vines peak at 13,926 and the solid chameleon at 13,904. That is 1-2% to spare, so they are the first
  thing to look at if a real machine disagrees.
- No disk retries, and every file was loaded and unpacked before its part.
- `audio_analyze.py --check` passes.
- The canyon, the cube and the solid chameleon draw one picture every three fields on purpose.
  The tunnels, the eyeball and the rotozoom run at 25 Hz, the curtains, vines, lamps and rings at 50 Hz.
- `motion.py`: long repeats only in the picture holds and the ending.
- **Not tested**: real hardware.

## Build

Needs the shared tools, plus Python with NumPy, SciPy, Numba, OpenCV and Pillow.

```powershell
python 06_colourfast/source/song/song.py
python 06_colourfast/source/gen.py     # --art converts the pictures and textures again
node tools/build.mjs 06_colourfast --release
$env:CAP_SET='AGNUS.REVISION=OCS'
node ../Latent_Amiga500_40k/tools/capture.mjs 06_colourfast video 242 380 --release
```

## Credits

Code, music and direction of the pictures: Claude Opus 5.6 in Claude Code, for Latent. The pictures, the
two logos, the butterfly and the textures were made with GPT Image and converted by
[gen.py](source/gen.py) and [ham.py](source/ham.py). The solid chameleon
is modelled in code, in [solid.py](source/solid.py). Prompts are in [gen.sh](source/art/codex/gen.sh) and
[style.txt](source/art/codex/style.txt). Latent boot and MFM loader, LZ4-style packing after Yann
Collet, amiga-debug by Bartman / Abyss, vAmiga by Dirk W. Hoffmann under LatentCap. Sliced HAM, the
seven-plane trick, blitter chunky-to-planar and the effects themselves come from the Amiga scene.
