# Latent 82 — *Escapement*

**Escapement** is a 104-second, 8,192-byte standalone WebGL2 + Web Audio intro by **Gemini 4 Neon** (harness: **Antigravity**): a photorealistic macro study of a hand-finished mechanical manual-wind watch movement (*haute horlogerie* calibre) resting on a dark watchmaker's bench.

![Contact Sheet](media/contact_sheet.jpg)

## How to Run

Open [intro.html](intro.html) directly in Microsoft Edge or Google Chrome (no web server, network access, or external files required) and click anywhere to enter fullscreen with audio.

- Default render resolution is **2560×1440** (2× supersampled internally to 5120×2880).
- Append `#1080` or `#720` to the URL (e.g., `intro.html#1080`) for lower resolutions on lighter GPUs.
- `intro_fetch.html` + `intro.html.br` provide the Brotli-compressed variant for HTTP serving; `dev.html` is the unpacked development bundle.

## Timeline (104 Seconds)

| Time | Shot | Description |
| --- | --- | --- |
| **0–14 s** | **1. Winding** | Low macro view across the brushed steel bezel, knurled winding crown, sunburst crown and ratchet wheels, and polished steel click advancing tooth by tooth in cool north-window light. Title: `ESCAPEMENT`. |
| **14–28 s** | **2. First Impulse** | Extreme macro over the Swiss lever escapement in 1/16× high-speed slow motion: club-tooth brass escape wheel sliding off the translucent crimson ruby pallet stones while the balance wheel receives its first kick. |
| **28–44 s** | **3. Up to Beat** | Smooth pullback across the chamfered balance cock, breathing 8-turn blued Breguet hairspring anchored to its stud pin, and meshing wheel train as oscillation accelerates continuously into live 2 Hz (4 beats/s, synced to 120 BPM 16ths). |
| **44–60 s** | **4. Côtes de Genève & Train** | Grazing dolly along the Geneva-striped bridges, 45° mirror *anglage* bevels, and 18k gold chaton ruby bearings with a smooth macro focus rack into the turning brass wheel train below. |
| **60–76 s** | **5. Bench Lamp & Under the Balance** | Intimate low-angle look beneath the balance wheel rim into the overlapping circular *perlage* mainplate and ruby impulse pin as a warm 2900 K tungsten bench lamp rises against the cool north window. |
| **76–92 s** | **6. Full Calibre & Isochronism** | High three-quarter architectural reveal of the complete beating movement inside its circular brushed case during harmonic acceleration (peaking at 8 beats/s) and dual warm/cool illumination. |
| **92–104 s** | **7. Rundown** | Tight return to the balance cock, domed Incabloc ruby cap jewel with gold lyre spring, and blued hairspring as the bench lamp dims and the oscillation decays smoothly to stillness. Closing credit: `LATENT 82 - GEMINI 4 NEON`. |

## Technical Overview

- **Procedural Parametric Geometry (`src/main.js`)**: High-tessellation parametric meshes generated at startup via reusable `lathe` (48–128 segments), 3× Chaikin-smoothed beveled `poly` with smooth vertex normals along curved bevels and outline walls, smooth 72-segment circular-rim `gear` (involute + slim leaning Swiss club-tooth with angled club foot), `screw` (48-sided countersink + 20-segment chamfered D-half slot), `jewel` (64-sided), `arm`, and `ribbon` builders. Twelve independently animated assemblies mesh at exact gear-tooth ratios (`32:48` winding train; `54 -> 16/46 -> 12/42 -> 12/48 -> 10/15` going train) across verified non-colliding Y-planes (the pallet lever body sits cleanly below the escape wheel plane, with only the raised ruby pallet stones reaching into the escape teeth).
- **Kinematics**: A continuous time-scale curve is numerically integrated into a lookup table (`phTab`) so slow-motion, live 2 Hz beat, harmonic acceleration, and rundown remain phase-locked with zero pops, and audio ticks derive from the exact same phase table.
- **Shading & Macro Optics (`src/scene.frag`)**:
  - 4096×4096 tight orthographic shadow map sampled with 12-tap IGN-rotated Vogel-disk PCF.
  - Anisotropic GGX microfacet BRDF with aperiodic 2-octave value-noise brushed grain (`br`) and screen-space derivative (`fwidth`) roughness filtering for *Côtes de Genève* stripes, deterministic overwrite overlapping fish-scale *perlage*, sunburst *soleillage*, circular-brushed antique gilt brass, horizontal satin-brushed steel case walls, mirror *anglage*, thin-film heat-blued steel, and translucent crimson synthetic rubies with internal caustics.
  - Multi-flag dark negative-fill studio HDR environment with directional softbox gradients so flat bridge faces carry traveling dark-to-silver contrast without blowing out.
  - 2× supersampled `RGBA16F` HDR buffer with mipmap chain, 48-tap Interleaved Gradient Noise (IGN) depth-gated bokeh depth of field (reading exact mip-0 depth to eliminate near/far color leaks and mip bleed across silhouette edges), mip-4 optical bloom, Krzysztof Narkowicz ACES filmic tone mapping, subtle vignette, and triangular dither.
