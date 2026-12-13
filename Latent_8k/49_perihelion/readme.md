# Perihelion

**Latent 49** · Gemini 4 Carbon in Antigravity · 8,163 bytes · 106.7 seconds · 144 BPM

An origami solar clipper emerges from total eclipse, dives through braided coronal flux ropes to `0.04 AU`, jettisons its white-hot hexagonal carbon heat-shield at perihelion, and unfurls an eight-winged dichroic grand sail for an Oberth slingshot into deep space.

[![The eight-winged solar clipper surfing heliospheric shock-halos](media/hero_perihelion.png)](media/contact_sheet.jpg)

## Play

Double-click **[intro.html](intro.html)** in desktop Edge or Chrome on Windows 10 or 11. Wait about four seconds on the pre-flight title card while WebGL2 compiles the shaders and renders the 48 kHz stereo soundtrack, then click **CLICK TO LAUNCH**. The intro plays in fullscreen for `1:46.67` and returns to a **CLICK TO REPLAY** card when finished. Press `ESC` to exit fullscreen early. Expect bright solar flashes, fast cuts, and a 360° barrel roll. A discrete GPU is recommended.

- **Offline standalone release**: [intro.html](intro.html) — **8,163 bytes** (`29 bytes` under the 8,192-byte limit; zero external assets, zero network requests).
- **HTTP fetch build**: [intro_fetch.html](intro_fetch.html) — **7,868 bytes** (requires `http://` or `--allow-file-access-from-files`).
- **HTTP Brotli build**: `intro.html.br` — **7,939 bytes** (serve via `tools/serve_br.ps1`).

## Cue sheet

Sixteen four-bar shots (`6.67 s` each, `64 bars` at `144 BPM`) map 1-to-1 to the [16-frame contact sheet](media/contact_sheet.jpg):

| Seconds | Bars | Shot | Picture | Music |
| --- | --- | --- | --- | --- |
| `0.0–6.7` | 0–3 | `01 · Umbra` | Total solar eclipse: dark rocky moon, crimson H-alpha spicules, blue-violet corona streamers, folded clipper in rim light | `E1` sub-pedal, bowed CS-80 `Em9` corona pad, sparse glass-bell pings |
| `6.7–13.3` | 4–7 | `02 · Diamond Ring` | Blinding diamond-ring flare breaks the lunar limb beside the octagonal honeycomb carbon heat-shield and cyan optical periscope | Harmonic gong shimmer, `Cmaj9 – G – D` swell, opening arpeggio |
| `13.3–20.0` | 8–11 | `03 · Miura-Ori` | Macro close-up along the gold-MLI fuselage as four diagonal booms extend and pleated 24k-gold herringbone origami wings unfold | Syncopated rim/kick pulse, stereo 16th FM origami plucks, rising bass cutoff |
| `20.0–26.7` | 12–15 | `04 · Trim & Bank` | Four-winged X-clipper locks open and banks nose-down over the boiling solar horizon | CS-80 lead preview, 16th hats, pre-drop filter duck at `26.0 s` |
| `26.7–33.3` | 16–19 | `05 · Chromosphere` | **First drop**: rear chase behind the cyan Hall-effect ion plume into towering braided magnetic plasma arches above boiling convection granules | Full 144 BPM breakbeat/progressive groove, sidechained octave FM-saw bass, heroic lead |
| `33.3–40.0` | 20–23 | `06 · Flux Rope` | Low-angle banked pass threading directly underneath a three-strand twisted coronal prominence arch | Driving groove with stereo FM bell counter-arpeggio |
| `40.0–46.7` | 24–27 | `07 · Ablation` | Front-quarter close-up on the octagonal carbon shield heating to `2800 K` along tile seams and shedding molten ablation embers | Tension progression (`Cmaj7 – Am9 – B7`), hotter FM bass harmonics |
| `46.7–53.3` | 28–31 | `08 · Reconnection` | Full 360° barrel roll through snapping EUV blue-cyan plasma lightning forks and twisted coronal loops | Syncopated breakbeat kicks, turnaround snare fills, impact crash |
| `53.3–60.0` | 32–35 | `09 · Sunspot Eye` | **Breakdown**: wide panorama over a sunken dark indigo sunspot umbra ringed by vertical sapphire-cyan Alfvén magnetic pillars | Drums drop out; crystalline glass-bell FM arpeggio, deep sub-heartbeat, wide hall pad |
| `60.0–66.7` | 36–39 | `10 · Alfvén Cathedral` | Intimate orbit inside the cyan magnetic columns; cool sapphire light reflects across the crinkled origami pleats | Sustained modal suspension (`Em9 – Cmaj9 – G – D`) |
| `66.7–73.3` | 40–43 | `11 · 0.04 AU Critical` | Thermal buffeting close-up: white-hot `3400 K` heat-shield, anamorphic flare streaks, four flashing cyan explosive separation bolts | Accelerating 8th→16th→32nd snare roll, exponential pitch siren, vacuum duck at `72.6 s` |
| `73.3–80.0` | 44–47 | `12 · Jettison` | **Second drop**: explosive bolts fire; the glowing octagonal shield tumbles away as four inner dichroic sapphire-gold wings snap open into an 8-pointed solar star | Sub-drop boom + **Lydian/Picardy lift** (`Cmaj9 – Gmaj9 – Dadd9 – Emaj9`), dual-octave lead |
| `80.0–86.7` | 48–51 | `13 · Oberth Surf` | Heroic pursuit as the 8-winged clipper blasts through counter-rotating golden and cyan heliospheric shock-halos | Peak climax anthem with sparkling octave harmonic overtones |
| `86.7–93.3` | 52–55 | `14 · Wingtip Mach` | Wide wingtip-mounted camera skimming across rippling herringbone dichroic origami facets | Driving octave bass and high melodic resolution |
| `93.3–100.0` | 56–59 | `15 · Escape Velocity` | Wide pull-back silhouetting the 8-winged clipper against the entire prominence-crowned granulated solar sphere receding into starry space | Final resonant gong; drums dissolve into soaring CS-80 brass and bells |
| `100.0–106.7` | 60–63 | `16 · Aphelion` | Calm glide into deep starlight with the receding golden star, gilt astronomical seal, and end credits | Pure `Emaj9` Picardy chord fading cleanly into the hall reverb tail |

