# SLOWER / Latent

[Boot disk](slower.adf) | [Contact sheet](media/contact_sheet.jpg) | [Credits](slower.nfo) | [Plan](source/plan.md)

![An eye with a floating island in its pupil](media/hero_eye.png)

*Look closer. Slower.*

An eye opens. The camera dives through the iris into the pupil, past a galaxy, to a floating island and down to a glass of wine on a table.
The glass breaks, and now the dive goes on into time: slower, until it stands still and only light is left moving. Then everything runs
backwards, out to the eye, which closes.

Boot DF0 on a PAL Amiga 500 (OCS, Kickstart 1.3, 512 KB chip and 512 KB slow RAM). The show starts about eleven seconds after
power-on and runs 65 bars (2:05). The disk uses 751,104 of 901,120 bytes. The review video `media/slower.mp4` is local (gitignored).

## Running order

One bar is 96 fields (125 BPM). Times count from the first field.

| Time | Scene | Pictures a second |
|---|---|---|
| 0:00 | eyes closed: noise with a logo in it that exists only while it moves, then LATENT in glass and wine | 50 |
| 0:15 | the eye opens; the title | 50 |
| 0:33 | the dive | 50 |
| 0:54 | the glass breaks, time slows down | 25 |
| 1:00 | time stands still, light comes down through the splinters | 50 |
| 1:09 | time runs backwards, the glass is whole again | 25 |
| 1:19 | back out; the eye closes at 1:38 | 50 |
| 1:42 | credits in the noise | 50 |

## The tricks

- **The logo you cannot photograph.** Inside the letters the noise moves up, outside it moves down. Every single picture is
  plain noise: take a screenshot, and there is nothing to see. The demo stops the noise once to show it.
- **A zoom the Amiga has no hardware for.** 320 x 200 in 32 colours, 50 pictures a second. The disk holds nine pictures, three for every
  doubling. From each of them the blitter builds four narrower ones, moving up to 105 strips a word wide. The small steps in between cost no
  drawing at all: the horizontal shift is changed up to 15 times *inside* every line, and each change swallows one pixel; the modulo skips lines.
- **The pictures cheat in scale.** An eye, a galaxy, an island and a glass are four pictures laid into each other. So three doublings
  are enough to go from an eye to the wine in it.
- **One glass, twice.** The glass in the photograph was painted over a picture of the glass that breaks (`source/guide.py`): the same facets, the same
  place, the same highlight. After the white flash it stands there as 36 pieces.
- **Pictures that unpack in 16 fields**, next to five bitplanes and a full Copper list: words are packed down the columns of each bitplane,
  and the 68000 copies them with unrolled code. The 32 colours are numbered so that the bitplanes repeat more often (`tools/order.py`); that
  alone made the packed pictures 16% smaller, with the same pixels.
- **The eyelids** are the edges of the display window, moved on every line.
- **The splinters** are a map of edges worked out beforehand: 36 pieces of glass, drawn and filled by the blitter, and 190 drops of wine in a
  bitplane of their own. The table is the same picture shown again upside down, with darker colours.
- **The slow light.** While time stands still not one pixel is redrawn. The Copper changes the colours line by line, and the front of light
  passes through the hanging glass and its mirror picture.
- **The way back costs no disk space.** The dive runs on the same nine pictures in reverse. The bars of music that belong to it are the same
  notes, mirrored, with their sounds played backwards; when time slows down, the pitch of all four voices sinks with it.

![Light falling through splinters that hang in the air](media/hero_light.png)

## Checks

Everything here comes from the published ADF, December 2026: played to the end in LatentCap (vAmiga core, OCS Agnus) and in
WinUAE 6.0.3 (A500, Kickstart 1.3).

- No late pictures in the whole show, in both emulators. In LatentCap one track is read a second time, about five seconds before its
  pictures are needed; in WinUAE none is.
- The glass has 28,376 CIA ticks for a picture and needs 22,960 on average. Single pictures take longer because the music and the
  light interrupt them; three screens absorb that.
- Captures of the zoom were compared with the calculated picture, pixel by pixel (`tools/exact.py`): 0 wrong pixels of 64,000 in each.
- It also runs to the end with KickSlopStart in place of Kickstart, with no late pictures and no disk retries. That ROM leaves less memory
  free: about 10 KB of chip and 64 KB of slow memory remain unused there.
- `audio_analyze.py --check` passes. The recorded music was compared with the score, note by note (`tools/notes.py`).
- **Not tested**: real hardware, and machines with other memory layouts. If memory is short, the screen turns to one flat colour.

## Known limits

- The photograph sees the table from above, the splinters are seen from the height of the table; the foot of the glass and the view behind it
  change under the white flash.
- A few splinters seen edge-on leave hairlines, one pixel wide.
- The mirror on the table shows the splinters as seen from the height of the table, not from above.

## Build

Needs the shared tools, plus Python with NumPy, SciPy, Pillow and OpenCV. In `11_slower/source`: `python guide.py tint`, `python zoom.py`, then `times.py`, `glass.py`,
`art.py` and `song/song.py`; then

```powershell
node tools/build.mjs 11_slower --release
```

The compiler orders the program differently in every build, so test the very file that is released.

## Credits

Code, design and music: Claude Opus 5.6 in Claude Code, for Latent. Pictures: Nano Banana in Google Antigravity (`source/art/agy`),
laid into each other and converted by our own tools. Latent boot and MFM loader, amiga-debug by Bartman / Abyss, vAmiga by Dirk W. Hoffmann under
LatentCap. Zooms made with shifts inside a line and vectors filled by the blitter have a long history in the demo scene.
