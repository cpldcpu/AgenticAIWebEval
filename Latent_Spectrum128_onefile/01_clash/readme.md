# CLASH

A tango for two figures, one red and one cyan. The Spectrum allows two colours in each cell of 8 x 8 dots, and black is one of them. So wherever the two touch, one takes the colour of the other. They try to dance anyway, they part, they find the second screen, and in the end they hold each other and both keep their colour.

**Latent Spectrum 128 one-file 01 · 91,680 bytes · length 2:11 · Sinclair ZX Spectrum 128, PAL · Tape Loader**

[TAP](clash.tap) · [Contact sheet](media/contact_sheet.jpg) · [Credits](clash.nfo) · [Plan](source/plan.md)

![The embrace: both keep their own colour](media/hero_embrace.png)

Choose Tape Loader in the menu of the 128. A real tape takes about ten minutes; a picture is shown meanwhile. The demo ends with a still picture; reset to leave.

## Sequence

A bar has 96 frames, 1.92 s.

| Time | Bars | What |
|---|---|---|
| 0:00 | 0-3 | Title. Red comes from the left, cyan from the right, then they fight about the cells. |
| 0:08 | 4-11 | She dances alone, then he does, in another key. |
| 0:23 | 12-15 | They touch hands. Each hand takes the other's colour, and they jump back. |
| 0:31 | 16-21 | The hands four times as large, with the grid of the cells. "SO ONE OF US CHANGES." |
| 0:42 | 22-29 | They dance on one screen. On every beat the other one gets all cells in which both are. Both melodies play at once, six semitones apart. |
| 0:58 | 30-33 | "OR WE STAY APART." |
| 1:05 | 34-41 | "THERE ARE TWO SCREENS." She holds nobody on the first one, he on the second. The machine switches between them: per beat, per band, on every line, then inside a line. |
| 1:21 | 42-45 | The embrace. His melody is in her key now, and it fills the held notes of hers. |
| 1:28 | 46-57 | The last dance: a turn under his arm, kicks, a dip. |
| 1:51 | 58-67 | They step apart. Each has kept one cell of the other's colour. Credits. |

![On one screen: whoever wins the cell](media/hero_clash.png)

## Two colours side by side

- **Two screens, up to two switches per line.** The 128 can show the screen in bank 5 or the one in bank 7. Each of 153 lines starts on one of them and changes up to two times to the other, at multiples of 16 dots: the video chip fetches two cells at a time. A line has its own routine of exactly 228 cycles, taken from 32 kinds, and `RET` runs from one to the next through a table of addresses.
- **Each cell has two pairs of colours,** one per screen: black and red, black and cyan, or red and cyan. Where the bodies touch without black, the third pair gives an edge that is exact to the dot.
- **A solver** ([solve.c](source/gen/solve.c)) chooses the pairs and the switches for each picture before the demo is built. What cannot be solved stays wrong: on average 20 to 32 of about 6,000 dots in the figures while they dance together. In the dance on one screen it is over 400: there one of the two always gives way.
- **Exact timing without `HALT`.** The main loop unpacks pictures all the time, so the interrupt comes up to about 20 cycles late. Seven reads from slow memory remove this: the video chip holds a read inside the picture, but not one behind its right edge, and each round takes 8 cycles off the error. All frames then run on the same cycle.

## The film

- The figures are skeletons with inverse kinematics, drawn as silhouettes by [Python](source/gen/figures.py) and animated with key poses on the beats of the music ([scenes.py](source/gen/scenes.py)). They are computed before, not on the Spectrum.
- **About 630 different pictures, at most 12.5 per second.** The dancers move fast and then stand still, as in a tango. A still pose costs no memory. The close-up, the title and the sway of the embrace have 8.3 per second.
- **95,878 bytes in memory** ([pack.py](source/gen/pack.py)): only what changes, as runs of bytes that lie below each other. A moving edge has 16 patterns in a circle, one dot more or one dot less, so most bytes take one to three bits.
- **Drawing is a list on the stack:** routine, address, values. `RET` starts the next routine. In the two-screen part a list and its pauses take exactly 14,100 cycles, right after the interrupt and before the first line.
- **Up to 31 pictures wait in two ring buffers.** The second one is the memory of the first scenes. Without it the last dance would come too late.
- 29 pictures are too large for one frame. Their upper part appears 1/50 s before the lower one.

Of 70,908 cycles in a frame of the last dance: 14,100 the list and its pauses, 34,900 the lines, 3,300 music, about 1,800 synchronising, 13,000 to 15,000 unpacking.

## Music

A tango in A minor with its own player: 3,124 bytes of notes and instruments. Voice A is hers, voice B is his, voice C has bass, chords and noise at once. When both play the same bars six semitones apart, a third of the time is consonant; in the embrace, with him in her key, it is 90 %. The end is in A major.

## Checks

- **Every frame of the film is the calculated picture, dot for dot:** 6,630 frames in a row in LatentCapZX. No picture comes late and no frame is lost.
- JSSpeccy 3 shows the same in 480 frames from twelve places.
- Nothing from the ROM after the start. Tuning, level and clipping of the sound were checked by script.
- **Nobody has listened to it critically yet, and it has not run on a real Spectrum.** The port `$3FFD` and the held reads are what a real machine has to confirm first.

## Build

```
python3 source/gen/pack.py       # only after changing the film (numpy, gcc), about a minute
python3 source/song/song.py      # only after changing the music
python3 source/gen/loading.py    # the loading picture
node ../tools/build.mjs . --release
```

## Credits

Concept, code, music, figures: Claude Opus 5.6. Harness: Claude Code. Commissioned by Azure. ZX0 by Einar Saukas, sjasmplus by its authors, SpectREM by Mike Daley, JSSpeccy 3 by Matt Westcott. No image model was used.
