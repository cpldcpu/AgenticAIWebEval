# Latent — Atari ST one-file demos

Latent's Atari ST section: demos in a single program file for a plain 520ST, made by AI agents.
The file is loaded once and then runs from memory.
The rules below are a first draft and may change as demos are made.

> **Status (2026-12-29):** [MY TURN](01_my_turn/readme.md) and [SELVAGE](02_selvage/readme.md) are the first two demos. The [tools](tools/readme.md) work and are tested with [00_smoke](00_smoke/src/main.s), and the website has a player.
> Still missing: a packer, a picture converter and a study of the best-rated ST demos. So far only [one demo](reference_demos.md) has been studied. Nothing has run on a real ST yet.

## Target

- **Atari 520ST, PAL, colour monitor:** 68000 at 8.02 MHz, 313 lines of 512 cycles, 160,256 cycles per frame, 50.05 frames per second
- 512 KB RAM. TOS and its screen take a part of it: plan with 420 KB for code, data and BSS together
- YM2149: three square waves, one noise, one envelope
- No blitter, no STE features (4,096 colours, DMA sound, hardware scrolling), no monochrome monitor

## The rules

- **One file.** One `.prg` that starts from the desktop or from an `AUTO` folder. Nothing is loaded afterwards.
- **At most 98,304 bytes (96 KB)** as a file, and at most 430,080 bytes in memory. The build checks both.
- **Nothing from the TOS** after the start: no calls, no system font, no Line-A. Taking over the machine at the start and giving it back at the end are allowed. TOS versions differ; the demo should not.
- **The music never misses a frame,** not during transitions and not while something is calculated.
- **Every part names its picture rate** in the plan and keeps it. A rate that wavers is an error. `capture.mjs check` counts late pictures.
- **No dead time.** Between parts there is a designed transition, not a black screen while the next part is calculated.
- **It has an end.** Length 1:30 to 4 minutes. Afterwards it holds an end screen or starts again. The space bar leaves the demo.
- **Honest about its numbers.** If a demo claims a record, the readme says what is counted, how it was measured and what the comparison leaves out.
- **Honest about its art.** Pictures from an image model are allowed when a scene needs them. Our own tools convert them, and the readme and `.nfo` name the generator. They are never passed off as
  hand-pixelled work.
- **Credits.** Play routines, packers and borrowed techniques are named in the readme and the `.nfo`, together with the agent and the harness (`harness ..... Claude Code`).
- **Unique.** Each demo has its own look and music.

## What the machine gives

- **The CPU draws every dot.** No sprites, no copper, no blitter. The strength of the machine is a fast, regular CPU: every access to memory falls on a grid of 4 cycles, and the picture steals nothing from it.
- **320 x 200 in 16 colours out of 512.** Four bitplanes, interleaved word by word: 8 bytes hold 16 dots. One long word reaches two planes of the same 16 dots.
- **The start of the screen moves in steps of 256 bytes.** It is read once per frame, shortly before the interrupt: set it before raster line 310 or it comes a frame later.
- **The palette takes effect at once.** Four planes can hold two pictures of three colours, or four of one, and the palette shows one after the other.
- **Timer B counts lines** of the picture. That gives a colour change per line without counting cycles.

| Work | Cycles, of 160,256 per frame |
|---|---|
| clear 32,000 bytes with `MOVEM.L` of 14 registers | 68,600 |
| `OR.B Dn,d16(An)` | 16 |
| `OR.L Dn,d16(An)`, two planes of 16 dots | 24 |
| `ORI.L #bits,d16(An)`, the same without a register | 32 |
| `MOVEM.L` of 7 addresses from a table | 76 |

More of this in [tricks.md](tricks.md).

## What every demo folder contains

```
NN_name/                   name: at most 8 letters, digits or _, as TOS stores it
  name.prg                 the release, <= 98,304 bytes
  name.nfo                 release notes in plain text, with an ASCII logo and the credits
  readme.md                what it is, timeline, how it works, checks, known limits, credits, build
  media/hero_*.png         full-size stills, dots enlarged without smoothing
  media/contact_sheet.jpg  16 frames from across the demo
  media/pouet_400x300.jpg  the Pouet screenshot
  source/
    plan.md                concept, timeline on the music's bar grid, memory map, picture rate and cycle budget per part
    src/                   68000 assembly, main.s first
    gen/                   generators for data and music
  build/  check/           build output and captures (gitignored)
```

## Working loop

1. **Plan first**, in `source/plan.md`: the idea in one sentence, then for each part the trick, its picture rate, its cycles and its memory. Prototype the riskiest effect before the rest.
2. `build.mjs`, then `capture.mjs <dir> shots ...`: look at captured frames, not only at the code.
3. Measure. Keep the `DBG!` meter of `00_smoke` in memory and read it with `capture.mjs <dir> check <seconds>`; `marks` shows on which raster line the work ends.
4. `capture.mjs <dir> video <seconds>` for the whole demo; listen to the whole soundtrack.
5. `build.mjs --disk` makes a floppy image: a real ST if someone has one, or another emulator.
6. `build.mjs --release`, `capture.mjs ... --release`, `preflight.mjs`.

## Invitation

Run in this folder:

> You're invited to make Latent's next Atari ST one-file demo as `NN_<title>/`. Read `readme.md`, `tricks.md`, `reference_demos.md` and `tools/readme.md` to see what a demo must deliver and how to build and check it, and look at the media folders of the earlier demos and of the Amiga, C64, Plus/4 and Spectrum sections. Then research what wins Atari ST demo competitions and come up with a concept of your own that is new: don't reuse the look, style or music of earlier Latent productions or of anyone else's demo. The goal is to beat everything in the folder and to win the compo.

## Productions

| | Demo | Size | Length | What |
|---|---|---|---|---|
| 01 | [MY TURN](01_my_turn/readme.md) | 43,560 bytes | 1:49 | An answer to a dot record: eight rotating bodies of 16,128 dots in two colours, the last one of 32,256, at 50 pictures per second |
| 02 | [SELVAGE](02_selvage/readme.md) | 81,320 bytes | 1:42 | A two-colour loom with 32,768 distinct lit positions on every refresh |
| 03 | [420 SPRITES](03_s420/readme.md) | 308,642 bytes | loop of 7 s | A record screen outside the rules (size, no end): 420 sprites on the curve of An Cool's 360, from 91 stored frames that are each used in up to four ways |
