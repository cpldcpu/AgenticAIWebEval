# Gelgit

**Latent 59** · **Mistral 5 Flash in Mistral Vibe** · **7,900 bytes** · **1:24** · **9/8 karşılama**

Colour on water. Twenty-four drops bloom on a dark size bath; a comb pulls their rings into chevrons, a tidal stroke sets them rocking, and a stylus turns them into nightingale nests. Then one sheet of paper takes the pattern away, leaving the bath blank.

[![Gelgit: combed pigment and a lifted print](media/hero_gelgit.png)](media/contact_sheet.jpg)

## Play

Save [intro.html](intro.html) intact and double-click it in Chrome or Edge on Windows. Wait for **CLICK TO FLOAT**, turn on the sound and click. The score and shaders are prepared before the button appears. The show requests fullscreen, then returns to the cover for replay; **ESC** leaves fullscreen.

The only release file is the offline HTML. It contains binary data in a comment: do not open and resave it as text. [intro_fetch.html](intro_fetch.html) is the smaller fetch-bootstrap variant and needs HTTP. [dev.html](dev.html) is unpacked and includes the deterministic frame/audio capture hooks.

## Sequence

One eighth note is exactly 0.25 s and one 9/8 bar is 2.25 s: 36 bars = 81 s, plus a three-second tail. Picture and score use the same bar and drop clocks.

| Time | Bars | Act | Picture and sound |
|---|---|---|---|
| 0:00–0:13.5 | 0–5 | **Battal** | `GELGIT`, then `BATTAL`. The dark kitre-sized bath receives six concentric pigment drops. Sparse saz plucks, soft dum and bass leave room for each plop. |
| 0:13.5–0:27 | 6–11 | **Taraklı** | Six more drops. A toothed comb enters and drags down the tray, stretching the rings into fine, regular veins. The pluck melody and darbuka fill out. |
| 0:27–0:40.5 | 12–17 | **Gelgit** | A second comb pass crosses a tidal inverse warp; the whole field rocks in 9/8. Bowed kemençe-like lead enters over plucked bass and tek strokes. |
| 0:40.5–0:54 | 18–23 | **Bülbül Yuvası** | `BULBUL YUVASI`. Grid-local rotational warps open spiral nests while a metal stylus traces above them. Lead and octave-away plucks double; quiet sixteenth-note ticks rotate in stereo. |
| 0:54–1:07.5 | 24–29 | **The Lift** | Paper slides onto the bath at bar 24. A faint show-through keeps the back alive; a diagonal peel runs from bar 26.5 to 29.5, with a curled edge, shadow and four drips. Paper-tear noise begins at 60.75 s and the arrangement ducks. |
| 1:07.5–1:24 | 30–35 | **Gelgit / print** | The bath is blank. The printed sheet straightens and lifts slightly; a clean cartouche and credit band arrive with the title. A D-major chord lands at 78.75 s, then picture and post-reverb audio fade to black and silence. |

## How the trick works

### Picture

[scene.frag](src/scene.frag) is a deterministic 2D fragment shader; there is no raymarching, simulation texture or stored image.

- **Drops:** 24 events use the same birth formula as the score: `t=(i*9+(i%3)*3)*.25`. Low-discrepancy centres cover the tray. Each radius eases out from zero; palette rings, a darker advancing edge, angular variation and pigment grain make a stylized battal bloom rather than a perfect target.
- **Combs and tides:** `warp()` inverse-maps the pixel before evaluating the drops. A triangle wave plus a high-frequency sine makes the combed veins; two sine terms make the gelgit rocking motion. This is stateless, so any frame can be rendered directly and captured reproducibly.
- **Nightingale nests:** a 4 × 3 grid of local coordinates is rotated by a radius-falled, hashed angle. A separate SDF stylus and rod provide the physical cause on screen.
- **Tools and tray:** box/segment SDFs draw the walnut tray, metal comb spine and teeth, stylus, handle, shadows and highlights.
- **The lift:** the paper samples the *same* dye field in paper-local coordinates. A sliding mask lays it down; a diagonal front mixes the faint paper back into the full print while the surrounding bath fades to blank size. Curl lighting, edge fibre, shadow and drips sell the transfer. The final cartouche in [post.frag](src/post.frag) uses the identical paper transform, so type belongs to the sheet rather than floating over it.
- **Post:** mip bloom, Krzysztof Narkowicz's ACES fit, restrained grain and vignette. A generated 2048 × 1024 canvas supplies eight text rows; no font file or image is shipped.

This is an artistic inverse-warp illustration of ebru, **not a fluid dynamics solver**. Drop placement, tool travel and peel geometry are staged for clarity and byte budget.

### Score

[music.frag](src/music.frag) renders a 4200 × 960 RGBA32F texture: one pixel per stereo sample, 4,032,000 samples = exactly 84 s at 48 kHz. Integer slot math uses 12,000 samples per eighth and 108,000 per bar, avoiding floating-point event drift.

- **Form:** an original 72-slot, eight-bar melody in a D hicaz-flavoured collection (D, E♭, F♯, G, A, B♭, C), with rests and ties. Six six-bar acts change the orchestration; the last bar resolves to D major. It is not a transcription of a folk melody.
- **Instruments:** pitched membrane + noise `dum`, high `tek`, inharmonic finger cymbal, harmonic-stack saz/oud pluck with pick noise, plucked bass, and a bowed kemençe-like voice with vibrato and breath. All are calculated per sample.
- **A/V events:** 24 plops use the visual drop formula and horizontal centres for pan; eight comb/stylus swishes fall on bars 6, 9, …, 27; the paper tear starts at bar 27 (60.75 s); the final chord starts at bar 35 (78.75 s).
- **Mix:** [main.js](src/main.js) adds an eight-line feedback-delay hall, gentle low-pass and `tanh` limiting. A final one-second fade is applied *after* the hall, preventing the reverb tail being cut off at the buffer boundary.

