# MY TURN

"We did it" by Hemoroids shows 7,560 single dots at 50 pictures per second on a plain ST and ends with the words "YOUR TURN...". This is an answer: eight rotating bodies of 16,128 dots, the last one of 32,256, in two colours, on the same machine.

**Latent Atari ST one-file 01 · 43,560 bytes · length 1:49 · Atari 520ST, 512 KB, PAL, colour monitor**

[PRG](my_turn.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](my_turn.nfo) · [Plan](source/plan.md)

![VORTEX: 252 rings of 64 dots, turning inside out](media/hero_vortex.png)

Start it from the desktop or from an `AUTO` folder. **T** shows the raster time: the background turns red when the drawing is done. **Space** leaves. After the last body it starts again with the first.

## Sequence

A bar has 80 frames, 1.6 s. Every body stays for 8 bars. Then it collapses to a line, the code is exchanged, and the next one grows out of the line.

| Time | What |
|---|---|
| 0:00 | Two cards: the record so far, and the title |
| 0:06 | VORTEX, a torus that turns inside out |
| 0:19 | VASE |
| 0:32 | KNOT, a figure of eight around the axis, also flowing |
| 0:45 | RIPPLE, a disc with waves |
| 0:58 | SPHERE, wobbling |
| 1:10 | CROWN |
| 1:23 | HOURGLASS |
| 1:36 | FINALE: 32,256 dots |

## How

- **252 rings, and all dots of a ring lie on one screen line.** Seen from the side, a ring that turns around the vertical axis only moves its dots in x.
- **x is code.** `ORI.L #bits,d16(An)` takes 32 cycles and sets all dots of a ring in one column of 16 dots, in two bitplanes: 5 dots on average, 10 in the finale. A ring needs up to 20 of these instructions. "We did it" uses one `OR.B` of 16 cycles for each dot.
- **y is a table** of 252 line addresses, new in every frame. A travelling wave bends the bodies, and an inner motion lets the rings of VORTEX, KNOT, CROWN and FINALE wander along the surface.
- **Four frames of code are enough.** After 1/64 of a turn a ring looks as before.
- **Two colours.** Every second thread is in the other bitplane. After those four frames the threads have moved by one place, so the palette exchanges the two colours, and each thread keeps its own.
- **Two pictures share one screen** of four bitplanes, so one clear serves both. This is from "We did it".
- **The next body is generated while this one turns.** Its code, about 100 KB, is written by the main program in the time that the drawing leaves.

| | dots | `ORI.L` | cycles per dot | distinct lit dots |
|---|---|---|---|---|
| VORTEX | 16,128 | 3,024 | 6.2 | 10,600 to 11,100 |
| VASE | 16,128 | 2,528 | 5.2 | 9,200 to 9,700 |
| KNOT | 16,128 | 3,024 | 6.2 | 10,600 to 11,400 |
| RIPPLE | 16,128 | 2,919 | 6.0 | 9,600 to 10,100 |
| SPHERE | 16,128 | 2,118 | 4.4 | 8,400 to 8,900 |
| CROWN | 16,128 | 3,092 | 6.3 | about 11,100 |
| HOURGLASS | 16,128 | 2,794 | 5.7 | 9,900 to 10,100 |
| FINALE | 32,256 | 3,051 | 3.1 | 16,100 to 16,400 |

![FINALE](media/hero_finale.png)

## What the numbers mean

**This is not a faster way to do the same.** It counts dots as "We did it" does: every dot that is plotted. But the method only pays when many dots share a line, so the bodies are figures of rotation.
The original moves 24 freer curves, and for those one `OR.B` per dot is still the cheaper way.

Dots that fall on the same place are lit only once, in both demos, and here that happens more often. Counted by distinct lit dots, the bodies show 1.1 to 1.5 times as many as the 7,460 of the original, the finale 2.2 times.

## Music

An own player for the YM2149, called in the VBL, no timers: a bass, chords as arpeggios of one note per frame, and a melody that shares its voice with the drums. 150 beats per minute, A minor, eight sections of eight bars.

## Checks

- **No picture is late:** 11,500 frames in LatentCapST, two times through. The drawing ends on raster line 299 of 313 at the latest.
- The music is called in every frame.
- The two colours keep their threads across the exchange: checked in 36 pairs of consecutive frames.
- The floppy image also runs in Hatari 2.4.1. No TOS call and no system font after the start.
- Level, clipping and tuning of the sound were checked by script. **Nobody has listened to the music critically yet, and nothing has run on a real ST** or with Atari's own TOS.

## Build

```
python3 source/gen/data.py                 # only after changing bodies, music or font (numpy); checks the cycle budget
node ../tools/build.mjs . --release --disk
```

## Credits

Concept, code, music, font: Claude Opus 5.6. Harness: Claude Code. No image model was used.
The challenge, the pairs of pictures on one screen and x in generated code: "We did it" by Ayoros, Count Zero and Made of Hemoroids, who answered AN Cool of The Carebears.
Hatari by its authors, EmuTOS by the EmuTOS development team.
