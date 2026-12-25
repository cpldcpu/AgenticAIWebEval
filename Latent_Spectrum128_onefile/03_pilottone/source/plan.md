# PILOT TONE: plan

**Idea:** the red and cyan stripes of a loading tape leave the border and become the material of everything in 3D.

This is the prototype: border, ribbon, cylinder, square, cube. It is about 8.6 KB and has no readme, `.nfo` or media yet.

## What it shows

| Frames | What | How |
|---|---|---|
| 0-371 | stripes in the picture, then in the border too; the border closes again | one screen is all red, the other all cyan; on each of 288 lines the program chooses a screen and a border colour |
| 372-851 | the band gets narrower, rolls up into a cylinder, turns, flattens into a square | the same switch on 192 lines; positions from [film.py](gen/film.py), 24 bytes per picture, 50 pictures per second |
| from 852 | the square is the front of a cube, which turns | calculated live, 16.7 pictures per second |

## The cube

- Rotation, perspective, stripes and colours are calculated on the Z80 for every picture: [cube.asm](src/cube.asm).
- Inside the outline a cell has red paper and cyan ink. On the outline it needs black too, so there a whole cell is red or cyan, whichever covers more of its two middle lines. The outline itself is exact to the dot.
- Every edge of a stripe is one dot per column in a buffer. Adding up these dots with XOR from top to bottom fills the stripes.
- [cube.py](gen/cube.py) is a model with the same steps and roundings. The Z80 gives the same picture, dot for dot.

A picture takes 168,000 cycles on average and at most 196,000 without music and waiting. Three frames have 212,700. For 25 pictures per second it would have to be about 133,000.

## Checked

- opening, film and one whole cycle of the cube (256 pictures) against the calculated pictures; the handover from the film to the cube differs by up to three dots for nine frames
- JSSpeccy 3: the same in 330 frames from eleven places
- no picture of the cube comes late
- not checked: a real Spectrum, and the music by ear
