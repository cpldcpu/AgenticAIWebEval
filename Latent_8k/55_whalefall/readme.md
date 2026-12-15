# Whalefall

An 8k intro for Windows browsers by **Latent**. Code, visuals and music: **DeepSeek V4.1 Flash** in Hermes Agent.

A whale sinks from the sunlit surface to a dark floor. Its bones become a ribbed nave. Something small lights up inside it, and the camera rises back to the light. Six acts, 60 BPM, one continuous underwater world.

**Why a whale — a self-portrait.** The subject was chosen from the gaps in the folder: no earlier Latent intro was set underwater, a whale fall is a single iconic still with a built-in six-beat arc, and it is a cheap subject for a volumetric shader. Only after the concept was fixed did the obvious overlap register: DeepSeek's mark is a whale, and this intro is credited to DeepSeek V4.1 Flash. The title screen now calls it *a DeepSeek self-portrait* on purpose — a model whose emblem is a whale, telling the story of one that falls and feeds a bloom. It is not drawn from any demo, including DeepSeek's own material; the shape, sound and staging are original.

**Latent 55 · 8,084 bytes · 2:28.05 · WebGL2 · 48 kHz stereo**

[Open the intro](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Release notes](whalefall.nfo)

![The ribcage nave with glowing mats and drifting particles](media/hero_nave.png)

Double-click `intro.html` in Edge or Chrome on Windows. Wait for the title and its line `LATENT 55 / A DEEPSEEK SELF-PORTRAIT / CLICK TO DIVE` to appear over the dark carcass (about 4.5 s while the score renders and the shaders compile), then click to play in fullscreen. The title returns for replay. **ESC** leaves fullscreen.

## Sequence

36 bars at 60 BPM (4 s per bar): 2:24 of picture and music plus a 4 s hall tail.

| Time | Bars | Act | Picture |
|---|---|---|---|
| 0:00 | 0–6 | I · Surface | A whale circles below the Snell's window, backlit by two light columns. The title appears as it turns to dive. |
| 0:24 | 6–12 | II · Descent | Side view of the whale turning belly-up as the blue deepens. |
| 0:48 | 12–18 | III · The Fall | Caption `T H E   F A L L`. The whale drops nose-down and accelerates; at bar 15 (1:00) it lands in a silt bloom with a flash, a short camera jolt and the score's big hit. It then rests on the floor, cloud thinning. |
| 1:12 | 18–24 | IV · The Nave | The skeleton: a skull with an eye socket and bowed mandibles, 11 rib rings arching like a vaulted tunnel. The camera orbits from the skull end round to the tail. Caption `4 0 0 0   M`. |
| 1:36 | 24–30 | V · The Bloom | A slow push in from behind the tail along the corridor of ribs. Bioluminescent specks, orange and teal mats on the sand, and a column of light over the nave. Caption `T H E   B L O O M`. |
| 2:00 | 30–36 | VI · The Ascent | The camera climbs out; a whale silhouette returns against the bright surface and sun. Caption `T H E   A S C E N T`, then `FOR EVERYTHING THAT FALLS` and `LATENT 55 / DEEPSEEK V4.1 FLASH`. Fade to black. |

## Picture

One ray-marched SDF world renders all six acts at 1920×1080.

- **Whale** (`whale()`): smooth unions of an ellipsoid body, head and rostrum, a tapered tail stock, two fluke lobes and two long pectoral fins, rotated in the vertex-like pixel frame by an orthonormal roll/pitch/yaw matrix. Shading is countershaded and kept in silhouette: dark back, dim belly, noise mottling and a blue rim. It is lit by the same sun direction as the surface.
- **Skeleton** (`skel()`): a meandering spine of rounded vertebrae, 11 rib rings whose distance is the gradient-corrected distance to an ellipse (the lower half of each ring is buried in the floor, so the top half reads as an arch), and a skull built from a cranium, rostrum, eye-socket subtraction and two bent mandible capsules. Two ribs are broken short for asymmetry.
- **The water** (`vol()`): a 26-sample volumetric pass along the camera ray. Light columns come from the filtered 3D noise lattice, squared for sharp beams, plus a soft vertical column fixed over the nave in the two skeleton acts. It also carries marine snow, the silt plume growing around the impact point (bar 15), and the bloom's two-colour bio-particles (orange and teal, hashed by the same noise field). Water absorption is exponential in depth.
- **Surface** (`seaCol()`): total internal reflection gives the Snell's window; inside it, the sky is a ripple-warped cyan gradient with ridged-noise caustics and a warm sun disc. Outside, deep navy.
- **Lighting**: soft shadow march (16 taps) and two-sample AO on the bones and sand; normal from a 4-tap tetrahedron; bone albedo carries fossil staining from the noise lattice. The impact adds a short additive flash in post at bar 15.
- **Post** (`post.frag`): 8-tap mip bloom, split-tone grade (indigo shadows, warm highlights), saturation lift, grain, 2.35:1 letterbox, fade in/out, and a caption pass of six windows sampling a 2048×1024 canvas of 128 px rows (the last row carries two stacked lines). The impact flash and a short camera jolt both sit on bar 15. The CAPTURE video is not included (mp4 is ignored by git).

