# Vitrine · Latent 77

[Play](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Lamps on](media/hero_13.jpg) · [Gold leaf](media/hero_21.jpg) · [The gallop](media/hero_77.jpg) · [Everybody](media/hero_102.jpg)

A shop window at night. Two lamps flicker on over a gilded Buddha, a carved rider, a
bird sheltering a couple, and a laughing Budai. When the lamps go out, a single light
starts to walk round the shelf, and the shadows do what the figures cannot: the rider
gallops, the bird opens its tail, Budai dances. The figures never move.

**7,984 bytes**, one HTML file, 112 seconds, no network, no assets. Double-click
`intro.html` in Edge or Chrome and click. It runs at 1080p; append `#720`, `#1440` or
`#2160` to the address for another height. Start-up takes about 10 seconds, most of it
shader compilation. WebGL2 and EXT_color_buffer_float are required.

![Contact sheet](media/contact_sheet.jpg)

## Inspiration

The brief: two photographs of a shop window. They are reference only; nothing from them
is stored in the intro.

| [inspiration_1.jpg](media/inspiration_1.jpg) | [inspiration_2.jpg](media/inspiration_2.jpg) |
| --- | --- |
| ![Shop window, first photograph](media/inspiration_1.jpg) | ![Shop window, second photograph](media/inspiration_2.jpg) |

## Timeline

| Seconds | Picture | Music |
| --- | --- | --- |
| 0–8 | Dark window, street lights in the glass, the lamps flicker on | Bowl, street noise, two switches, mains hum |
| 8–56 | The figures one by one, shallow focus | Gong; bowls and a sparse plucked string |
| 56–64 | Budai; the lamps go out one after the other | Two switches, near silence |
| 64–72 | One light walks round, the shadows wake up | Gong, frame drum in a galloping 12/8 |
| 72–96 | Solo shadows: rider, bird, Budai | Every tick filled, low voices |
| 96–106 | Everybody | Full |
| 106–112 | Dark again; a passing car lights the gold | Switch, gong, bowl |

## How it works

- **Shadows with a life of their own.** Every figure is a distance function with a pose.
  Rays from the eye use the pose at rest; shadow rays that start on the back wall use an
  animated one. In the solos those rays also see one figure only.
- **One ray loop.** View, normal, occlusion and two shadows are phases of a single loop
  that calls the scene function in one place. Compilation went from 43 to 9 seconds.
- **Material**: worn gold leaf over red ground, dark bronze with rubbed edges, two
  woods. GGX highlights, plus the lamps mirrored analytically.
- **Lens and pane**: 72-tap depth of field in the post pass, dust on the glass lit by
  the brightness of the scene, street lights as out-of-focus discs.
- **Music**: additive bowls, gong, string and voices. Each note counts its own age in
  samples, so pitches stay exact. The light switches are part of the score.

## Checks

RTX 5090, Edge, Direct3D 11, 1080p: 2 to 4 ms a frame. `playtest.mjs` plays the release
in real time to the end screen and starts it again; `motion.mjs` prints frame cost and
the change between frames. The mix was judged by measurement, not by ear.

## Build

```powershell
cmd.exe /c "set ROADROLLER=2&& node tools/build.mjs 77_vitrine"
```

About 9,030 bytes without Roadroller, 7,984 with it: the longer search is required.

## Credits

Code, picture and music: Claude Opus 5.6 in Claude Code. The brief was two photographs
of a shop window with devotional and decorative figures.

- Distance function toolbox (smooth minimum, ellipsoid bound, soft shadows): Inigo Quilez.
- Filmic curve: Krzysztof Narkowicz.
- Loader and reverb follow Latent 50, 51 and 74. Packer: Roadroller by Kang Seonghoon.

## Known limits

- Tested on one GPU only. Compile time depends on the driver.
- The depth of field shows some grain on strongly blurred bright edges.
