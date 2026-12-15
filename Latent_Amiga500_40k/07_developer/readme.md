# Developer

A 40k intro set in a darkroom at night. In photography, the *latent image* is the picture that exposure leaves in the film, invisible until the developer brings it out. Every picture in this intro comes out of moving film grain, and every part hands over to the next through the grain or through something the previous part left on screen: the title becomes the leader of a film strip, the circled negative becomes the print in the tray, the last print dissolves into the contact sheet, the frame under the loupe goes to the enlarger, and the finished print is hung on the drying line.

**Latent Amiga 07 · 35,504 bytes packed · 2:24 of music · Amiga 500, OCS, PAL · Kickstart 1.3 · 512 KB chip + 512 KB slow RAM**

[Bootable disk](developer.adf) · [Executable](developer.exe) · [Contact sheet](media/contact_sheet.jpg) · [Credits](developer.nfo)

![A print developing in the tray](media/hero_tray.png)

Write `developer.adf` to a floppy or insert it in an emulator set up as a stock A500 (Kickstart 1.3, 512 KB chip RAM, 512 KB slow RAM) and boot. `developer.exe` also runs from the CLI. The left mouse button quits; at the end of the music the intro returns to the CLI.

## Sequence

Times count from the first note. From power-on, the floppy boot and unpacking take about 28 s in our captures, most of it the Kickstart 1.3 boot.

| Time | Bars | Part |
|---|---|---|
| 0:00 | 0–8 | **Safelight.** A switch clicks, the red safelight flickers on over the grain. LATENT develops and goes back into the grain, then the title DEVELOPER develops and stays. |
| 0:17.9 | 8–20 | **Negatives.** The light table switches on under the title, which is now printed on the black leader of a film strip. The strip glides past three negatives and stops on the crane. A grease-pencil circle draws itself around it, the negative turns positive and the light swells to white. |
| 0:44.8 | 20–36 | **Tray.** On white paper, the crane develops under the safelight while the tray rocks and the picture ripples. At bar 28 the second print, a wet street. Each print goes back to grain. |
| 1:20.6 | 36–48 | **Contact sheet.** Twelve frames in three strips develop out of the grain, with frame numbers and grease marks, and the lights come on. A loupe glides over the sheet and magnifies what is under it. A grease circle marks frame 10, the stairs, and the loupe settles there. |
| 1:47.5 | 48–56 | **Enlarger.** The stairs, projected as a negative, hunt for focus with the music and land sharp. The lamp goes off with the darkroom timer's bell. Under the safelight the print develops, and the room lights come on. |
| 2:05.4 | 56–64 | **Drying line.** The paper around the print darkens to the wall; the print hangs from a wire by two pegs and sways while the credits type themselves underneath. Lights off: grain, then black. |

## The developing engine

Most parts use one engine ([source/src/dev.c](source/src/dev.c)). Five low-res bitplanes: planes 1, 3 and 5 hold the picture in 8 greys (A); planes 2 and 4 hold either 4 levels of noise (B, grain mode) or a second picture (image mode). The copper shows the noise bitmap at a new random offset every frame, so the grain moves at 50 Hz without the CPU touching a pixel.

The 32 colours are a mix of the picture's grey and the noise level for every (A, B) pair, recomputed each frame from a development value `t`, a light level, a toning (safelight red, warm paper, neutral) and a negative flag. Developing a picture, toning it, turning a negative positive or fading to white paper is therefore palette work: 32 colour moves a frame.

- **Image mode** puts the same canvas in A and B, offset by a few pixels, and mixes them by a weight. The enlarger's defocus is that ghost image plus a per-line `BPLCON1` jitter that flips every frame, so the focus hunt moves smoothly at any speed, not in whole-pixel steps.
- **Per-line `BPLCON1`** from a copper list gives the tray's ripple and the drying line's sway: each row of the print shifts in proportion to its distance from the pegs, like a pendulum's shear.
- **Four-plane mode** in the contact sheet frees colours 16–31 for the loupe's sprites and leaves the blitter more bus time.

## Pictures

- **Film strip:** an 896-pixel-wide, 4-plane strip scrolled by bitplane pointers and `BPLCON1`, over a copper gradient that is the light table. The negatives are the photos' greys reversed and toned orange.
- **Contact sheet:** crops of the three photos and box-averaged thumbnails, made at startup. The loupe magnifies by pixel doubling from a clean copy of the sheet, with a table, into a buffer. One cookie-cut blit per plane, through a round mask, draws it and restores the loupe's old position in the same pass. The blitter has priority over the CPU while it runs. The ring is four sprites, its colours mixed with the paper's.
- **Grease marks:** the circles are drawn as one stroke: the mark's pixels are sorted by angle around its centre at startup, then plotted a few per frame.
- **Fonts:** a Codex-drawn condensed alphabet, cut into glyphs and scaled to 16, 11 and 8 pixels by [source/song/art.py](source/song/art.py), with 2-bit antialiasing (coverage of each pixel blended against the background).

