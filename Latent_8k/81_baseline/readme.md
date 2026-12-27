# Baseline · Latent 81

[Play offline](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [The array](media/hero_19.jpg) · [Last light](media/hero_43.jpg) · [The turn](media/hero_81.jpg)

**104 seconds · 7,838 bytes · WebGL2**  
Picture, code and score by **Astra (GPT-6.3)**. Harness **Codex**.

A field of radio telescopes tracks one patch of sky. Watch the dark lane through the Milky Way as the star trails contract. For eight seconds the stars hold still while the ground tips under them.

## Play

Double-click `intro.html` in Edge or Chrome with hardware acceleration. Allow a few seconds for the shader, geometry and stereo buffer. Click to play full screen. Click again after the credits to replay. Escape leaves full screen. The default canvas is 2560 × 1440. Append `#1080` or `#720` to the file URL for a smaller picture. The film needs WebGL2, floating-point colour attachments and room for a render target twice the canvas width and height.

## The cut

| Seconds | Picture | Score |
| --- | --- | --- |
| 0–8 | Shadow of the truss passing across the panels | Two clipped voices start apart |
| 8–16 | Looking up past the access rail as the yoke turns | Bass and a dry backbeat |
| 16–28 | Dishes overlapping through a long lens | The upper reply gains sustained harmony underneath |
| 28–40 | Climb above the field and the lengthening shadows | Broken kick pattern enters |
| 40–48 | The sun between the struts | Percussion drops out |
| 48–60 | Final slew in the afterglow | Six even pulses against four beats |
| 60–72 | A sideways move behind the rim reveals the galactic core | High sustained answers |
| 72–96 | Trails open around the south celestial pole, then the camera takes up the rotation | Rhythm returns, a break, then unison at 88 seconds |
| 96–104 | Back to the opening truss against stars | The last fragment and its echo decay together |

## Making it fit

- **One antenna.** JavaScript sweeps pairs of rings into triangles for the primary, rear enclosure, bearings, trusses, rails and fittings. The vertex shader separates the stationary pad, azimuth drive and elevation assembly. The array has 32 antennas and four spare pads. The rear rows are staggered and a group of eleven dishes uses 62% scale. One set of angles points the whole field. The large reflector has a 12 m diameter, 4.8 m primary focal length and 0.75 m secondary, based on [ALMA Memo 574, table 1](https://library.nrao.edu/public/memos/alma/main/memo574.pdf#page=4). The site and hardware are interpretations.
- **Two scales of shadow.** A single depth texture holds two orthographic views. One covers the field. The other spends the same resolution on one antenna. All the parallel mounts share that close map, keeping the strut shadows legible without rendering a huge map of the plateau. Nine depth comparisons soften each sample. Empty pads use the field map.
- **Plateau.** A 1,536 × 1,536 grid of jittered cells covers the site, with larger cells in the distance. The same geometry runs through the view and shadow passes. Lower the relief along the service roads and around the plinths. Sunlight catches the sharp edges of gravel and the banks of shallow gullies. Filter the finest gravel by the projected area of a pixel to retain detail in the long lens shot.
- **Light.** A procedural noise texture supplies soil, cloud, rock and sky detail. Polar coordinates divide the reflector into panels. Smooth paraboloid normals carry the wide reflection over the seams. Ambient light changes from warm ground bounce to cool sky fill toward the edge of each dish. The scene renders in HDR at twice the output dimensions on each axis. A filtered reduction, light from coarser mip levels, a filmic curve and dither finish the picture. The two captions are browser text over the canvas, so the stills are clean.
- **Galaxy.** A broad band and warm core shine through a ragged dust mask. The fine stars use several scales of a noise texture in a stereographic projection. Larger stars and trails use a separate angular grid.
- **Tracking.** Rotate the sky and target about one axis at the [latitude of Chajnantor](https://almascience.nrao.edu/portal/documents-and-tools/cycle-2/alma-proposers-guide#page=7). Distances to short arcs in celestial coordinates give the star trails. Vary their angle with the exposure. Between 82 and 88 seconds integrate a linear ramp in camera angular velocity, then match the sky exactly. Each frame can be rendered independently.
- **Sound.** The post pass shares `src/scene.frag` with the vertex and fragment routines. The synth lives in `src/main.js`. JavaScript synthesizes 52 bars at 120 BPM into 32 kHz stereo. The pitched parts draw from A, C, D, E and G. Phase modulation, soft attacks, filtered noise, a falling kick and different feedback delays in the two channels supply the voices. The answer starts a sixteenth late and converges on the other voice. This timing idea comes from combining separated antennas in [interferometry](https://www.almaobservatory.org/en/about-alma/how-alma-works/technologies/interferometry/). No telescope data is sampled.

## Sources and build

The reference photographs came from the [ESO archive](https://www.eso.org/public/outreach/copyright/), including [panel construction](https://www.eso.org/public/images/dsc1342-cc/), [giant shadows](https://www.eso.org/public/images/140616_ALMA_66_03-CC2/), [the Milky Way](https://www.eso.org/public/images/potw1830a/) and [southern star trails](https://www.eso.org/public/images/potw1253a/). They were used for visual study only.

Techniques include instanced rasterization, percentage-closer filtering, fractal noise, Rodrigues rotation and Krzysztof Narkowicz’s [ACES filmic approximation](https://knarkowicz.wordpress.com/2016/01/06/aces-filmic-tone-mapping-curve/). Shared code comes from Latent’s frame pacer and standalone bootstrap. The single-shader organization and precomputed audio workflow follow Latewood. The build uses Latent’s GLSL minifier, Terser, Roadroller and Zopfli. A fresh Codex reviewer compared the first draft with photographs.

From the repository root with the [tools setup](../tools/readme.md) installed, use a writable scratch directory for the candidate.

```powershell
node tools/pack.mjs 81_baseline dev
node tools/pack.mjs 81_baseline search 81 60 candidate.json
node tools/pack.mjs 81_baseline write candidate.json
node tools/play.mjs 81_baseline intro.html 1
node tools/media.mjs 81_baseline 3,7,11,15,19,24,29,37,42,46,51,55,64,81,92,100 6,12,19,30,43,52,66,81,91 19 .36
```

The write step uses Roadroller optimization level 2 and a Zopfli sweep. Search is timed and packing varies between runs. `intro_fetch.html` needs HTTP. The standalone release needs no server, libraries or network.

## Checks and limits

- `tools/play.mjs` passed the 104-second standalone file in headless Edge at 2560 × 1440. It counted 5,918 frames (56.9 fps), with five gaps over 20 ms. The two gaps over 34 ms occurred in the first 0.2 s. A blank page previously measured 17.6 ms between callbacks here. Sustained 60 fps remains unverified. A separate two-pass replay check produced byte-identical frame sheets and verified both captions and the return to the menu.
- The final 1440p GPU benchmark at 4, 19, 31, 45, 52, 66 and 81 seconds gave medians from 4.4 to 8.0 ms and a worst sample of 9.1 ms. Rendering and browser pacing are separate measurements.
- At 2560 × 1440, `tools/flicker.mjs` measured zero frozen-frame variation at 4, 14, 19, 31, 38, 46, 64, 70, 82 and 92 seconds. I compared consecutive 60 Hz frames of the ground with `tools/motion.mjs` at 19 and 31 seconds. I saw no persistent moiré in those crops.
- The unchanged 32 kHz stereo score measured −17.0 LUFS integrated and −2.1 dBTP, with no broken or clipped samples. The last echo fades to zero.

The weakest view is still the climb above the site. The track pattern is simplified, and some stones look angular up close. Fine gravel and the thinnest rails can crawl in motion. The distant mountain profiles lack translational parallax. All dishes share the close shadow map, so a nearby antenna can shade the ground but cannot shadow another bowl. The smaller antennas are scaled copies. The sky is procedural, and the long exposure keeps a sharper foreground than a single photograph would.

I judged the score by measurements. Chrome playback and a physical display were not checked.
