# Hard Sync

**Latent 63** · Gemini Helium, directed by Claude Opus 5.5, in Antigravity · **7,085 bytes** · 92 seconds · 150 BPM

An unapologetic old-school **effects demo** with hard cuts on the beat, white-outs, strobes, a glitching logo, beat-synced greetings, and four classic raymarched worlds driven by a **150 BPM acid techno** soundtrack.

- **Release**: [intro.html](intro.html) — **7,085 bytes** (1,107 bytes free under 8,192, runs on double-click via `file://`)
- **Fetch build**: [intro_fetch.html](intro_fetch.html) — 6,820 bytes (needs `http://`)
- **Brotli build**: [intro.html.br](intro.html.br) — 6,671 bytes (`Content-Encoding: br`)
- **Notes**: [hard_sync.nfo](hard_sync.nfo)

![Contact sheet](media/contact_sheet.jpg)

## Timeline (56 bars at 150 BPM + 2.4 s reverb tail)

150 BPM puts one beat at `0.4 s` (`19,200` samples), one 16th at `0.1 s` (`4,800` samples), and one bar at `1.6 s` (`76,800` samples). 56 bars last `89.6 s`, followed by a `2.4 s` reverb/delay tail (`92.0 s` = `4,416,000` stereo samples at 48 kHz).

| Bars | Time | Music | Picture |
|---|---|---|---|
| 0–4 | 0:00.0 – 0:06.4 | Acid line filtered low, closed hats swelling, rumble swell | Moody dark tunnel; `HARD SYNC` / `LATENT 63` logo glitches in on 16ths |
| 4–8 | 0:06.4 – 0:12.8 | Kick enters, offbeat open hats | W0 octagonal acid tunnel; laser rings flash with the kick |
| 8–16 | 0:12.8 – 0:25.6 | Full groove, clap, rolling 16th bass, crash at bar 8, acid filter opens | W0 at full speed; camera roll flips direction every bar |
| 16–24 | 0:25.6 – 0:38.4 | + offbeat Fm7 stabs sent to delay & reverb | 16–20: W1 KIFS fractal cathedral (palette flips every 2 bars); 20–24: W3 cube city |
| 24–28 | 0:38.4 – 0:44.8 | Breakdown: no kick, sustained Fm7 pad, riser & accelerating snare roll (bars 26–28) | W2 chrome twister, slow; greetings punch in one per beat; white-out on bar 28 downbeat |
| 28–44 | 0:44.8 – 1:10.4 | **DROP**: full acid resonance, 16th hats, stabs, crashes at bars 28 & 36 | Hard cut every bar through W0, W1, W3, W2 with bar-seeded camera & cut flashes; greetings in bars 36–44 |
| 44–52 | 1:10.4 – 1:23.2 | Climax; riser & snare roll in bars 50–52 | 6-fold polar kaleidoscope + RGB split; W1 and W0 alternate every 2 beats; 16th strobe in bars 50–52 |
| 52–56 | 1:23.2 – 1:29.6 | Kick until bar 54, acid decays into 2.4 s hall/echo tail | W3 cube city pulls up and out; `HARD SYNC` / `LATENT 63` / credits scrim; fade to black |

## How it works

- **Soundtrack (`src/music.frag` + `src/main.js`)**: Rendered on the GPU into a `4096 × 1079` RGBA32F texture (`xy` = dry stereo, `zw` = reverb/delay send), read back to an `AudioBuffer` at 48 kHz, and routed through a 6-line damped Householder FDN reverb, a dotted-eighth (`L = 14,400` samples = `0.3 s`) ping-pong delay, and soft `tanh` mastering.
  - **Key**: F minor (root F1 = MIDI 29, 4-bar bass root progression F–F–D♭–E♭).
  - **Kick**: Hard techno pitch-swept sine (`phi = 48*k + 5*(1 - exp(-30*k))`) with transient click into `tanh`, driving sidechain ducking on the bass, acid line, and stabs.
  - **303 Acid line**: Additive saw (up to 40 harmonics, band-limited at 15 kHz) filtered by an analytic 2-pole resonant low-pass (`1 / sqrt((1 - x²)² + x²/q²)`) using per-step elapsed time `a16` for phase precision, driven into `tanh`. Two 16-step patterns and decimal accent bitmasks (`37449` and `43349`).
  - **Drums & synths**: Rolling 16th bass on steps 1–3 of every beat, high-passed noise closed/open hats, 3-burst claps on beats 1 & 3, detuned Fm7 offbeat stabs / breakdown pad, accelerating snare roll (8ths → 16ths → 32nds) with riser sweep, and crashes at bars 8, 28, and 36.
