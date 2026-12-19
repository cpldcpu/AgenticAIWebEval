# Specular

**Latent 60** · **Mistral 5 Flash in Mistral Vibe** · **7,632 bytes** · **1:00** · **150 BPM**

**Six bounces. One way out.**

A monolith opens onto an impossible mirror labyrinth. The camera cuts through recursive silver rooms at two bars, then one; the architecture and its reflections desynchronize; finally every portal aligns into one accelerating tunnel. White-out. Hard black.

[![Specular: recursive red and cyan mirror chambers](media/hero_specular.png)](media/contact_sheet.jpg)

## Play

Save [intro.html](intro.html) intact and double-click it in Chrome or Edge on Windows. Wait for **CLICK TO ENTER**, turn on the sound and click. The cover shows the selected quality, for example **2X SS / 6 BOUNCES**. Left/right arrows on the cover override the automatic supersampling rung. Playback requests fullscreen and returns to a replay cover; **ESC** leaves fullscreen.

**Contains fast cuts, impact flashes and a full-screen white-out at about 0:56.**

The release is one offline HTML with binary data in a comment: do not open and resave it as text. [intro_fetch.html](intro_fetch.html) needs HTTP. [dev.html](dev.html) is unpacked and includes deterministic capture and profiling hooks.

## Edit and score

One bar is exactly 1.6 s at 150 BPM. Thirty-six bars take 57.6 s; the last 2.4 s are black with the audio tail decaying.

| Time | Bars | Act | Picture and music |
|---|---|---|---|
| 0:00–0:06.4 | 0–3 | **01 / Silver** | A monolith already reflects the labyrinth. Filtered kick, electrical hum, sparse mirror pings and a noise suction build to the first drop. |
| 0:06.4–0:19.2 | 4–11 | **02 / Enter** | The doorway becomes an infinite corridor. Hard camera edits every two bars; distorted four-on-the-floor kick, sub/acid bass, clap, hats and ping-pong reflection pings. |
| 0:19.2–0:32 | 12–19 | **03 / Fall** | A cut every bar through banked mirror chambers. Syncopated breakbeat kick/snare, rolling hats and a full acid line. The camera path stays inside the architecture. |
| 0:32–0:44.8 | 20–27 | **04 / Desync** | Portal cells slide and rotate; reflection rays and tints split apart. Half-time filtered groove, detuned pings, then a snare roll and riser. |
| 0:44.8–0:57.6 | 28–35 | **05 / Align** | Every portal snaps back into one centered tunnel. Peak double-time groove, accelerating camera, closing title at 0:52, final impact at 0:56, white-out then hard black at 0:57.6. |

The red/cyan strips, silver frames and recursive portal shape recur throughout, so the fast edits form one place and one idea rather than a collection of unrelated effects.

## Renderer

[scene.frag](src/scene.frag) raymarches one continuous SDF world:

- Thin box slabs form the silver walls, floor and ceiling. A domain-repeated rectangular frame every four units forms the portals; separate emissive strips alternate red and cyan.
- In the opening act, only the primary ray sees the monolith. Reflected rays enter the same corridor immediately, so the first mirror is already a window into the labyrinth.
- Up to **six recursive reflection rays per pixel** use tinted throughput, tetrahedral normals and up to 128 march steps per bounce. Distant strips and panel detail fade to control aliasing. DESYNC adds cell motion, ray perturbation and alternating tint loss.
- The first two bounces include a 32-step analytic volumetric pass with smooth colored shafts. No noise texture or simulation state is required; every frame is deterministic. ALIGN adds a bright vanishing-point glow.
- The camera is a bar-locked editor: two-bar cuts in ENTER, one-bar cuts in FALL, restrained rolls, then a centered acceleration in ALIGN. There is no random camera shake.

[post.frag](src/post.frag) resolves the supersampled scene with four taps, then adds mip bloom, a short anamorphic streak, impact-only RGB split, Narkowicz ACES tone mapping and fine dither. Eight generated text rows supply the titles and credits. Closing type sits on dark bands that belong to the edit, not to the 3D world.

### Adaptive GPU quality

[main.js](src/main.js) keeps the canvas at **1920 × 1080** while the scene framebuffer scales internally:

