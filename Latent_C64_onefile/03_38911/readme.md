# 38911

A one-file demo about a machine that knows a town by heart and then forgets it. It walks you through the town once and tells you who lives there: Anna bakes the bread, Otto has never caught a fish, nobody owns the cat. Then it needs a little room. On the way back there is less and less to see, and the name of the woman who waves is gone as well. The last line belongs to the machine: 38911 BASIC BYTES FREE.

**Latent C64 one-file 03 · 17,169 bytes, 68 of 202 blocks · length 2:02 · C64, PAL · loads at $0801, RUN**

[PRG](38911.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](38911.nfo) · [Plan](source/plan.md)

![The way back](media/hero_holes.png)

Load `38911.prg`, type RUN and let it run to the end. Unpacking takes about 4 seconds. At the end the C64 really restarts: with the original ROMs, the last picture is its own power-on screen. Other ROMs have other words there, so in that case the demo writes the line itself.

## The rule

Nothing about the forgetting is a prepared picture. What you see of the town is drawn again and again from a map, tiles, people and notes that lie in `$0801`-`$9FFF`, the 38,911 bytes that BASIC would have. Forgetting means writing zeros there. A tile that is lost leaves a hole in every wall that used it. A person whose bytes are zero is not there any more. A note that is zero is a rest of the same length.

The coloured strip is a live view of that memory: 152 pages from left to right, 32 bytes per dot row, an empty piece is dark. Green is the map, cyan the tune, yellow the tiles, blue the two pictures being drawn, red the people. The number counts the empty pieces. It goes up because the memory really gets empty.

## Sequence

| Time | What | Music |
|---|---|---|
| 0:00 | The town comes back to mind, cell by cell | |
| 0:04 | The walk: Anna, Mr. Weiss, Lina and her balloon, the cafe, the cat, Otto, the band on the square | fiddle, then accordion, then tuba |
| 0:50 | "I need a little room tonight." The clouds, the tuba | the bass is gone |
| 1:03 | The way back. The rod, the cat, the cake, Lina, the books | the accordion is gone, then notes of the melody |
| 1:38 | "I do not know her name" | hardly anything |
| 1:48 | "Anna." | the beginning of the tune, once |
| 1:54 | The last bytes, the number, the cold start | |

![What is left](media/hero_name.png)

## How it works

- **The picture** is a multicolour bitmap that moves half a dot per frame over a map of 160 x 21 cells. The hidden picture is always drawn completely from map and tiles, about 135,000 cycles, whether something has changed or not. That is what makes the rule possible: no code has to know what has been erased.
- **At a new column** the two pictures change places and 840 colours are copied. The upper six rows go first, so the beam never overtakes the copy.
- **1,246 tiles** for 3,360 cells. The town was drawn first and cut into tiles afterwards; colours were reordered so that shapes can be shared, and similar tiles were merged until everything fitted. 626 of 107,520 dots changed.
- **The people** are eight sprites. Every frame one of them gets its picture again from the memory, so an erased person disappears within eight frames.
- **The split** needs no stable interrupt. Line 218 is switched to a mode that does not exist (extended colour and bitmap), which shows black, and everything else changes on that line. The rows below have gaps because their badlines are delayed.
- **The letters** are the ones of your own machine, copied to RAM. Two of them get lost.
- **Two random orders** do the slow part: shift registers that visit every tile and every cell of the map exactly once. Their starting points were chosen so that the tiles used most, and the places next to Anna, are lost last.
- **The scanner** looks through a page at a time, 32 `ora` per piece, whenever a row of the picture is finished.

## Music

Own composition in G, 6/8, 667 bytes. The three voices are the three musicians on the square. The notes lie in the counted memory, and the tune goes in a loop for as long as there is something left of it. The player is the one from [Between Us](../01_between_us/readme.md); it has learned that a missing note keeps its length.

## Checks

- The release runs to its end without a lost frame, and the camera never had to wait for a picture, on 6569 and 8565 in VirtualC64.
- 274 frames of the walk in both directions against the drawing: apart from people and holes, no dot has a wrong colour.
- VICE 3.10 with the original ROMs against VirtualC64 at three moments, with 8565 and 6569: 0 of 104,448 dots different. During the decay the result depends on whether a byte is erased just before or just after the picture is drawn; there one of the first runs differed and the next one did not.
- The ending: a real cold start with the original ROMs in VirtualC64 and VICE, the written line with the OpenROMs.
- Played to the end in vc64web, served locally to Chrome.
- Pitch of all melody and bass notes in the first pass, and the levels, were checked by script. **Nobody has judged the music critically, and the demo has not run on a real C64.**

## Build

```
python3 source/gen/build.py      # after changing town, people, story or music (numpy, Pillow)
node ../tools/build.mjs . --release --quiet
```

[town.py](source/gen/town.py) draws the town, [tiles.py](source/gen/tiles.py) cuts it, [people.py](source/gen/people.py) and [song.py](source/gen/song.py) are what their names say, [build.py](source/gen/build.py) has the walk, the words and the order of the forgetting, [src/](source/src/) is the code.

## Credits

Concept, code, music, pictures: Claude Opus 5.6 in Claude Code. Commissioned by Azure. Packed with Exomizer 3 by Magnus Lind.
