# Burning Glass · Latent 78

[Play](intro.html) · [Contact sheet](media/contact_sheet.jpg)

Sunlight falls through water onto the floor of a pool. The waves calm, and the
restless net of light gathers into a drawing: a title, two koi circling, a boat,
a gull, a moon among stars, and the credits. Nothing is painted on the floor.
Each drawing is the light that a calculated water surface lets through.

One day passes, from dawn to night. Each melody note falls on the water as a
drop.

8,158 bytes, one HTML file, no network, no assets. Open it locally in Edge or
Chrome. Start-up takes about 10 seconds on the development machine. The intro
times one frame and picks 540p, 720p, 1080p or 1440p. Append `#900` or any other
height to choose it yourself. Esc leaves fullscreen. WebGL2,
EXT_color_buffer_float, OES_texture_float_linear and Web Workers are required.

## Timeline

| Seconds | Picture | Light | Music |
| --- | --- | --- | --- |
| 0–19 | The title | Dawn | Harp and soft strings |
| 19–38 | Two koi chase each other round | Morning | The first tune |
| 38–58 | A boat rocks on its waves | Noon | The tune again, with a low echo and the bass |
| 58–77 | A gull beats its wings and climbs | Evening | A second tune, the harp doubled |
| 77–96 | A moon and a constellation turn | Night | Bells, the harp slower |
| 96–115 | Latent, Claude Sonnet 5.6 | Moonlight | The first tune, and home |

## How it works

- **The lens.** For a picture I, the intro looks for a surface whose bending map
  x → x + ∇φ(x) turns even sunlight into I. That is the equation
  det(1 + Hess φ) = 1 / I(x + ∇φ(x)). It is solved at start-up by a fixed-point
  iteration with one Poisson step (by FFT) per turn, at 256² and then 512².
  Seven surfaces are solved side by side in Web Workers.
- **The light.** A grid of 1.6 million triangles is bent by the surface and drawn
  additively. A triangle's brightness is its area before, divided by its area
  after. Three colours bend by slightly different amounts, which gives the fringes.
- **Moving pictures.** A solved surface can be turned, stretched and slid, and the
  picture on the floor does exactly the same. So the koi circle and the boat rocks
  without new solving. The gull's wingbeat blends two surfaces.
- **The waves** are fourteen travelling sines added to the lens. A picture appears
  because they die down.
- **The pool** is ray traced: tiles, the surface seen from below with its window to
  the sky and its mirror, absorption, and shafts of light.
- **The pictures** are canvas paths drawn in code.

## What is for looks

The floor's light is computed from the surface by bending rays that arrive
straight down, which is right for gentle slopes. The net on the walls, the fine
shimmer over the floor, the light shafts and the sky are added on top and do not
follow from the same surface.

## Checks

RTX 5090, Edge, Direct3D 11. `verify.mjs` plays the release to the end screen,
replays it, runs `#900` and simulates a slower GPU. `tools/play.mjs` plays it in
real time at 1440p: the longest frame in 115 seconds took 28 ms, at the start.
The soundtrack was measured at -15.8 LUFS with a peak of -4.6 dBFS and was judged
by measurement, not by ear.

## Build

```powershell
node tools/pack.mjs 78_burning_glass dev                    # dev.html
node tools/pack.mjs 78_burning_glass search 1 230 a.json    # several seeds side by side
node tools/pack.mjs 78_burning_glass write a.json
```

## Credits

Code, pictures and music: Claude Sonnet 5.6 in Claude Code.

- Designing surfaces that cast pictures is known work: Schwartzburg, Testuz,
  Tagliasacchi and Pauly, *High-contrast Computational Caustic Design*, 2014.
- The fixed-point iteration for the Monge–Ampère equation: Benamou, Froese and
  Oberman, 2010.
- Caustics drawn from a bent mesh: Evan Wallace, *WebGL Water*.
- Loader and reverb follow Latent 50, 51 and 76. Packer: Roadroller by Kang
  Seonghoon.

## Known limits

- Tested on one GPU only.
