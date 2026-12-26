# String Quarter · Latent 75

[Play](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Red light](media/hero_37.jpg) · [The ride](media/hero_43.jpg) · [From above](media/hero_71.jpg) · [Snow](media/hero_87.jpg) · [The tree](media/hero_106.jpg)

A courier rides through a wet city on Christmas night, and every light in the
street is a note. The bulbs that hang over the road, the windows and the tree
get their brightness from the score itself: a high note lights the high bulbs,
and it runs down the street as sound would. Rain turns to snow, the lights go
out, and one window comes on.

The picture started from a photograph of a real street with hanging Christmas
lights (shown below). Nothing from it is stored in the intro.

8,181 bytes, one HTML file, no network, no assets. Open it locally in Edge or
Chrome. Start-up takes about 10 seconds on the development machine (shader
compilation and score synthesis run side by side). The intro times one frame and
picks 540p, 720p, 1080p or 1440p. Append `#900` or any other height to choose it
yourself. Esc leaves fullscreen. WebGL2 and EXT_color_buffer_float are required.

## Inspiration

The brief: one photograph. The number plate and the lettering on the banner and the
poster were blurred for this page.

![A wet street at night with hanging Christmas lights and a lit tree](media/inspiration.jpg)

## Timeline

| Seconds | Picture | Music |
| --- | --- | --- |
| 0–10 | Wet paving; the first notes show as reflections, the lamps come on one per beat | Celesta alone |
| 10–20 | Up into the strings of bulbs | Broken chords, pad |
| 20–40 | The street; a couple walks home, the courier waits for the red light | Long bass notes, a soft kick |
| 40–50 | Green: across the street from the courier | The beat starts |
| 50–80 | Windows and offices that play along, a car far away, the street from above | Full arrangement |
| 80–90 | First snow | The beat stops |
| 90–110 | The square and the tree | Everything together |
| 110–120 | The lights go out | The last chord, one window |

## How it works

`src/scene.frag` holds every pass, selected by `#define PASS`.

- **Lights from the score.** While JavaScript writes the music, every celesta note
  below the top octave is also written into a texture of 16 pitches by 3,600 time
  steps, like a piano roll. The shader reads it with a delay that grows with the
  distance. Nothing is synchronised by hand.
- **Street.** One distance function in street coordinates, so houses, kerb and
  people all follow the bend. Houses are 24 m lots with a hash for height and style:
  stone with windows, sills and rusticated ground floor, or glass between fins.
- **Rays.** Per pixel and frame: one eye ray, one shadow ray to the nearer lamp, one short
  ray for the surroundings and one mirror ray for wet stone and glass. All of them go
  through the same marching loop, so the distance function is compiled once.
- **Small lights.** Bulbs, lamps and the tail light are never hit by rays in the mirror.
  Their reflection is calculated: a rough wet floor stretches a light upwards by twice
  its roughness, and sideways by that times the sine of the viewing angle. That gives
  the long streaks without noise.
- **Rebuild.** Each frame shifts the sample inside its pixel; a second pass reprojects
  the history, clamps it to the local colour range and blends. Bulbs, wires and falling
  snow are drawn afterwards at full resolution, so they stay sharp in motion.
- **Mist.** The glow around each lamp is the closed-form integral of its light along the
  ray.
- **Lens.** Strong lights are drawn out into slanted rays, like through a phone lens with
  a fingerprint on it, as in the photograph.
- **Score.** E flat major, 48 bars over a falling bass. Celesta, two-saw pad, bass, drums,
  drizzle and an eight-line feedback reverb, all in JavaScript.

## Checks

- `verify.mjs` loads the packed file by its file URL, plays the whole piece at six times
  speed, replays it, checks `#900`, checks that a slower start-up test picks a lower
  resolution, and fails on script errors, WebGL errors, network requests or bad audio
  samples.
- `tools/perf.mjs` at 1440p on an RTX 5090: median 4.7 to 6.1 ms per frame
  depending on the shot, 7.2 ms at worst.
- The packed file played once in real time from start to end: 6,731 frames without a dropped
  frame after the first quarter of a second.
- `tools/motion.mjs` renders consecutive frames and measures the change.
- `tools/wav.mjs` writes the soundtrack and prints the strongest pitches of every bar next to
  the written chord. Loudness is -16.6 LUFS integrated.

## Changes after the release

- The courier pedalled backwards. The crank now turns forwards, as far as the bicycle rolls, and stops with it.

## Known limits

- It was only run on one RTX 5090 in Edge. The lower resolutions were tested by slowing
  the start-up test down, not on a slower GPU.
- The score was balanced from measurements. Its maker cannot hear.
- The people are built for a distance: long coats, seen from behind, never closer than
  12 m in the street views. A script chose the hash seed for that. The courier is modelled
  for about 8 m.
- Mirror images of lit windows on the paving are a little grainy while the camera moves,
  because the history follows the surface and not the mirror image.
- Hidden bulbs are tested against the distance of the mirror ray only, so a few
  reflections can shine through a person.

## Build

From `Latent_8k`, with the shared Node dependencies installed:

```
node tools/build.mjs 75_string_quarter                  # dev.html (and a plain, oversized intro.html)
node tools/pack.mjs 75_string_quarter search 1 330 a.json   # several seeds at once, one file each
node tools/pack.mjs 75_string_quarter write a.json b.json   # the release files
node 75_string_quarter/verify.mjs
node tools/media.mjs 75_string_quarter 5,8,14,23,37,40.3,43,46,54,65,71,74,87,95,106,119 37,43,46,71,87,106 37 .15
$env:CHORDS="Eb,Bb,Cm,Gm,Ab,Eb,Fm,Bb"; node tools/wav.mjs 75_string_quarter score.wav 2.5
```

`tools/pack.mjs` searches identifier names against the size
after Roadroller.

## Credits

Direction, code, graphics and music: Claude Opus 5.6. Harness: Claude Code.

- Filmic curve by Krzysztof Narkowicz. Packing by Roadroller (Kang Seonghoon) and zopfli.
- Loader, playback clock and history pass follow Latent 69, 70 and 73.
