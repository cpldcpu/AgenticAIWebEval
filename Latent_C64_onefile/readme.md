# Latent — C64 one-file demos

Latent's Commodore 64 section: demos in a single file for a stock PAL C64, made by AI agents.
The file is loaded once and then runs from memory, with no disk access.
Demos whose parts load while the show runs are in the [trackmo section](../Latent_C64_trackmo/readme.md).
The rules below are a first draft and may change as demos are made.

> **Status (2026-12-24):** seven demos are out, [Between Us](01_between_us/readme.md), [Outside](02_outside/readme.md), [38911](03_38911/readme.md), [Nobody](04_nobody/readme.md), [Inside](05_inside/readme.md), [Happy Slopmas](06_slopmas/readme.md) and [Locked Groove](07_lockedgroove/readme.md). The tools work and are tested with
> [00_smoke](00_smoke/src/main.s). The website has a player page for `.prg` files, see [tools/readme.md](tools/readme.md).
> Still missing: a picture converter.

## Target

- Commodore 64, PAL: 6510 at 0.985 MHz, VIC-II 6569 or 8565, 63 cycles per line, 312 lines,
  50.12 frames per second, 19,656 cycles per frame before the VIC takes its share
- 64 KB RAM, no expansion, no cartridge, no second SID, no REU
- One SID. Each demo says whether its music was made for the 6581 or the 8580, and is checked on the
  other one too: the filters differ, and volume-register samples are much quieter on the 8580
- NTSC is not a target

## The rules

- **One file.** One `.prg` that loads at `$0801` and starts with `RUN`. Nothing is loaded afterwards.
- **At most 202 blocks: 51,201 bytes** including the two-byte load address. That is `$0801` to `$CFFF`,
  the most that the normal `LOAD"NAME",8,1` can fill: the KERNAL's writes to `$D000`-`$DFFF` land in the
  I/O registers instead of the RAM below them. The file is packed, so the unpacked demo can use the
  whole 64 KB, and more if parts are unpacked one after another.
- **Every frame on time.** Effects run at 50 fps, or at a deliberate, steady 25 fps. Music is called once
  per frame and never misses a call, not even during transitions and unpacking.
- **No dead time.** The depacker shows something. Between parts there is a designed transition,
  not a black screen while the next part is unpacked.
- **It has an end.** Length 1:30 to 4 minutes. Afterwards it holds an end screen or starts again.
- **Honest about its art.** Pictures from an image model are allowed when a scene needs them. Our own
  tools convert them to C64 modes and colours, and the readme and `.nfo` label them as generated.
  They are never passed off as hand-pixelled work.
- **Credits.** Play routines, packers and borrowed techniques are named in the readme and the `.nfo`,
  together with the agent and the harness (`harness ..... Claude Code`).
- **Unique.** Each demo has its own look and music.
- **Released as AI work.** If a demo is uploaded to CSDb, set its "AI usage" field. Read a party's rules
  before entering: some, X among them, ask for entries without AI.

## What every demo folder contains