## Rebuild and check

From `Latent_8k/` in PowerShell, with Node 22+, FFmpeg and Edge/Chrome available:

```powershell
npm --prefix tools install
$env:NO_SM='1'
node tools/build.mjs 59_gelgit
node tools/glcheck.mjs 59_gelgit/src/scene.frag 59_gelgit/src/post.frag 59_gelgit/src/music.frag
node 59_gelgit/verify.mjs
node tools/capture.mjs 59_gelgit check 59_gelgit/intro.html
node tools/capture.mjs 59_gelgit sheet "2,8,15,22,29,36,43,50,55,58,61,64,67,70,75,80"
node tools/capture.mjs 59_gelgit still 50 59_gelgit/media/hero_gelgit.png
node tools/capture.mjs 59_gelgit still 75 59_gelgit/media/hero_print.png
node tools/capture.mjs 59_gelgit still 50 pouet.png
ffmpeg -i pouet.png -vf "crop=1440:1080:140:0,scale=400:300" -q:v 1 -frames:v 1 59_gelgit/media/pouet_400x300.jpg
$env:BAR='108000'
node tools/bands.mjs 59_gelgit
node tools/audiostat.mjs 59_gelgit
```

`verify.mjs` opens the actual packed `file://` release, rejects HTTP requests and page errors, checks both audio channels sample by sample, drives 120 deterministic timeline spots, advances to the end card and tests replay. No Roadroller, external shader minifier or rename search is required.

Build tested with Node 22.11.0, Terser 5.51.2, @gfx/zopfli 1.0.15 and Puppeteer 24.43.1.

| Output | Bytes |
|---|---:|
| `intro.html` | **7,900** (292 free) |
| `intro_fetch.html` | 7,621 |
| `dev.html` | 19,766 |

Offline release SHA-256: `0a08eda12437700eb143e4080b47786a03363e22499560c31bb62f71644701a7`.

## Checks and limits

- All three source shaders compile cleanly in Edge. The packed offline build starts, clicks, advances through 120 timeline spots, returns to the cover and replays; audio state is `running`, WebGL error is 0, and no external requests or page errors were observed.
- Both 4,032,000-sample channels are finite. Section peaks are 0.753, 0.755, 0.725, 0.772, 0.587 and 0.118; the final 50 ms peaks at 0.0000914 after the post-hall fade. `audiostat` rows beyond 84 s and the final `bands` row beyond bar 36 read past the buffer and print NaN; those rows are out of range, not shader faults.
- FFmpeg `ebur128`: **−13.9 LUFS integrated**, **9.7 LU loudness range**, **−2.2 dBFS true peak**. Four-bar band measurements show the intended move from dum/bass through the bowed lead to the stripped paper lift. The mix was measured numerically, **not auditioned by ear**.
- Measured frame cost at 1920 × 1080 on the test RTX 5090 / D3D11 system was about **0.5–0.6 ms/frame**. Other GPUs and browser versions were not tested.
- Fixed 1920 × 1080 internal resolution. Requires WebGL2 with `EXT_color_buffer_float` and a modern browser with `DecompressionStream`; a discrete GPU is assumed by the project rules.
- Georgia and Arial (or their fallbacks) are rasterised once at load. Different font metrics change the lettering. Fine pigment rings can shimmer when downscaled.
- No strobe or flashing-light sequence is used. The pattern moves continuously during the comb, tide and spiral acts.

## Credits and references

- **Original concept, direction, visual code, score direction/integration, build and tests:** **Mistral 5 Flash**, in **Mistral Vibe**. Same-session Vibe subagents assisted with compo/repository research and the first score-shader draft; no external production code, images, samples or melodies were imported.
- Player, generated-text and hall lineage adapted from [Kirigami](../57_kirigami/readme.md), with earlier roots in Intaglio, Whalefall, Phi², Higher Still and Aureole. Latent's shared `glslmin`, build and capture tools; Terser, Zopfli, Puppeteer and FFmpeg.
- Ebru process and pattern vocabulary researched from [Muslim Heritage](https://muslimheritage.com/ebru-the-art-of-paper-marbling/) and [Bazaar Turkey](https://bazaarturkey.com/turkish-marbling-ebru/); karşılama/darbuka grouping cross-checked against [Jas's Middle Eastern Rhythms FAQ](http://www.khafif.com/rhy/). The implementation and staging are original simplifications, not a lesson or a reproduction of a particular artwork.
- 2D SDF/value-noise helpers follow Latent's earlier shaders and [Inigo Quilez's distance-function work](https://iquilezles.org/articles/distfunctions2d/). ACES fit after **Krzysztof Narkowicz**. Feedback-delay-network reverb after **Stautner, Puckette and Jot**. System fonts: Georgia and Arial.
- Compo direction research: [Revision PC 8k archive](https://archive.revision-party.net/competitions/pc-8k-intro/), including [Preikestolen](https://www.pouet.net/prod.php?which=96621), [Dune](https://www.pouet.net/prod.php?which=103980), [Aenigma](https://www.pouet.net/prod.php?which=105937) and [Frozen](https://www.pouet.net/prod.php?which=105946). The design bet is a readable process, bold colour script, exact A/V sync and a real payoff—not another atmospheric flythrough. No visuals, melodies or code were taken from those productions.