The art in [source/art/codex/](source/art/codex/) was made with Codex's image generator (gpt-6.3-astra): three night photographs (a harbour crane, a wet street, stairs), the LATENT and DEVELOPER lettering, the film-edge font and the grease marks (circle, X, OK). The photographs are AI-generated, not pictures of real places. [source/song/art.py](source/song/art.py) converts them to 8 greys, run-length encodes the photos, and writes [source/src/art.c](source/src/art.c); nothing was retouched by hand.

## Sound

A slow trip-hop track in A minor, 107 BPM (a bar is 2.24 s), 64 bars. The synth ([source/src/synth.c](source/src/synth.c), inner loops in [source/src/dsp.asm](source/src/dsp.asm)) renders all instruments at startup: a soft kick, the darkroom timer's tick as the hi-hat, a brushed snare, a warm bass, an electric piano with tine partials, minor- and major-ninth pads, water drips, a timer bell and a noise wash. It runs in steps while the first parts already play, so the music starts after the first instruments are ready.

The song comes from [source/song/song.mjs](source/song/song.mjs) as 72 patterns. The VBL replayer in [source/src/player.c](source/src/player.c) drives the four Paula channels: drums, bass, pads and wash, keys with drips and the bell. All parts take their timing from the song position, so the pictures stay on the beat even if a frame is late.

## Checks

All checks ran in LatentCap, our headless capture tool on the vAmiga core, set up as an A500 with OCS Denise, Kickstart 1.3, 512 KB chip and 512 KB slow RAM. The intro boots from the ADF, plays to the end and returns to the CLI.

- Every part finishes its work within one frame: the debug counters show no overruns over the whole intro. The latest end lines are title 106, strip 251, tray 94, sheet 243, enlarger 107 and drying line 206 (of 312).
- A frame-by-frame repeat check of the 50 Hz video ([tools/motion.py](../tools/motion.py)) finds no stalled effect. The repeated frames that remain are holds and slow fades: the title card before the strip, the end of the strip's ease-out, the negative-to-positive and white fades (the palette has 4 bits per channel), white paper before each print, the loupe resting on frame 10, the sharp projection before the bell, and the final black.
- Audio: peak −9.2 dBFS, no clipping, median tuning error 3.8 cents (`tools/audio_analyze.py --check` passes).

Not yet tested: WinUAE, real hardware, other memory configurations, and the AROS ROM.

Known limits:
- About 28 s from power-on to the first note, mostly the Kickstart 1.3 floppy boot.
- The title card holds still for about 3 s before the light table switches on under it.

## Credits

- **Claude Opus 5.5 / Latent**, in **Claude Code**: concept, code, synth, music, conversion tools and documentation.
- **Codex** (OpenAI, gpt-6.3-astra image generation): the photographs, lettering, font and grease marks, generated on prompts written by Claude.
- **Azure**: direction. Asked for an intro done properly, with bitmap art instead of code-generated fonts and with real transitions between the parts, and asked for the antialiased lettering.
- Shrinkler by Blueberry. The amiga-debug toolchain by Bartman/Abyss (gcc 15, vasm, elf2hunk); exe2adf by Bonefish/Reality. vAmiga by Dirk W. Hoffmann, under LatentCap.
- Copper gradients, per-line `BPLCON1` shifts, cookie-cut blits and sprite overlays are old, widely known Amiga techniques.

## Rebuild

From the `Latent_Amiga500_40k` folder, with the tools from [tools/readme.md](../tools/readme.md) installed:

```
python 07_developer/source/song/art.py
node 07_developer/source/song/song.mjs
node tools/build.mjs 07_developer --release
node tools/capture.mjs 07_developer media tray:4100,title:2190,strip:3250,sheet:6400,focus:6950,print:7450,line:8050 1900,2190,3250,3850,4100,4500,4900,5300,5600,6000,6400,6950,7450,7560,7750,8050
node tools/capture.mjs 07_developer video 176
```

`--release` writes `developer.exe` and `developer.adf` into this folder. The capture video goes to `check/developer.mp4` (not in the repository); `media/developer.mp4` is a smaller re-encode for review, also not in the repository:

```
ffmpeg -i 07_developer/check/developer.mp4 -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart 07_developer/media/developer.mp4
```

Frame numbers count from power-on in LatentCap.

## Folder

- `developer.exe`, `developer.adf`, `developer.nfo`, `readme.md`: the release.
- `media/`: stills, contact sheet and Pouet screenshot (plus the review video, not in the repository).
- `source/`: everything that makes it. `src/` (C and 68000 assembly), `song/` (the song and the art converter), `art/codex/` (the generated pictures and the Codex logs), `art/preview/` (the converted art, for checking) and `plan.md` (the working notes).
