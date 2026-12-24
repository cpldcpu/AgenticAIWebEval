# Riptide

A sea dragon over rippling water, and what lies under the surface: a tunnel, two skies, a planet, a rotozoomer full of eyes, a mirror ball, a maelstrom and a twisting tower. The effects run at 50 pictures per second.

**Latent Plus/4 one-file 03 · 35,217 bytes, 139 blocks · length 2:25, then the logo stays and the last part of the music repeats · Plus/4, PAL, 64 KB · RUN**

[PRG](riptide.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](riptide.nfo) · [Plan](source/plan.md)

![The opening picture](media/hero_dragon.png)

| Eyes | A tower in the sea |
|---|---|
| ![](media/hero_eyes.png) | ![](media/hero_tower.png) |

| Mirror ball | Maelstrom |
|---|---|
| ![](media/hero_mirror.png) | ![](media/hero_maelstrom.png) |

| Tunnel | The logo |
|---|---|
| ![](media/hero_tunnel.png) | ![](media/hero_logo.png) |

## Pictures that swim

The dragon and the logo have 160 x 200 dots and get new colours on every second line, as the opening picture of [Sliver](../02_sliver/readme.md) does. Here every pair of lines is also shifted sideways by 0 to 7 dots, anew in every frame. The processor has 45 cycles for two lines, and in them it writes the colour map, the vertical scroll, two shared colours and the horizontal scroll. Two waves are added up for the shifts. At first only the reflection moves; then the storm climbs out of the water into the picture.

Two things we learned about the TED on the way:

- It reads the brightness of a line's first cell too early. That cell is black here: hue 0 is black at any brightness.
- After the last row it counts on into a 26th, whose address wraps around to the first cell of the picture.

## Small pictures

The effects use 64 x 40 blocks of 4 x 4 dots. The bitmap never changes. Each cell shows one block on its left and one on its right, and the colour map is switched every four lines.

- **One routine for five effects.** The tunnel, the skies, the planet, the mirror ball and the maelstrom are maps: for every block a place in a small texture, a shade and a hue. The program turns the map into code, nine bytes for two blocks. A register holds the position of the texture, so moving it costs nothing.
- **Steps between the dots.** The texture has only 16 x 8 dots, and a slow movement would jump. So the code uses both index registers, and the second one is half a step ahead. Each block belongs to the register that fits its place better. In the skies, the planet, the mirror ball and the maelstrom, every two rows of blocks also take turns between two pairs of positions, a quarter of a step apart.
- **The mirror ball** is ray-traced beforehand. What it reflects is computed on the Plus/4, because its map points into the same moving floor.
- **The rotozoomer** has a texture in the TED's full colours. Ready-made tables hold pairs of neighbouring dots for nine directions, so that one read gives two blocks. Half of the columns' and rows' positions are worked out and the other half mirrored. The brightness is new in every frame, the hues in every second one.
- **The tower** picks one of 256 ready-made lines for each of its rows. The turn changes from row to row in fractions.

## Water as a curtain

Between two parts the water rises, one row per frame. When it covers everything, the next part is unpacked and turned into code behind it. The rows above the water line still show the effect, because the generated code is cut off at the water line by a single instruction.

## Timeline

| Bar | Time | |
|---|---|---|
| 0 | 0:03 | the dragon; the picture opens from the water line |
| 4 | 0:11 | storm |
| 6 | 0:15 | the water rises; title |
| 10 | 0:22 | tunnel |
| 18 | 0:38 | two skies |
| 26 | 0:53 | pearl |
| 34 | 1:08 | eyes: the rotozoomer |
| 44 | 1:28 | mirror ball |
| 52 | 1:43 | maelstrom |
| 62 | 2:02 | the twisting tower |
| 72 | 2:22 | back to the surface; the light goes out |
| 74 | 2:25 | the logo, credits; the music repeats from here |

One bar is 96 frames, 1.9 seconds.

## Memory

| | |
|---|---|
| `$0200-$05FF` | words in the water, tables for the pictures |
| `$0600-$0FFF` | packed parts that found no other place |
| `$1001-$1FFF` | interrupts, water, code generator, depacker |
| `$2000-$7F7F` | the picture; later bitmap, two maps, the part on its way in, the texture in 8 shades, water |
| `$7F80-$ACFF` | generated code, or a part's own program and tables |
| `$AD08-$F964` | script, music, packed parts |

Unpacked, the demo takes nearly all of the memory; that is why the file is smaller than allowed.

## Music

125 beats per minute, A minor, two voices, by a small player of its own: song and player take about 3 KB. The sound is set 100 times per second, twice per frame.

## Checks

- 9,600 frames without a late picture, across the point where the music repeats.
- In the seven effects every frame differs from the one before, except one frame of the rotozoomer.
- One small slip: when the picture changes to the blocks, at 0:17, the music waits for half a frame.
- Both pictures and all seven effects are also right in VICE 3.8. The first version of the picture code was not; it is now set to the middle of the range that works in VICE and in plus4emu.
- Audio: no clipping.
- **Not tested on a real Plus/4.** The two pictures matter most there.
- **Nobody has listened to the music yet.**

## Credits

Concept, code, maps, music, logo: Claude Opus 5.6 in Claude Code. The dragon is a picture by GPT Image, converted by our own program; the [prompt](source/art/dragon_prompt.md) is included. The eye in the rotozoomer and on the tower is the dragon's. Made on the TED core of [plus4emu](https://github.com/istvan-v/plus4emu) by Istvan Varga, packed with [Exomizer](https://bitbucket.org/magli143/exomizer) 3 by Magnus Lind, assembled with [cc65](https://cc65.github.io/). None of the tricks is new: fetching colours more often, scrolling line by line, block graphics, generated code and tunnels made of maps are all known from other demos.

## Build

```
bash source/make.sh --release          # pictures, maps, song, packed parts, program
```

Needs Python with numpy, scipy and Pillow. `PYTHON` names the Python to use, `EXOMIZER` the packer. `ART=0` keeps the converted pictures.
