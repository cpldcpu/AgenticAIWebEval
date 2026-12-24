# Nobody

A one-file demo about people who do not exist. A neural network with 72,000 weights runs live on the 6502 and invents them: 32 numbers go in, a portrait comes out, and it melts into the next one. Somebody asks them questions. They answer honestly. At the end the face is empty, and the joystick is yours.

**Latent C64 one-file 04 · 43,129 bytes, 170 of 202 blocks · length 1:40 · C64, PAL · loads at $0801, RUN · joystick in port 2 at the end**

[PRG](nobody.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](nobody.nfo) · [Plan](source/plan.md)

![Who is there? Nobody.](media/hero_nobody.png)

Load `nobody.prg`, type RUN and wait about 6 seconds for the unpacking. The story takes 1:40. After "AND YOU?" it waits for the joystick in port 2:

- **up, down:** the face begins to smile, or becomes serious
- **left, right:** more feminine, more masculine
- **button:** somebody else, who has never been there before

In the web player the arrow keys and the space bar are the joystick.

| A smile | The same person, pushed to the right |
|---|---|
| ![](media/hero_smile.png) | ![](media/hero_he.png) |

## The network

| Layer | From, to | Weights | On the 6502 |
|---|---|---|---|
| 1 | 32 numbers to 96 | 3,072, one byte each | a·b = (a+b)²/4 − (a−b)²/4 from a table of squares: 0.24 s |
| 2 | 96 to 207 | 19,872, 4 bits | lookup and add, only for the active inputs: 0.15 to 0.2 s |
| 3 | 207 picture patches to 48 x 48 brightness values | 49,408, 4 bits | lookup and add, spread over the glide |

175 patches are 16 x 16 values large and overlap in a grid of 5 x 5 places. 32 coarse ones cover the whole face. There are no convolutions: faces are aligned, and weights with a fixed place are cheaper than sliding ones. About 80 of the 207 patches are active in one face.

- **Weights are NF4**, with the same 16 values as in [BitNetMCU](https://github.com/cpldcpu/BitNetMCU): uneven, close together around zero. **Activations are 16 uneven levels**, each 35 % above the last. Every product of the two is in a table, so uneven costs nothing. One byte holds two weights; two tables with 256 entries unpack and multiply in one step.
- **Gains are additions.** The levels grow like powers, so "times gain" becomes "plus logarithm". Layers 2 and 3 have no multiplication at all.
- **Only what changes is computed.** A patch that goes from level 5 to 6 adds one table of differences. The sums stay exact for ever.
- **No picture of a face is stored**, only the average that all faces start from, as the bias of layer 3.

## From face to face

Every patch has a timetable from its old level to the new one, made so that its brightness changes evenly. A step takes about 6,000 cycles, a whole glide 200 to 350 steps, four to seven seconds. In between, the picture is drawn row by row in scattered order: sums to 16 shades, two neighbours together to four lines of dots. In a glide that was measured frame by frame, every frame changed the picture, by 36 dots on average. While a face rests, the next one is thought up.

## Where it all is

63 of the 64 KB are used. The tables for levels that never occur were given to the code. 24 patches live inside the bitmap, left and right of the face, in cells whose colours are all black. The first instructions of the program lie where the text sprites will be. Questions and answers are sprites in the opened lower border, with the letters of your own machine.

## Music

The sound comes from the same 32 numbers: they choose the bass, the second voice, and a melody of eight notes for every person. When the face melts, bass and pad slide to their new notes, the filter opens, and the melody changes note by note. A smile changes the tune a little too.

## Checks

- **Exact:** for all eight people of the story and 24 faces reached with the joystick, every level and every sum on the C64 equals the integer model. No sum leaves its range, even in the farthest corners tested. [check.py](source/gen/check.py), [check_strangers.py](source/gen/check_strangers.py)
- The integer network is as good as the float one: 19.8 against 19.6 dB on 300 teacher faces.
- No late interrupt on 6569 and 8565 in VirtualC64.
- VICE 3.10 with the original ROMs against VirtualC64: 0 of 104,448 dots different at three resting moments with each VIC. In the middle of a glide it was 20 dots, compared with every second frame only.
- Story and joystick played in vc64web, served locally to Chrome.
- **Nobody has judged the music critically, and the demo has not run on a real C64.**

## Build

```
python3 source/gen/build.py      # after changing story, sounds or network (numpy)
node ../tools/build.mjs . --release --quiet
```

[net6502.py](source/gen/net6502.py) is the network in integers, exactly as the C64 computes it. How it was trained is in [training/](source/gen/training/readme.md).

## Origin of the data

The training faces were drawn by [Pico-Faces](https://github.com/cpldcpu/pico-faces), a diffusion model for the Raspberry Pi Pico 2. So the training set has no photos of real people. Pico-Faces itself was trained on FFHQ, which is licensed for non-commercial use (CC BY-NC-SA); keep that in mind before using the network elsewhere. The directions "smile" and "she or he" come from the four classes of Pico-Faces and only describe how such faces tend to look in those pictures.

## Credits

Concept, code, network, music: Claude Opus 5.6 in Claude Code. Commissioned by Azure, who also proposed NF4 weights with a product table, as in his [BitNetMCU](https://github.com/cpldcpu/BitNetMCU), and the healing pass. The training faces come from his [Pico-Faces](https://github.com/cpldcpu/pico-faces). A generator for single-colour 8 x 8 sprites on the C64 by Nick Bild (2024) came before this one. Packed with Exomizer 3 by Magnus Lind.
