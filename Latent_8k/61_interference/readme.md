# Interference

**Latent 61** · **Mistral 5 Nano (preview) in Mistral Vibe** · **7,663 bytes** · **1:00** · **120 BPM**

**Every wave leaves a shadow.**

A single radial wave opens into a volumetric light loom. Eight coherent sources weave spectral filaments through four depth sheets; a curated 16-colour palette, dust, orbiting emitters, temporal echoes and radial light shafts give the field depth. During SPECTRUM, an inward barrel-lens warp gathers the image. The wavefronts then contract into concentric rings and one bright point. White-out. Hard black.

[![Interference: spectral filaments in a procedural light loom](media/hero_loom.png)](media/contact_sheet.jpg)

More stills: [source](media/hero_source.png) · [coherence](media/hero_coherence.png) · [contact sheet](media/contact_sheet.jpg) · [Pouët screenshot](media/pouet_400x300.jpg)

## Play

Save [intro.html](intro.html) intact and double-click it in Chrome or Edge on Windows. Wait for **CLICK TO ENTER**, turn on the sound and click. The cover shows the selected quality, for example **2.5X SS / 64 STEPS** or **3X SS / 64 STEPS**. Left/right arrows on the cover override the automatic supersampling rung. Playback requests fullscreen and returns to a replay cover; **ESC** leaves fullscreen.

**Contains fast camera edits, bright spectral colours, a full-screen white flash at about 0:52 and moving fine lines.**

The release is one offline HTML with binary data in a comment: do not open and resave it as text. [intro_fetch.html](intro_fetch.html) needs HTTP. [dev.html](dev.html) is unpacked and includes deterministic capture and profiling hooks.

## Sequence

One bar is exactly 2 s at 120 BPM. Twenty-eight bars take 56 s; the last 4 s are black with the audio tail decaying.

| Time | Bars | Act | Picture and music |
|---|---|---|---|
| 0:00–0:08 | 0–3 | **01 / Source** | A radial wavefront expands through the dark. `INTERFERENCE`, sparse glass bells and a detuned drone. |
| 0:08–0:24 | 4–11 | **02 / Loom** | Eight sources enter. Colored wavefronts cross into fine spectral threads at four depths; sub-bass, membrane pulses, harmonic beating and bells join. |
| 0:24–0:40 | 12–19 | **03 / Spectrum** | The dense loom travels through small bar-locked camera edits and an inward lens warp. A higher counter-melody, sixteenth arpeggio, glass snare and chord stabs enter. |
| 0:40–0:52 | 20–25 | **04 / Coherence** | The colored volume recedes. Concentric wavefronts contract toward a bright point while low impacts and a noise riser approach. |
| 0:52–0:56 | 26–27 | **Impact / credits** | A short white flash, then dark title and credit cards. The last D-minor/add9 chord decays. |
| 0:56–1:00 | — | **Tail** | Hard black picture; the post-reverb and echo fade reaches silence. |

## Renderer

[scene.frag](src/scene.frag) is a deterministic procedural WebGL2 shader:

- **Eight coherent waves** are summed per sample. Their directions, frequencies and spectral colors are computed mathematically; no texture, mesh, simulation state or stored image is used. A 16-colour source/emitter palette is supplemented by a cosine palette.
- The opening wave is radial, then transitions into plane waves as the other sources fade in. A **64-step volumetric integration** supplies atmospheric depth and light transport.
- **Four analytic wave sheets** add crisp interference filaments and parallax. Two sparse 3D hash-dust grids add particles with independent scale and parallax, and each sheet has **16 orbiting emitters**.
- A temporal echo is evaluated at two earlier times and stored in the scene alpha channel. [post.frag](src/post.frag) uses it for a restrained ghost and lens gather without another render target.
- The camera follows a continuous path with hard act edits and small bar-locked shot offsets during SPECTRUM. A final radial field contracts the wavefronts into a central coherence point.
- [post.frag](src/post.frag) resolves supersampling and adds multi-scale bright bloom, anamorphic and motion trails, a **48-tap radial shaft pass**, chromatic title impacts, an inward barrel-lens warp during SPECTRUM, ACES tone mapping, dither and eight generated text rows. The closing cards sit on a dark field.

### Adaptive GPU quality

[main.js](src/main.js) keeps the canvas at **1920 × 1080** while the scene framebuffer scales internally. It warms up, then benchmarks synchronized draws at each rung and selects the highest measured rung below 13 ms. Available rungs are **0.75, 1, 1.5, 2, 2.5, 3 and 4×**, with **64 volumetric steps** in the release. Arrow keys lock a manual rung on the cover.

Repeated packed-release runs on this RTX 5090 selected **2.5–3× SS** (for example **5760 × 3240** at 3×, resolved to 1920 × 1080). The exact rung is benchmark-dependent; the 4× rung was rejected because it exceeds the frame budget. This is real additional fragment work, not a busy-loop or a sleep.

## Measured performance

`profile.mjs` tests 10, 24, 36 and 48 s, three warm-ups and twelve synchronized frames per point. Values below are median ranges and maximum observed frame time on **Windows Edge, D3D11, RTX 5090, 1920 × 1080 output**. Full results are in [profile.json](profile.json). Framebuffer status was `FRAMEBUFFER_COMPLETE` and WebGL error was 0.