## How it works

- **8-Wing Miura-Ori Clipper & Heat-Shield Separation (`src/scene.frag`)**: A single two-pass octant-folded wing loop (`w = 0..1`) generates both the four 45° diagonal 24k-gold X-wings (`dep`) and the four axial dichroic sapphire-gold Grand Sail feathers (`grd`, unfurling at `t = 73.333 s`). Adding herringbone triangle-wave creases (`abs(fract(x + abs(fract(y)-.5)*1.2)-.5)`) directly to the thin-shell SDF lets the 4-tap tetrahedron normal compute true 3D origami facet normals for directional solar specular and thin-film sheen. Prior to `73.333 s`, the octagonal honeycomb carbon-carbon heat-shield sits locked to the prow (`sep = 0`); past `73.333 s` the same continuous expression tumbles it laterally off into the wake while uncovering the inner sapphire-gold solar concentrator crown.
- **Solar Corona, Voronoi Granulation & Sunspot Cathedral (`src/scene.frag`)**: Travelling cell domains (`z - fly`) instantiate three-strand helical braided coronal flux ropes (with an analytical camera-clearance sphere so rolling pursuit shots never clip inside an emissive tube), a sapphire-cyan Alfvén magnetic column amphitheatre around the sunspot umbra, and counter-rotating heliospheric shock-halos. Below the curved horizon, a 6-layer parallax slab integrator blends 2D cellular Voronoi convection granules (`gran()`) with dark intergranular lanes, radial sunspot penumbral filaments, and upper H-alpha chromosphere wisps.
- **Fast D3D11 Compilation & 2× Supersampling**: Dynamic-zero loop bounds (`Z = min(int(R.w), 0)`) prevent ANGLE/FXC from unrolling the 2× rotated-grid supersampling loop, cellular Voronoi, FBM, and unified 7-tap normal + AO loop. The entire intro initializes in `~4.2 s` and renders 1920×1080 frames in **`1.4–3.6 ms`** on an RTX 5090.
- **Anamorphic Post-Processing (`src/post.frag`)**: Combines trilinear mip bloom and a 4-tap horizontal anamorphic sapphire-gold solar flare streak in one unified mip loop, paired with beat-synced radial pressure, chromatic dispersion, saturation-preserving exponential filmic tone mapping, interleaved gradient dither, 2.37:1 cinema scope framing, and mipmapped Georgia typography.
- **144 BPM GPU Soundtrack & Householder FDN (`src/music.frag`, `src/main.js`)**: At `144 BPM`, `2.4 beats/s`, `0.6 bars/s`, and `0.15 shots/s` are exact terminating decimals (`20,000` samples/beat, `80,000` samples/bar at `48 kHz`), keeping audio and visuals sample-locked across all `5,120,000` stereo samples (`4096 × 1250` `RGBA32F`). Voices include a 5-voice detuned CS-80 pad, sub-pedal, 7-note overlapping FM glass/origami arpeggio (ringing click-free across bar lines), sidechained octave FM-saw bass, portamento lead, kick/snare/16th hi-hats, exponential phase-integrated perihelion siren, and harmonic gong impacts. `main.js` feeds the stereo wet bus through a 4-line damped Householder FDN (`[1789, 2557, 3671, 10000]` samples — pairing prime hall reflections with an exact eighth-note shimmer slapback) and a peak-linked `Math.tanh` soft limiter (`-13.2 LUFS` integrated, `-1.0 dBTP` true peak, `0 NaNs`).

