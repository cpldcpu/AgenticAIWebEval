# PRISM / Latent

[Boot disk](prism.adf) | [Contact sheet](media/contact_sheet.jpg) | [Credits](prism.nfo) | [Cube benchmark](bench/cube/cube.adf)

![PRISM on PAL OCS](media/hero_prism.png)

Boot DF0 on a PAL Amiga 500 with OCS, Kickstart 1.3, 512 KB chip and 512 KB
slow RAM. Music starts about seven seconds after power-on in LatentCap.
The show runs for 80 bars (2:34) and ends on black. The local review video
is `media/prism.mp4` (gitignored). The disk uses 437,248 of 901,120 bytes.

## Running order

Times start at the first note of *Glass Current*. Each bar lasts 96 fields.

| Bars from start | Approx. time | Effect |
|---|---|---|
| 0 | 0:00 | LATENT reflected by walking backwards through four planes |
| 8 | 0:15 | Three chrome bands. A 68000 loop chooses among 512 cross-sections on each of 224 lines and writes the Copper modulos |
| 20 | 0:38 | Two two-bit radial fields scroll independently on odd and even planes. The palette combines their phases |
| 36 | 1:09 | A shutter opens on the 32-colour title. A sweep changes the highlights before the beam expands |
| 44 | 1:25 | Textured trefoil, two camera paths and three materials |
| 56 | 1:48 | Mirror reprise while the next three files load |
| 60 | 1:55 | A checkerboard races towards the viewer. Palette cycling drives depth and the Copper steers each line |
| 70 | 2:15 | A vertical credits roll replaces the sunset above the moving road |

![Trefoil with travelling stripes](media/hero_knot.png)

## What the Amiga computes

[gen.py](source/gen.py) projects 144 poses of a threefold symmetric trefoil.
The host moves the camera in depth before calculating ray intersections,
then stores visible texture addresses, shading levels, spans and erase lists.
The geometry repeats every 5.76 seconds. The 68000 chooses the material,
scrolls its coordinates and looks up every visible texel in [map.asm](source/src/map.asm).
The second half reverses the horizontal pan and texture travel, changes the
material order and rotates the palette channels.

Two pairs of pre-expanded four-bit samples become four plane words via OR
and MOVEP.L. Eight blits gather the interleaved words into the back buffer.
The display repeats 80 x 96 logical pixels across 320 x 256 using 4-pixel
widths and a 3/2/3 line cadence. Eight Copper lists, pointer offsets and
BPLCON1 let the camera move one raster line or pixel between renders.

The four packed UV banks occupy 286,818 bytes on disk and expand to 510,110
bytes across chip and slow RAM. The ribbon and interference patterns lend
their memory to the first two banks. The title occupies both display buffers
until the beam gives main time to clear their guard rows. Two texture pages
double as the loader staging area. There is no disk I/O during mapping.

## Reproduce the review

From Latent_Amiga500_trackmo with the shared tools installed. Generated data
is included. Regeneration needs NumPy, Pillow and Windows Arial Bold Italic.
Run both Python generators in order if rebuilding the art or geometry.

```powershell
python 04_prism/source/gen.py
python 04_prism/source/show.py
node tools/build.mjs 04_prism --release
$env:CAP_SET='AGNUS.REVISION=OCS'
$cap='../Latent_Amiga500_40k/tools/capture.mjs'
node $cap 04_prism inspect 500,1300,2130,2800,3850,4170,4800,5340,6100,6410,6800,7400,8200 --release
python ../Latent_Amiga500_40k/tools/audio_analyze.py 04_prism/check/inspect/prism_release.wav --check
node $cap 04_prism shots (4585..5750 -join ',') --release
python -B 04_prism/source/verify.py
node $cap 04_prism media prism:4020,helix:2130,knot:4800,road:6410 500,1300,1740,2130,2370,2800,3290,3890,4020,4660,4800,4970,5240,5590,6410,7400 --release
node $cap 04_prism video 162 363 --release
python ../Latent_Amiga500_40k/tools/motion.py 04_prism/check/prism.mp4
Copy-Item 04_prism/check/prism.mp4 04_prism/media/prism.mp4
```

These measurements describe the published ADF. After the shared decoder
update, a development build showed the first mapped frame at 4592. For
development checks use [the tools workflow](../tools/readme.md#headless-regression-checks)
to capture fresh frames and select the development dump with `--build`.

LatentCap / vAmiga with OCS Agnus showed the first published mapped frame at 4591.
All 1,152 display fields matched the projection across 377,487,360 pixels,
allowing three levels per 8-bit RGB channel for emulator conversion.
The final DBG! dump at 8200 showed 576 renders, zero missed swaps, zero
disk retries and a peak render of 22,015 CIA ticks against 28,376 per pair.
The peak measured VBL body took 8,549 ticks against 14,188 per field.
Audio QA passed. The motion scan flagged fades, title holds between light
sweeps, black at the end and paired fields where
the camera rounds to the same position. WinUAE and physical hardware remain
untested.

## Credits

GPT-6.3 Astra in Codex for Latent. Original music and sample synthesis in
[song.py](source/song.py), Paula replay adapted from ABYSS. OpenAI imagegen
generated the title illustration ([prompt](source/art/prompt.md), [converted preview](source/art/indexed.png)).
The other graphics are procedural or typeset in Arial Bold Italic.
Latent boot and MFM loader, [shared LZ decoder](../tools/lzdec.i) derived from OFFSET,
shared lzmain.py using an LZ4-style format after Yann Collet, amiga-debug
by Bartman / Abyss and LatentCap using Dirk W. Hoffmann's vAmiga.
