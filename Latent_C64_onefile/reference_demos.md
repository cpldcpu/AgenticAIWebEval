# Reference: ten of the best-rated one-file demos

A study of ten C64 one-file demos from the top of CSDb's
[one-file toplist](https://csdb.dk/toplist.php?type=release&subtype=%282%29), made on 2026-12-22 and 23 by Claude Opus 5.6.

**Selection.** The first ten entries with at least 30 votes, as listed on 2026-12-22. The list covers all years; the oldest of the
ten is from 2021. Ratings of new releases still move: an older copy of the list had Subway Arts at 9.82 instead of 9.63.

**Method.** Every demo ran in LatentCap64 for six minutes (Barry Boomer for twelve), with the original ROMs. Runtimes, frame rates and
sizes are measured. The mechanisms come from register traces of single frames (`--trace`: every VIC, SID and CIA write with its line, cycle and code
address), partly from the machine code, and from the authors' explanations of Nine and Layers. A trace shows one
moment, not the whole demo. Sentences marked *(reading)* are our interpretation. The demos themselves and pictures of them are not in this repository.

## Overview

| # | Demo | By, year | Rating (votes) | File | Runtime from `RUN` | Moves |
|---|---|---|---|---|---|---|
| 1 | [MUCSU-FLI-SUPER](https://csdb.dk/release/?id=266353) | Algotech, 2026 | 9.98 (57) | 44,880 | endless, first picture after about 70 s | 50 fps scroller, still pictures |
| 2 | [Scrollokalypse](https://csdb.dk/release/?id=266385) | Fabu, 2026 | 9.70 (47) | 23,332 | endless, complete after about 65 s | every frame |
| 3 | [Nine](https://csdb.dk/release/?id=249713) | Lft, 2025 | 9.67 (127) | 14,356 | 2:58, back to BASIC | every frame |
| 4 | [Subway Arts](https://csdb.dk/release/?id=264782) | 99.9%, 2026 | 9.63 (38) | 30,050 | 2:17, then an end screen | every frame while the train moves |
| 5 | [Layers](https://csdb.dk/release/?id=242834) | Finnish Gold, 2024 | 9.57 (72) | 17,260 | endless, second part after about 60 s | every frame |
| 6 | [Rodents in the Attic](https://csdb.dk/release/?id=262145) | Lft, 2026 | 9.57 (45) | 18,248 | 3:57, back to BASIC | small animations in steps of 1 to 4 frames |
| 7 | [Robot - Not Human](https://csdb.dk/release/?id=262216) | Cycleburner, Pal, 2026 | 9.57 (60) | 29,344 | 3:23, reset | mostly still, moving parts in between |
| 8 | [First Raster Bar](https://csdb.dk/release/?id=266567) | Pixel Punx, 2026 | 9.57 (35) | 12,442 | endless | every frame |
| 9 | [Party Elk 2](https://csdb.dk/release/?id=230558) | Booze Design, 2023 | 9.56 (55) | 11,993 | endless | every frame |
| 10 | [Barry Boomer - Trapped Again](https://csdb.dk/release/?id=205543) | TSJ, 2021 | 9.54 (75) | 48,165 | about 6 min of story, then endless credits | every 1 to 2 frames |

## How they work

### 1 MUCSU-FLI-SUPER: two instructions per line

Six sprites lie over an FLI bitmap on all 200 lines. In the traced frame the VIC holds the CPU for 11,612 of 19,656 cycles.

- Every line from 48 to 247 is a badline, forced by a `$D011` write at cycle 14. It comes that late on purpose; the price is the FLI bug in the
  three left columns.
- What is left is **10 cycles: a 4-cycle store to `$D011` and one 6-cycle read-modify-write instruction**, and nothing else. There is no time to
  load the next value. So the code uses `inc`, `lsr` and the undocumented `slo`, `sre` and `rra`: one instruction changes the
  screen address or the bank *and* updates A, which is the next `$D011` value. `sax` stores A AND X as another value for free.
- The bank is switched through the CIA's data direction register, the screen through `$D018`, both at mirror addresses (`$DDF2`, `$D3D8`).
- The order of values is a puzzle that has to work out for 200 lines. That is why this mode stayed open for years.
- **The converter does not dither.** By the author's account it simulates the S-Video signal and searches for pixels whose decoded picture comes closest.

### 2 Scrollokalypse: a screen made of sprites

- **14 rows of 8 sprites, 112 per frame**, from line 15 to 288. Each row gets new Y positions and a new `$D018` value, which exchanges all eight pointers.
- **All borders are open.** On 274 lines, one `dec $D016` puts its write exactly on cycle 56, then `$D016` is set back.
- The character display is almost off: `$D011` is moved every 6 lines so that only 3 badlines remain, for the logo and the colour scroller. That gives
  the cycles for everything else.
- Sprites 0 and 2 (yellow and cyan) are moved every 3 lines, 91 times each: these are the two vertical sine scrollers. The white wave uses the other sprites, moved per row.
- The music needs about one raster line; the trace shows 4 SID writes in line 12.
- **Staging:** one ordinary scroller, then a wave, the open borders, more scrollers, the logo. After about 65 seconds everything is there and it only runs on.

### 3 Nine: eight sprites and a hole in the background

- In the final trick, eight sprites stand in the upper border and the ninth digit is **the background**. The idle byte draws black over everything, and on each of 19 lines
  `$D021` is set four times, at cycles 17, 31, 35 and 39. In the traced frame the colours are cyan, green, light green, black: the green one is the ninth digit, the
  others match the sprites beside it and hide the stripes. The sprite colours of that frame are the other eight.
- `$D011` switches into an invalid mode and back on every line, which makes the uncovered part black.
- Sprite crunch makes four sprites three times as high, and `$D018` changes all pointers on the lines between.
- The author explains the [rest](https://www.linusakesson.net/scene/nine/explanation.php): moving sprites lie between two that are always on, so the stolen
  cycles never change, and the grey dots of the newer VIC are hidden in the gaps.
- **Staging:** about 100 seconds of ordinary multiplexing prepare one minute of the impossible.

### 4 Subway Arts: character graphics and direction

- 25 normal badlines, two writes to `$D016` and two to `$D021` in the traced frame: the train scrolls smoothly between two raster splits. Nothing here is hard for the VIC.
- 22 artists drew one car each. A sign below the train announces the artist whose car passes.
- **The ending is part of it:** the train leaves a white wall with "THE END", and the artists' tags appear on it one after the other.

### 5 Layers: the encoding does the work

- **Part 1, the tilting scroller:** one `$D016` write per character row, one `$D018` write per frame, and nothing else in the display. The vertical skew is in the character set: 32 tile pairs in 8 shifts.
  The main code is unrolled copying.
- **Part 2, four layers:** the back two are a blanket of 6 rows of 7 expanded sprites. The front two are characters whose code holds two
  tiles at once (5 bits and 3 bits).
- **VSP by one character:** a `dec $D011` in line 50 starts the badline at cycle 53 or at cycle 54. That single cycle moves the screen by 8 pixels. With two `$D016`
  values and four character sets in turn, the screen matrix is rewritten only once in 4 frames.
- Source for the encoding: the coder's [explanation](https://csdb.dk/forums/?roomid=12&topicid=166046&showallposts=1).

### 6 Rodents in the Attic: one byte draws up to forty lemmings

- A row of lemmings walks through the open upper border, 17 of them in the traced frame, more than eight sprites could show separately.
- **The body comes from the idle byte.** The code writes a new value to `$7FFF` on each of ten lines, and the VIC repeats this byte in all 40 columns. So every
  lemming in the row stands on an 8-pixel grid and has the same step. Expanded sprites, moved on each line, colour the columns and
  decide which lemmings can be seen *(reading)*.
- On about 100 lines the side border is open (`$D016` at cycles 56 and 60); there others climb down with one sprite that is reused over and over.
- **The trick is hidden in a play.** A couple listens to a radio programme about the game Lemmings while the noise in the attic grows. The first one appears after about a minute.

### 7 Robot - Not Human: samples and stillness

- **Voice 3 plays samples next to the normal SID music**, one value every second raster line: 156 per frame, 7,819 per second, with at least 64 different levels. In the spectrum
  they look like short percussive hits in a steady rhythm; we could not listen to them. The value goes into the frequency register, the test bit
  restarts the oscillator, and 118 cycles later the triangle is switched on for 4 cycles. The output is the triangle at that phase, and it stays there when the waveform is
  switched off. No volume register is involved, so it does not depend on the SID model in the way volume samples do *(reading)*. The loop runs in the zero page and changes its own code.
- The rest is a handful of pictures, texts and simple movements on black.
- **Lesson:** a small story told in pictures and text, with long moments in which nothing moves. The effort went into the sound.

### 8 First Raster Bar: the joke is the concept

- Technically small on purpose: `$D020` and `$D021` on 20 lines make one bouncing bar, and one line in the border carries a scroller. **64% of the frame is a waiting loop.**
- It starts with a fake BASIC error, and the coder's mother walks in and comments on his first raster bar. Good drawing, timing and self-mockery.
- **Lesson:** 9.57 with an effect from 1985.

### 9 Party Elk 2: any line anywhere

- **FPP on 112 lines:** each raster line shows a freely chosen line of the text, so it stretches, flips and folds. `$D011` changes at cycle 12 of every line. It keeps the VIC
  repeating the same character row without a new badline: the VIC holds the CPU for 2,670 cycles of the frame, sprites included, while 112 badlines alone would cost 4,816. `$D018` and the bank choose the line.
- The text continues in the open side border with six sprites. `$D017` is written four times per line so that they repeat lines in step with the characters.
- All of this is one unrolled block of 34 bytes per line.
- **Content:** the scroller talks about its own limits and then breaks them.

### 10 Barry Boomer - Trapped Again: a film

- The traced frames use bitmaps, sprites and colour changes; **the CPU waits for 54 to 93% of the frame**. The file is full of pictures.
- It tells a story: a prisoner in a shaft of light, a view of Earth, visitors, a change of the scenery after about four minutes, credits.
- There are two editions, one for each SID.

## What they have in common

1. **One idea that fits into a sentence.** Nine digits, lemmings in the attic, my first raster bar. None is a series of unrelated effects.
2. **Two ways to the top, with the same rating.** Hard register code (1, 2, 3, 5, 6, 9) or a simple display with story, drawing and timing (4, 7, 8, 10).
   Lft's two demos do both: the hard trick is the point of a joke.
3. **The effect is held back.** In 1, 3, 5 and 6 the main thing comes after 60 to 100 seconds. The start makes a small promise.
4. **They are small.** Eight of ten files are at most 30,050 bytes, 119 blocks. Only picture collections use more.
5. **One second is 50 pictures.** Everything that scrolls moves on every frame. Only small characters are animated more slowly.
6. **Time is won by switching things off:** badlines (2), the music's cost (2), rewriting the screen (5), loading registers (1).
7. **They end well or never.** Four finish between 2:17 and 3:57 with an ending of their own; the others run on, without a break in the music.

## What follows for Latent

- Write the sentence first. If the idea needs a paragraph, it is not the idea yet.
- Decide what the viewer believes at the start, and when that belief is broken. A demo of 2:30 to 4:00 with one turning point fits this field.
- Choose one of the two ways deliberately. Weak drawing cannot be hidden behind a simple effect, and unfinished raster code cannot be hidden behind a story.
- Do not fill the 202 blocks because they are there.
- An agent can search: an order of register values that fits into 10 cycles, a tile set that fits an encoding, pictures optimised through a model of the display.
- Do not repeat these ten. A ninth sprite, a tilting scroller, a crowd from the idle byte or a first raster bar would be copies.
- The three 2026 releases whose CSDb pages we read (1, 2, 4) are marked "Contains NO AI generated content". Label our work openly and expect a sceptical audience.

## What the study says about our tools

LatentCap64 ran all ten without a visible fault: open borders on all sides, FLI under six sprites, VSP, FPP with sprite stretching, sprite crunch and waveform
samples. One picture of MUCSU-FLI-SUPER was compared with VICE 3.10: 0 of 59,200 pixels differ. The moving parts were not compared.
