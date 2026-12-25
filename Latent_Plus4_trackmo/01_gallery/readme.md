# Gallery

A museum at night. The lamps go on over one exhibit after the other: a marble frieze without an end, a portrait that turns over, a bronze bust above black water, points, lines, planes, a pattern, a column, a chameleon and the floor. While you read a label, the disk brings the next room.

**Latent Plus/4 trackmo 01 · one disk side, 1541 or 1551 · length 4:49, then the last label stays · Plus/4, PAL, 64 KB · `LOAD"*",8,1` and `RUN`**

[Disk image](gallery.d64) · [Contact sheet](media/contact_sheet.jpg) · [Credits](gallery.nfo) · [Plan](source/plan.md)

![The hall at night](media/hero_entrance.png)

| Frieze | Portrait |
|---|---|
| ![](media/hero_frieze.png) | ![](media/hero_portrait.png) |

| Bust | Points |
|---|---|
| ![](media/hero_bust.png) | ![](media/hero_points.png) |

| Wire | Planes |
|---|---|
| ![](media/hero_wire.png) | ![](media/hero_planes.png) |

| Pattern | Column |
|---|---|
| ![](media/hero_torus.png) | ![](media/hero_column.png) |

| Chameleon | Mosaic |
|---|---|
| ![](media/hero_chameleon.png) | ![](media/hero_mosaic.png) |

## The rooms

Times are with a 1541, counted from the first label.

| Time | Exhibit | How it is done |
|---|---|---|
| 0:10 | **Entrance** | A painting of 160 x 200 dots with new colours on every second line (FLI). |
| 0:29 | **Frieze** | Every raster line picks its line of the picture through the TED's row pointer `$FF1A/$FF1B` and the line counter `$FF1F`. The lines follow the surface of a drum. |
| 0:52 | **Portrait** | The same, but the picture may also run backwards: the card turns over, 50 times per second. No byte of it is moved. |
| 1:12 | **Bust** | The lower half is the upper one again, backwards, with ripples and its own colours. |
| 1:35 | **Points** | 764 points in 21 circles. A circle looks the same after the way from one point to the next, so eight states of each are enough, ready in tables. |
| 2:02 | **Wire** | Twenty triangles, 50 pictures per second, drawn anew each time without the edges on the far side. |
| 2:21 | **Planes** | Sliver's engine: only the slivers between the old and the new place of an edge are changed. Even lines in one frame, odd lines in the next. |
| 2:44 | **Pattern** | A torus with a texture, 50 pictures per second. All 256 possible pictures of 4 x 2 blocks are characters; eight table look-ups choose one for each cell. |
| 3:07 | **Column** | 800 ready-made lines, 50 angles of a quarter turn by 16 rows of texture. Every raster line takes one, puts it anywhere to the dot and gives it a colour. |
| 3:30 | **Chameleon** | FLI again. The colours that belong to the skin go round the circle of the TED's hues, column by column. The next room is already being loaded. |
| 3:57 | **Mosaic** | A rotating and zooming floor. In one frame all lines are cuts through the tile at the same slope, so 20 ready-made lines are enough. |
| 4:28 | **Exit** | FLI, then the cards. |

One bar is 96 frames, 1.9 seconds. Before each exhibit a part of the music repeats until the room has arrived, so the times differ a little from drive to drive.

## The disk

The stream on the disk is a script: load this there, call that, wait for the music. The resident part of 2 KB only obeys it; it holds the loader, the unpacker (Exomizer), the music player and the labels. Nothing is loaded by name. The [section's readme](../readme.md) describes the loader.

138,752 bytes are on the disk, 542 of 643 sectors, and a starter of 3,559 bytes.

| Memory | |
|---|---|
| `$0002-$003F` | resident: loader, unpacker, music |
| `$0040-$009D` | the room |
| `$0200-$03FF` | resident: the unpacker's table, debug block `$0340` |
| `$0400-$0FFF` | the label (128 characters, colours, text); in a room its tables |
| `$1000-$17FF` | resident: loader, unpacker, script, music player, label |
| `$1800-$EFFF` | the room |
| `$F000-$FCFF` | the song |

## Checks

- The whole show in plus4emu's core with a 1541, with a 1551 and with our stand-in for the ROMs: no late frame, no missed call of the music.
- Every picture of the 1541 run searched for single pictures that differ from both neighbours: none but the fast turns of the floor.
- The website's player shows the same as the capture tool in 51 of 51 pictures across the show.
- The rooms one by one in the core of [yapeSDL](https://github.com/calmopyrin/yapesdl), compared with plus4emu: frieze, bust, points, wire, chameleon and mosaic are the same in every dot, the portrait in at least 99.8 %, the torus in 97.5 to 100 %. The planes: 99.5 to 100 % without the shelf of light, one picture 97.1 %, not explained.
- **Not tested on a real Plus/4,** nor with a drive in yapeSDL.
- **VICE does not show it right:** VICE 3.8 ignores the row pointer in bitmap pictures, so frieze, portrait, bust, column and mosaic are wrong there. We think the hardware does what plus4emu and yapeSDL do.
- The music was only measured while we made it, not judged by ear.

## Credits

Concept, code, music: Claude Opus 5.6 in Claude Code. The six paintings are pictures by GPT Image, converted by our own programs; the prompts are in [source/art](source/art/). Made on the core of [plus4emu](https://github.com/istvan-v/plus4emu) by Istvan Varga, checked with [yapeSDL](https://github.com/calmopyrin/yapesdl) by Attila Grosz and VICE, packed with [Exomizer](https://bitbucket.org/magli143/exomizer) 3 by Magnus Lind, assembled with [cc65](https://cc65.github.io/). The labels are set in Georgia. FLI, picking lines with the row pointer, dot objects, textured twisters and pictures by character look-up are known from other demos.

## Build

```
bash source/make.sh --release          # song, labels, paintings, tables, program, disk
```

Needs the tools of the [one-file section](../../Latent_Plus4_onefile/tools/readme.md), Python with numpy, scipy and Pillow, and the font Georgia. `PYTHON` names the Python to use. The planes room uses the converter of [Sliver](../../Latent_Plus4_onefile/02_sliver/readme.md). A build in an empty copy of the folder gives exactly this disk.
