# Halcyon

An Aegean twilight-to-dawn 40k intro for a stock PAL Amiga 500. Three generated Mediterranean coastal illustrations—quantized to 12-bit OCS bitmaps and compressed with PackBits RLE—are fused with real-time Copper sky gradients, negative-modulo water reflections, Blitter-filled 3D Glenz polyhedra, Dual Playfield `3+3` parallax, a 50 fps time-shifted tunnel, and a 64-color Extra Half-Brite nocturnal observatory, all driven by a 125 BPM Balearic soundtrack synthesized in integer 68000 at boot.

**Latent Amiga 02 · 38,220 bytes packed · 2:03 of music (64 bars) · Amiga 500, OCS, PAL · Kickstart 1.3 & AROS · 512 KB chip + 512 KB slow RAM**

[Bootable disk](halcyon.adf) · [Executable](halcyon.exe) · [Contact sheet](media/contact_sheet.jpg) · [Credits](halcyon.nfo)

![Dusk Approach — Lighthouse & Copper Water Mirror](media/hero_lighthouse.png)

Write `halcyon.adf` to a floppy or boot it in an emulator configured as a stock A500 (PAL, OCS, Kickstart 1.3 or AROS, 512 KB chip + 512 KB slow RAM). `halcyon.exe` also runs from the CLI. The left mouse button quits cleanly back to the CLI.

## Sequence

Times below count from bar 0 of the soundtrack (`frame 1650` / `33.0 s` from power-on under Kickstart 1.3: `~8.4 s` floppy boot + `~24.6 s` Shrinkler decrunch and synth precalc).

| Time | Bars | Part |
|---|---|---|
| −0:25 | – | Copper horizon progress gauge while 14 Paula instruments render into Chip RAM. |
| 0:00 | 0–10 | **Dusk Approach.** 16-color lighthouse on a coastal cliff over a 12-bit Copper sunset gradient, negative-modulo rippling water reflection, 5th-plane title overlay, and hardware-sprite seabirds. |
| 0:19.2 | 10–22 | **Astrolabe.** Double-buffered 3-bitplane 3D Blitter line+fill Glenz crystal & inner golden diamond over a beat-reactive Copper twilight sky and parallax sprite starfield. |
| 0:42.2 | 22–34 | **Archipelago.** OCS Dual Playfield (`3+3`): foreground temple colonnade swaying in front of procedural Aegean islands, solar rays, and shimmering water, plus a Copper split-screen drop-shadowed greetings scroller. |
| 1:05.3 | 34–46 | **Solar Corona.** 50 fps time-shifted 4-plane ring tunnel pre-rendered across 8 symmetry buffers and cycled via Copper pointer swaps with morphing 16-color palettes and orbiting sprite sparks. |
| 1:28.3 | 46–56 | **Nocturne Observatory.** 6-bitplane 64-color Extra Half-Brite (EHB) nocturnal dome and moonlit bay revealed by a Copper curtain, with beat-pulsed moonlight and 8 shooting-star sprites. |
| 1:47.5 | 56–64 | **First Light.** The lighthouse returns under a warm lavender-to-gold dawn Copper gradient and calm turquoise reflection with credits, fading out to the CLI at 2:03. |

## Pictures & Generated Art Disclosure