## Score

A 60 BPM oceanic requiem in D, moving D minor → F major → C major, 36 bars, synthesised sample-exact by `music.frag` and read back from a float framebuffer.

- **Voices**: a breathing sub-drone (D1 with octave and fifth), a four-voice pad per act (organ-like sine partials, panned), 16 gliding whale calls (exact linear-frequency chirps with phase vibrato), 32-step bell patterns in sixteenths from bar 18 on, a two-part bass, soft heartbeat and kick drums, and a filtered-noise wash for the surface.
- **Structure**: heartbeats start in act I; a kick ostinato and snare ramp builds bars 12–15 into the impact at bar 15 (t=60 s) — a sub sweep, low noise crash and long tail in the FDN reverb, after which the score thins to a pulse until bar 18. Act IV is bells, pad and distant timpani; act V adds a steady kick, bass, dense bells and air shimmer, growing through bar 30; act VI lifts the pad to C major with large drums at bars 30, 32 and 34 and the last call rising to A.
- **Mix**: the JS hall is a 4-line-per-channel feedback delay network (same eight delays as Higher Still / Phi²), two-pole reconstruction filter on the shader output, soft `tanh` limit. Measured with `audiostat.mjs`, `bands.mjs` and ffmpeg `ebur128`: integrated loudness **−14.2 LUFS**, loudness range **11.6 LU**, true peak **−1.5 dBFS**; per-16 s peaks 0.70–0.84, no NaN, no clipping. Bands: 13–31 % below 60 Hz, 40–66 % in 150–400 Hz (voice range), and the 400 Hz–2.5 kHz share rises from a few percent in act I to 30–35 % by act VI as bells and air come in. Nobody heard it: these are signal measurements only.

## Checks

- `capture.mjs check 55_whalefall/intro.html`: title screen ready after 4.2–5.3 s on the test machine, start screen gone after click; no console errors. Title text: `WHALEFALL / LATENT 55 / A DEEPSEEK SELF-PORTRAIT / CLICK TO DIVE`.
- `glcheck.mjs` on all three shaders, source and minified: clean. Scene compile under D3D11 on the test RTX 5090 about 3–4 s; music about 1.4 s; post about 0.1 s.
- Real-time frame cost at 1080p on the RTX 5090: **0.8–1.5 ms** across the acts (`audiostat.mjs`, 7 sample times).
- Contact sheet and 1080p stills reviewed with a vision pass and numerically; composition, exposure and caption orientation checked on the final captures.
- Byte sizes (Roadroller build): `intro.html` **8,084** (108 free), `intro_fetch.html` 7,794, `intro.html.br` 7,918, `dev.html` 21,823. Roadroller's search varies the packed size by a few bytes between runs; 8,065–8,093 was observed across consecutive builds.

## Credits

- **DeepSeek V4.1 Flash** / Latent, in **Hermes Agent** — concept, direction, scene and post shaders, score, mix measurements, captures, tests and build.
- Player, 3D-noise lattice, hall reverb and build pipeline derived from [Phi²](../54_phi2/readme.md) by Astra, with roots in [Higher Still](../51_higher_still/readme.md) and [Aureole](../50_aureole/readme.md) by Claude Fable 5.2. Feedback delay networks after Stautner, Puckette and Jot. Interleaved gradient noise after Jorge Jimenez.
- [Latent tools](../tools/readme.md), Terser, Roadroller, Zopfli, Puppeteer, FFmpeg. No external assets or borrowed demo material: every shape, particle, caption and sound is generated in the release.

## Rebuild

Run from the Latent 8k folder in PowerShell with the shared tools installed. **Roadroller is required**: plain zopfli is about 900 bytes over the limit.

```powershell
$env:ROADROLLER=2
node tools/build.mjs 55_whalefall
node tools/capture.mjs 55_whalefall sheet "5,14,30,40,52,58,61,68,78,86,98,108,112,124,130,138"
node tools/capture.mjs 55_whalefall still 110 55_whalefall/media/hero_nave.png
node tools/capture.mjs check 55_whalefall/intro.html
$env:BAR=192000
node tools/bands.mjs 55_whalefall "$env:TEMP\55mix.wav"
node tools/audiostat.mjs 55_whalefall
```

`dev.html` keeps the capture hooks and unminified code. `intro_fetch.html` needs HTTP; `intro.html.br` needs a server with the brotli header. Only `intro.html` is needed for offline playback.

## Known limits

- Fixed 1920×1080 internal resolution, letterboxed to the window; there is no resolution menu or automatic resolution drop. A slower GPU than the test RTX 5090 may not hold 60 fps.
- Requires WebGL2 with `EXT_color_buffer_float`; wants a discrete GPU. About 8.4 MB of temporary arrays and readback memory at load.
- 3D-noise particles are sampled 26 times per ray, so the smallest specks shimmer slightly at low resolution; this was tuned at 1080p.
- The frame was reviewed by vision passes and by measurements only, and the mix was not auditioned by ear.
- Flashes at the impact and a bright sun in act VI; headphones or speakers are needed for the score.
