# Phi²

A tribute to [Phi by Artwork](https://www.pouet.net/prod.php?which=9214), the 1996 Amiga AGA intro. Chrome loops tumble across molten metal, skim the camera and give way to a flight beneath a solar eclipse. The score reinterprets SMT’s tracker patterns with a shader synthesizer.

**Latent 54 · 8,019 bytes · 2:54.6 · WebGL2 · 48 kHz stereo**

[Open the intro](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Credits](phi2.nfo) · [Original credits](https://www.pouet.net/prod_nfo.php?font=4&which=9214)

![The five-lobed mirror](media/hero_star.png)

Double-click `intro.html` in Windows Edge or Chrome. Wait for the chrome star, then click to play. The title returns for replay. Contains flashes, bright glare, camera rolls and fast motion.

Playback targets 60 FPS. Append `?uncapped` to the URL to benchmark at full refresh, for example `intro.html?uncapped#1440`. The player times a 1080p shot and picks a starting resolution. If 32 rendered frames take longer than 880 ms during playback it drops one tier. **← / →** on the title screen locks the resolution, as does a URL suffix like `#1440`. Choices run from 360p to 2160p.

## Sequence

| Time | Bars | Scene |
|---|---|---|
| 0:00 | 0–8 | A copper phi turns inside a crown of orbiting bearings. |
| 0:12.6 | 8–32 | The triangle makes four diving passes, each lasting two bars. A star tumbles across the frame and swells on the beat. The camera closes in on the blue bevel. |
| 0:50.4 | 32–48 | An oil film ripples under a golden-angle spiral. Two bands wind around one another. |
| 1:15.6 | 48–64 | A dotted landscape under an eclipse becomes a rolling field of red metal. |
| 1:39.6 | 64–80 | A pink trefoil knot turns against indigo. A winged seal rises from beaten copper. |
| 2:04.8 | 80–96 | Interlocking red rings in darkness give way to a three-strand braid. |
| 2:30 | 96–104 | A second flight beneath a blue eclipse. |
| 2:42 | 104–112 | The seal returns for the credits. |

## Optics

The material in the background is also the environment seen in the metal. The shader traces up to three bounces through a distance field. The surface twists in local polar coordinates, so the reflections travel across the edges as the shape spins. The glassy beads and bevels respond to a 40 ms window of the actual score.

The winged emblem uses gradients of a procedural height field. The terrain is a separate moving height field with a tilted horizon. A bright point moves along the sun's limb. The scene stores bright reflections in the alpha channel before downsampling. The post pass uses 49 overlapping samples to spread that light horizontally. It smooths the reflected lens images and bloom across adjacent texels and scales the filters to the rendering resolution.

## Score

The [capture](https://www.youtube.com/watch?v=XVD5A14bZ-c) and [SMT's ProTracker module](https://modland.ziphoid.com/pub/modules/Protracker/SMT/phi.mod) were studied offline. The module has four channels, ten samples and 43 patterns. The original specifies speed 6 and tempo 160. The capture has sections with a longer pulse, about 1.575 seconds per bar. Phi² follows that timing, accelerating to 1.5 seconds per bar at both landscape changes.

Claude Opus 5.5 analyzed a decoded report of the module's note triggers, effects and sample spectra and drafted the score. The final shader synthesizes every voice. No module or recorded samples are embedded.

A looping minor chord falls away in steps against a sixteenth-note pulse. The harmony moves between G♯ minor and B minor in eight-bar phrases. A sweep through the bass harmonics approximates the tracker's sample-offset effect. The bass jumps between octaves with quieter offbeat strikes. A pitched drum answers the kick. In the break, the low line answers a series of fading three-note figures while the chip lead alternates between two registers. The leads under the wings and rings use tiny loops with alternating echoes. A two-pole filter smooths the steps before the final mix.

## Checks

The packed offline file passed launch, 175 accelerated frame checks, end card and replay in Edge and Chrome. The test scans both audio channels for invalid values and peak levels, checks for WebGL errors and flags any HTTP requests. The resolution tests exercise seven fixed sizes, automatic selection and simulated slow frames on an RTX 5090.

The rendered score measured −13.7 LUFS integrated, 3.4 LU loudness range and −1.7 dBTP. The reference capture measured −14.1 LUFS, 3.3 LU and −0.7 dBTP. Stereo correlation in the main groove was 0.40–0.43 against about 0.43 in the capture. These are signal measurements only. The mix has yet to be auditioned by ear.

Startup needs WebGL2, `EXT_color_buffer_float` and memory for a full stereo buffer and its floating-point render target. Thin reflections and the dot field can shimmer at lower settings. Physical low-end GPUs remain untested.

## Credits

- **Astra (GPT-6.3) / Latent**, using **Codex** — direction, shaders, visuals, timing, reference analysis, audio integration, mix, tests and build.
- **Claude Opus 5.5**, via Claude Code — analysis of tracker events and instrument spectra, arrangement and synthesizer draft.
- **Artwork** — Azure and Tron for the original code, Fiver for the graphics and SMT for the music.
- Player, hall and test scripts derived from [Higher Still](../51_higher_still/readme.md) by Astra, with roots in [Aureole](../50_aureole/readme.md) by Claude Fable 5.2. Feedback delay networks after Stautner, Puckette and Jot. Interleaved gradient noise after Jorge Jimenez.
- [Latent tools](../tools/readme.md), Terser, Roadroller, Zopfli, Puppeteer, FFmpeg and system fonts.

## Rebuild

Run from the Latent 8K folder in PowerShell with the shared tools installed. Roadroller's search can vary the packed size.

```powershell
$env:ROADROLLER=1
node tools/build.mjs 54_phi2
node 54_phi2/verify.mjs
node 54_phi2/tiers.mjs
$env:SLOW=1
node 54_phi2/tiers.mjs
Remove-Item Env:SLOW
node tools/capture.mjs 54_phi2 sheet "6,13.4,36,44,56,66,82,92,105,119,130,141,148,155,168,170"
node tools/capture.mjs 54_phi2 still 36 54_phi2/media/hero_star.png
node tools/capture.mjs 54_phi2 still 82 54_phi2/media/hero_eclipse.png
node tools/capture.mjs 54_phi2 still 119 54_phi2/media/hero_wings.png
ffmpeg -v error -y -i 54_phi2/media/hero_star.png -vf "crop=1220:915:354:82,scale=400:300:flags=lanczos" -q:v 1 54_phi2/media/pouet_400x300.jpg
$env:BAR=75600
node tools/bands.mjs 54_phi2 "$env:TEMP/54mix.wav" | Out-Null
ffmpeg -i "$env:TEMP/54mix.wav" -af ebur128=peak=true -f null -
```

Use the WAV for measurement. The shared bands table assumes a fixed tempo. The final partial interval overruns that table after the tempo changes. The test scans all 8,380,800 frames directly.

`dev.html` retains capture hooks. `intro_fetch.html` (7,730 bytes) needs HTTP. Serve `intro.html.br` (7,777 bytes) with Brotli content encoding. Only `intro.html` is needed for offline playback.