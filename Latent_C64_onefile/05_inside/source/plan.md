# Inside: plan

After Outside, where somebody leaves the screen, somebody goes in. The idea in one sentence: a house whose rooms do not fit into it, and a tune that goes round with them.

## Story

| Steps | Text | What happens | Music |
|---|---|---|---|
| dark | INSIDE | | two drops, then the chords |
| lap 1 | WALK AROUND THE PILLAR. | stone, then portraits | theme, second room: C minor |
| lap 2 | FOUR TURNS. BACK AGAIN? NO. | books | E flat minor |
| lap 3 | ONE PILLAR. HOW MANY ROOMS? | violet stone | F sharp minor |
| lap 4 | FOUR. | the cold room | A minor |
| | THIS IS THE FIRST AGAIN. | portraits | C minor, light out |
| there | A SHORT CORRIDOR. | five squares | a few notes up and down |
| back | AND BACK. IT WAS SHORTER BEFORE. MUCH SHORTER. | the end is the beginning, twice | the endless scale |
| loop | SOMEBODY IS HERE. YOU FOLLOW. FASTER. YOU STOP. | the figure does what you do | canon; the echo stops later |
| | DO NOT TURN AROUND. IT IS YOU. | you turn, and see the same back | both voices together |
| way out | A LIGHT. OUTSIDE. | the landscape of Outside | the theme in major |
| end | LATENT 2026. NOW YOU. PORT 2. | the four rooms, joystick | the key follows the room |

One step is two frames. One side of the pillar has 42 steps on average = 84 frames = one bar of 12 triplets, so every doorway falls on the first beat of a new key.

## Memory

| from | what |
|---|---|
| $0200 | results of the rays, heights of both buffers, raster colours |
| $0400 | music |
| $0801 | main loop, interrupts, tune; $0C00 two source pictures |
| $1000 | three textures in four depths of fog (before: start code, music). In the corridor with the figure its code is in the third |
| $7000 | code for the walls, ceiling and floor |
| $A700 | program, story, texts, palettes |
| $C000 | four screens: two halves of each row, two buffers |
| $D000 | characters: two shades each; $D800 four source pictures (under the I/O) |
| $E000 | squares, maps, tangents, logarithms, heights, fog |
| $F800 | text sprites; $FA00 one source picture, tables, the figure |

## Budget for one picture in two frames (39,312 cycles)

| | cycles |
|---|---|
| VIC: 50 badlines per frame | about 4,200 |
| interrupts for the second screen and the raster colours | 4,500 |
| rays, 10 to 25 of them | 6,000 to 10,000 |
| columns: height, texture, fog | 4,000 |
| walls, floor and ceiling | 7,000 to 11,000 |
| music, text | up to 2,000 |

## Decided on the way

- A bitmap was too slow, four screens in character mode are 1,700 bytes per picture.
- Corridors were one square wide at first. Two are faster (less wall) and show more of the raster colours.
- Walls have three colours, so that the fourth is free for floor and ceiling and can change with the raster.
- Rays give up after 12 squares. Before, one in the endless corridor came round and drew a wall in front of the camera.