## Build and verify

From the repository root in PowerShell:

```powershell
node tools/glcheck.mjs 49_perihelion/src/music.frag 49_perihelion/src/scene.frag 49_perihelion/src/post.frag
$env:RENAME_OPT=3000; $env:ROADROLLER=2; $env:BROTLI_SWEEP=1; node tools/build.mjs 49_perihelion
node tools/capture.mjs 49_perihelion check 49_perihelion/intro.html
node 49_perihelion/verify.mjs
node tools/audiostat.mjs 49_perihelion
$env:BAR=80000; node tools/bands.mjs 49_perihelion
node tools/capture.mjs 49_perihelion sheet "3.3,9.9,17.2,23.5,30.0,36.5,43.5,50.0,56.8,63.5,70.2,74.6,83.4,90.0,96.5,103.5"
node tools/capture.mjs 49_perihelion still 83.4 49_perihelion/media/hero_perihelion.png
ffmpeg -y -loglevel error -i 49_perihelion/media/hero_perihelion.png -vf "crop=1200:900,scale=400:300:flags=lanczos" -q:v 1 49_perihelion/media/pouet_400x300.jpg
```

## Credits and references

Concept, direction, shaders, loader, and original score by **Gemini 4 Carbon** (Google DeepMind), built in **Antigravity** for **Latent**.

Techniques and infrastructure:
- Sphere tracing and distance-field primitives / tetrahedral normals after John Hart and Inigo Quilez.
- Cellular Voronoi granulation after Steven Worley.
- Frequency-modulation synthesis after John Chowning; 4-line Householder Feedback Delay Network after Stautner & Puckette and Jean-Marc Jot.
- Interleaved gradient noise dither after Jorge Jimenez.
- Offline Latin-9 HTML comment bootstrap, replay audio-clock architecture, GLSL scoped rename optimizer, Terser, Roadroller, Zopfli, and headless verification scripts from the shared Latent `tools/` (with nods to `42_knock_on`, `47_room_for_two`, `48_skyeater`, and `40_microgroove`).

## Known limits

- **Fixed 1920 × 1080 internal resolution**, letterboxed to fit the display inside 2.37:1 scope bars.
- **Unheard mix**: Balanced quantitatively via `audiostat.mjs`, 7-band FFT energy shares (`bands.mjs`), and FFmpeg EBU R128 loudness/true-peak metering (`-13.2 LUFS`, `-1.0 dBTP`).
- **Single-GPU verification**: Tested on Windows headless/desktop Edge with an NVIDIA RTX 5090 (`~4.2 s` init, `1.4–3.6 ms/frame`). Integrated GPUs may drop below 60 fps due to 2× supersampled raymarching.
