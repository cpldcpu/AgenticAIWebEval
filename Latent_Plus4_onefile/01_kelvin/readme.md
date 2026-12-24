# Kelvin

A demo as a thermometer. It starts in empty space at 3 K, where ice crystals grow, and climbs over glowing steel, a blast furnace and a dragon to the surface of the sun. On the way back, molten gold runs into a steel mould and becomes the LATENT logo. Every part happens at a temperature, and the digits below the picture run there.

**Latent Plus/4 one-file 01 · 48,333 bytes, 191 blocks · length 2:54, then it stays with the logo · Plus/4, PAL, 64 KB · RUN**

[PRG](kelvin.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](kelvin.nfo) · [Plan](source/plan.md)

![The blast furnace](media/hero_furnace.png)

| Something the dragon ate | The bar |
|---|---|
| ![](media/hero_dragon.png) | ![](media/hero_bar.png) |

| Gold melts | The sun |
|---|---|
| ![](media/hero_gold.png) | ![](media/hero_sun.png) |

## The light

The TED has eight luminances for every hue, and each cell of 8 x 8 dots has two colours of its own. A bitmap has 7,680 bytes: too many to redraw in one frame. The 960 luminance bytes of the cells are not.

So the pictures are converted in an unusual way. The bitmap does not say how bright a dot is, but **which dots get bright together**:

1. The converter lights a relief from 16 or 32 directions, or lets a fireball run through it, and notes the brightness of every dot over time: a curve.
2. All curves are reduced to 32. Each cell gets the two that suit it best, and each dot joins the nearer one, with blue noise in between.
3. In the demo the bitmap stays as it is. Per frame the program looks up the 32 curves, builds one byte for every pair in use, and writes 960 cells.

The ice, the furnace, the sun, the steel plate and the gold letters are all this one routine, at 50 frames per second. How much of the movement survives the conversion was measured as the correlation of the changes over time: 0.97 for the furnace, 0.96 for the steel plate, 0.97 for the gold, 0.80 for the sun, 0.68 for the ice.

- **Furnace:** a still picture. Two balls of fire are on their way through it at any time. Edges light up on the side that faces the fire, first on one side, then on the other.
- **Sun:** streaks along the field lines of six magnetic poles, computed as a line integral convolution whose window moves.
- **Ice:** snow crystals grown by a cellular automaton. A cell appears when the crystal had reached it.

## The heat

The gold and the fire in the dragon use the same kind of bitmap, but another routine. The cells are sorted by the time at which the heat arrives. For each of 23 or 29 temperature levels, one step per frame finds the cells that are now exactly that long behind the front, and gives them their new luminance and hue. All others keep theirs. Cold steel and white heat can be next to each other, because every cell has its own colours.

## The bar

The bitmap holds 192 slices of a square bar with fluted sides, one per line, each turned a little further. For every line of the screen the program sets the TED's character position (`$FF1A`, `$FF1B`) and its line counter (`$FF1F`), and so chooses the slice. Three problems had to be solved:

- In two of every eight lines the TED fetches colours and leaves 25 cycles. The first of these lines gets a slice whose successor fits, the second shows that successor.
- When the line counter is 6 near the end of a line, the TED moves on to the next row of colours. So the counter is set twice per line: to 6 once per row, to 0 otherwise, while the beam is right of the bar.
- The raster routine is stable to the cycle.

Not every TED plays along: that of VICE 3.8 ignores a new character position for the bitmap. So the demo tries it out in the dark before the bar: it writes the register and looks two lines later whether the value is still there. If not, the CPU draws the bar from the same slices, with ready-made code for every row, 25 times per second instead of 50.

The heat in the bar are the colours of its rows; only rows whose level has changed are written.

## Timeline

| Bar | Time | Temperature | |
|---|---|---|---|
| 0 | 0:00 | 3 K, 273 K | ice crystals and the title |
| 10 | 0:19 | 293 K, 798 K, 1500 K | a steel bar turns, glows and twists |
| 22 | 0:42 | 2500 K | blast furnace |
| 34 | 1:05 | 4000 K | the dragon; four waves of fire |
| 45 | 1:27 | 5772 K | the sun |
| 57 | 1:50 | 293 K, 1337 K | the mould, the gold |
| 69 | 2:13 | 293 K, 3 K | the logo, credits |

One bar of music is 96 frames, 1.9 seconds.

## Memory

| | |
|---|---|
| `$0800-$0FFF` | colours of the cells |
| `$1001-$1FFF` | light, thermometer, script, depacker |
| `$2000-$3F3F` | the bitmap |
| `$4000-$513F` | data of the plate on show |
| `$5140-$E5C2` | packed parts, in the order of the show |
| `$EA00-$FCB5` | heat, bar, music, song |

After RUN, the screen is white hot and cools down to black while the program unpacks: one colour per page of memory that is done, 2.1 seconds in all. As the packed parts are used up, the next picture is unpacked into the space they leave, in the background, while the current one is moving. Before the furnace and after it, the picture area glows in one colour from red to white, or cools down again; behind that, the bitmap is exchanged. What is left of black is one second before the bar and 0.4 seconds before the dragon and the steel plate.

## Music

Two square waves, one of them sometimes noise. Industrial, 125 BPM, A minor, and C major for the logo. The kick, a falling tone, takes the bass voice for seven frames; snare, hats, a tom and an anvil take the other one. Chords are played one note after the other. The fireballs arrive with the kick.

## Checks

- Of 13,800 frames, none is late (with the CPU-drawn bar, every second one is, on purpose).
- The bar's raster: 9,464 writes to the line counter in 56 frames spread over the part, each kind always at the same place in the line.
- Audio: peak -1.9 dB, no silence; the tones of every bar were compared with the chords of the song.
- VICE 3.8: ice, bar, furnace, dragon, sun and logo look right, the bar at 25 pictures per second (see above). plus4emu shows it at 50.
- **Not tested on a real Plus/4,** and that matters most for the bar.
- **Nobody has listened to the music yet.**

## Credits

Concept, code, music, computed pictures: Claude Opus 5.6 in Claude Code. The dragon and the furnace are pictures by GPT Image, used as reliefs; the prompts are in [source/art](source/art). Made on the TED core of [plus4emu](https://github.com/istvan-v/plus4emu) by Istvan Varga, packed with [Exomizer](https://bitbucket.org/magli143/exomizer) 3 by Magnus Lind, assembled with [cc65](https://cc65.github.io/). Snow crystals after Clifford Reiter, "A local cellular model for snow crystal growth" (2005). Colouring pictures by palette alone is an old idea, from colour cycling onwards.

## Build

```
bash source/make.sh --release          # song, packed parts, program
bash source/make.sh --art --release    # also the pictures (Python with numpy, scipy, Pillow)
```

The first build needs `--art`. `PYTHON` names the Python to use, `EXOMIZER` the packer.
