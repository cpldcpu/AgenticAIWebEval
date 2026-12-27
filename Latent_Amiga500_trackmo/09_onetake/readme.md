# ONE TAKE / Latent

[Boot disk](onetake.adf) | [Contact sheet](media/contact_sheet.jpg) | [Credits](onetake.nfo) | [Plan](source/plan.md)

![A lamp in front of a carved face](media/hero_face.png)

*One light. One take. No cuts.*

A small light wakes up in the dark and goes through five rooms. It never leaves the screen and the camera never cuts. It finds a name in
a carved wall, and a face that does not like to be woken.

Boot DF0 on a PAL Amiga 500 (OCS, Kickstart 1.3, 512 KB chip and 512 KB slow RAM). The show starts about sixteen seconds after
power-on and runs 69 bars (2:12). The disk uses 883,200 of 901,120 bytes. The review video `media/onetake.mp4` is local (gitignored).

## Running order

One bar is 96 fields (125 BPM). Times count from the first field.

| Bar | Time | Room |
|---|---|---|
| 0 | 0:00 | the wall: LATENT, the title, the face |
| 16 | 0:31 | a breath |
| 18 | 0:34 | smoke, which has plans |
| 28 | 0:53 | a glass ball in a painted room |
| 41 | 1:18 | the credits, in stone |
| 55 | 1:45 | a desk, from morning to night |

## The tricks

- **The lit walls.** The picture on the screen never changes. It is a still half-brite picture in which a colour does not mean a colour but a
  piece of surface: every eight lines have 28 of them, each also in half brightness. The Copper loads those 28 colours again
  for every eight lines, and a stream from the disk says how bright each piece is, 12.5 times a second with the steps between worked out.
  Relief, cast shadows and flicker were computed beforehand from height maps. The wall is 592 lines high and scrolls.
- **The smoke** was simulated in three dimensions on a PC. The Amiga gets 25 pictures a second, up to 251 new tiles of 8 x 8 pixels in each,
  while the disk is still reading the rest of it. Each line has its own 15 colours.
- **The glass ball** rolls and flies in front of a HAM painting. In HAM a pixel is only a change of its left neighbour, so anything that moves
  smears its surroundings. The ball uses only the 16 fixed colours, and behind its right edge three pixels set blue, red and green back
  to what the painting has there. It shows what is right behind it, 1.8 times larger, and is drawn anew for each of its 25 pictures a second.
- **The desk** is a lit wall again, with 49 sets of colours from dawn to night. The monitor shows the first room.
- **No cuts.** While one room plays, the next one is read, unpacked and prepared. The loader reads a track while it decodes the last one.

![A glass ball in a painted room](media/hero_room.png)

## Checks

Everything here comes from the published ADF, played to the end in LatentCap (vAmiga core, OCS Agnus), December 2026. The glass ball was
rebuilt on 2026-12-27; the WinUAE 6.0.3 row (A500, Kickstart 1.3) and the check for flashes are from the version before.

- No missed fields in the whole show. Busiest field in CIA ticks, of 14,188:

  | | wall | smoke | ball | credits | desk |
  |---|---|---|---|---|---|
  | LatentCap | 6,198 | 12,354 | 12,435 | 8,098 | 6,006 |
  | WinUAE, version before | 6,129 | 12,370 | 12,177 | 8,098 | 5,993 |

- The smoke's buffer never held less than 37 KB before the end of the file. The light was never late.
- It also runs to the end with KickSlopStart in place of Kickstart, with no missed fields. In each run the loader read one track twice.
- No flash and no jump between two fields in the video. `audio_analyze.py --check` passes.
- Light, scrolling and the spark move at 50 Hz, the smoke and the ball at 25.
- **Not tested**: real hardware, and machines with other memory layouts.

## Build

Needs the shared tools, plus Python with NumPy, SciPy, Pillow and PyTorch (for the smoke). [plan.md](source/plan.md) has the order of the generators.

```powershell
python pack.py                          # in 09_onetake/source, after the generators
node tools/build.mjs 09_onetake --release
```

## Credits

Code and music ("Carry the Light"): Claude Opus 5.6 in Claude Code, for Latent. The reliefs, the desk and the painted room were made with
GPT Image (prompts in [gen.sh](source/art/codex/gen.sh)) and lit and converted by our own tools. Latent boot and MFM loader, LZ4-style
packing after Yann Collet, amiga-debug by Bartman / Abyss, vAmiga by Dirk W. Hoffmann under LatentCap. Palette tricks, streamed
pictures and HAM bobs have a long history in the demo scene.