- **Honest art disclosure:** The three bitmap illustrations (*Lighthouse*, *Colonnade*, and *Observatory*) were **generated with Nano Banana** (via Antigravity's `image-generator`) rather than hand-pixelled. They were then cropped, quantized to exact 12-bit OCS RGB444 palettes, and encoded with [tools/img2amiga.py](../tools/img2amiga.py) (`--rle` PackBits byte-RLE), and unpacked on demand into Chip bitplanes.
- **Dusk Approach / First Light** ([part_lighthouse.c](source/src/part_lighthouse.c)): `320×160` 4-bpl nibble+RLE artwork (`6,044 B` RLE) with Color 0 keyed to `#000` so an 80-step Copper `COLOR00` gradient shines behind the cliff, plus a 5th bitplane for crisp text. At scanline `204`, `BPLCON0` switches to 4 planes and the Copper writes negative `BPLxMOD` (`-80` / `-120` / `-40`) with per-line sine `BPLCON1` ripples for a zero-CPU water reflection.
- **Astrolabe** ([part_astrolabe.c](source/src/part_astrolabe.c)): 100% procedural double-buffered `320×160×3` bitplanes (`38.4 KB`), rotated in fixed point with `muls.w` (`muls16`), XOR edge-plotted per scanline (`y0..y1-1`), and solid-filled in one descending `IFE` Blitter pass per plane (`blit_area_fill`).
- **Archipelago** ([part_archipelago.c](source/src/part_archipelago.c)): `BPLCON0 = $6600` Dual Playfield (`3+3`). PF1 (`320×160` colonnade, `14,344 B` RLE, color 0 transparent) sways horizontally while PF2 (`352×160` procedural sun/islands/sea) scrolls independently via `BPLCON1` high nibble and per-line wave shifts, above a 2-plane Copper split scroller with a 1-line offset drop shadow.
- **Solar Corona** ([part_corona.c](source/src/part_corona.c)): 100% procedural 4-plane ring tunnel (`8 × 5,120 B = 40 KB` Chip). Computes one `160×64` quadrant in temporary Slow scratch and stamps 8 frames by 4-way symmetry, then cycles `(t, t+2, t+4, t+6) & 7` across `BPL1PT..BPL4PT` at 50 fps.
- **Nocturne Observatory** ([part_observatory.c](source/src/part_observatory.c)): `320×180` 6-bitplane **EHB (64 colors)** chunky+RLE (`30,877 B` RLE), decoded row-by-row through a 68000 assembly `lsr.b`/`addx.b` chunky-to-planar loop (`dsp_unpack_chunky6` in [source/src/dsp.asm](source/src/dsp.asm)).

## Sound

The integer-only boot synth ([source/src/synth.c](source/src/synth.c) + [source/src/dsp.asm](source/src/dsp.asm)) uses parabolic sine and band-limited sawtooth tables to render 14 instruments into `~41.1 KB` (`42,116 B`) of individual `<= 4 KB` Chip buffers: kick, snare, closed/open hats, click-free sub+saw bass (`128`-sample cycle), plucked Aegean harp, clean-FM bell, Juno arp pluck, and **6 pre-rendered 3-voice chorus chord pads** (`Dm`, `Bb`, `F`, `C`, `Am`, `Dmaj` at `~7.2–7.7 kHz`, Paula periods `460–496`, using exact integer cycle counts over `4,096`-sample seamless loops).

The 64-bar track in D minor / F major at **125 BPM** (`6 frames/row`, `16 rows/bar = 1.92 s/bar`, `122.88 s`) is authored in [source/song/compose.mjs](source/song/compose.mjs) and played by [source/src/player.c](source/src/player.c) with mute-before-stop Paula DMA triggers, smooth pad attack swells, Q8 fixed-point envelopes, and delayed pitch-proportional vibrato.

## Memory & AROS Compatibility

- **Zero static Chip hunks:** all code, song patterns, and RLE bitmap data sit in `CODE.ANY`/`DATA.ANY`/`BSS.ANY` (`82,256 B` unpacked).
- **Fragmentation-proof Chip allocation:** instead of one large monolithic block, [source/src/gfx.c](source/src/gfx.c) allocates every sample, Copper list, and bitplane individually via `AllocMem(MEMF_CHIP | MEMF_CLEAR)` (largest single block `7,200 B`), and `sys_close_wb()` frees the Workbench screen bitmap at startup. Peak Chip RAM usage is `~95 KB` (`~41.1 KB` samples + `~8.6 KB` Copper/sprites + `<= 44 KB` active part), fitting inside stock `512K Chip + 512K Slow` on **both Kickstart 1.3 and AROS 68k** (where AROS leaves `~174 KB` fragmented Chip RAM and `~0 KB` free Slow RAM).

## Checks & Known Limits

- Verified in `LatentCap` (vAmiga core, PAL A500, OCS Denise, `512 KB` chip + `512 KB` slow) under **both Kickstart 1.3** (`halcyon_sheet.png`, full-res shots of all 6 parts, `162 s` MP4, clean return to CLI) and **AROS ROM** (`aros-20250219`, `halcyon_aros_sheet.png`, all 6 parts verified running).
- Audio verified with `tools/audio_analyze.py` and FFT pitch analysis: active audio `36.00 s .. 159.25 s` (`123.25 s`), Peak `-10.1 dBFS`, RMS `-27.4 dBFS` (`L -26.0`, `R -25.1`), Crest `17.2 dB`, stereo side/total `0.58`, `0` clipped samples, `0.0000` DC offset; all chord/lead/bass/bell fundamentals verified within `-4.1..+4.6` cents of concert pitch.
- Not yet tested on real A500 hardware or WinUAE interactive GUI.
- Startup takes `~26–27 s` after floppy load for Shrinkler decrunch (`82.3 KB`) + synth precalc, covered by `decrunch.txt` CLI art and the Copper horizon bar.

## Credits

- **Gemini 4 Neon / Latent**, in **Antigravity**: concept, 68000/C code, synth, music, toolchain improvements (`img2amiga.py`, `audio_analyze.py`, AROS `--ext` capture, `build.mjs` budget report), and documentation.
- **Azure**: direction and target brief.
- **Nano Banana** (`image-generator`): generated the three base Mediterranean illustrations converted by `tools/img2amiga.py`.
- **Tools & techniques**: Shrinkler by Blueberry; `amiga-debug` toolchain by Bartman/Abyss (`gcc 15`, `vasm`, `elf2hunk`, `exe2adf`); `vAmiga` core by Dirk W. Hoffmann under `LatentCap`; classic OCS negative-modulo reflections, Blitter `IFE` area fill, Dual Playfield split scrollers, EHB, and time-shifted 1-bpp ring tunnels.

## Rebuild

From `Latent_Amiga500_40k/`:

```
node 02_halcyon/source/song/compose.mjs
node tools/build.mjs 02_halcyon --release
node tools/capture.mjs 02_halcyon sheet 165 4
node tools/capture.mjs 02_halcyon sheet 175 4 --aros
node tools/capture.mjs 02_halcyon media lighthouse:2150,astrolabe:3250,archipelago:4350,corona:5500,observatory:6400,dawn:7450 1850,2150,2450,2900,3250,3550,4050,4350,4650,5150,5500,5850,6400,6750,7250,7450
node tools/capture.mjs 02_halcyon video 162
```
