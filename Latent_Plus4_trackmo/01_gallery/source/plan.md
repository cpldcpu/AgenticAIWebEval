# Gallery: plan (2026-12-25)

A museum at night. One lit exhibit at a time on black. Before each exhibit its wall label: a title and one short line. The next room loads while the label can be read. The music has a part that repeats until the room is there.

| | Exhibit | Effect | Program |
|---|---|---|---|
| 0 | Entrance: the hall at night, LATENT as cut metal letters | FLI, logo | `rooms/paint` |
| 1 | Frieze: a marble relief without an end | drum, row pointer in every line | `rooms/roll.inc`, part 0 |
| 2 | Portrait: Sun and Moon in one picture, one of them always upside down | flip | `rooms/roll.inc`, part 1 |
| 3 | Bust on polished black | mirror with ripples | `rooms/roll.inc`, part 2 |
| 4 | Points: a planet with rings | 764 dots | `rooms/points` |
| 5 | Wire: twenty triangles that open and close | 3D lines, hidden lines | `rooms/wire` |
| 6 | Planes: a twisting bar over a shelf of light | filled 3D, longer border for the processor | `rooms/planes`, SLIVER's engine |
| 7 | Pattern: a torus | textured, four patterns, every picture | `rooms/torus` |
| 8 | Column | textured twister | `rooms/twist` |
| 9 | Chameleon | FLI, the skin changes its colours; loads the floor meanwhile | `rooms/paint` |
| 10 | Mosaic floor, seen from above | rotator | `rooms/floor` |
| 11 | Exit: the museum at dawn, then cards with credits and thanks | FLI, text | `rooms/paint`, labels |

## Frame

The stream on the disk is a script: load this there, call that, wait for the music. The resident part only obeys it.

| Memory | |
|---|---|
| `$0002-$003F` | resident: loader, unpacker, music |
| `$0040-$009D` | the room |
| `$0200-$03FF` | resident: unpacker's table, debug block `$0340` |
| `$0400-$0FFF` | the label (128 characters, colours, text); in a room its tables |
| `$1000-$17FF` | resident: loader, unpacker, script, music player, label |
| `$1800-$EFFF` | the room |
| `$F000-$FCFF` | song |
| `$FD00-$FF3F` | input/output |

Rules for rooms: never write `$01`; voice 1's high bits are in `$FF12`, so whoever writes that adds `fh`; call `play` once per frame.

Found while checking every picture of the whole run: a row-pointer room needs the display on (black mode) before line 0 of its first picture;
work that takes more than one picture shows as one garbled picture that sampled checks step over, so look at all pictures (search for single ones
that differ from both neighbours), and give every room a late counter.