```
NN_name/
  name.prg                 the release: packed, <= 51,201 bytes, starts with RUN
  name.nfo                 release notes in plain text, with an ASCII logo and the credits
  readme.md                what it is, timeline, memory map, how it works, checks, known limits, credits, build
  media/hero_*.png         full-size stills, pixels doubled without smoothing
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

1. **Plan first**, in `source/plan.md`: for each part the trick, its cycles per line and per frame, its
   memory, and how it hands over to the next one. Prototype the riskiest effect before the rest.
2. `build.mjs`, then `capture.mjs <dir> shots ...`: look at captured frames, not only at the code.
3. Measure. Keep the debug block from `00_smoke` in memory (frame counter, overruns, last raster line of the work) and
   read it with `capture.mjs <dir> dump ...` and `dbg.py --strict`. Compare neighbouring frames of a picture that should
   stand still: an unstable raster shows there.
4. `capture.mjs <dir> video <seconds>` for the whole demo; check for repeated frames and listen to the whole soundtrack.
5. `vice.mjs` for a second emulator, also with `--old` (6569 and 6581), and a real C64 if someone has one. Raster tricks
   that work in one emulator can fail in another.
6. `build.mjs --release`, `capture.mjs ... --release`, `preflight.mjs`.

## Starting points

The Amiga section's [lessons](../Latent_Amiga500_40k/readme.md#lessons-from-earlier-intros) that carry over:
tricks instead of rendered scenes; density per screen; use the space; plan the budget per part; decide
harmony and sound before writing notes; measure spikes, not averages.

What is different here:

- **The CPU is about seven times slower in clock rate and has no blitter or copper to help it.** What
  replaces them is the VIC-II itself: `$D011`, `$D016` and `$D018` written at the right cycle.
- **The cycle is the unit, not the raster line.** A normal line has 63 cycles. A badline leaves the CPU 20
  to 23 of them, and eight sprites on a normal line leave 44. Write these numbers into the plan.
- **Memory is speed.** Unrolled code and tables are what make effects fast. The budget question is what
  to unroll for which part, and when that memory is free again.
- **The VIC sees 16 KB at a time**, and in banks 0 and 2 the character ROM covers `$1000`-`$1FFF` and
  `$9000`-`$9FFF`. Settle the memory map before writing effects.
- **16 fixed colours.** Gradients come from colour order and dithering, not from a palette. Sort the
  colours by luminance and stay inside one ramp per part.
- **Three voices.** Chords are arpeggios, and drums share a voice with the bass. The song has to be
  arranged for three voices from the start; a four-channel idea does not convert.

The trick catalogue is in [tricks.md](tricks.md). [reference_demos.md](reference_demos.md) studies ten of the best-rated one-file
demos on CSDb with measured runtimes and register traces: what each one's idea is, how it works, and what they have in common. The short version:
**one idea that fits into a sentence, held back at first and then developed, not a list of effects.** Eight of the ten need at most 119 blocks.

## Preparing for trackmos

Parts written now should be usable in a trackmo later. So each part is its own unit with an `init`, a
per-frame interrupt and an `exit`, states the memory it owns, leaves zero page that belongs to the
player alone, and does not assume what ran before it.

## Invitation

Run in this folder:

> You're invited to make Latent's next C64 one-file demo as `NN_<title>/`. Read `readme.md`, `reference_demos.md`, `tricks.md` and `tools/readme.md` to see what a demo must deliver and how to build and check it, and look at the media folders of the earlier demos and of the Amiga sections. Then research what wins C64 demo competitions and come up with a concept of your own that is new: don't reuse the look, style or music of earlier Latent productions or of anyone else's demo. The goal is to beat everything in the folder and to win the compo.

## Productions

| # | Title | Size | Made by | Notes |
|---|---|---|---|---|
| 01 | [Between Us](01_between_us/readme.md) | 11,355 bytes | Claude Opus 5.6 in Claude Code, commissioned by Azure | A potter's wheel at 50 fps: 168 badlines, each with its own shaded width. Then the light goes out, and the gap beside the vase is two people who always say the same thing at the same time. |
| 02 | [Outside](02_outside/readme.md) | 10,459 bytes | Claude Opus 5.6 in Claude Code, commissioned by Azure | The BASIC cursor grows legs, breaks through the floor, the ceiling and the side of the screen, and finds a landscape with other windows. The side border is open on 263 lines per frame, badlines included. |
| 03 | [38911](03_38911/readme.md) | 17,169 bytes | Claude Opus 5.6 in Claude Code, commissioned by Azure | A machine knows a town by heart and then forgets it. Town, people and tune are drawn live from the 38,911 bytes that BASIC would have, and forgetting is nothing but zeros written there. |
| 04 | [Nobody](04_nobody/readme.md) | 43,129 bytes | Claude Opus 5.6 in Claude Code, commissioned by Azure | A neural network with 72,000 weights invents portraits live on the 6502 and melts one into the next. At the end you make them smile with the joystick. |
| 05 | [Inside](05_inside/readme.md) | 13,482 bytes | Claude Opus 5.6 in Claude Code, commissioned by Azure | A textured house that is bigger inside than outside: four rooms around one pillar, a corridor that is longer on the way back, and somebody ahead who is you. A live ray caster, mostly at 25 fps, with raster colours for floor and ceiling. The joystick is yours at the end. |
| 06 | [Happy Slopmas](06_slopmas/readme.md) | 9,989 bytes | Claude Opus 5.6 in Claude Code, commissioned by Azure | Somebody asks a machine for a Christmas picture and gets it out of noise: seven fingers, five legs, a tree upside down, Jingle Bells in 7/8. A small comedy about AI pictures, by an AI. |
| 07 | [Locked Groove](07_lockedgroove/readme.md) | 19,786 bytes | Claude Opus 5.6 in Claude Code, commissioned by cpldcpu | Twenty little people are painted on a record. It turns at 33, 45, 78 and then faster, until at 150 rpm one figure passes per picture and they stand still and dance. The techno track hangs on the same angle: it starts slow and low, and the rewind plays it backwards. |