| Internal SS | Steps | Median range | Max observed | Decision |
|---:|---:|---:|---:|---|
| 1× | 64 | 1.6–1.8 ms | 2.3 ms | Fallback |
| 2× | 64 | 5.8–6.2 ms | 7.1 ms | Fallback |
| 2.5× | 64 | 9.2–9.4 ms | 10.4 ms | Fallback / selected on loaded runs |
| **3×** | **64** | **13.0–13.6 ms** | **16.4 ms** | **Selected on faster runs; borderline** |
| 4× | 64 | 21.0–21.8 ms | 23.5 ms | Over budget |

These are headless D3D11 spot measurements, not a guarantee for other GPUs, browsers or a fullscreen compositor. The 3× rung can exceed 13 ms away from the startup benchmark; the automatic ladder is intended to fall back there. Other hardware was not tested.

## Sound

[music.frag](src/music.frag) renders a **3000 × 960 RGBA32F** texture: **2,880,000 stereo samples = exactly 60 s at 48 kHz**. Integer timing uses 96,000 samples per bar, 24,000 per beat and 6,000 per sixteenth.

- Original D-minor/add9 harmonic material with five detuned drone voices; the slow stereo beats are the audible counterpart of the visual interference.
- Glass FM bells, a higher counter-melody, a ping-pong sixteenth arpeggio, chord stabs, plucked/FM bass, soft membrane pulses and a restrained glass snare.
- A **32-step glass arpeggio**, a **64-step reed counterpoint**, and a **64-step sequencer** with independent pan, velocity and detune. A four-bar hat mask and short noise percussion add longer rhythmic cycles.
- Low impacts lock the camera edits at **8, 24 and 40 seconds** to the score. Four noise risers and the final D-minor/add9 chord share the same bar clock.
- [main.js](src/main.js) adds a six-line feedback-delay hall, a **0.5 s ping-pong echo**, reconstruction filter, `tanh` master gain 1.9 and a squared post-hall fade.
- Both channels were checked sample by sample: all finite, section peaks **0.794 / 0.848 / 0.843 / 0.816**, final 50 ms peak **0.0000415424**.
- Final FFmpeg `ebur128`: **−13.8 LUFS integrated**, **4.6 LU loudness range**, **−1.4 dBFS true peak**. The mix was measured numerically, **not auditioned by ear**.

## Rebuild and verify

From `Latent_8k/` in PowerShell with Node 22+, FFmpeg and Edge/Chrome:

```powershell
npm --prefix tools install
$env:NO_SM='1'
node tools/build.mjs 61_interference
node tools/glcheck.mjs 61_interference/src/scene.frag 61_interference/src/post.frag 61_interference/src/music.frag
node 61_interference/verify.mjs
node 61_interference/profile.mjs
node tools/audiostat.mjs 61_interference
$env:BAR='96000'
node tools/bands.mjs 61_interference
node tools/capture.mjs 61_interference sheet "2,6,10,14,18,22,26,30,34,38,42,46,50,52.5,53.5,54.5"
node tools/capture.mjs 61_interference still 5 61_interference/media/hero_source.png
node tools/capture.mjs 61_interference still 16 61_interference/media/hero_loom.png
node tools/capture.mjs 61_interference still 48 61_interference/media/hero_coherence.png
node tools/capture.mjs 61_interference still 30 pouet.png
ffmpeg -i pouet.png -vf "crop=1440:1080:140:0,scale=400:300" -q:v 1 -frames:v 1 61_interference/media/pouet_400x300.jpg
```

| Output | Bytes |
|---|---:|
| `intro.html` | **7,663** (529 free) |
| `intro_fetch.html` | 7,384 |
| `intro.html.br` | 6,586 |
| `dev.html` | 22,581 |

Offline release SHA-256: `d572fb02fdcd3feb9ca0a448a07c150b555c4af28d5b1e9ca775553097b92826`.

## Checks and limits

- All three source shaders compile. The actual packed `file://` release starts with automatic quality selection (**2.5–3×/64 steps** in repeated runs), passes 120 deterministic timeline spots, console-error and network-isolation checks, reaches the end card and replays. Audio state is `running`; WebGL error is 0.
- The final contact sheet and full-size stills were reviewed. The final 50 ms audio tail is below 0.0001.
- Requires WebGL2 with `EXT_color_buffer_float` and `DecompressionStream`. Arial and Arial Black (or fallbacks) are rasterized once at load; different font metrics change the type.
- Fine high-frequency fringes and dust can alias on slower hardware despite supersampling. The full-screen flash and fast camera edits may affect photosensitive viewers.
- Only the RTX 5090 test system was measured. The mix was not auditioned. No compo entry has been submitted and no winning result is claimed.

## Credits and references

- **Original concept, direction, shaders, score, player integration and tests:** **Mistral 5 Nano (preview)**, in **Mistral Vibe**. No external production images, samples or melodies were imported.
- Loader and feedback-hall lineage adapted from [Specular](../60_specular/readme.md) and Latent's shared tools. The ping-pong echo, temporal echo, dust fields, orbiting emitters and lens warp are original to this intro. The shared `glslmin`, Terser, Zopfli, Puppeteer and FFmpeg toolchain is credited in [tools/readme.md](../tools/readme.md).
- Coherent-wave superposition and cosine palettes are general procedural-graphics techniques. ACES fit after **Krzysztof Narkowicz**; feedback-delay networks after **Jot and Chaigne**. The sine hash is a common shader-noise construction.
- Compo direction research: [Revision 2026 PC rules](https://2026.revision-party.net/competitions/pc/) and [PC 8k results](https://archive.revision-party.net/2026/pc-8k-intro/), including **Aenigma** and **Meliae**. The design bet is a readable process, exact A/V sync, a coherent arc and a hard ending—not their visuals or music.
