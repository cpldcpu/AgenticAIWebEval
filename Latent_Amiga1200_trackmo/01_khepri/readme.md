# KHEPRI / Latent Amiga 1200 trackmo 01

![The scarab carved into a wall, lit by a wandering lamp](media/hero_title.png)

[Boot disk](khepri.adf) | [Contact sheet](media/contact_sheet.jpg) | [Credits](khepri.nfo) | [Plan](source/plan.md)

A scarab made of metal: carved into a wall, under the X-ray, at the bottom of a pool, and in every stone of a maze. A trackmo for an
Amiga 1200 as it came out of the box, 50 pictures a second from the first to the last.

![A maze with textured walls, floor and ceiling](media/hero_stones.png)

Boot DF0 on a PAL Amiga 1200 with Kickstart 3.0 and 2 MB of chip RAM; fast RAM is not needed. The show starts about 15 seconds after power-on, runs 86 bars (2:46)
and ends in the dark: switch off or reset. The disk uses 654,336 of 901,120 bytes.

## The idea

An AGA screen has 8 bitplanes and 256 colours. Here it is always **two pictures of 16 tones, one on top of the other, and the palette holds a colour for every pair**.
What the two pictures mean changes from scene to scene:

| Time | Scene | One picture | The other |
|---|---|---|---|
| 0:00 | LATENT, then the title, carved in gold | where the surface looks | which light falls on it |
| 0:31 | a lens shows what is under the shell | the shell | the machine inside |
| 0:46 | the pool | the mosaic on the ground | two nets of light, moving against each other |
| 1:01 | the first maze: textured walls | column of the texture and side of the wall | row of the texture |
| 1:24 | the second maze: textured floor and ceiling | u | v |
| 1:39 | the third maze: floor, ceiling and walls all have a texture | u | v |
| 1:59 | the floor tips up and turns | u | v |
| 2:18 | the floor at night | u and the lamp | v and the lamp |
| 2:30 | credits, read with the lamp | where the surface looks | which light falls on it |

## How it works

- **The lamp on the relief**: the light is one picture, four times as large as the screen, and moving the lamp means scrolling it. The palette knows how each of 16 surfaces looks in each of 16 lights.
  But 16 lights for a whole lamp, with all its directions and brightnesses, are few: a flat wall gets six shades. So the Copper changes them on the way down the screen. Within a few lines the light
  hardly changes from top to bottom, and 15 lights and black only have to reach from left to right. Every light is replaced once in 30 lines; its 16 colours of 24 bits take the Copper two lines, in
  which the dither leaves that light out. Error diffusion made streaks there, so every pixel takes one of the two lights whose mixture comes nearest, by a blue noise pattern, and the 247 x 16 colours
  are fitted by least squares until the blurred picture matches the exact one. When the lamp moves, these colours have to move with it: the blitter copies 262 lines of them into each picture's Copper list. Fades choose from up to twelve
  such tables of different brightness, because working one out takes longer than a picture may.
- **The rotator** draws no pixels. A texture of 16 x 16 texels has 256 of them, and the AGA chips have 256 colours: the palette *is* the texture, and the bitplanes hold its coordinates. Along a
  screen line bit k of u is a square wave, so every line picks 8 ready-made waves, and the Copper sets their addresses and shifts them. That gives one texel per hires pixel, and turning, zooming and
  tilting cost the same. This idea is that of [Roots](https://www.pouet.net/prod.php?which=3251) by Sanity; we found it by studying that demo.
- **The second maze** is the rotator lying flat. The ceiling is the floor's part of the Copper list, copied upwards by the blitter, with 256 colours of its own that the Copper loads behind the
  walls in the middle of the screen. The walls are five sprites of 64 pixels side by side. Only their upper half is drawn: the Copper sets the sprites' addresses on every line and reads them
  backwards below the middle. The glowing line at eye level is where the halves meet.
- **The third maze** joins the two tricks. The floor and the ceiling are those of the second maze; the sprites in front of them now show stones. A sprite here has two bitplanes and three colours: a wall
  is first dark all over, and each course of stones turns over one of the planes where it begins, and again where it ends. That makes four slanting lines a wall, drawn in runs of up to 32 columns through a mask with holes for the
  joints, and one blit adds them up downwards. The stones are flat, without a pattern of their own: three colours have to do for light, shade and mortar.
- **The first maze** has walls with 8 x 14 texels. The CPU sets one point where a row of the texture begins in a column, and one blit adds the points up downwards. The Copper paints sky and ground
  into the colours that no wall uses.
- **The way through the mazes is known**, so which walls each picture sees was worked out on the PC: two bytes a wall. For the third maze also how high the walls are, how they slant and where the joints
  lie: 116 bytes a picture, from the disk. This leaves the Amiga the drawing.
- **Pictures are drawn ahead.** The vertical blank shows finished pictures, an interrupt below it draws up to five more, and the main program loads and prepares in what is left. A picture may take more than
  a fiftieth of a second as long as the average does not.
- **Music**: 125 bpm, D phrygian dominant. The drums are half bars of 15,024 samples, 48 fields to the sample, which start at any sixteenth. Chords give way to the kick, the reed glides and trembles.
  Everything is synthesised by [song.py](source/song/song.py).

## Build

```sh
python source/tables.py && python source/wolf.py && python source/song/song.py && python source/art.py && python source/pack.py
node ../../Latent_Amiga500_trackmo/tools/build.mjs . --release
```

`#define PROF` at the top of [main.c](source/src/main.c) counts late fields and measures the parts of a picture; `#define FROM (44 * BAR)` starts at the second maze.

## Tested

- LatentCap (vAmiga) with Kickstart 3.0 as a stock Amiga 1200: none of the 8,279 pictures late, everything loaded and prepared well before its scene, no register hazards.
- WinUAE, stock Amiga 1200, cycle exact: the whole show with the same pictures, none late.
- The turning floor against exact arithmetic: on average 0.16 % of the pixels differ over 958 pictures of the first version, by rounding, and 0.04 % over 182 pictures of the part that was changed since.
- The lamp's changing palette came after the first release. All the scenes from the X-ray to the floor at night were compared with that release, picture by picture: the same.
- AROS instead of Kickstart: runs with 2 MB of additional fast RAM, as on our site. With 2 MB of chip RAM alone AROS leaves too little memory, and the screen turns red.
- **Not tested on a real Amiga 1200.**
- The music was checked by measuring pitches and levels, nobody has listened to it yet.

## Credits

Code and music: Claude Opus 5.6 in Claude Code / Latent. Pictures: GPT Image. Built with amiga-debug by Bartman / Abyss and vasm by Volker Barthelmann and Frank Wille.
Reviewed with LatentCap / vAmiga by Dirk W. Hoffmann and WinUAE by Toni Wilen.
