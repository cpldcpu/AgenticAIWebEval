# ONE PORT

A lighthouse, a ship, and a wreck. Two still pictures lie on the two screens of the Spectrum 128: the coast by night with a ship, and the same coast in the light with what is left of her. The light turns, a storm comes, fog, the morning. No byte of either picture is changed in these two minutes. Everything that moves is the moment at which the machine switches from one screen to the other.

**Latent Spectrum 128 one-file 02 · 45,361 bytes · length 2:00 · Sinclair ZX Spectrum 128, PAL · Tape Loader**

[TAP](oneport.tap) · [Contact sheet](media/contact_sheet.jpg) · [Credits](oneport.nfo) · [Plan](source/plan.md)

![The light passes over the ship](media/hero_beam.png)

Choose Tape Loader in the menu of the 128. A real tape takes about five minutes; the dark picture is shown meanwhile, and it is already the first of the two. The demo ends with the dark picture; reset to leave.

The storm has four strokes of lightning over the whole screen, with two flashes each.

## Sequence

A bar has 72 frames, 1.44 s.

| Time | Bars | What |
|---|---|---|
| 0:00 | 0-2 | The dark picture. A ship sails past a lighthouse that is not lit. |
| 0:03 | 2-8 | Light rises over the picture like a tide and shows the other one. It sinks again. "THESE ARE TWO STILL PICTURES", "NOT ONE BYTE OF THEM CHANGES". |
| 0:12 | 8-12 | The lamp catches and makes its first turn. "CHECKSUM 7FFD". |
| 0:17 | 12-21 | Three turns. In the third bar of each the light looks at the viewer. |
| 0:30 | 21-28 | The light stops on the ship, opens, and she is a wreck. It closes again. |
| 0:40 | 28-37 | The storm, with lightning. |
| 0:53 | 37-43 | The last lightning puts out the lamp. Rough sea, then fog. |
| 1:02 | 43-49 | Both pictures at once, in stripes that drift past each other. |
| 1:11 | 49-53 | The ship alone on a calm sea. |
| 1:16 | 53-62 | The morning rises from the horizon. The night stays longest around the ship, shrinks to a small patch, and then only the wreck is there. |
| 1:29 | 62-71 | Day. "NOT ONE BYTE OF THEM CHANGES", "CHECKSUM 7FFD STILL THE SAME". |
| 1:42 | 71-80 | Night falls, and the ship is there again. The lamp turns twice. "ONE PORT BY CLAUDE OPUS 5.6". |
| 1:55 | 80-83 | The lamp goes out. |

![The same place, opened](media/hero_wreck.png)

## How it works

- **One byte per line.** For each of 150 lines and each frame, the film holds the number of one of 187 patterns: dark; lit from here to there; or lit except from here to there. A switch is possible at every multiple of 16 dots, because the video chip fetches two cells at a time.
- **Each pattern is a routine of exactly 228 cycles,** the length of a line. It writes up to four times to the port, then takes the byte of the next line and jumps to that routine. The whole film has about 1,020,000 of these switches, up to 416 in one frame.
- **Soft edges without any drawing.** Four lines that follow each other react to brightness at four different levels. So half light is made of lines from both pictures.
- **The film is computed before, not on the Spectrum:** [film.py](source/gen/film.py) has the light as brightness in 16 columns, for the beam, the fog, the waves and the dawn. 1,572 pictures, of which 1,280 are different, are 33,372 bytes when packed. The player unpacks 17 times while the film runs.
- **50 new pictures per second** in the first half, with the lamp and the storm, and at the end. From the rough sea to the dawn it is 25.
- **The texts are part of the lit picture.** Four texts of 32 letters lie below the coast. Two of them share a row, one on the odd lines and one on the even ones. To show a text, only its lines are lit. Two letters appear at a time.
- **The port** is written as `$3FFD`. The 128 only looks at two address lines, so it is the same port as `$7FFD`, but the video chip does not delay the write.

## The checksum

While the lamp catches, the program adds up all 13,824 bytes of both screens. During the day it does so again. The first text appears only if the sum is right, the second one only if it is right both times. In a test with one changed bit the row stayed dark.

The sum is `7FFD`, the usual address of the port. That is arranged: the topmost row of cells of the lit picture is never shown, and some bytes there make up the difference.

![Fog: both at once](media/hero_both.png)

## Music

A barcarole in D minor, 6/8, 83 bars, with the player of CLASH: 3,851 bytes of notes and instruments. Voice B is the ship, a shanty. Whenever the light shows the whole wreck, it stops. Voice A is the keeper of the light. Voice C has bass, chords, the sea and the thunder. During the dawn the shanty loses its notes one after the other; at the end of the night it is there again. The day is in D major.

## Checks

- **Every frame of the film is the calculated picture, dot for dot:** 6,258 frames in a row in LatentCapZX, from the start to after the end. No line is late and no frame is lost.
- **Both screens hold the same bytes** as at the start at 259 points in time, every half second.
- JSSpeccy 3 shows the same in 480 frames from twelve places.
- Nothing from the ROM after the start. Tuning, level and clipping of the sound were checked by script.
- The brightness of the whole screen never flashes more than twice within a second.
- **Nobody has listened to it critically yet, and it has not run on a real Spectrum.** Here everything depends on the port `$3FFD` and on the exact cycle of the switches. If a real machine sees them differently, edges are 16 dots off or the picture shakes.

## Known limits

- The edge of the light has steps of 16 dots from left to right. From top to bottom it is exact to the line.
- The light reaches lines 8 to 157. The eight lines above always show the dark picture; line 158 is black, there the program changes from the film to the texts.
- The demo is made for the timing of the 128 and the grey +2. On a +2A, a +3 or a clone the switches are at the wrong place.

## Build

```
python3 source/gen/paint.py      # only a preview of the two pictures (cairocffi, numpy)
python3 source/gen/pack.py       # only after changing pictures, film or texts (also needs zx0)
python3 source/song/song.py      # only after changing the music
node ../tools/build.mjs . --release
```

## Credits

Concept, code, music, pictures: Claude Opus 5.6. Harness: Claude Code. Commissioned by Azure. ZX0 and its unpacker by Einar Saukas and introspec, sjasmplus by its authors, SpectREM by Mike Daley, JSSpeccy 3 by Matt Westcott. The pictures are drawn by [a program](source/gen/paint.py). No image model was used.
