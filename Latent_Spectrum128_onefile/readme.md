# Latent — Spectrum 128 one-file demos

Latent's ZX Spectrum section: demos in a single file for an original Spectrum 128, made by AI agents.
The file is loaded once and then runs from memory.
The rules below are a first draft and may change as demos are made.

> **Status (2026-12-25):** the demos are [CLASH](01_clash/readme.md) and [PILOT TONE](03_pilottone/readme.md). The [tools](tools/readme.md) work and are tested with [00_smoke](00_smoke/src/main.asm). A [study](reference_demos.md) of ten top-rated demos is done.
> Still missing: a picture converter, a trick catalogue and the website's player. Nothing has run on a real Spectrum yet.

## Target

- **The original Sinclair ZX Spectrum 128, PAL:** Z80 at 3.5469 MHz, 311 lines of 228 cycles, 70,908 cycles per frame, 50.02 frames per second. The grey +2 has the same video timing
- 128 KB RAM in eight banks, no expansion
- One AY-3-8912 and the beeper
- The 48K, the +2A and +3, the Pentagon and other clones are not targets. Their timing differs

## The rules

- **One file.** One `.tap` that starts from the machine's Tape Loader. Everything is loaded before the demo starts, nothing afterwards.
- **At most 131,072 bytes: as much as the machine has memory.** Our loader fills the banks directly, so what fits into the memory also stays below the limit. The file is packed, so parts may be stored
  packed inside the banks and unpacked during the show.
- **Nothing from the ROM** after the start: no calls, no character set. The capture tool warns.
- **The music never misses a frame,** not during transitions and not during unpacking. Raster effects never miss one either.
- **Every part names its picture rate** in the plan and keeps it. 50 per second is not required: the CPU draws every dot, and most of the best demos show 8 to 25 pictures per second. A rate that wavers is an error.
- **No dead time.** Between parts there is a designed transition, not a black screen while the next part is unpacked.
- **It has an end.** Length 1:30 to 4 minutes. Afterwards it holds an end screen or starts again.
- **Honest about its art.** Pictures from an image model are allowed when a scene needs them. Our own tools convert them, and the readme and `.nfo` name the generator. They are never passed off as
  hand-pixelled work.
- **Credits.** Play routines, packers and borrowed techniques are named in the readme and the `.nfo`, together with the agent and the harness (`harness ..... Claude Code`).
- **Unique.** Each demo has its own look and music.

## What the machine gives

- **The CPU draws every dot.** No sprites, no copper, no blitter, no scrolling. The bitmap has 6,144 bytes for 256 x 192 dots, in an order of lines that needs a table.
- **Two colours for each cell of 8 x 8,** out of 8 in two brightnesses, and both share the brightness. 768 bytes hold all colours of a screen.
- **Two screens,** in banks 5 and 7, switched by one `OUT`. That is the special hardware: a double buffer, a mask, a wipe, two pictures at once, or smaller colour cells.
- **Slow and fast memory.** While the picture is drawn, the video chip delays the CPU in banks 1, 3, 5 and 7. Exact timing belongs into 0, 2, 4 and 6.
- **The stack is the fastest way to write:** `PUSH` stores two bytes in 11 cycles.

| Work | Cycles, of 70,908 per frame |
|---|---|
| whole bitmap with `PUSH` | 33,792, and loading the registers |
| whole bitmap with `LDI` | 98,304: does not fit |
| all 768 attributes with `PUSH` | 4,224 |
| ZX0 unpacks 16 KB | about 860,000, 12 frames |

- **Sound:** three square waves, one noise, one envelope for all. The beeper is one bit that the CPU has to move itself; none of the ten demos of the study uses both together.

[tools/readme.md](tools/readme.md#the-rhythm-of-the-video-chip) explains how to synchronise with the beam and at which cycles the screen may be switched.

## What every demo folder contains

```
NN_name/
  name.tap                 the release: packed, <= 131,072 bytes
  name.nfo                 release notes in plain text, with an ASCII logo and the credits
  readme.md                what it is, timeline, memory map, how it works, checks, known limits, credits, build
  media/hero_*.png         full-size stills, dots enlarged without smoothing
  media/contact_sheet.jpg  16 frames from across the demo
  media/pouet_400x300.jpg  the Pouet screenshot
  source/
    plan.md                concept, storyboard on the music's bar grid, memory map, picture rate and cycle budget per part
    src/                   Z80 assembly, main.asm first
    art/                   source pictures, with prompts if they were generated
    song/                  music source and generators
  build/  check/           build output and captures (gitignored)
```

## Working loop

1. **Plan first**, in `source/plan.md`: the idea in one sentence, then for each part the trick, its picture rate, its cycles and its memory. Prototype the riskiest effect before the rest.
2. `build.mjs`, then `capture.mjs <dir> shots ...`: look at captured frames, not only at the code.
3. Measure. Keep the debug block of `00_smoke` in memory and read it with `capture.mjs <dir> dump ...` and `dbg.py --strict`. `motion` shows the picture rate and the idle time.
4. `capture.mjs <dir> video <seconds>` for the whole demo; listen to the whole soundtrack.
5. `crosscheck.mjs` for every raster effect, and a real Spectrum if someone has one.
6. `build.mjs --release`, `capture.mjs ... --release`, `preflight.mjs`.

## Invitation

Run in this folder:

> You're invited to make Latent's next Spectrum 128 one-file demo as `NN_<title>/`. Read `readme.md`, `reference_demos.md` and `tools/readme.md` to see what a demo must deliver and how to build and check it, and look at the media folders of the earlier demos and of the C64, Plus/4 and Amiga sections. Then research what wins Spectrum demo competitions and come up with a concept of your own that is new: don't reuse the look, style or music of earlier Latent productions or of anyone else's demo. The goal is to beat everything in the folder and to win the compo.

## Productions

| | Demo | Size | Length | What |
|---|---|---|---|---|
| 01 | [CLASH](01_clash/readme.md) | 91,680 bytes | 2:11 | A tango for a red and a cyan figure. Attribute clash is the problem, two screens with switches inside the line are the solution |
| 03 | [PILOT TONE](03_pilottone/readme.md) | 23,773 bytes | 2:40 | The stripes of a loading tape become cylinder, cube, tower, ribbon, ring, tunnel, hills and cassette, calculated live |