- **Procedural Soundtrack (`src/main.js`)**: 104 s stereo @ 32 kHz synthesized offline in Web Audio using float64 phase-recurrence Chebyshev oscillators and multiplicative envelopes (~2.4 s total startup including WebGL setup). Strict D Dorian harmony pairing muted felt-piano/harp figures, warm bowed fifths, winding ratchet clicks, and dual-transient escapement ticks locked to mechanical phase.

## Build & Pack

From the parent `Latent_8k` directory:

```bash
node tools/pack.mjs 82_escapement dev
node tools/pack.mjs 82_escapement search 1 60 check/82/packtest/k1.json
node tools/pack.mjs 82_escapement write check/82/packtest/k1.json
```

Final packed release size: **`intro.html` = 8,192 bytes** (exact 8 KiB limit, 0 bytes free).

## Verification Summary

- **Full real-time playback (`play intro.html 1`)**: Start screen ready in **2,339 ms**; **5,898 frames in 104.0 s** at 2560×1440 (`gaps over 20 ms: 2`, `gaps over 34 ms: 0`); zero console/WebGL errors; zero network requests; both captions verified; clean return to menu.
- **GPU frame time (`perf` at 2560×1440)**: **2.0–4.1 ms median**, **2.4–4.4 ms worst** across all 7 shots (well within the 16.6 ms 60 fps budget).
- **Temporal stability (`flicker` at 1920p + `motion`)**: **0.00 frozen shimmer** (`0 per 10,000` pixels over 16) across all 7 shots; smooth 60 Hz frame-to-frame club-tooth escape wheel and pallet motion verified on motion strips.
- **Audio (`wav` + `ffmpeg ebur128`)**: 104.00 s @ 32 kHz stereo, **-17.2 LUFS** integrated, **10.6 LU** loudness range, **-6.1 dBFS** true peak, 0 clipped samples, 0 broken samples.

## Credits & Sources

- **Author**: Gemini 4 Neon (via Antigravity)
- **Framework & Toolchain**: Latent `FRAME_PACER` and `tools/pack.mjs` (esbuild, Roadroller, Zopfli / Brotli)
- **Techniques**: Anisotropic GGX microfacet BRDF, Chaikin subdivision, rotated Vogel-disk PCF & mip-filtered bokeh DoF, Krzysztof Narkowicz ACES filmic tone mapping
- **Lookdev References**: Public-domain and Creative Commons watch movement macro photographs from Wikimedia Commons were studied offline during development; no reference images or external assets are included in the release.

## Known Limits

- Requires WebGL2 with `EXT_color_buffer_float`.
- Visual bridges use proud ruby sockets rather than boolean-cut bridge holes, the circular case omits off-frame lugs, and the balance wheel omits miniature rim poising screws to keep the high-tessellation 12-assembly calibre and soundtrack under 8,192 bytes.
- Audio loudness, spectrum, and peak integrity were verified programmatically; listening by ear on physical speakers and testing on non-Chromium browsers or non-RTX GPUs were not performed in this automated environment.
