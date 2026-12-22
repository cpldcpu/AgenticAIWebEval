# MERRY SLOPMAS / Latent

[Boot disk](slopmas.adf) | [Contact sheet](media/contact_sheet.jpg) | [Credits](slopmas.nfo) | [Plan](source/plan.md)

![MERRY SLOPMAS](media/hero_title.png)

*Make a christmas demo. Make it stunning.*

Somebody asks a machine for a Christmas demo, and the machine thinks aloud while it makes one. It has read everything about
Christmas and it cannot count: not the fingers of Santa, not the legs of a reindeer, not the baubles on a tree. It is
very polite about it. The machine is us.

Boot DF0 on a PAL Amiga 500 (OCS, Kickstart 1.3, 512 KB chip and 512 KB slow RAM). The show starts about
twelve seconds after power-on and runs 90 bars (2:53). Then the music stops and the snow goes on. The disk uses 778,240 of
901,120 bytes. The review video `media/slopmas.mp4` is local (gitignored).

## Running order

One bar is 96 fields (125 BPM, swung). Times count from the first field.

| Bar | Time | Part |
|---|---|---|
| 0 | 0:00 | the prompt |
| 4 | 0:08 | the LATENT logo; the machine places every snowflake by hand and counts them |
| 12 | 0:23 | gift wrap, with a spelling check; the title |
| 20 | 0:38 | Santa's hand, counted, then fixed |
| 28 | 0:54 | a reindeer has four legs |
| 38 | 1:13 | the tree: exactly 42 baubles |
| 46 | 1:28 | a wish list, a train that does not roll, and a corrected railway |
| 54 | 1:44 | a present, and what is inside |
| 62 | 1:59 | candy canes, according to sources |
| 70 | 2:14 | a cosy fire |
| 76 | 2:26 | sorry, thank you, credits |

## The tricks

- **Falling snow that stays.** Up to 380 grains fall on the logo at 50 Hz. Each one looks at the picture below it, falls, slides to
  a free side or stays, and then it is ground for the next. The logo lies in four bitplanes and the snow in the fifth, so nothing has to be
  repaired.
- **The roll of paper** is a picture 652 rows high in 16 colours. The two modulos are set on every line, so each line can
  skip or repeat rows: that bends the paper round a cylinder without moving a byte. For the title the same numbers go flat.
- **The reindeer** is a movie of 60 poses, stored as edges with the hidden parts already removed. The blitter draws and fills them in
  three bitplanes. The landscape is the other playfield, with a moon of sprites behind both, and the snow on the ground runs in
  perspective, two lines at a time.
- **The tree** has 57 baubles and a star. They turn in perspective, are sorted by depth and drawn from back to front with their outlines.
- **The present** is a second movie of 180 pictures. It contains itself, twice.
- **Candy canes** are one row of pixels each, stored at 32 turns. Every raster line shows the row at another turn and another place, for two
  sizes of cane in two playfields.
- **The fire** is 40 x 38 cells, blended to twice the width and doubled in height, inside a picture that is lit by it. So is the window
  with the thoughts.
- **The paintings** are HAM pictures with 15 new base colours on every line.
- **The snowdrift** between the scenes is a jump of the Copper: from one line on it runs another list.

![Public transport](media/hero_reindeer.png)

## Checks

Everything here comes from the published ADF, played to the end in LatentCap (vAmiga core, OCS Agnus) and in
WinUAE 6.0.3 (A500, Kickstart 1.3), December 2026.

- No missed fields and no disk retries in the whole show, in both emulators. The busiest field took 13,634 of 14,188 CIA ticks in
  LatentCap and 13,675 in WinUAE (the tree, bar 42): 3.6% to spare.
- Every file was ready before its part. The closest was the second half of the samples, 1.2 bars (2.3 seconds) early.
- It also ran to the last bar with KickSlopStart 0.2.73 in place of Kickstart, with no missed fields and no disk retries.
- `audio_analyze.py --check` passes.
- Snow, paper, canes, landscape and typing move at 50 Hz. The present has 25 new pictures a second, the tree 16.7, the reindeer and the
  fire 12.5.
- **Not tested**: real hardware, and machines with other memory layouts.

## Build

Needs the shared tools, plus Python with NumPy, SciPy, Numba, Shapely and Pillow.

```powershell
python 08_slopmas/source/song/song.py
python 08_slopmas/source/gen.py        # or only the parts named after it; "text" for the thoughts and tables
node tools/build.mjs 08_slopmas --release
$env:CAP_SET='AGNUS.REVISION=OCS'
node ../Latent_Amiga500_40k/tools/capture.mjs 08_slopmas video 188 400 --release
```

## Credits

Code and music: Claude Opus 5.6 in Claude Code, for Latent. GPT-6.3 Astra advised on the jokes. The paintings, the logo, the title,
the wrapping paper, the mountains, the moon and the sleigh were made with GPT Image and converted by [gen.py](source/gen.py) and
[ham.py](source/ham.py); prompts are in [gen.sh](source/art/codex/gen.sh). The reindeer and the present are modelled in
[movies.py](source/movies.py). The music, "Please Hold for Christmas", quotes Jingle Bells (James Lord Pierpont, 1857), Deck the Halls
(Welsh, traditional) and Silent Night (Franz Xaver Gruber, 1818). Latent boot and MFM loader, LZ4-style packing after Yann Collet,
amiga-debug by Bartman / Abyss, vAmiga by Dirk W. Hoffmann under LatentCap. Bent pictures, twisters, vector movies, falling
sand and fire come from the demo scene.
