# Albedo · Latent 73

[Play](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Black ice](media/hero_74.png) · [Night floes](media/hero_103.png) · [Aurora](media/hero_113.png) · [Ice cave](media/hero_66.png)

Albedo is the fraction of light that a surface gives back. The intro visits
five Arctic surfaces from the brightest to the darkest while the sun goes down.
Snow gives the light back, the sea keeps it all.

8,190 bytes, one HTML file, no network, no assets. Open it locally in Edge or
Chrome. Start-up takes 9 to 13 seconds on the development machine (shader
compilation and score synthesis run side by side). Left and right select 540p,
720p, 900p, 1080p, 1440p or 2160p; click to play. The intro
times one heavy frame at start-up and offers the resolution that the GPU can hold,
at most 1440p. Append `#1080` to skip the test and start with 1080p. Esc leaves fullscreen. WebGL2 and EXT_color_buffer_float are
required.

## Timeline

| Seconds | Caption | Picture | Music |
| --- | --- | --- | --- |
| 0–24 | Snow gives the light back | Wind-carved snow and drifting spindrift, then a glacier from the air with fog in the valley, crossed by a skein of birds | Low strings; a bell-like string states the theme |
| 24–48 | Sea ice keeps some | Drifting pack ice and sea fog against the sun, then floes heaving in a swell | Glass sixteenths, cracks that sing downwards |
| 48–72 | Old ice keeps all but blue | An ice cave with a running stream, lit through its walls | A second theme, an octave lower, less wind |
| 72–96 | Black ice keeps most | Black ice breaking open at sunset, then cracks and frozen methane | Glass and the theme return, the fullest chords |
| 96–120 | The sea keeps it all | Swell, floes, fog and broken moonlight under the aurora | The theme comes to rest on the home chord |

One note opens each chapter, and its echoes fade by that chapter's albedo.

## The numbers

The score uses 0.85, 0.60, 0.40, 0.10 and 0.06; they are no longer shown on screen.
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
  one marching loop, so the height function is compiled once. The precision of
  every ray follows the length of its whole path, so shadows and bounces far away
  do not compute detail that nobody can see.
- **Noise.** One pass draws 128 by 128 cells of gradient noise with derivatives
  into a texture. Everything after the terrain reads it.
- **Rebuild.** Each frame shifts the sample inside its pixel. A second pass
  reprojects the history with depth and camera, clamps it to the local colour
  range and blends the new samples in at full resolution.
- **Sky.** Single scattering through a curved atmosphere with Rayleigh, Mie and
  ozone terms, also used as haze between camera and mountains. Cirrus sits at
  7 km. The aurora is marched between 95 and 260 km.
- **Water.** Every frame a pass draws a 64 m tile of sea: 99 waves with random length,
  heading and phase, each with a whole number of periods and the speed that deep
  water gives its length. The sea reads the tile twice, once at 64 m and once turned
  and at 9 m, so the repeat does not show. The mip levels hold slope and squared slope;
  their difference is the roughness of the waves too small to be seen. Noise bends
  the crests and leaves smooth slicks between gusts. Light comes through the crests.
- **Floes.** Two sizes of cells, with a clear step where the ice leaves the water. They
  read the long waves of the same tile, so they rise and tilt with the swell and no wave
  runs over them.
- **Fog.** The same march draws spindrift on the snow, valley fog on the glacier and
  sea smoke on the water; one number per shot sets its height.
- **Black ice.** The refracted ray walks through 3D cell-noise crack sheets and
  stacks of flattened bubbles.
- **Birds.** Fifteen silhouettes drawn in the last pass, only in the glacier shot.
- **Cave.** Two sizes of scallops are cut from a tunnel. The glow is absorbed
  along an estimated ice thickness, sampled behind the refracted ray.
- **Clock.** The picture follows the display clock. The audio clock moves in steps of
  about 3 ms and sometimes stands still for a frame, which made the camera stutter.
  It is capped at 60 frames a second, on a 120 Hz display too; `?uncapped` in the address
  lifts the cap.
- **Score.** D major and B minor, one eight-step theme line over twenty chords.
  JavaScript writes 120 seconds of 32 kHz stereo: bowed saw pads, struck strings,
  glass, wind, lake-ice chirps and an eight-line feedback reverb.

## Checks

- `verify.mjs` loads the packed file by its file URL, checks every resolution in
  the menu, plays the whole piece at six times speed, replays it, checks that a
  slower start-up test offers a lower resolution, and fails on
  script errors, WebGL errors, network requests or bad audio samples.
- `tools/perf.mjs` at 1440p on an RTX 5090: median 5 to 10.3 ms per frame depending
  on the shot, against 6 to 16 ms before the rays, waves and noise were reworked. Played
  at normal speed the packed file drew 7,143 frames in the 119 seconds that were
  counted, which is a steady 60 per second.
- `tools/motion.mjs` renders consecutive frames and measures the change.
- Loudness is -17.4 LUFS integrated, true peak -5.2 dBFS.

## Known limits

- It was only run on one RTX 5090 in Edge. Slower GPUs should start at a lower
  resolution by themselves, but that was not tested on real hardware. The start-up test
  reads a busy GPU as a slow one; the arrow keys override it.
- The score was balanced from measurements (loudness, octave bands, spectrogram).
  Its maker cannot hear.
- Shaded snow keeps a little noise. Edges of reflections in the black ice are
  grainy up close, because the history follows the surface and not the mirror image.
- A few floes in the night shot show speckles on their shaded side.
- The birds are flat drawings: no shadow on the glacier, no reflection in the water,
  and hard to see where they pass dark rock.
- The gravel floor of the cave is softer than the ice above it.
- The floes bend a little with the swell instead of tilting as stiff plates, and the
  swell does not break or foam against them.
- Sun glitter and distant reflections on the water are a little grainy up close.
- The solid black ice at 84 s is ice: only the camera and the light move.

## Build

From `Latent_8k`, with the shared Node dependencies installed:

```
node tools/build.mjs 73_albedo                          # dev.html (and a plain, oversized intro.html)
node tools/pack.mjs 73_albedo search 1 480 a.json       # several seeds at once, one file each
node tools/pack.mjs 73_albedo write a.json b.json       # the release files
node 73_albedo/verify.mjs
node tools/media.mjs 73_albedo 4,10,17,22,26,34,42,46,54,58,66,74,82,90,103,113 10,26,42,66,74,90,103,113 82
```

`tools/pack.mjs` replaces `RENAME_OPT` here: it searches identifier names against the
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