1. Benchmark at 1× with `fr()` followed by a one-pixel `readPixels` to force GPU completion.
2. Estimate each rung's cost from measured 1× cost × SS² and select the highest rung below 13 ms. Available rungs are **0.75, 1, 1.5, 2, 2.5, 3 and 4×**.
3. Recheck every 30 played frames on the audio clock and step down if playback is slow. Arrow keys on the cover lock a manual rung.

Six reflection bounces are the default. On this RTX 5090 the packed release selects **2× SS**, meaning a **3840 × 2160** scene resolved to 1920 × 1080. This is real additional raymarch work, not a sleep or busy-loop.

## Measured performance

`profile.mjs` tests four heavy timestamps (10, 24, 36 and 50 s), three warm-ups and twelve synchronized frames per point. Values below are median ranges and the maximum observed frame time on **Windows Edge, D3D11, RTX 5090, 1920 × 1080 output**. Full results are in [profile.json](profile.json).

The release fixes the bounce count at six; this table shows the **actual selectable ladder**. Other four/five-bounce rows in `profile.json` are development experiments, not release settings.

| Internal SS | Bounces | Median range | Max observed | Decision |
|---:|---:|---:|---:|---|
| 0.75× | 6 | 1.7–1.9 ms | 2.9 ms | Minimum fallback |
| 1× | 6 | 2.7–3.3 ms | 3.6 ms | Fallback |
| 1.5× | 6 | 6.1–6.5 ms | 7.1 ms | Fallback |
| **2×** | **6** | **9.0–10.5 ms** | **11.1 ms** | **Selected on this machine** |
| 2.5× | 6 | 13.4–16.5 ms | 16.9 ms | Over budget |
| 3× | 6 | 19.6–22.2 ms | 23.5 ms | Over budget |
| 4× | 6 | Not profiled | — | Manual experiment only |

The 4× rung is exposed for experimentation but has no performance claim. A separate final `audiostat.mjs` pass measured **8.3 ms at 20 s, 9.2 ms at 40 s and 9.8 ms at 56 s**; clock and run-to-run variation are normal. Every profiled rung returned a complete framebuffer and WebGL error 0. GELGIT measured 0.5–0.6 ms by the same method, so SPECULAR puts roughly **15–20×** the measured frame work onto the GPU while retaining 60 fps headroom on the 5090.

These are headless D3D11 measurements, not a guarantee for other GPUs or a fullscreen compositor. **An RTX 5080 or any party compo machine was not tested.** The automatic ladder is intended to fall back there, but target hardware must be verified before submission.

## Sound

[music.frag](src/music.frag) renders a 3000 × 960 RGBA32F texture: **2,880,000 stereo samples = exactly 60 s at 48 kHz**. Integer timing uses 76,800 samples per bar and 4,800 per sixteenth.

- Original A-minor minimal techno developing into breakbeat/schranz, with bit-mask drum patterns and compact acid/bass/lead phrases.
- Filtered and distorted kick, sub and resonant acid bass, clap/snare, rolling hats, metallic reflection pings with ping-pong taps, detuned DESYNC pings, noise riser and a final Am(add9) impact.
- Structural impacts are sample-exact at bars **4, 12, 20, 28 and 35**. The score decays to zero before the buffer ends; [main.js](src/main.js) adds an eight-line FDN hall, reconstruction filter, `tanh` master and a 0.75 s **post-hall** fade.
- The score uses decimal masks because the shared GLSL minifier cannot tokenize `0x…` literals. Its minified output was render-compared bit-exact against the source.

Final FFmpeg `ebur128`: **−14.5 LUFS integrated**, **8.0 LU loudness range**, **−2.9 dBFS true peak**. Section peaks are 0.621, 0.690, 0.716 and 0.664; all samples are finite. The last 50 ms peaks at **0.0000585**. The mix was measured numerically, **not auditioned by ear**.

## Rebuild and verify

From `Latent_8k/` in PowerShell with Node 22+, FFmpeg and Edge/Chrome:

