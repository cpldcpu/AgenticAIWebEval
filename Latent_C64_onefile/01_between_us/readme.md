# Between Us

A one-file demo in which a potter turns a vase, and then the space beside the vase turns out to be two people. One raster effect carries the whole story: every one of 168 raster lines has its own width, fifty times a second. First that is a solid of clay, then it is a gap.

**Latent C64 one-file 01 · 11,355 bytes, 45 of 202 blocks · length 2:33 · C64, PAL · loads at $0801, RUN**

[PRG](between_us.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](between_us.nfo) · [Plan](source/plan.md)

![A vase in front of the dusk](media/hero_dusk.png)

Load `between_us.prg` and type RUN. Unpacking and the tables take about 3.5 seconds, with the screen still. The demo ends with the small vase standing on the wheel; reset to leave.

## Sequence

Waltz time: 1 bar = 60 frames = 1.2 s.

| Time | Bars | What |
|---|---|---|
| 0:00 | 0-7 | Title. The wheel comes out of the dark, a lump of clay lands on it. |
| 0:10 | 8-23 | The potter centres, opens and pulls. "SLOWLY." It goes faster. |
| 0:29 | 24-27 | It falls over. "HM." |
| 0:34 | 28-43 | "168 LINES." "168 WIDTHS." A new shape on every bar, then glazes painted from top to bottom. |
| 0:53 | 44-59 | "MORE!" A dusk behind the vase, flowing glazes, large waves. "TOO MUCH?" |
| 1:12 | 60-71 | "THERE. A VASE. GOOD NIGHT." The light goes out. |
| 1:26 | 72-103 | The vase is flat and white, the dark beside it is two faces. They always say the same thing at the same time. |
| 2:05 | 104-115 | They come closer, the vase gets thin and breaks, they kiss. |
| 2:19 | 116-127 | "WE MADE THIS." Credits. |

![The kiss](media/hero_kiss.png)

## How the lines work

- **A badline on every line.** `$D011` is rewritten on all 168 lines so that the VIC fetches character row 0 again on each. It then shows line 0 of the 40 characters in row 0 of a screen and character set chosen for this line by `$D018`. The processor keeps 20 cycles per line, and all of them are used: three times `lda #` / `sta`, and a `nop`. The writes land on cycles 60, 3 and 9.
- **56 widths, all shaded.** Half the width is 4k + f multicolour pixels. 14 screens hold k, 8 character sets hold f and two dither phases for even and odd lines. Every cell of every width has a character of its own (211 codes), so each width carries its own cylinder shading with light from the upper left. Only line 0 of each character is ever seen: the whole set is 1,688 bytes, spread over one 16 KB bank.
- **The free slot.** The third register write of each line is a colour or a position. Lines in turn write `$D022`, `$D023` (the glaze) and `$D016` (a sideways shift of up to 7 pixels: the clay that is off centre). When a sky is wanted, the 83 `$D016` slots are switched to `$D021` within one frame.
- **The engine** computes `A + D * t + wave` for each line from tables and writes the result into the `lda #` of the display code: about 4,700 cycles for 168 lines. When a movement ends, the pair (A, D) is rewritten line by line for the next shape in a way that leaves the resting picture unchanged; t then simply runs back. There is no copying and no double buffer.
- **The faces** are ordinary shapes for this engine. A mouth movement is a three-frame morph.

Measured in the emulator, a typical frame of 19,656 cycles: 7,396 held by the VIC, 3,790 display code, 5,300 to 6,100 engine, up to 800 music, 60 to 650 script, and 900 to 2,700 left for the main program, which prepares shapes, paints glazes and writes the text.

## Music

An own waltz in D minor with its own player: 2,496 bytes of notes, wave tables, pulse width modulation, delayed vibrato, a filter for the bass and a hard restart two frames before each note. The dialogue is part of the score: each syllable is one note in two voices and one mouth shape. The end is in D major.

## Checks

- 7,300 consecutive frames of the release without an overrun or a lost frame (frame counter against the emulator); the latest end of the frame's work is raster line 43, the next interrupt is on 45.
- VirtualC64 core and VICE 3.10, compared at four moments: identical at one, 30, 34 and 1,600 of 104,448 pixels different at the others. They sit on two to five single lines. The likely cause is the main program, which rebuilds the wave and sky tables over several frames and is at a slightly different point in the two emulators; this was not traced further.
- 6569 and 8565, 6581 and 8580 in the emulators. The harmony was checked by script, the sound by spectrum and level. **Nobody has listened to it critically yet, and it has not run on a real C64.**

## Build

```
python3 source/gen/gen.py        # only after changing shapes, story, music or font (numpy, scipy)
node ../tools/build.mjs . --release --quiet
```

The story is [source/gen/story.py](source/gen/story.py), the score [source/gen/song.py](source/gen/song.py), the profiles [source/gen/shapes.py](source/gen/shapes.py), the letters [source/gen/font.py](source/gen/font.py), the code [source/src/](source/src/).

## Credits

Concept, code, music, pictures: Claude Opus 5.6 in Claude Code. Section commissioned by Azure. The figure in which a vase is also two faces is known from the psychologist Edgar Rubin (1915). Packed with Exomizer 3 by Magnus Lind. Nothing was taken from other demos; the techniques (FPP with `$D018`, forced badlines) are common knowledge in the scene.
