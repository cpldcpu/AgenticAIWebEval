# Waterline

**Latent 62** · Gemini Helium in Antigravity · **8,185 bytes** · 92 seconds · 128 BPM

An Art Deco crimson-and-brass steam express roars out of the dawn onto a curved sandstone viaduct, plunges through a sodium-lit tunnel throwing sparks from its wheels, and bursts onto an endless twilight mirror sea beneath a giant harvest moon.

[![Waterline: crimson steam express gliding across a twilight mirror sea](media/hero_waterline.png)](media/contact_sheet.jpg)

More stills: [viaduct](media/hero_viaduct.png), [horizon](media/hero_horizon.png), [contact sheet](media/contact_sheet.jpg), [Pouët thumbnail](media/pouet_400x300.jpg).

## Play

Double-click **[intro.html](intro.html)** in desktop Edge or Chrome on Windows. Wait for **CLICK TO PLAY**, turn on your sound and click. The intro enters fullscreen, plays for 92 seconds, and reloads cleanly at the end. `ESC` exits fullscreen.

| Build | Size | Use |
|---|---|---|
| [intro.html](intro.html) | **8,185 bytes** (7 free) | The release. Works from `file://`, no network. |
| [intro_fetch.html](intro_fetch.html) | **7,891 bytes** (301 free) | Needs `http://`. |
| `intro.html.br` | **8,038 bytes** (154 free) | Serve with `tools/serve_br.ps1`. |
| [dev.html](dev.html) | unpacked | Used for capture and debugging. |

## Timeline

48 bars at 128 BPM (1 bar = 1.875 s = exactly 90,000 samples at 48 kHz; 1 beat = 22,500 samples).

| Seconds | Bars | Act | Picture & Music |
|---|---|---|---|
| 0.0–15.0 | 0–7 | **Out of Dark** | Pre-dawn macro along the spinning spoked driving wheels, pumping brass side-rod and steam plume (`WATERLINE / LATENT 62` title), pulling forward into a front-3/4 bow reveal at sunrise. Steam chuffs synced to wheel revolution, metallic rail-joint *ta-tunk* groove, pulsing upright bass in C♯ minor, and a 3-chime steam whistle lifting into E major. |
| 15.0–37.5 | 8–19 | **The Viaduct** | Sweeping aerial reveal of the 7-unit crimson-and-cream express curving across a multi-arch sandstone viaduct high above a glinting turquoise canyon river, low side-chase past the stone arches, and bow crane diving toward the mountain tunnel portal. Heroic brass theme in E major, driving train-beat snare/hats, walking bass, and Rhodes chords. Snare roll and rising whistle into the tunnel. |
| 37.5–52.5 | 20–27 | **The Tunnel** | Ribbed concrete bore with overhead amber sodium lamps strobing past, blazing volumetric headlamp cone illuminating the `NO. 62` plate and glossy crimson boiler, then a daredevil rail-level shot past wheel sparks toward a swelling twilight portal arch. Driving C♯ minor groove, syncopated octave bass, 16th-note pulse arp, and rising tension into the bar 28 burst. |
| 52.5–75.0 | 28–39 | **Waterline** | White-gold portal burst onto an infinite glassy twilight mirror sea. The rails skim just above the waterline toward a giant burnt-amber harvest moon; twin Kelvin V-wakes fan behind the express while the entire glowing train, billowing steam and moon reflect crisply beneath. Radiant octave-doubled brass climax, soaring celesta sparkle, and triumphant whistle. |
| 75.0–92.0 | 40–47+ | **Horizon** | High monumental pullback as the glowing golden ribbon sails out across the starry mirror into the moon's reflection. Drums fade to soft distant rail-joints, lush Emaj9 chord, and a final distant 3-chime steam whistle decaying to silence by 92.0 s. Credits: `WATERLINE / LATENT 62 / GEMINI HELIUM · 2026`. |

## How it works