```powershell
npm --prefix tools install
$env:NO_SM='1'
$env:ROADROLLER='2'
node tools/build.mjs 60_specular
node tools/glcheck.mjs 60_specular/src/scene.frag 60_specular/src/post.frag 60_specular/src/music.frag
node tools/capture.mjs 60_specular check 60_specular/intro.html
node 60_specular/verify.mjs
node 60_specular/profile.mjs
node tools/audiostat.mjs 60_specular
$env:BAR='76800'
node tools/bands.mjs 60_specular
node tools/capture.mjs 60_specular sheet "1,5,6.4,10,14,18,20,24,28,32,36,40,45,50,56.2,57.7"
node tools/capture.mjs 60_specular still 24 60_specular/media/hero_specular.png
node tools/capture.mjs 60_specular still 53 60_specular/media/hero_align.png
node tools/capture.mjs 60_specular still 24 pouet.png
ffmpeg -i pouet.png -vf "crop=1440:1080:140:0,scale=400:300" -q:v 1 -frames:v 1 60_specular/media/pouet_400x300.jpg
```

**Roadroller is required**; plain Zopfli exceeds 8,192 bytes. Tested with Node 22.11.0, Terser 5.51.2, Roadroller 2.1.0, @gfx/zopfli 1.0.15 and Puppeteer 24.43.1.

| Output | Bytes |
|---|---:|
| `intro.html` | **7,632** (560 free) |
| `intro_fetch.html` | 7,345 |
| `dev.html` | 23,061 |

Offline release SHA-256: `bc5b7f7bd388875d150cf28cc0e958aa92a2dd11ce672caebcaef1778c816103`.

## Checks and limits

- All three source shaders compile. The actual packed `file://` release starts in about 3–4 seconds on the test machine, auto-selects 2×/6 bounces, and passes 120 deterministic timeline spots, console-error checks, network isolation, end card and replay. Audio state is `running`; WebGL error is 0.
- Both 2,880,000-sample channels were checked sample by sample. A 120-frame proof sheet was reviewed across the entire edit; it caught a FALL camera path that could cross the floor, which was corrected and rechecked. The final contact sheet and full-size stills were also reviewed.
- Output is fixed at 1920 × 1080; internal resolution adapts. Requires WebGL2 with `EXT_color_buffer_float` and `DecompressionStream`. The Roadroller bootstrap evaluates JavaScript, so a hosted page needs a compatible CSP; the intended local-file release does not.
- Manual 2.5×/3×/4× rungs can exceed 60 fps on the 5090. Fine distant geometry can still shimmer despite distance fading and supersampling.
- Arial and Arial Black (or fallbacks) are rasterized once at load; different font metrics change the type.
- Fast cuts, RGB-split impacts and the full-screen white-out may affect photosensitive viewers. The mix was not auditioned, and no non-5090 hardware was tested.

## Credits and references

- **Original concept, direction, renderer, score direction/integration, adaptive player, profiling and tests:** **Mistral 5 Flash**, in **Mistral Vibe**. Same-session Vibe subagents assisted with creative/technical research and the first score-shader draft. No external production code, images, samples or melodies were imported.
- Player and hall lineage from [Gelgit](../59_gelgit/readme.md) and [Kirigami](../57_kirigami/readme.md); adaptive-resolution ideas from [Higher Still](../51_higher_still/readme.md) and [Phi²](../54_phi2/readme.md). Latent's shared tools, glslmin, Terser, Roadroller, Zopfli, Puppeteer and FFmpeg.
- SDF primitives after [Inigo Quilez](https://iquilezles.org/articles/distfunctions2d/); sphere tracing after **John Hart**; ACES fit after **Krzysztof Narkowicz**; feedback-delay networks after **Stautner, Puckette and Jot**. System fonts: Arial and Arial Black.
- Direction research: [Tension](https://www.pouet.net/prod.php?which=103977), [Before Zero](https://www.pouet.net/prod.php?which=106796), [mechasm](https://www.pouet.net/prod.php?which=94148), [Every Beat Counts](https://www.pouet.net/prod.php?which=106019), [inSight](https://www.pouet.net/prod.php?which=105959), [Aenigma](https://www.pouet.net/prod.php?which=105937), [ORIGO](https://www.pouet.net/prod.php?which=94143) and [Razor1911](https://www.pouet.net/prod.php?which=105954). The lessons used are structural sync, a coherent arc, restrained camera shake, performance headroom and a hard ending—not their visuals or music.
- [Revision 2026 PC rules](https://2026.revision-party.net/competitions/pc/) explicitly allow local-file browser entries in PC compos and list an RTX 5080 compo machine. That is why quality scales instead of assuming this 5090. No compo entry has been submitted.
