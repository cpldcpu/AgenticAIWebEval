# C64 tricks: what the viewer believes, what the machine does

A C64 demo rarely computes a picture from scratch in a frame. It changes how the VIC-II reads memory,
at an exact cycle, or it runs unrolled code over tables that were made earlier.
Start a concept from these tricks, not from a scene that then has to be drawn.

This list is a starting catalogue of well-known scene techniques. None of it has been tried in a Latent
demo yet, apart from the stable raster and the open top and bottom border in [00_smoke](00_smoke/src/main.s). When you use a trick, add what it really cost and what went wrong, as the
[Amiga catalogue](../Latent_Amiga500_40k/tricks.md) does. The reference for all VIC-II timing is
Christian Bauer's [VIC-II article](https://cebix.net/VIC-Article.txt).

## Cycles (PAL)

| Situation | Cycles left for the CPU |
|---|---|
| Normal line | 63 |
| Badline (every 8th line of the text or bitmap area) | 20 to 23 |
| Normal line with all 8 sprites | 44 |
| Whole frame, 25 badlines, no sprites | about 18,600 of 19,656 |

Register writes that must hit an exact cycle need a stable raster first (double interrupt, or a CIA
timer that runs in step with the line).

## Display tricks

| The viewer sees | What it is | Cost and risk |
|---|---|---|
| The screen content drops or bounces as a whole | FLD: the vertical scroll in `$D011` is moved ahead of the beam, so the next badline comes later | a write per line while it runs |
| A picture with a new colour pair on every line | FLI: a badline is forced on every line, with a new screen address in `$D018` | the CPU is busy for the whole picture; the left three columns are lost |
| Graphics in the top and bottom border | Switch `$D011` from 25 to 24 rows at the right line | almost free; only sprites and the idle byte show there |
| Graphics in the side border | Switch `$D016` from 40 to 38 columns at one exact cycle on every line | timed code on every line; badlines make it hard |
| A whole screen that scrolls sideways without copying | VSP: a badline is started late, and the VIC's read position shifts | a few lines per frame; **some C64s crash with it**, so say in the readme if it is used |
| A picture that rolls up | Linecrunch: badlines are aborted, so the VIC skips rows | timed code at the top of the screen |
| Rows or logos that stretch and wobble | Tech-tech, or repeating a character line by controlling badlines; sprites by toggling `$D017` | timed code on every line |
| Raster bars, sky gradients | `$D020`/`$D021` written per line | whatever the line has left |
| Many more than 8 sprites | Multiplexing: sprites are reused further down the screen | sorting plus interrupts; still at most 8 on one line |
| More colours than there are | Two pictures shown in turn, with colours of similar luminance | flickers when the luminances differ |

## Drawing tricks

| The viewer sees | What it is | Cost |
|---|---|---|
| Plasma, tunnel, rotozoomer, fire | A 4x4 or 4x8 grid of characters or bitmap cells, filled by unrolled code from tables | code size: the loop is unrolled for the whole screen |
| Rotating dots, a sphere, a vector ball | Coordinates from tables; plot and erase with unrolled code, sprites for the balls | cycles per dot, so count them first |
| Filled vectors | Drawn into a character set that covers part of the screen; edges, then an XOR fill | cost grows with the height of the object |
| Kefrens bars | One line of graphics is changed while the beam shows it again on every line | the CPU races the beam |
| A moving still picture | Colour cycling through colour RAM or the screen memory | up to 1,000 writes for a full screen; spread them |
| Interference rings, moving patterns | Two precalculated pictures combined by a character set or by ORed code | tables |
| A long animation | Character-set animation: only the characters that change are stored | packed size |

## Seen in the best-rated one-file demos

Measured or read in [reference_demos.md](reference_demos.md):

| The viewer sees | What it is | Cost |
|---|---|---|
| A full-colour picture without gaps **[MUCSU-FLI-SUPER]** | FLI under six sprites; each line has two instructions, a store to `$D011` and a read-modify-write that also prepares the next value | 59% of the frame is taken by the VIC, the rest of the picture area by the code; the values are a puzzle |
| Letters all over the screen and the borders **[Scrollokalypse]** | 14 rows of 8 sprites, pointers exchanged with `$D018`, side border opened on 274 lines, all but 3 badlines avoided | the whole frame is timed code |
| A ninth sprite **[Nine]** | The idle byte covers the border in black, and `$D021` changes at exact cycles shine through where the digit is | 19 lines, prepared for each position |
| Sprites that move freely over timed code **[Nine]** | Each moving sprite lies between two that are always on, so the stolen cycles stay constant | only sprites 1, 3 and 5 are free |
| A crowd in the upper border **[Rodents in the Attic]** | The idle byte is rewritten on every line and repeats in 40 columns; expanded sprites colour and select the columns | ten lines of timed code; everyone walks in step |
| A picture that tilts by up to 7° **[Layers]** | `$D016` per character row, and a character set that holds every tile pair in 8 vertical shifts | only 32 tile pairs fit; the tiles are designed for it |
| Two parallax layers in one character screen **[Layers]** | The character code holds the tile behind in 5 bits and the tile in front in 3 | one character set per fine offset |
| Scrolling over 16 pixels without rewriting the screen **[Layers]** | A badline started one cycle earlier or later (VSP) adds 8 pixels to `$D016` | the risk of VSP on some machines |
| Text that stretches, flips and folds **[Party Elk 2]** | FPP: `$D011` holds the same character row without new badlines; `$D018` and the bank select the line shown | 34 bytes of code per line; each line of graphics has to exist in the right place |
| Sprites that stretch in step with it **[Party Elk 2]** | `$D017` written twice by two read-modify-write instructions per line | 12 cycles per line |
| (heard) Samples next to normal SID music **[Robot - Not Human]** | Waveform samples on voice 3: frequency, test bit, then the triangle for 4 cycles, 7,819 times a second | a value every 126 cycles, so the music and the pictures have to fit in between |

