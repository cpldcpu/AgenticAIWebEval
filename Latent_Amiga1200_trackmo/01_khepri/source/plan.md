# KHEPRI: plan

A trackmo for the stock Amiga 1200. A scarab made of metal: carved into a wall, alive under the X-ray, sunk in a pool, laid into the floor
of a maze. One idea carries every scene: **a screen of 8 bitplanes is two pictures of 16 tones, and the palette holds a colour for every pair**.
The pair can be surface and light, outside and inside, floor and ripples, or the two coordinates of a texture. That needs AGA.

125 BPM, 6 fields a sixteenth, 96 fields a bar, 50 pictures a second everywhere.

| bar | field | scene | the two pictures | what happens behind it | buffers |
|---|---|---|---|---|---|
| 0 | 0 | LATENT, carved; a lamp wanders over it | direction of the surface; one of 16 lights, which the Copper replaces down the screen | drums, bass, reed; relief 2; X-ray | 2 |
| 8 | 768 | the scarab and the title | the same | the pool; maze 2's lists | 2 |
| 16 | 1536 | X-ray: a lens shows what is under the shell | shell, inside | tables for the rotator, over the light map and the reliefs | 2 |
| 24 | 2304 | the scarab on the floor of a pool | mosaic, two moving nets of light | maze 1's lists | 2 |
| 32 | 3072 | first maze: textured walls | column of the texture, row | what the third maze's walls look like (112 KB) | 4 |
| 44 | 4224 | second maze: textured floor and ceiling | u, v; walls are sprites | nothing | 6 |
| 52 | 4992 | third maze: the same way, but the walls are built of stones | u, v; sprites: light, shade, mortar | light map until bar 54 | 6 |
| 60 | 5760 | its walls sink into the ground; the picture closes on the horizon | | | |
| 62 | 5952 | the picture opens on the floor, which tips up; from bar 66 it turns | u, v | credits 1-4 | 3 |
| 72 | 6912 | the floor at night, with a lamp | u, v and light | nothing | 3 |
| 78 | 7488 | credits, carved, read by the lamp | as at the start | nothing | 2 |
| 86 | 8279 | dark, the end | | | |

## Engine

- Level 3: the vertical blank counts, shows the newest finished picture (address for the Copper's second list) and plays; the blitter works through a list.
- Level 1: draws ahead, as far as there are buffers. A view that takes more than a field costs nothing as long as the average is below one.
- `main()`: disk, unpacking, tables.
- The Copper always starts with one small list that jumps to the picture's own in line 16. The CPU must not restart it, as a blit may be running.
- Maze 3 had to be paid for: 430 lines a picture in the first version, where 313 are allowed. Now it always stays ahead. The PC works out heights, slopes and joints; the floor's distances are a table; three courses of stones, as five were 4 % too slow.
- The lights of the lamp: event e of 247 replaces light `ORDER[e % 15]` on lines 2e - 30 and 2e - 29 of the light map, 18 moves a line. The dither is blue noise between two lights, as error diffusion made streaks; `art.py` fits dither and colours to each other in three rounds. Mirrored lights rest together, so half a light map is enough on the disk. The CPU would need 565 lines to dim the colours of one picture, as bitplanes and Copper leave it little of the bus; the blitter copies them from tables.
- The walls each picture of the mazes sees are worked out on the PC. Rays on the Amiga took 70 lines of 313, as their code does not fit the 68020's cache.

## Memory (2 MB chip)

| block | KB | bars 0-15 | 16-31 | 32-61 | 62-86 |
|---|---|---|---|---|---|
| W | 640 + 64 | light map, reliefs 1 and 2, the lights' colours at 4 brightnesses | built: rotator tables | tables | tables |
| A | 291 | 8 more brightnesses for the first fade, then the pool | the pool | light map | light map |
| B | 292 | X-ray arrives | X-ray | maze 1 in the first half; maze 3's walls in the second | credits |
| maze 2 | 204 | | built | six pictures | the lights' colours and lists |
| samples | 42 + 84 | in two blocks | | | |
| program | 230 | with its tables | | | |

About 67 KB are left with Kickstart 3.0. AROS needs 2 MB of fast RAM for itself, as our website gives it.

## Prototypes (done, December 2026, `amiga_work/pairs`)

- Rotator, 1 pixel wide in hires, checked against an exact model: 894 pictures, on average 0.16 % of the pixels differ.
- Maze with textured walls. Maze with textured floor and ceiling (flat walls): about 245 of 313 lines a picture.

The rotator's principle, a palette as the texture and bitplanes as its coordinates, is that of Roots by Sanity. We found it by looking at that demo.
