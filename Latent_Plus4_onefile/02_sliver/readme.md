# Sliver

Filled vectors, 50 pictures per second. A glass tiger opens the show; then come a cube, a solid that changes its shape on every bar, woven strips, a gem, a glass cube over rings, a folded ribbon, two solids in one place and six letters. The program never draws a solid. It only draws the slivers by which this picture differs from the last one.

**Latent Plus/4 one-file 02 · 34,396 bytes, 136 blocks · length 2:37, then the last part repeats · Plus/4, PAL, 64 KB · RUN**

[PRG](sliver.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](sliver.nfo) · [Plan](source/plan.md)

![The opening picture](media/hero_tiger.png)

| A sheet of light | Only the slivers that change |
|---|---|
| ![](media/hero_sheet.png) | ![](media/hero_cube.png) |

| Look through it | The logo, through a crystal |
|---|---|
| ![](media/hero_glass.png) | ![](media/hero_logo.png) |

## Only the slivers

- **The canvas** is 128 x 160 dots in multicolour characters, three colours and black, in a single buffer.
- **The change.** Every edge remembers where it was on each line. If it has moved, the dots between the old and the new place are exclusive-ored with the difference of the two faces' colours. An edge that has not moved on a line costs a comparison.
- **Two fields.** One picture draws the even lines, the next one the odd lines. Fast edges look combed for a moment; that is the price of 50 pictures per second.
- **Overlaps are free.** Where two faces overlap, their colours combine to a third one. The strips, the glass and the two solids are made of nothing else. So is the start: a sheet passes over a title that is written in black on black.
- **Time can be borrowed.** A picture that needs longer than a frame takes the time from the next one. The movement follows the clock, not the drawing.
- **The turning speed is planned.** The converter counts the cycles of every picture and slows the turning, smoothly, where the program would fall behind.

Stored are the corners on the screen every 8 frames and the visible faces of every frame. The program interpolates the corners and does the edges, the filling and the colours.

## A longer border

The Plus/4's processor is nearly twice as fast in the border: 109 cycles per line instead of 65 or 25. The canvas needs only 21 of the 25 rows. So at the end of the canvas the program writes the TED's line counter (`$FF1D`) and jumps from line 171 to 202. The 31 lines come back as border, half of them below and half above. A frame still has 312 lines, but about 1,700 more cycles.

## The tiger

The opening picture has 160 x 200 dots and 113 colours. A normal multicolour picture has two free colours per 8 x 8 cell and two for the whole screen. Here the program makes the TED fetch new colours every second line, from four maps in turn, and changes the two shared colours as well. So each cell of 4 x 2 dots has two colours of its own, and every pair of lines another two. The processor has 25 cycles in such a line.

The slit in which the picture opens and closes is made of the same tables: a closed pair of lines points to an empty map.

## Timeline

| Bar | Time | |
|---|---|---|
| | 0:00 | the tiger |
| 2 | 0:10 | a sheet of light finds the title |
| 10 | 0:22 | cube |
| 18 | 0:35 | eight corners, a new shape on every bar |
| 26 | 0:48 | three strips |
| 34 | 1:01 | twelve faces |
| 42 | 1:14 | a glass cube over rings |
| 50 | 1:27 | ribbon |
| 58 | 1:40 | two solids in one place |
| 66 | 1:52 | six letters |
| 78 | 2:12 | the logo, credits; repeats from here |

One bar is 80 frames, 1.6 seconds.

## Memory

| | |
|---|---|
| `$1001-$19D5` | interrupts, opening picture's routine, depacker |
| `$2000-$7BFF` | first the tiger, unpacked, and the first packed parts; then characters, tables and two buffers for parts |
| `$7C00-$B4DF` | packed parts |
| `$BC80-$FAD8` | vectors, script, music, song |

The part on show is in one buffer while the next one is unpacked into the other. Unpacked, the demo takes nearly all of the memory; that is why the file is smaller than allowed.

## Music

150 beats per minute, A minor. Bass and kick share one voice, melody, chords, snare and hats the other. The player sets the sound 100 times per second, twice per frame.

## Checks

- 16,345 frames without a lost or repeated one, across the song's loop.
- No picture is given up. In 84 of the 7,520 frames of the show the drawing is more than one frame behind; most of these are in the changing solid and in the letters.
- The opening picture was compared dot by dot with the converter's, in plus4emu and in VICE 3.8.
- VICE 3.8 also shows eight moments of the show correctly.
- Audio: all 230 long tones within 25 cents, no clipping.
- **Not tested on a real Plus/4.** The jumps of the line counter and the opening picture matter most there.
- **Nobody has listened to the music yet.**

## Credits

Concept, code, solids, music: Claude Opus 5.6 in Claude Code. The tiger is a picture by GPT Image, converted by our own program; the [prompt](source/art/tiger_prompt.md) is included. Made on the TED core of [plus4emu](https://github.com/istvan-v/plus4emu) by Istvan Varga, packed with [Exomizer](https://bitbucket.org/magli143/exomizer) 3 by Magnus Lind, assembled with [cc65](https://cc65.github.io/). None of the tricks is new: drawing only the changes, fetching colours more often and moving the line counter are all known from other demos.

## Build

```
bash source/make.sh --release          # solids, pictures, song, packed parts, program
```

Needs Python with numpy, scipy and Pillow. `PYTHON` names the Python to use, `EXOMIZER` the packer.