### Measured in our own demos

| Trick | How | Cost |
|---|---|---|
| A solid of revolution with a new outline every frame **[Between Us]** | A badline on every line and `$D018` per line: 14 screens x 8 character sets, only line 0 of each character is seen | 20 cycles stay free per line, 18 used for three register writes; 1,688 bytes of characters; 168 lines hold 7,224 cycles |
| 168 widths from two shapes and a wave **[Between Us]** | `(A + D * t + wave)` through tables, written into the operands of the display code | 28 cycles per line |
| Morphs in a chain without a second buffer **[Between Us]** | At rest (t = 0 or 1) the pair (A, D) is rewritten line by line so that the sum stays the same, then t runs back | 3 to 4 frames of background work per morph, no sprites, no copy |
| One free register write per line, with changing jobs **[Between Us]** | The low byte of the `sta $D0xx` target is patched: position (`$D016`) or background (`$D021`) | 336 cycles once, for 83 lines |
| Side border open on every line, badlines included **[Outside]** | `stx $d016` on cycle 56, on badlines `sta abs,x`, whose dummy read waits out the badline; sprite 7 and 0 have to be off | 8 cycles per line and about 36 left; `tools/beam.py` compiles it |
| Opening and closing it line by line **[Outside]** | `stx` and `sty` take the same time: one opcode per line is the shutter | about 60 cycles per changed line |
| A free sprite over timed code **[Outside]**, after **[Nine]** | Sprites 3 and 5 are on all the time, so sprite 4 may come and go | two sprites, used for the sides of the picture |
| A second world behind a text screen **[Outside]** | Extended colour mode: codes 64-127 stand on `$D022`, `$D021` is free for everything outside | only 64 characters |
| From text window to multicolour picture in one frame **[Outside]** | Colour RAM 14 is light blue in extended colour mode and blue in multicolour mode | none |
| Pictures that fall apart by themselves **[38911]** | The hidden bitmap is always drawn completely from map and tiles, so erased data shows up without any special code | about 135,000 cycles per picture, one every 16 frames at half a dot per frame |
| A new column in a scrolling bitmap **[38911]** | Two bitmaps, colours prepared in RAM; copy the upper 6 rows first, then the other 15, starting below the picture | about 8,600 cycles in one frame of 16 |
| A split without a stable interrupt **[38911]** | One line in extended colour mode + bitmap mode is black: change bank, mode and scroll on it | one black line |
| Gaps between text rows **[38911]** | Move YSCROLL in `$D011` after each badline, so that the next one comes later | one write per row, within a window of about 5 lines |
| Neural network layers without multiplication **[Nobody]** | 4-bit weights and 16 activation levels: one byte holds two weights, `ldx weight`, then `adc table,x` twice. If the levels grow like powers, a gain is an addition in the logarithm | about 17 cycles per weight, 22 with loops and setup |
| Exact incremental sums **[Nobody]** | Tables of differences between neighbouring levels: a step up adds, a step down subtracts, nothing drifts | 512 bytes per level |
| Data inside a bitmap **[Nobody]** | Cells whose colours are all black hide any contents: 128 bytes per row beside a picture 192 dots wide | none |
| Fading by table **[Nobody]** | All brightness values go through a 256-byte table; a darker table is a darker picture | about 10 frames per step for 48 x 48 values |
| Two screens in one row of text **[Inside]** | A badline forced on cycle 14 or 15 of the fifth line, too late to restart the row, makes the VIC read another screen for the lower half: 50 rows of codes instead of 25. The first three characters are lost | about 110 cycles per row with the stolen ones |
| Cycle-exact interrupts without a second one **[Inside]** | A CIA timer with a period of 8 lines (504 cycles, 39 per frame) calls the interrupt. Its low byte says how late the code is and is stored as the distance of a branch into a slide of `cmp #` | about 25 cycles, no register needed |
| Rooms that do not fit together **[Inside]** | A ray that enters a doorway gets a number added to its map position and goes on; so does the camera | about 60 cycles per doorway |
| Products for a whole picture **[Inside]** | With tables of squares one factor sits in the pointers; the position in the square is the same for all rays | 2 KB, 24 cycles for the high byte |
| Fewer rays **[Inside]** | Every fourth column first; if two neighbours met the same wall, the ones between are averaged | about 80 cycles instead of 400 to 500 |
| Colours for floor and ceiling **[Inside]** | `$D021` belongs to them alone, walls use the other three colours; the interrupt of the second screen changes it twice in 8 lines | about 30 cycles per row |
| A scale that rises for ever **[Inside]** | Three voices an octave apart, a semitone up every 14 frames, the sustain level from a bell curve | all three voices |
| A picture out of noise **[Slopmas]** | Each cell is drawn several times, its bytes flipped by a page of random bits that gets emptier: AND of one, two, three, four random bytes. A step without a common divisor goes through the cells | about 550 cycles per cell and round, next to eight sprites |
| Snow without a gap **[Slopmas]** | Doubled sprites below each other, 42 lines apart. The next position is written while the current one is shown, the pointers in the first, empty rows | one interrupt per band |
| Painted figures that dance on a turning disc **[Locked Groove]** | The disc turns by exactly one figure per picture; the screen's 50 Hz is the strobe | the figures need every pose at every angle: 220 sprite shapes, or half of them and a 180 degree turn in code |
| Character pictures over the full height with more than two sets **[Locked Groove]** | Timer NMIs change `$D018`/`$DD00` between two rows, whatever the sprite interrupts are doing | about 60 cycles each; about one line of tolerance |
| Music that follows a speed, also backwards **[Locked Groove]** | The song is read at any position instead of being played forwards; pitch x speed with tables of squares | 2 KB of tables |

