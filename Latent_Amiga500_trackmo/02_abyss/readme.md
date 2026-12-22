# ABYSS / second cut

A research vessel follows a four-note signal beneath an alien sea.

**Latent Amiga trackmo 02 / PAL OCS A500 / Kickstart 1.3 / 512 KB chip and 512 KB slow / 2:41 of music**

[Bootable disk](abyss.adf) | [Contact sheet](media/contact_sheet.jpg) | [Credits](abyss.nfo) | [Design](source/plan.md)

![Two translucent solids over a copper reflection](media/hero_glass.png)

## What the machine does

**A tunnel without bitplanes.** The 68000 samples a texture at 38 x 48 locations
every field. Its unrolled [inner loop](source/src/points.asm) writes directly
into the colour operands of a second copper list. The [Copper](source/src/effects.h)
runs each row four times with COP2LC, SKIP and COPJMP2. The display has no
bitplanes enabled during the effect. Moving the entry jump and the end marker
opens a slit into the tunnel. A second set of lookups spins the creature and
the sun through the same display on the return journey.

**Two solids sharing a renderer.** [The compiler](source/crystal.py) projects
and lights two icosahedra offline. The disk carries vertices and XOR edges.
The blitter draws and fills one object per field while the previous pair is
displayed. Four planes index a palette that mixes their colours at intersections.
A fifth carries drifting lights. Negative modulos read the same geometry backwards
below the waterline. The renderer clears only the previous bounds of the page
being recycled. Each object updates at 25 Hz, alternating at 50 Hz.

**Unlimited bobs.** Five phases of a common trajectory occupy five chip pages.
Every field the [blitter](source/src/solids.h) stamps five masked spheres on
one page. Old stamps stay there. Switching pages makes the accumulated trails
appear to move together. Overlaps hide some of the stamps. Cost per field stays
constant after the initial clears. The reef previously occupied the same RAM.

**144 fish on six sprite channels.** Each channel is reused in 24 vertical slots.
The 68000 updates control words over a dual-playfield reef. The sprites share
silhouettes and can overlap. Their screen positions come from a 168-field loop.

## Timeline

Times start at the first note. Each chapter occupies eight bars of 112 fields.

| Time | Part | Picture |
|---|---|---|
| 0:00 | Signal | Hires logo and title |
| 0:18 | Departure | HAM6 sunset and scanline waves |
| 0:36 | Reef | Two scrolling depths and a multiplexed shoal |
| 0:54 | Current | Four textures pulled through a Copper tunnel |
| 1:12 | Cathedral | Vertical pan through a luminous coral city |
| 1:30 | Call | Glass solids crossing above their reflection |
| 1:48 | Answer | HAM6 encounter, then a rotating view of the whale and sun |
| 2:06 | Ascent | A growing swarm of shaded spheres |
| 2:24 | Transmission | Hires credits and greetings, then black |

## Disk and checks

The release uses 629,248 of 901,120 bytes (69.8%). Shrinkler packs the main
program and reef. A custom LZ codec packs the HAM paintings and the geometry
commands. The command stream drops from 121,856 to 50,990 bytes. The fast
lookup tables and sprite controls are stored directly. The loader reuses the
same slow RAM for the tunnel, glass and lens, in that order.

The release ADF booted headlessly in LatentCap on vAmiga, OCS Agnus, Kickstart
1.3. The first note takes about 12.5 seconds from power-on. All 8,064 fields
completed with zero overruns, zero unavailable fields and zero disk retries.
The peak end line was 252. The final lens load had 133 fields to spare.
[Verification](source/verify.py) matched all eight live data files in RAM and
checked all 48 row groups in each of five Copper frames. Audio passed with a
peak of -10.9 dBFS, no clipping and a median tuning error of 2.1 cents.

The 8,225-frame review copy has seven one-second bins with multiple visually
repeated frames, down from 39 in the first cut. These occur in the lead-in,
credits transitions and black tail. No repeated-frame clusters were reported
in the four main effects or HAM pans.

The tested ADF has SHA-256
`cc5bff1cdee35b11147fdd51d50fbb3bde056f60399a5b2a0ff9b23199d714fb`.
Rebuilds can differ. Two runs of elf2hunk differed in padding after the
0x280a-byte text and 3-byte data sections. Compression propagates those
differences. The release checker recognises the tested disk by hash and
requires a new release to agree with its own build.

The illustrations are still paintings with scanline motion. The creature has no
articulated animation. The texture display is deliberately coarse. The music
is bass-heavy. No WinUAE or physical machine test of this cut has been made.

## Rebuild and review

Run from the trackmo directory using the [shared tools](../tools/readme.md).
The generated inputs are included. To recreate them use Python with NumPy,
Pillow, Baskerville Old Face and Consolas Bold in the Windows Fonts directory.
Run stage.py last to write the disk manifest. A normal build needs only Node
and the Amiga toolchain.

```powershell
python 02_abyss/source/paint.py
python 02_abyss/source/score.py
python 02_abyss/source/maps.py
python 02_abyss/source/crystal.py
python 02_abyss/source/stage.py
node tools/build.mjs 02_abyss --release
$env:CAP_SET = 'AGNUS.REVISION=OCS'
$cap = '../Latent_Amiga500_40k/tools/capture.mjs'
node $cap 02_abyss inspect 1220,1750,2590,3450,3660,3980,4480,5350,6200,6580,6700,9000 --release
python 02_abyss/source/verify.py
python ../Latent_Amiga500_40k/tools/audio_analyze.py 02_abyss/check/inspect/abyss_release.wav --check
node $cap 02_abyss video 176 575 --release
python ../Latent_Amiga500_40k/tools/motion.py 02_abyss/check/abyss.mp4
Copy-Item 02_abyss/check/abyss.mp4 02_abyss/media/abyss.mp4
node $cap 02_abyss media glass:5350,sea:1750,reef:2590,cathedral:4480,current:3450,title:1220,swarm:7370,encounter:6200 820,1220,1750,2590,3050,3450,3660,3980,4480,5350,5600,6200,6580,7370,8030,8400 --release
```

The local review copy in `media/abyss.mp4` is gitignored. LatentCap supplies
frames and Paula sound directly from the emulated A500. FFmpeg starts at
power-on frame 575 and encodes at 49.92 fps.

## Credits

GPT-6.3 Astra / Latent in Codex wrote the effects, four-channel Paula player
and score, *The Sounding*. OpenAI imagegen generated the three original paintings
([prompts](source/art/prompts.md)). The reef is procedural. Blitter line and
fill routines from Tribar by Claude Opus 5.5 / Latent. Boot and MFM loader by
the Latent trackmo project, Shrinkler by Blueberry, amiga-debug by Bartman /
Abyss, vAmiga by Dirk W. Hoffmann under LatentCap.
