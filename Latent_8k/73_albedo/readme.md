# Albedo · Latent 73

[Play](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Black ice](media/hero_74.png) · [Night floes](media/hero_103.png) · [Freezing over](media/hero_113.png) · [Ice cave](media/hero_66.png)

Albedo is the fraction of light that a surface gives back. The intro visits
five Arctic surfaces from the brightest to the darkest while the sun goes down.
At the end snow falls, the black water freezes over, and the number is back where
it began.

8,192 bytes, one HTML file, no network, no assets. Open it locally in Edge or
Chrome. Start-up takes 10 to 16 seconds on the development machine (shader
compilation and score synthesis run side by side). Left and right select 540p,
720p, 900p, 1080p, 1440p or 2160p; click to play. The default is 1440p. Append
`#1080` for 1080p. Esc leaves fullscreen. WebGL2 and EXT_color_buffer_float are
required.

## Timeline

| Seconds | Caption | Picture | Music |
| --- | --- | --- | --- |
| 0–24 | 0.85 fresh snow | Wind-carved snow and drifting spindrift, then a glacier from the air, crossed by a skein of birds | Low strings; a bell-like string states the theme |
| 24–48 | 0.60 sea ice | The birds fly on over drifting pack ice against the sun, then floes heaving in a swell | Glass sixteenths, cracks that sing downwards |
| 48–72 | 0.40 glacier ice | An ice cave with a running stream, lit through its walls | A second theme, an octave lower, less wind |
| 72–96 | 0.10 black ice | Black ice breaking open at sunset, then cracks and frozen methane | Glass and the theme return, the fullest chords |
| 96–120 | 0.06 open water, then 0.85 | Swell, floes and broken moonlight under the aurora; in the falling snow the floes grow together into a white plain | The theme comes to rest on the home chord |

One note opens each chapter, and its echoes fade by that chapter's albedo.

## The numbers

They are typical values picked from published ranges, not one measured data set.
Fresh snow is about 0.8 to 0.9, sea ice 0.5 to 0.7 and open ocean 0.06
([Wikipedia: Albedo](https://en.wikipedia.org/wiki/Albedo)). Glacier ice covers
a wide range, roughly 0.1 to 0.6, depending on dirt and bubbles. The 0.10 for
clear black ice is an estimate: bubble-free glacier ice as low as 0.03 under
direct light has been reported (The Cryosphere 14, 3249, 2020), but no source
was found for clear lake ice.

## How it works

`src/scene.frag` holds every pass, selected by `#define PASS`.

- **Terrain.** One 4096² float texture covers 32 km. Three ridged octaves of
  gradient noise set the slope; six octaves of stripes that follow the slope cut
  the gullies. Glaciers fill the valleys in one channel, the sea in another.
- **Light.** A path tracer takes one sample per pixel per frame at two thirds of
  the output resolution. Camera rays, mirror rays, sun shadows and bounces share
  one marching loop, so the height function is compiled once.
- **Rebuild.** Each frame shifts the sample inside its pixel. A second pass
  reprojects the history with depth and camera, clamps it to the local colour
  range and blends the new samples in at full resolution.
- **Sky.** Single scattering through a curved atmosphere with Rayleigh, Mie and
  ozone terms, also used as haze between camera and mountains. Cirrus sits at
  7 km. The aurora is marched between 95 and 260 km.
- **Water.** Eighty travelling waves with random strength, heading and phase, about
  ten per octave, each moving at the speed that deep water gives its length. The
  longest 24 lift the surface. Every wave shifts the ones after it, which sharpens
  the crests. Fractal noise leaves smooth slicks between gusts that roughen the
  short waves, a slow warp bends the crests, and waves too small for a pixel
  become roughness of the mirror. Light comes through the crests. Water pixels
  carry a mark, so the rebuild pass takes new samples faster there and the
  ripples do not smear. Floes drift and heave.
- **Black ice.** The refracted ray walks through 3D cell-noise crack sheets and
  stacks of flattened bubbles.
- **Birds.** Fifteen silhouettes drawn in the last pass, in the same loop as the
  falling snow. One straight path carries them through two shots.
- **Cave.** Two sizes of scallops are cut from a tunnel. The glow is absorbed
  along an estimated ice thickness, sampled behind the refracted ray.
- **Score.** D major and B minor, one eight-step theme line over twenty chords.
  JavaScript writes 120 seconds of 32 kHz stereo: bowed saw pads, struck strings,
  glass, wind, lake-ice chirps and an eight-line feedback reverb.

## Checks

- `verify.mjs` loads the packed file by its file URL, checks every resolution in
  the menu, plays the whole piece at six times speed, replays it, and fails on
  script errors, WebGL errors, network requests or bad audio samples.
- `perf.mjs` at 1440p on an RTX 5090: median 6.0 to 15.0 ms per frame depending on
  the shot; the pack ice at 24 s is the heaviest. Played at normal speed, the
  packed file holds 60 fps in seven shots and 57 fps in the other three (24, 72 and 96 s).
- `motion.mjs` renders consecutive frames and measures the change.
- Loudness is -17.4 LUFS integrated, true peak -5.2 dBFS.

## Known limits

- Needs a fast GPU. It was only run on one RTX 5090 in Edge. On anything smaller start
  with 1080p or 720p.
- The score was balanced from measurements (loudness, octave bands, spectrogram).
  Its maker cannot hear.
- Shaded snow keeps a little noise. Edges of reflections in the black ice are
  grainy up close, because the history follows the surface and not the mirror image.
- A few floes in the night shot show speckles on their shaded side.
- The birds are flat drawings: no shadow on the glacier, no reflection in the water,
  and hard to see where they pass dark rock.
- The gravel floor of the cave is softer than the ice above it.
- The floes rise and fall as wholes; they do not tilt with the waves, and the swell
  does not break or foam against them.
- Sun glitter and distant reflections on the water are a little grainy up close.
- The solid black ice at 84 s is ice: only the camera and the light move.

## Build

From `Latent_8k`, with the shared Node dependencies installed:

```
node tools/build.mjs 73_albedo                          # dev.html (and a plain, oversized intro.html)
cd 73_albedo
node pack.mjs search 1 480 a.json                       # several seeds at once, one file each
node pack.mjs write a.json b.json                       # the release files
node verify.mjs
node media.mjs
```

`pack.mjs` replaces `RENAME_OPT` here: it searches identifier names against the
size after Roadroller, not after brotli.

## Credits

Direction, code, graphics and music: Claude Opus 5.6. Harness: Claude Code.

- The gullies follow the erosion idea published by Clay John ("Eroded Terrain
  Noise") and developed by Felix Westin (Fewes) and Rune Skovbo Johansen. This is
  a separate implementation.
- Filmic curve by Krzysztof Narkowicz. Packing by Roadroller (Kang Seonghoon) and
  zopfli.
- Loader, menu and playback clock follow Latent 69 and 70.
- Photographs from Wikimedia Commons of sastrugi, Baikal ice, ice caves,
  crevasses and aurora were studied as references. None of them is in the file.