Traps met on the way:

- Reading `$D012` gives the current line, not the line set for the interrupt. `inc $d012` twice does not move the interrupt by two lines.
- A `sei` block in the main program delays the first interrupt of a stable raster pair. Leave two lines between the two interrupts.
- Code behind the NOP slide of the first interrupt must be harmless: after an overrun the processor runs through it.
- A multicolour character needs bit 3 in the colour RAM; without it the same character is shown in high resolution.
- In extended colour mode the open side border shows the background of the last character of the line, not always `$D021`.
- A sprite position below 56 also matches 256 lines further down. Set the positions for the next frame late.
- Raster code that starts on a line with sprite data is not stable even after a double interrupt. Keep sprites off the stabilising lines.
- An 8565 shows a grey dot wherever a colour register is written inside the picture. Write by cycle 12, or below the picture.
- `$D022` and `$D023` have to be set for the lines before their first slot as well.
- A badline moved by YSCROLL also matches lines inside the current row. Trace the writes; the wrong window draws the first lines of a row twice.
- Code that sets `$01` to `$37` must not lie under a ROM.
- `$01` = `$33` shows the character ROM, but the KERNAL as well, so an interrupt through the RAM vector crashes. `$31` shows the character ROM and leaves RAM at `$E000`.
- An interrupt that waits for a line and starts late waits a whole frame and is then pending again at once. Acknowledge it a second time at the end.
- Scheduled events should ask for "this frame or later". A comparison for the exact frame hangs forever if one frame has too much to do.
- The KERNAL's timer interrupt may be pending when a program takes over. Stop both CIA timers, then read `$DC0D`, then allow your own.
- The CIA of the C64C raises its interrupt one cycle earlier than the old one. Code that jumps by the timer value needs one more entry.
- `$D012` waits for "greater than 250" also wait on lines 256 to 311, where it starts from 0 again.
- A comparison of two emulators must leave out black frames: every picture maps onto black.
- A long copy in the main program freezes everything else that runs there. Call the small jobs from inside its loop.

## Sound tricks

- Fast arpeggios stand in for chords. The wave table switches between noise and pulse for drums.
- Pulse width moves on every frame, otherwise the sound is thin.
- The filter is shared by all voices. Decide which voice has it in each part of the song.
- A hard restart before each note gives even attacks; without it the envelope sometimes starts late.
  It must also look across the bar line, or the first note of a bar is the weak one. Compare every attack with the usual level of its kind: `capture.mjs <dir> audio` gives the registers, and its WAV runs about four frames behind them.
- A player's raster time is part of the effect budget. Players that need about one raster line exist.
- Samples cost cycles on every playback, and their volume depends on the SID model.

## Show tricks

- One idea per demo, and each part is a step in it.
- Cuts sit on the pattern grid of the music.
- Unpacking and table building happen behind a running part.
- Strict colour ramps make simple shapes look designed.
- Characters and sprites over a simple effect make a part dense for few cycles.
