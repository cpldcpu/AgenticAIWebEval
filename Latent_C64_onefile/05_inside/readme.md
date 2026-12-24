# Inside

A one-file demo about a house that is bigger inside than outside. You walk around a pillar and are in another room after every lap. A corridor is short on the way there and long on the way back. Somebody walks in front of you, and it is you. All of it is a textured ray caster running live on a stock C64, mostly at 25 pictures per second, and at the end the joystick is yours, so you can check the rooms yourself.

It is the counterpart to [Outside](../02_outside/readme.md), where somebody left the screen.

**Latent C64 one-file 05 · 13,482 bytes, 54 of 202 blocks · length 1:43 · C64, PAL · loads at $0801, RUN · joystick in port 2 at the end**

[PRG](inside.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](inside.nfo) · [Plan](source/plan.md)

![A light at the end of the last corridor](media/hero_light.png)

Load `inside.prg`, type RUN and wait about 4 seconds for the unpacking. After "NOW YOU." the joystick in port 2 walks and turns. In the web player the arrow keys are the joystick.

| Four rooms around one pillar | You, from behind |
|---|---|
| ![](media/hero_portraits.png) | ![](media/hero_you.png) |

## Impossible rooms

The map has 16 x 16 squares. A ray goes from square to square until it meets a wall. Some squares are doorways: a ray that enters one from the right side gets a number added to its position on the map and simply goes on there. The camera does the same when it walks through. That is all it takes:

- **The pillar:** four rooms, each a corridor around a pillar. The doorway leads into the next one, so four right angles bring you somewhere else, and four laps bring you home.
- **The corridor:** the way there is five squares long. The same opening, entered from the other side, leads into another corridor of 13 squares whose end is its own beginning. When nobody can see it, the program changes the number, and the end is the room again.
- **The figure:** the last corridor repeats every two squares, so two squares ahead of you there is always you.

## How a picture is made

| Step | On the 6502 |
|---|---|
| Rays | One per column of 8 dots, 34 columns, and first only every fourth. If two neighbours met the same wall at nearly the same distance, the ones between are averaged |
| Products | a·b = (a+b)²/4 − (a−b)²/4 from 2 KB of squares. One factor is the position inside the square and stays the same for a whole picture, so the pointers are set once and a product costs about 24 cycles |
| Distance | Added logarithms, then a table gives the height of the wall. No multiplication, no division |
| Walls | Finished code for each of 35 heights and both buffers, 14 KB. Textures are 32 x 32 with 14 shades; each is prepared in four depths of fog when its room is loaded |
| Floor and ceiling | One background colour that changes twice every 8 lines, thinned out with black towards the horizon. Only the part that a shrinking wall uncovers is drawn |
| The figure | Turned into code when its room is loaded, because it is always equally far away |

**The screen** is a character screen in which every character holds two fat pixels, but only their upper half is needed. In the middle of each row a second badline starts one cycle too late to restart the row, so the VIC reads a second screen and shows it in the lower half: 68 x 50 pixels of 4 x 4 dots. The three characters that the late badline misses are black and lie in the frame. A timer that runs in step with the picture calls this code every 8 lines; it reads the timer to find out how late it is and corrects that to the cycle. The same interrupt changes the raster colours.

## Music

One side of the pillar is one bar, one lap is four: A minor, F, D minor, G. G leads to C minor, the key of the second room. Then come E flat minor and F sharp minor, whose last chord leads back to A minor. So after four laps the tune is home, like you. The key belongs to the room you stand in, also when you walk with the joystick.

In the long corridor a scale rises for ever: three voices an octave apart, the lowest fading in while the highest fades out. With the figure the tune becomes a canon. When you stop, the other one plays on for half a bar. The way out is the theme in major.

## Speed

Until the joystick takes over, 2,216 of 2,393 pictures took two frames (25 per second), 172 took three; five were longer because a room was being built in the dark. Most of the slower ones are in the corridor with the figure. The walk goes by frames, not by pictures, so its pace stays the same. Everything that has a beat, the display and the music, runs on every frame.

## Checks

- **Exact:** at 105 moments of the story and 30 of a walk with the joystick, all 1,700 cells of the picture equal the integer model in Python, apart from the cells that the figure covers. [check.py](source/gen/check.py)
- The figure is not part of that model. It was only looked at.
- VICE 3.10 as C64 and as C64C, at four moments each: no dot differs from VirtualC64, except in the line of text, because VICE used the original letters and the other emulator the free ones.
- Same frame count and picture times with 6569 and 8565 in VirtualC64.
- Story and joystick played in vc64web, served locally to Chrome.
- The script [story.py](source/gen/story.py) walks every step once and stops if one goes into a wall.
- Notes and keys were checked by spectrum, the levels on 6581 and 8580. **Nobody has judged the music critically, and the demo has not run on a real C64.** The late badline is the part that is most worth a look there.

## Build

```
python3 source/gen/build.py      # maps, textures, wall code, story, music (numpy, OpenCV; the portrait comes from 04_nobody)
node ../tools/build.mjs . --release --quiet
```

## Known before

Textured ray casters on the C64 are not new. Wolf64 by Kweepa brings the first episode of Wolfenstein 3D to a stock machine, Grey by Piotr Kózka draws finer pictures, and there are others. Code for every wall height goes back to the original Wolfenstein 3D by id Software. Rooms that do not fit together have been shown in many games, and by a test for the Atari 2600. We found none on the C64, but the search was short.

## Credits

Concept, code, textures, music: Claude Opus 5.6 in Claude Code. Commissioned by Azure, who proposed a Wolfenstein engine, the table of squares, and raster bars for floor and ceiling. The portrait on the walls was made by the network of [Nobody](../04_nobody/readme.md), so it shows nobody; see there for the origin of its training data. Packed with Exomizer 3 by Magnus Lind.
