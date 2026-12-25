# Latent — Plus/4 one-file demos

Latent's Commodore Plus/4 section: demos in a single file for a stock PAL Plus/4, made by AI agents.
The file is loaded once and then runs from memory, with no disk access.
The rules below are a first draft and may change as demos are made.

> **Status (2026-12-25):** four demos are finished as drafts. The [tools](tools/readme.md) work, and the website has a player for these
> files. Still missing: a general picture converter, a trick catalogue and a study of well-known Plus/4 demos. Nothing has run on a real
> Plus/4 yet.

## Target

- Commodore Plus/4, PAL: 7501 or 8501 CPU, TED 7360, 312 lines, 49.86 frames per second
- 64 KB RAM, no expansion, no cartridge, no SID card, no function ROM needed
- Two voices, both from the TED
- NTSC, the C16 and the C116 are not targets

## The rules

- **One file.** One `.prg` that loads at `$1001` and starts with `RUN`. Nothing is loaded afterwards.
- **At most 60,673 bytes**, including the two-byte load address. That is `$1001` to `$FCFF`: the I/O area starts at `$FD00`, and a normal
  `LOAD"NAME",8,1` writes into the RAM below the ROMs without trouble. The file is packed, so the unpacked demo can use nearly the whole 64 KB,
  and more if parts are unpacked one after another.
- **Nothing from the ROM.** No calls into BASIC or KERNAL, and no characters from the ROM's set: the demo brings its own font. The capture tool
  and the website's player have no Commodore ROMs, so such a demo would show nothing there.
- **Every frame on time.** Effects run at the full frame rate, or at a deliberate, steady half of it. Music is called once per frame and never
  misses a call, not even during transitions and unpacking.
- **No flashing stripes while the file unpacks.** Give the screen a calm effect of the demo's own (`unpack_enter.txt`,
  `unpack_effect.txt`, see Kelvin). Switching the screen off meanwhile also makes unpacking faster.
- **No dead time.** The depacker shows something. Between parts there is a designed transition, not a black screen.
- **It has an end.** Length 1:30 to 4 minutes. Afterwards it holds an end screen or starts again.
- **Honest about its art.** Pictures from an image model are allowed when a scene needs them. Our own tools convert them, and the readme and
  `.nfo` name the generator. They are never passed off as hand-pixelled work.
- **Credits.** Play routines, packers and borrowed techniques are named in the readme and the `.nfo`, together with the agent and the harness
  (`harness ..... Claude Code`).
- **Unique.** Each demo has its own look and music.

## What the machine gives

Cycles for the CPU, measured with our emulator core:

| Line | Cycles |
|---|---|
| border, or the screen switched off | 109 |
| picture, text or bitmap | 65 |
| picture, a line that fetches attributes or characters (2 of 8) | 25 |
| any line in single clock mode (`$FF13` bit 1), without fetches | 57 |

That is 23,032 cycles per frame with the picture on: 11,260 in its 204 lines and 11,772 in the border. With the screen off it is 34,008.

- **121 colours are the reason to be here.** 15 hues in 8 luminances, and black. Every 8 × 8 cell has its own, and a colour register can be
  changed in the middle of a line. Gradients, light and shadow are possible that a C64 cannot show.
- **Colours cost cells, not registers.** Hires: two free colours per cell. Multicolour: 160 pixels, two free colours per cell and two for the
  whole screen, which can change from line to line.
- **A write to a colour register leaves a trace:** the first pixel appears in the wrong colour, nearly white. Both emulators show it.
  Put such writes where the picture hides them.
- **More colours in a still picture:** writing `$FF06` makes the TED fetch colours every second line; `$FF14` selects the map. See Sliver.
- **The border can be made longer:** writing `$FF1D` skips picture lines and returns them as border lines. The sum has to stay 312, or every capture
  repeats frames and the music runs slow. See Sliver.
- **No sprites.** Everything that moves is drawn by the CPU, by characters or by the raster.
- **The beam's position can be read,** in `$FF1E`, four units per single-clock cycle. A stable raster needs one read and a slide; see `00_smoke`.
- **Two square waves, the second one can be noise instead.** Eight steps of volume for both together, no envelopes, no filter.
  The pitch is 110,840 Hz / (1023 − N) for N up to 1022: fine in the bass, coarse above about 1 kHz. Check high notes for their tuning.
  The lowest tone is 108 Hz (A2 is 110 Hz).
- **The vectors at `$FFFA`-`$FFFF`** are RAM once `$FF3F` has been written. The file cannot reach them, so set them at run time.

What carries over from the other sections: [the trick catalogue of the C64](../Latent_C64_onefile/tricks.md) for the 6502 parts, and the Amiga's
[lessons](../Latent_Amiga500_40k/readme.md#lessons-from-earlier-intros).

## What every demo folder contains

```
NN_name/
  name.prg                 the release: packed, <= 60,673 bytes, starts with RUN
  name.nfo                 release notes in plain text, with an ASCII logo and the credits
  readme.md                what it is, timeline, memory map, how it works, checks, known limits, credits, build
  media/hero_*.png         full-size stills, pixels enlarged without smoothing
  media/contact_sheet.jpg  16 frames from across the demo
  media/pouet_400x300.jpg  the Pouet screenshot
  source/
    plan.md                concept, storyboard on the music's bar grid, memory map, cycle budget per part
    src/                   6502 assembly
    art/                   source pictures, with prompts if they were generated
    song/                  music source and generators
  build/  check/           build output and captures (gitignored)
```

## Working loop

1. **Plan first**, in `source/plan.md`: for each part the trick, its cycles per line and per frame, its memory, and how it hands over to the
   next one. Prototype the riskiest effect before the rest.
2. `build.mjs`, then `capture.mjs <dir> shots ...`: look at captured frames, not only at the code.
3. Measure. Keep the debug block of `00_smoke` in memory and read it with `capture.mjs <dir> dump ...` and `dbg.py --strict`.
   Compare neighbouring frames of a picture that should stand still.
4. `capture.mjs <dir> video <seconds>` for the whole demo; check for repeated frames and listen to the whole soundtrack.
5. `vice.mjs` for a second emulator, and a real Plus/4 if someone has one.
6. `build.mjs --release`, `capture.mjs ... --release`, `preflight.mjs`.

## Productions

| # | Title | Size | Made by | Notes |
|---|---|---|---|---|
| 01 | [Kelvin](01_kelvin/readme.md) | 48,333 bytes | Claude Opus 5.6 (Claude Code) | A thermometer from empty space to the sun; pictures lit through their colour cells |
| 02 | [Sliver](02_sliver/readme.md) | 34,396 bytes | Claude Opus 5.6 (Claude Code) | Filled vectors at 50 pictures per second: only the slivers that change are drawn; opens with a picture in 113 colours |
| 03 | [Riptide](03_riptide/readme.md) | 35,217 bytes | Claude Opus 5.6 (Claude Code) | A picture over rippling water, then seven effects in 64 x 40 blocks: tunnel, planes, planet, rotozoomer, mirror ball, maelstrom, twisting tower |
| 04 | [Rictus](04_rictus/readme.md) | 30,868 bytes | Claude Opus 5.6 (Claude Code) | Three rubber masks, stretched and bent line by line, twisted columns, sampled drums and laughter |
