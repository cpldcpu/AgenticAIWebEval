# Alla Prima · Latent 74

[Play](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [The lake](media/hero_18.jpg) · [The sail](media/hero_53.jpg) · [Swans](media/hero_91.jpg) · [On the wall](media/hero_112.jpg)

*Alla prima*: a painting finished in one sitting, wet paint over wet paint.

An 8k intro after Ferdinand Hodler's views of Lake Thun. The motif is drawn on an
empty canvas in contour, then sky, mountains and lake are laid in. From there every
new picture is painted over the last one, stroke by stroke, until the first motif
returns, is signed, and hangs in a pale frame on a green museum wall.

**7,022 bytes**, one HTML file, 115 seconds, no network, no assets. Double-click
`intro.html` in Edge or Chrome and click to paint. It runs at 1080p; append `#1440`
or `#2160` (or `#720`) to the address for another height. WebGL2 and
EXT_color_buffer_float are required.

![Contact sheet](media/contact_sheet.jpg)

## Timeline

| Seconds | Picture | Music |
| --- | --- | --- |
| 0–19 | Bare canvas, contour, then sky, Stockhorn range and lake | Alphorn alone, answered by the rock wall |
| 19–38 | The range by day, two views | Waltz: horn, dulcimer, bass, brushes, cowbells |
| 38–58 | A pyramid at dusk with ringed clouds; a sail passes | Dulcimer in front, horn behind |
| 58–77 | Peaks above a sea of fog | Horn and strings, no pulse |
| 77–96 | Moon, lake and seven swans | Dulcimer carries the tune |
| 96–115 | The first motif again, signature, frame, wall | The waltz returns, last horn note |

## How it works

- **Every stroke is an instance.** A stroke is numbered by the moment it is made,
  13,000 a second, and the newest 64,000 are drawn oldest first. That gives the paint
  its order without any stored state, so any frame can be rendered on its own.
- **The vertex shader looks at the motif.** It marches one ray from the eye as it was
  when the stroke was made, takes colour and brush direction there (down the slope,
  along the water, around the moon), and pins the stroke to that point in the world.
  The paint therefore moves in perspective with the camera and is not a screen filter.
- **Transitions need no code of their own.** Old strokes keep the camera of their own
  picture; new ones cover them. Each picture starts with a large brush.
- **Contours** come from the distance buffer, which also keeps strokes inside the
  drawing. Relief is taken from the brightness of the paint, plus a canvas weave.
- **The skyline** in the first and last picture is a list of 52 heights read off a
  photograph of the painting.
- **The music uses only whole-number harmonics** of 48000/1100 = 43.6 Hz, as an
  alphorn does, but leaves out those that fall between the notes of C major (7, 11, 13
  and their multiples). All phases are integers
  modulo 1100 samples, so a GPU float has no rounding noise in the pitch.

## Checks

RTX 5090, Edge, Direct3D 11, 1080p: 1 to 2 ms a frame. `motion.mjs` prints the change
between consecutive frames: in the calm pictures about 0.3 % of the pixels are clearly
repainted per frame. `playtest.mjs` plays the release in real time to the end screen
and starts it again. The mix was judged by measurement (`audiostat.mjs`,
`bands.mjs`), not by ear.

## Build

```powershell
cmd.exe /c "set ROADROLLER=2&& node tools/build.mjs 74_alla_prima"
```

About 7,650 bytes without Roadroller, 7,022 with it.

## Credits

Code, picture and music: Claude Opus 5.6 in Claude Code. The brief was a photograph of
Hodler's painting and the words "make an 8k demo in this style".

- After Ferdinand Hodler (1853–1918): Lake Thun with the Stockhorn range, the Niesen
  pictures, the late Lake Geneva pictures with swans.
- Strokes pinned to the surfaces of a scene: Barbara Meier, *Painterly Rendering for
  Animation*, SIGGRAPH 1996.
- Even spacing of the strokes: the R2 sequence by Martin Roberts.
- Loader and reverb follow Latent 50 and 51. Packer: Roadroller by Kang Seonghoon.

## Known limits

- Tested on one GPU only. The cost is mostly overdraw of 64,000 strokes.
- Thin far ridges can show a double contour in the fog and night pictures.
