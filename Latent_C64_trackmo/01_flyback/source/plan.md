# FLYBACK: plan

**Idea:** a ride on the electron beam of a television. In a picture tube two coils bend the beam, one sideways and one up and down, and their fields add up. The main effect does the same: colour = P(h[x] + v[y]).

## Story

The beam is slow enough to follow. It gets fast, the picture is white, a title. Then the way of the picture: chip and board, cathode, gun, neck, coils, shadow mask, three colours of phosphor, the lines on the glass. Last the view from outside: a living room, a cat, the credits on the television. Somebody switches off; line, dot, dark. The cat turns round.

## Order on the disk

[show.py](show.py) is the script. The starter brings the resident part ($0800-$17FF: loader, unpacker, music) and shows snow. Every piece is packed on its own and unpacked while it is read.

| Plays | Loads meanwhile | Memory |
|---|---|---|
| snow | beam, title | beam $2000-$53FF, title $5400-$65FF |
| title | board, filament | board $2000-$32FF, $C000-$EF7F; filament $F000-$FF17 |
| filament | coils, phosphor | coils $2000-$97E5, $9800-$FFFF; phosphor $1800-$1B0D |
| phosphor | lines, room | lines $4000-$7AF5; room $8000-$BFFF |

Beam, board, coils, lines and room take the whole machine while they play. Title, filament and phosphor run in the interrupt alone.

## The coils

| Picture | h | v |
|---|---|---|
| Gun | log x | -log y |
| Neck | x² - 2 x cx | y² - 2 y cy |
| Bars | x sin a | y cos a |
| Rubber | two waves | a wave |
| Shadow mask | cos kx | cos ky |

- The curves are `A + D*t + phase` with a product from tables of squares, or a walk through a table in any step.
- The product is calculated once for two lines. That was needed for 25 pictures per second.
- The neck uses steps of 1 instead of 2, so one bit of the character set is free: half a colour further, for smoother rings. They pass 2.1 times a second; faster rings flash too much.
- Between two scenes the display is switched off for about half a second while the character sets are exchanged.

## Tried and changed

- Prototype: the unrolled code wrote the neck's codes in steps of 16 instead of 8, and the circles had flat sides. Found because a corner turned black.
- The prototype's sixth picture, a ball, was left out: a picture tube has no place for it in the story.
- Rings at 25 pictures per second with a new colour in every second one flashed on 51 % of the picture.
- The flight's sprites were sometimes used again too early, 41 times in 220 frames, because a request for the raster line that was just set stayed waiting. Corrected.
