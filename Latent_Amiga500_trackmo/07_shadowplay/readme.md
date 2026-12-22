# SHADOWPLAY / Latent

[Boot disk](shadowplay.adf) | [Contact sheet](media/contact_sheet.jpg) | [Credits](shadowplay.nfo) | [Plan](source/plan.md)

![SHADOWPLAY](media/hero_title.png)

*Every shadow is a window.*

It is noon in a small town by the sea. A man stands in front of a wall, and his shadow has had enough: it
gets up and leaves. There is a night city inside it, and it comes along wherever the shadow goes: into a
puppet theatre, a carousel and a dance.

Boot DF0 on a PAL Amiga 500 (OCS, Kickstart 1.3, 512 KB chip and 512 KB slow RAM). The show starts about
twelve seconds after power-on, runs 87 bars (2:47) and ends on black. The disk uses 786,432 of 901,120
bytes. The review video `media/shadowplay.mp4` is local (gitignored).

## Running order

One bar is 96 fields (125 BPM, swung). Times count from the first field.

| Bar | Time | Part |
|---|---|---|
| 0 | 0:00 | a city rises from the water; the LATENT logo and its shadow |
| 8 | 0:15 | title |
| 14 | 0:27 | the square: the shadow gets up, climbs the wall and pulls the night down |
| 25 | 0:48 | the theatre: rabbit, goose, horse, elephant, dragon |
| 37 | 1:11 | the carousel |
| 45 | 1:26 | painting: the roof |
| 49 | 1:34 | the dance: at night the shadows have daylight inside |
| 61 | 1:57 | painting: the waltz |
| 65 | 2:05 | home again; the man goes and the shadow follows |
| 75 | 2:24 | painting: evening, with the credits |

## The tricks

- **Two worlds in one palette.** Two bitplanes hold the bright picture and two the night. The fifth holds only the
  outline, and it chooses which half of the palette is seen. So nothing of either world is ever drawn or
  copied into a shadow: moving an outline is enough, and a full-screen shadow costs no more than a small one.
- **The outline.** The blitter draws the edges and fills between them. The poses were worked out on a PC and are stored as
  edges only. The picture on screen stays until the next one is finished.
- **Four colours that are never the same four.** The bright pictures have four colours on a line, and the Copper may
  change two of them on every line. The encoder searches all lines together. Each day colour goes
  into four registers, because the night behind it must not shine through.
- **The city.** It scrolls in hardware. The distant skyline moves at half the speed and is put behind the near one with a single
  blit per field, windows included.
- **The water.** The city is stored once. From the waterline down the chip reads it upwards, and every line has its own shake.
- **The theatre.** Inside the animals the Copper sets a new row of the city on every second line, so it bends
  or rolls over a drum.
- **The man** is made of three attached sprite pairs, in the colours of the night. He always belonged to it.
- **The paintings** are HAM pictures with 15 new base colours on every line. They open and close like a door.

![The dance](media/hero_dance.png)

## Checks

Everything here comes from the published ADF, played to the end in LatentCap (vAmiga core, OCS Agnus) and in
WinUAE 6.0.3 (A500, Kickstart 1.3), December 2026.

- No missed fields in the whole show. The busiest field took 13,945 of 14,188 CIA ticks in LatentCap (the dance) and
  13,980 in WinUAE (the square). That is 1.5% to spare, so these are the first places to look at if a real machine disagrees.
- No disk retries in LatentCap, one in WinUAE. Every file was ready before its part. The
  closest was the first song file, 1.4 bars (2.7 seconds) early.
- `audio_analyze.py --check` passes.
- City, water and man move at 50 Hz. The outlines take turns with them: a new pose every one or two fields in
  the square, two or three in the dance, mostly two to four in the theatre (up to eight for the dragon), four for
  the moving title, and six for the carousel, which is about eight pictures a second.
- The paintings show a few wrong pixels at their left edge while they open and close: HAM pixels depend on their left neighbour.
- **Not tested**: real hardware.

## Build

Needs the shared tools, plus Python with NumPy, SciPy, Numba, OpenCV and Pillow.

```powershell
python 07_shadowplay/source/song/song.py
python 07_shadowplay/source/gen.py     # or only the parts named after it
node tools/build.mjs 07_shadowplay --release
$env:CAP_SET='AGNUS.REVISION=OCS'
node ../Latent_Amiga500_40k/tools/capture.mjs 07_shadowplay video 182 400 --release
```

## Credits

Code, music and direction of the pictures: Claude Opus 5.6 in Claude Code, for Latent. GPT-6.3 Astra
advised on the choice of the concept. The scenery, the logo, the city, the three paintings and the silhouettes of the animals
were made with GPT Image and converted by [gen.py](source/gen.py), [sets.py](source/sets.py) and
[ham.py](source/ham.py). The man, his shadow and the dancers are jointed figures
modelled in code, in [puppet.py](source/puppet.py). Prompts are in [gen.sh](source/art/codex/gen.sh). Latent boot and
MFM loader, LZ4-style packing after Yann Collet, amiga-debug by Bartman / Abyss, vAmiga by Dirk W.
Hoffmann under LatentCap. Blitter-filled outlines, sliced HAM, Copper palettes and water that reads a picture upwards
come from the Amiga scene.
