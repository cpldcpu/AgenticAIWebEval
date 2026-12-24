# Reference: ten top-rated Spectrum 128 demos

A study of ten ZX Spectrum demos, made on 2026-12-24 by Claude Opus 5.6 in the manner of the
[C64 study](../Latent_C64_onefile/reference_demos.md).

**Selection.** The ten prods of type "demo" for the ZX Spectrum with the most net thumbs on Pouët (up minus down) that were released since January 2021.
Source: Pouët's data dump of 2026-12-23. The start year is our choice: without it, the top of the list is much older (mescaline synesthesia, 2009, 202 thumbs
up; aeon, 2008, 179). Thumbs add up over the years, so new demos stand lower; three from 2025 and 2026 follow in a [separate table](#newer-and-still-climbing).

**Method.** All demos ran from start to end in a headless Spectrum 128 and Pentagon 128, an early build of LatentCapZX on the core of [SpectREM](https://github.com/mikedaley/web-spec).
Runtimes, picture rates, idle time and register writes are measured in every frame. At 83 chosen frames every write to the paging port and the border, every attribute
write and the CPU time per address were recorded. For ganzfeld and STOPgenocide we also read parts of the published source. Sentences marked *(reading)* are our interpretation.
We could see and measure the sound, but not listen to it. The demos and pictures of them are not in this repository.

## Overview

| # | Demo | By, date | Pouët up / down | ZX-Art (votes) | File | Show |
|---|---|---|---|---|---|---|
| 1 | [unspoken](https://www.pouet.net/prod.php?which=96930) | Stardust, 2024-04 | 100 / 0 | 4.57 (18) | 78,053 tap | 2:30, end picture |
| 2 | [ganzfeld](https://www.pouet.net/prod.php?which=93967) | 3SC, 2023-03 | 98 / 0 | 4.48 (13) | 44,449 tap | 3:32, black |
| 3 | [In Color](https://www.pouet.net/prod.php?which=94083) | Darklite, Offence, 2023-04 | 90 / 0 | 4.45 (12) | 100,175 tap | 6:12, black |
| 4 | [Add Mortem](https://www.pouet.net/prod.php?which=103905) | Arise, Joker, 2025-04 | 82 / 0 | 4.45 (12) | 488,008 tap, loads during the show | about 3:28, then an endless end part |
| 5 | [Grongy time](https://www.pouet.net/prod.php?which=92900) | Eye-Q, 2022-11 | 71 / 0 | 4.33 (8) | 48,088 in four files, trd | about 5:30, then it starts again |
| 6 | [Add Astra](https://www.pouet.net/prod.php?which=95230) | Joker, Arise, 2023-09 | 69 / 0 | 4.43 (11) | 578,887 tap, loads during the show | 5:41, reset |
| 7 | [Elysium State](https://www.pouet.net/prod.php?which=92986) | Stardust, 2022-10 | 68 / 0 | 4.59 (19) | 106,696 in five files, trd, loads once more after 66 s | 2:53, end picture |
| 8 | [We Are The 8-Bits](https://www.pouet.net/prod.php?which=93964) | Hooy-Program, 2023-03 | 63 / 0 | 4.45 (12) | 75,451 tap | 3:15, end picture |
| 9 | [VOID](https://www.pouet.net/prod.php?which=87732) | Invaders, 2021-01 | 48 / 0 | 4.37 (9) | 80,143 tap | 7:40, then endless credits |
| 10 | [STOPgenocide](https://www.pouet.net/prod.php?which=93966) | Kitten Rescuers, Invaders, SinDiKat, 2023-03 | 47 / 0 | 4.37 (9) | 97,437 tap, loads its epilogue after 3:36 | 6:08, end picture |

Grongy time and Elysium State were found only as disk images and ran on the Pentagon model; the others ran on the 128. File sizes are those of the versions we ran.

## How fast they are

Each second of the show was put into a class by the number of new pictures in it. Idle is time in `HALT` or in a loop in which no register and no memory changes.

| Demo | 45 or more | 20 to 44 | 3 to 19 | still | Median per second | CPU idle |
|---|---|---|---|---|---|---|
| unspoken | 16% | 18% | 61% | 5% | 14 | 35% |
| ganzfeld | **91%** | 6% | 2% | 1% | 50 | **1%** |
| In Color | 26% | 54% | 9% | 11% | 25 | 21% |
| Add Mortem | 17% | 10% | 58% | 15% | 16 | 43% |
| Grongy time | 23% | 2% | 70% | 6% | 9 | 25% |
| Add Astra | 4% | 32% | 57% | 6% | 17 | 36% |
| Elysium State | 28% | 48% | 24% | 1% | 26 | 43% |
| We Are The 8-Bits | 19% | 5% | 48% | 28% | 6 | 69% |
| VOID | 3% | 10% | 65% | 21% | 8 | 27% |
| STOPgenocide | 22% | 25% | 44% | 9% | 17 | 31% |

**This is the biggest difference from the C64 list.** There, most demos move on every frame. Here only one does. Eight to twenty pictures per second are normal, because the CPU draws
every dot, and the audience accepts it.

## How they work

### 1 unspoken: a cut every few seconds

- Black, white and red; one shape or texture at a time: a lettering that is blown apart, a tunnel, solids built from dots, icons turned as thick slabs, a grid of dots, fractals.
- Drawn into the hidden one of the two screens and then shown, on average 14 times per second. Not from lack of time: in one traced frame the CPU waits for 96%, in another for 74%.
- **The timetable is fixed, not the speed.** On the Pentagon model it also lasts 2:30, and there it shows more pictures per second in most parts.
- **The music is a register stream:** 0 to 14 register writes per frame, 4.6 on average. Most of the others write 13 registers in every frame.
- **Lesson:** two and a half minutes, about twenty ideas, no scroller and no credits part. Editing carries it.

### 2 ganzfeld: everything at 50

- Named after what the eye does when it is shown nothing with a structure. It begins as a "System Diagnostic Test", and that text page is already a raster effect: 4,096 attribute writes per frame, a new set for each line.
- The title gives the rule: few colours, simple shapes, always in motion. Patterns of tiles, a field of particles, a landscape of tiles.
- **For long stretches it rewrites the whole bitmap in every frame:** 6,158 bytes per frame in the tile parts. In the traced frames 46 to 62% of the CPU time are `PUSH` instructions:
  two bytes in 11 cycles, fed by generated code.
- The source calls it "lagging behind the beam": the picture is drawn in pieces while the previous part of the screen has already been shown, so no second screen is needed.
- The CPU waits for 1% of the show.
- Its [source](https://github.com/3sc-demos/ganzfeld) is public, with many comments, but without a licence: read it, do not copy it.

### 3 In Color: colour where there is none

The Spectrum gives an 8 x 8 cell two colours. This demo spends itself on breaking that rule, in a different way each time:

| Second | What happens in a frame | Result |
|---|---|---|
| 0-12 | 197 writes to the paging port, one per line | two screens mixed line by line |
| 36-67 | **4,608 attribute writes: 24 columns on each of 192 lines** | cells of 8 x 1 |
| 98-113 | 3,024 attribute writes, 28 columns wide | a plasma whose colours change on 179 of 191 line borders |
| 179-190 | 195 screen switches at the end of the line, in an irregular order | a second picture appears inside the first |
| 68-82, 194-209 | about 60 switches, 1,800 to 2,000 attribute writes | colour cells of 8 x 2 at 50 Hz |
| 209-225, 260-291 | **30 switches, one every 8 lines but shifted by half a cell**, about 800 attribute writes | colour cells of 8 x 4 at about 25 Hz |

- The attribute code is unrolled: the traced frame visits 7,260 different addresses, with 42% of the time in `PUSH`, 16% in `POP`, 8% in loading the stack pointer.
- It says on screen what it is about: test cards, a colour bar, the word COLOR.

### 4 Add Mortem and 6 Add Astra: drawn pictures, streamed

- Trackmos: they load seven and six more times while they run, from tape or from a disk interface. The text file recommends DivMMC.
- Strong drawings carry them: skulls, astronauts, lettering. Between them vectors, dots and a chequered ribbon. Add Astra tells a story, opened by a title card, "act one".
- Add Mortem switches screens on 120 lines per frame in one part, so a text and a moving net of lines overlap without being mixed by the CPU.
- In the vector parts of Add Astra, 45 to 57% of the time is `PUSH`: clearing the screen costs more than the lines.
- These two are out of reach for a one-file section, but they show what the audience votes for.

### 5 Grongy time: sprites, faces, jokes

- 48 KB, and it feels full: a graphic artist's portfolio with a new gag every ten to twenty seconds, among them a Windows error message on a Z80.
- Technically modest. Most of it runs at 9 or 10 pictures per second. The turning faces use one stack trick after the other (24% `PUSH`, 21% `POP`).
- It has no end; it starts again.

### 7 Elysium State: the paging port as a brush

- **Two switches per line on 193 lines (386 writes per frame):** at the left edge of every line one screen, from a chosen column on the other. Both hold a complete picture, so
  a line of formulas turns into a drawing, and the drawing into a coloured portrait, without a single byte being copied. The port is written at cycle 23 and, for example, at 125 or 193.
- **A switch every four lines, 32 writes per frame:** colour cells of 8 x 4 for almost nothing. 26% of that frame are still idle.
- **6,144 attribute writes: all 32 columns on all 192 lines**, for the logo with its gradient. This ran on the Pentagon model, whose video chip never stops the CPU.
- Stands on its pictures: two large portraits.

### 8 We Are The 8-Bits: a song with gags

- To the idea of a well-known song about robots, three computers sing one line in ever new situations, with the words as subtitles.
- **The CPU waits 69% of the time**, more than in any other demo of the list. Pictures of flat colour that respect the cells, so there is no colour clash to hide.
- In the middle, one hard effect as a joke: a turning sheep in many colours, with up to two screen switches per line and 1,440 attribute writes per frame. The subtitle explains it.

### 9 VOID: a film

- Seven and a half minutes of science fiction in short shots: planets, a ship, a base, a portrait, a city, with a line of text below.
- 8 pictures per second are typical. The credits name the engine: objects on paths in a 16-bit space, with changing palettes.
- **One colour per shot.** Cyan, yellow, magenta or blue on black: that avoids the clash of colours and separates the scenes.
- For the portrait the code chooses one of the two screens on each of 194 lines, in an irregular order: the face appears out of torn stripes. In the first seconds it plays samples through
  the AY, more than 40 register writes per frame.

### 10 STOPgenocide: satire about plasmas and twisters

- "Whenever you do a plasma or twister, god kills a kitten." Then it does plasmas and twisters, well, and shows the consequences.
- The parts of six coders in one story. A kernel of a few hundred bytes runs a table: which bank, which part, which frame to wait for; the next part is unpacked while the music plays.
- The kitten twister renews 6 KB per frame with generated code (53% `PUSH`). The plasma changes attributes only.
- Its [source](https://github.com/mborik/STOPgenocide-forever2023-demo) shows a complete, scripted Linux build with sjasmplus and ZX0.

## Newer and still climbing

| Demo | By, date | Pouët up / down | ZX-Art (votes) | Show | Median per second | What we saw |
|---|---|---|---|---|---|---|
| [corvet](https://www.pouet.net/prod.php?which=104850) | Stardust, 2025-08 | 38 / 0 | 4.37 (9) | 2:44 | 10 | vectors only: one coloured tangle of lines after another, 4 music writes per frame |
| [Anabasis](https://www.pouet.net/prod.php?which=106103) | Stardust, 2026-04 | 32 / 1 | 4.33 (8) | 2:57 | 16 | particles that form letters, a portrait, water |
| [The Pencils](https://www.pouet.net/prod.php?which=106665) | Kpacku, 2026-07 | 32 / 1 | 4.45 (12) | 5:07 | 50 | black and white portraits, a story, small figures at the full rate |

## What they have in common

1. **Style before speed.** Only ganzfeld is fast throughout. The others choose the rate that the picture needs.
2. **Few colours at a time.** One or two colours on black in most scenes, or colours that follow the cells. In Color is the exception, and there it is the subject.
3. **The two screens are the special hardware.** The 128 has no sprites and no copper. It can switch between two complete screens with one `OUT` of 12 cycles.
   All ten use the second screen. Five of them (3, 4, 7, 8, 9) also switch in the middle of a frame: for a wipe, a mask, two pictures at once, or smaller colour cells.
4. **The stack is the blitter.** `PUSH` leads in traced frames of eight demos, all but unspoken and VOID.
5. **A cut every 5 to 20 seconds** *(reading)*. Even at 8 pictures per second nothing stays long.
6. **They end.** Seven of ten finish with an end picture, black or a reset.
7. **Two ways again:** a display trick as the event (2, 3, 7) or story, drawing and humour (4, 5, 6, 8, 9, 10). unspoken lives on its editing.

## What follows for Latent

- **Do not demand 50 pictures per second.** The C64 rule "at 50 fps, or a deliberate, steady 25" would exclude most of these ten. So our rule is: the music and raster effects never miss
  a frame, and every drawn part names its rate in the plan and keeps it.
- **Know what a frame buys.** Cycles without waiting for the video chip, of 70,908 per frame:

  | Work | Cycles |
  |---|---|
  | whole bitmap with `PUSH`, 6,144 bytes | 33,792 and loading the registers |
  | whole bitmap with `LDI` | 98,304: does not fit |
  | all 768 attributes with `PUSH` | 4,224 |
  | one line | 228 |

- Kelvin on the Plus/4 already animates through colour cells. Do not start the Spectrum with that.
- An agent can search. Good subjects: orders of screen switches, generated `PUSH` code, sequences of dots or lines that change as little as possible between two pictures.
- Do not repeat these: 8 x 1 colour as a demonstration, a wipe between two portraits, singing computers, kittens, a perception test.
- **Free on this list:** nobody uses the beeper together with the AY, and nobody lets the viewer do anything after the start.

## What the study says about our tools

All thirteen demos ran through without a visible fault. 31 moments in ten demos were then repeated in a second emulator, [JSSpeccy 3](https://github.com/gasman/jsspeccy3), from the same memory and registers, and four frames
each were compared dot by dot (320 x 240):

- **25 of 31 are identical in all four frames**, among them both 8 x 1 colour effects on the 128, the one with 32 columns on the Pentagon and the parts that rewrite the bitmap at 50 Hz.
- 5 differ, by 1 to 2,387 of 76,800 dots in a frame. All of them switch the screen in the middle of a line. Our smoke test shows the reason: the emulators apply such a write 4 cycles apart, which moves
  the edge by 16 dots for half of all cycles. We do not know which is right; [tools/readme.md](tools/readme.md#the-rhythm-of-the-video-chip) lists the cycles on which both agree. In Elysium State only the
  first frame differs.
- 1 (Grongy time) differs from the second frame on, by 3,949 dots; the cause is unknown.

No demo was compared with a real Spectrum.