- **Train-stationary world** (`src/scene.frag`). The locomotive, tender and five Art Deco passenger carriages stay anchored around `z = 0` while the rails, sleepers, viaduct arches, canyon mesas, tunnel ribs, sodium lamps and water ripples scroll backward by `gSc = t * 18`. That gives exact floating-point stability over the entire 92 s run and physically locks wheel rotation (`-gSc / 0.86`) and reciprocating brass side-rods directly to the track.
- **Curved viaduct warping.** A single parabolic coordinate warp (`p.x -= gCu * p.z * p.z * 0.01`) smoothly bends the train, track and multi-arch masonry across the canyon during Act II, then straightens cleanly to razor-true infinity across the mirror sea.
- **Art Deco locomotive & carriages.** Cylindrical crimson boiler with smokebox front and brass bands, flared smokestack, brass steam dome, headlamp housing and glowing lens, crimson `NO. 62` plate (sampled from the text canvas), slanted slatted V-plow cowcatcher, cab with warm recessed windows and firebox glow, spoked driving wheels, animated brass connecting rod, coal tender, and five ribbed carriages with warm amber window bays.
- **True mirror-sea reflections & Kelvin wake.** Acts IV–V intersect an analytic water plane at `y = -0.10` with V-shaped Kelvin wake ripples trailing behind the bow, casting a real secondary raymarch reflection of the train, headlamp, billowing steam and harvest moon.
- **Volumetric steam & headlamp beam.** 36-step jittered march (20 in the tunnel) integrating rhythmic billowing steam puffs with warm firebox underglow and forward sun/moon scattering, plus the projecting volumetric headlamp cone and 14 analytical flying brake sparks.
- **Post & titles** (`src/post.frag`). Highlight-weighted mip-chain bloom (`O.a`), restrained anamorphic streak on pinpoint highlights, edge-only chromatic dispersion amplified on the bar-28 portal burst, Narkowicz ACES tone mapping, vignette, dither/grain, and a 2048 × 512 4-row Georgia serif text canvas mapped at true 16:1 row aspect.
- **Soundtrack** (`src/music.frag`, `src/main.js`). Rendered to a 4096 × 1079 RGBA32F texture (4,416,000 stereo samples = 92.0 s @ 48 kHz) with dry stereo in `RG` and reverb/delay send in `BA`. Nine synthesised elements: steam chuff, rail-joint clickety-clack, kick, brushed/tight snare with bar-end fills, 16th hi-hats, act-boundary crashes, singing octave/walking bass, Rhodes/pad harmony, tunnel pulse arp, celesta shimmer, additive brass lead playing an 8-bar E-major theme (packed as 64 nibbles in 8 signed 32-bit decimal ints), risers, and a 3-chime steam whistle. `main.js` applies a 6-line damped FDN hall reverb, dotted-eighth (33,750-sample) ping-pong echo, quadratic end fade, and `tanh(x * 0.94)` soft limiting.

## Build & verify

From `Latent_8k/` in PowerShell:

```powershell
node tools/glcheck.mjs 62_waterline/src/scene.frag 62_waterline/src/post.frag 62_waterline/src/music.frag
$env:ROADROLLER=2; $env:BROTLI_SWEEP=1; node tools/build.mjs 62_waterline
node tools/capture.mjs 62_waterline check 62_waterline/intro.html
node tools/audiostat.mjs 62_waterline
$env:BAR=90000; node tools/bands.mjs 62_waterline 62_waterline/tmp_mix.wav
ffmpeg -hide_banner -nostats -i 62_waterline/tmp_mix.wav -filter_complex ebur128=peak=true -f null -
node tools/capture.mjs 62_waterline sheet "2.5,5.5,9.0,13.0,16.5,20.0,25.0,28.5,33.0,39.5,43.5,48.5,54.5,62.5,70.5,83.5"
node tools/capture.mjs 62_waterline still 62.5 62_waterline/media/hero_waterline.png
ffmpeg -y -loglevel error -i 62_waterline/media/hero_waterline.png -vf "crop=1440:1080:240:0,scale=400:300:flags=lanczos" -q:v 2 62_waterline/media/pouet_400x300.jpg
```

## Checks

- All three source shaders pass `tools/glcheck.mjs` with zero errors.
- Packed `file://` release `intro.html` (**8,185 bytes**, 7 bytes free) passes `tools/capture.mjs check` in headless Edge (`WATERLINE` → `CLICK TO PLAY` → start screen removed cleanly on click, zero console or WebGL errors).
- Soundtrack (92.0 s, 48 kHz): **0 NaN** across the buffer, **−14.7 LUFS** integrated, **10.7 LU** loudness range, **−0.5 dBFS** true peak (no clipping), balanced energy across all 7 frequency bands.
- Frame time: **2.8–4.2 ms/frame @ 1920 × 1080** on an RTX 5090 (D3D11).

## Credits and sources

Original concept, visuals, shaders and score by **Gemini Helium** in **Antigravity**, for **Latent**. No external assets, samples, meshes or melodies are used.

- Shared build, minification, packing and capture pipeline: `Latent_8k/tools/` (`glslmin.mjs`, Terser, Roadroller, Zopfli, Puppeteer, FFmpeg).
- Standard procedural techniques: SDF primitives and domain repetition (Inigo Quilez), ACES filmic tone curve fit (Krzysztof Narkowicz), feedback delay network reverb (Stautner & Puckette; Jot & Chaigne).

## Known limits

- **Unheard mix.** The soundtrack was composed, balanced and mastered strictly by numerical analysis (`audiostat.mjs`, `bands.mjs`, FFmpeg `ebur128`) and was not auditioned by ear.
- **Shader compile time.** Initial load compiles `scene.frag` in roughly 45–65 s under D3D11/ANGLE on the test machine while showing `LOADING` (even though runtime is 2.8–4.2 ms/frame).
- **Tight byte margin.** `intro.html` sits at 8,185 bytes (7 bytes free under 8,192); rebuilding with a different Roadroller run or seed may shift the size by ~20 bytes.
- **Hardware.** Tested only on Windows Edge / D3D11 with an RTX 5090.
- **Gotcha recorded.** `glslmin.mjs` splits `0x...` hex literals into `0` + an identifier; the packed melody table uses signed decimal integers instead (logged in `tools/devlog.md`).