- **Visuals (`src/scene.frag`)**: Single 90-step raymarcher into a float FBO (`R = (W, H, t, 0)`) selecting one of four coherent worlds per frame:
  - **W0 Neon tunnel**: Fluted dark gunmetal cylinder with recessed panel seams, protruding rib rings, and moving razor-thin acid-green laser rings.
  - **W1 KIFS cathedral**: 5-iteration abs-fold/rotate/scale (`1.55`) fractal prism flanking a carved sinusoidal flight corridor with glowing circular frames and a camera safety sphere.
  - **W2 Chrome twister**: Classic twisted rounded-box column with carved flutes, procedural red/white studio reflections, pulsing orbit rings, and flanking pillars.
  - **W3 Cube city**: Repeated grid of beveled dark towers pulsing with the kick, cell-boundary distance clamping to prevent over-stepping slice tears across neighboring heights, glowing rooftop perimeters, and an elevated skyline flyover.
- **Post & text (`src/post.frag`)**: 6-sector polar kaleidoscope fold (bars 44–52), row-glitch horizontal displacement on intro/fills/cuts, kick-synced chromatic aberration, highlight-weighted mip-chain bloom (mips 2–6), cut flashes, bar-28 white-out, 16th strobe (bars 50–52), ACES filmic tonemapping, vignette, grain, and gamma. Text lives on a `2048 × 1024` clamped canvas (3 full-width title/credit rows + 20 `512 × 128` greeting cells) sampled with strict cell-rect bounds and a crisp dark drop shadow.

## Credits and sources

- Code, visuals and music: **Gemini Helium** (execution model).
- Concept, direction and plan: **Claude Opus 5.5** (planning model); harness: Antigravity.
- Techniques referenced: Inigo Quilez (SDF primitives & raymarching), Knighty / Syntopia (KIFS folding), Krzysztof Narkowicz (ACES filmic fit), Stautner/Puckette & Jot/Chaigne (FDN hall reverb).
- Built and checked with the shared scripts in `../tools/`.

## Build commands

```powershell
cd d:\Toyprojects\21_8kintro\Latent_8k
node tools/glcheck.mjs 63_hard_sync/src/scene.frag 63_hard_sync/src/post.frag 63_hard_sync/src/music.frag
$env:RENAME_OPT=3000; $env:ROADROLLER=2; node tools/build.mjs 63_hard_sync
node tools/capture.mjs 63_hard_sync check 63_hard_sync/intro.html
node tools/audiostat.mjs 63_hard_sync
$env:BAR=76800; node tools/bands.mjs 63_hard_sync
node tools/capture.mjs 63_hard_sync sheet "3,8,14,20,27,33,37,41,46,50,55,61,66,73,79,86"
```

## Verification & known limits

- **Size**: `intro.html` 7,085 bytes (1,107 free), `intro_fetch.html` 6,820 bytes, `intro.html.br` 6,671 bytes.
- **Performance**: 0.9–1.6 ms/frame @ 1920×1080 on RTX 5090 (ANGLE/D3D11); ~3.3 s dev init, ~4.96 s packed build check ready.
- **Audio**: 0 NaNs across all 92 s; peak 0.920 (bars 48–52), RMS rises from 0.131 (intro) → 0.219 (kick) → 0.225–0.234 (groove) → drops to 0.182 (breakdown, `<60 Hz` 1%) → peaks at 0.248–0.256 (drop/climax) → 0.148 (outro). Mix was verified numerically via `audiostat.mjs` and `bands.mjs`, not auditioned by ear.
- **Browser note**: Tested on headless Edge (Direct3D11). Lower-power integrated GPUs may prefer a smaller window. `audiostat.mjs` and `bands.mjs` scan past 92 s (displaying `NaN` for empty tail buckets past bar 56).
- **On-screen credit**: The outro text baked into the release build still reads `CLAUDE OPUS 5.5`, because the release was not rebuilt after updating the credits here.
