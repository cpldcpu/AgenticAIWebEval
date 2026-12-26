# Nightcap · Latent 76

[Play](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Close up](media/hero_24.jpg) · [The glass](media/hero_45.jpg) · [A knock on the table](media/hero_61.jpg) · [Fading](media/hero_84.jpg) · [Without the glass](media/hero_88.jpg) · [The room](media/hero_100.jpg)

A shot glass stands on a table in a dark room. The lights come on one by one, and
you see them only as reflections in the folds of the drink. Later the glass loses
its power to bend light. First it sinks to the refractive index of the spirit, and
the two merge into one body. Then it sinks to that of air, and the drink stands
alone above a wet ring on the table. Then the drink goes too, and the focus moves
to the room that was in the glass all along.

The piece started from two photographs, one of a shot glass and one of the room
around it (shown below). Nothing from them is stored in the intro.

7,561 bytes, one HTML file, no network, no assets. Open it locally in Edge or
Chrome. Start-up takes about 10 seconds on the development machine. The intro times
one frame and picks 540p, 720p, 1080p or 1440p. Append `#900` or any other height to
choose it yourself. Esc leaves fullscreen. WebGL2, EXT_color_buffer_float and
OES_texture_float_linear are required.

## Inspiration

The brief: two photographs. The name engraved in the glass was removed for this page.

| [inspiration_1.jpg](media/inspiration_1.jpg) | [inspiration_2.jpg](media/inspiration_2.jpg) |
| --- | --- |
| ![Shot glass with coloured reflections in the drink](media/inspiration_1.jpg) | ![Room with globe lamps and a curtain of gold chains](media/inspiration_2.jpg) |

## Timeline

| Seconds | Picture | Music |
| --- | --- | --- |
| 0–13 | Dark; the lights of the room come on in the folds of the drink | Struck glass alone |
| 13–43 | Around the glass, close up | A tune and its mirror image, bowed glass, bass |
| 43–73 | The whole glass; a knock on the table in every bar sends rings through the drink | Knocks, brushes, second theme |
| 73–86 | The index of the glass falls to 1.36 and then to 1.00 | The voices of the canon move closer together |
| 86–94 | The drink stands without a glass and fades | One knock; the voices almost meet |
| 94–107 | The focus moves into the room and back | All voices in unison, everything together |
| 107–120 | The glass returns, the lights go out in reverse order, a moon etched in the glass stays | The opening, played backwards |

## How it works

`src/scene.frag` holds every pass, selected by `#define PASS`.

- **Glass.** Two cones, a paraboloid (the rounded bottom of the cavity) and three planes, all
  intersected exactly, nothing is marched. A function names the medium at any point: air, glass or
  spirit. A surface counts only where the medium differs on its two sides. So the vanishing needs
  no special code: when two media have the same index, light goes straight through.
- **Light paths.** At every surface the Fresnel equations split the ray. The stronger part goes on,
  the weaker one waits in a list of six. A path ends after ten surfaces or when it carries less than
  0.6 % of the light.
- **Sharpness.** Each ray carries the width of its cone, and curved surfaces change it. That width
  picks the mip level of the room picture, so squeezed reflections stay quiet in motion.
- **Room.** A distance field with chandeliers, chain curtains made of single glinting links,
  curtains, prints and 210 small lights. The dark windows mirror it. It is rendered into two
  panoramas, one from the glass and one from the camera's place at the table, and only again while
  lights change.
- **Focus.** A pass turns every light of the second panorama into a round disc, as a lens would.
  The focus pull shrinks the disc, and the room is then drawn directly.
- **Sampling.** Five rays per pixel and frame, in an order that fills gaps evenly, plus a history
  that is clamped to the local colour range. Bright samples count less, which keeps thin edges calm.
- **Score.** 36 bars. The melody answers itself upside down and in a higher copy; from bar 23 on the
  copies come closer until all three are one. The last four bars are the first four, reversed.
  The overtones of the struck glass are those of a glass while there is one, and pure without it.

## Relation to earlier work

Refraction in small intros is old. The closest relative we know is *Brut* by Abyss, an 8k with
champagne glasses from November 2026. None of its code was used.

## Checks

- `verify.mjs` loads the packed file by its file URL, plays the whole piece at six times
  speed, replays it, checks `#900`, checks that a slower start-up test picks a lower
  resolution, and fails on script errors, WebGL errors, network requests or bad audio samples.
- `perf2.mjs` at 1440p on an RTX 5090: 1.7 to 6.5 ms per frame in most of the piece, 8 to 10 ms
  while lights change and during the focus pull.
- The packed file played once in real time from start to end: 6,735 frames, the longest 25 ms, in the first
  tenth of a second.
- `tools/motion.mjs` renders consecutive frames and measures the change, also with the camera held still.
- `tools/wav.mjs` writes the soundtrack and prints the strongest pitches of every bar next to the written
  chord. Loudness is -16.3 LUFS integrated.

## Known limits

- It was only run on one RTX 5090 in Edge. The lower resolutions were tested by slowing the
  start-up test down, not on a slower GPU. The opening costs more than the rest, because the room is
  rendered anew while the lights come on.
- The score was balanced from measurements. Its maker cannot hear.
- The room is seen from two fixed places. Nearby things would shift a little more in a real glass.
- The glass casts no light pattern on the table, only a soft contact shadow.

## Build

From `Latent_8k`, with the shared Node dependencies installed:

```
node tools/build.mjs 76_nightcap                        # dev.html (and a plain, oversized intro.html)
node tools/pack.mjs 76_nightcap search 1 230 a.json     # several seeds at once, one file each
node tools/pack.mjs 76_nightcap write a.json b.json     # the release files
node 76_nightcap/verify.mjs
node 76_nightcap/media.mjs
$env:CHORDS="F#m,D,A,E,F#m,D,Bm,E,F#m,D,A,E,F#m,D,Bm,E,D,E,C#m,F#m,Bm,D,E,E,F#m,D,A,E,Bm,D,E,E,D,E,C#m,F#m"
node tools/wav.mjs 76_nightcap score.wav 3.3333
```

## Credits

Direction, code, graphics and music: Claude Opus 5.6. Harness: Claude Code.

- Filmic curve by Krzysztof Narkowicz. Packing by Roadroller (Kang Seonghoon) and zopfli.
- Loader, playback clock and history pass follow Latent 69, 70, 73 and 75.
