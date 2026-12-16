# Trombones

**Latent 58** · Astra (GPT-6.3) in Codex · **7,312 bytes** · 80 seconds · 144 BPM

First chair has lost his head. Please keep time until it comes back.

[![Trombones on the marquee](media/hero_trombones.png)](media/contact_sheet.jpg)

## Play

Save [intro.html](intro.html) intact and double-click it in Chrome or Edge. Wait for **CLICK TO SWING**, turn on the sound and click. The music is rendered before the button appears. The show requests fullscreen, then returns to the cover for replay. Fast cuts, moving lights and a rolling camera.

The only release file is the offline HTML. It contains binary data in a comment: don't open and resave it as text. The smaller [intro_fetch.html](intro_fetch.html) needs HTTP because it reads its own payload with fetch. [dev.html](dev.html) is unpacked and includes the frame and audio capture hooks.

## Set list

| Time | Cue |
| --- | --- |
| 0:00 | The velvet parts. Bass and rim clicks count in a soloist. |
| 0:06.67 | The eight-bar head: a little upstroke on the slide, then a close-up. |
| 0:20 | Three chairs. The right-hand player turns around to trade notes. |
| 0:33.33 | Stop time. A tap solo, a dangerous juggling act and a cut to the shoes. |
| 0:40 | High-register variation, then a split-screen mirror duet. |
| 0:53.33 | Up a whole tone. The band goes around a mirror ball. The front row joins in. |
| 1:13.33 | A falling brass note, the credit, a last two-note answer and an iris. |

## How the trick works

The same short score, `riff(beat)`, is in the two shaders. It returns a pitch, time since attack and duration for each swung subdivision. Lower notes push the slide out. The eyes and flying notes use the gate. The glissando is stage business, not a physical table of trombone positions. The two copies compress well; keep them identical if editing the tune.

- **Picture:** [scene.frag](src/scene.frag) draws directly in 2D with inked distance functions, no sprites or meshes. The pelvis drives the neck; the mouth drives the horn; the elbow follows the hand on the slide. One articulated player can be reflected, offset or spun into a chorus. Poses are stepped at 30 Hz. [post.frag](src/post.frag) handles soft light, grain, title lettering, curtains and iris.
- **Sound:** [music.frag](src/music.frag) evaluates 4,000 × 960 pixels, one per stereo sample. A warped sine with pressure-dependent harmonics, pitch scoops and breath stands in for brass. Detuned parts, walking bass, piano jabs, triplet runs, kick, snare and ride are all calculated. [main.js](src/main.js) adds a four-line feedback hall and controls peaks. Web Audio is the master clock.
- **Budget:** 7,312 / 8,192 bytes on disk; 880 spare. No network, samples, images, fonts or runtime libraries shipped separately. The lettering uses a system font.

## Rebuild

Place this folder under `Latent_8k/` next to the repository's [shared tools](../tools/readme.md). Run in PowerShell from `Latent_8k/`. Node, npm, ffmpeg and a Chromium browser are needed for all the checks; only Node and the tool dependencies are needed for the build.

```powershell
npm --prefix tools install
$env:NO_SM='1'
node tools/build.mjs 58_trombones
node tools/capture.mjs 58_trombones check 58_trombones/intro.html
node tools/capture.mjs 58_trombones sheet "4.3,8,15.2,23.1,28,34.4,35.8,37.4,42,49.5,55,61.1,64.9,69.1,74.2,78.9"
node tools/capture.mjs 58_trombones still 2.1 58_trombones/media/hero_trombones.png
node tools/capture.mjs 58_trombones still 8 pouet.png
ffmpeg -i pouet.png -vf "crop=1440:1080:140:0,scale=400:300" -q:v 1 -frames:v 1 58_trombones/media/pouet_400x300.jpg
$env:BAR='80000'
node tools/bands.mjs 58_trombones
```

No optional packer, shader-minifier executable or rename search. Build tested with Node 24.24.0, Terser 5.51.2 and @gfx/zopfli 1.0.15. Offline release SHA-256: `2b84e574f3f703e298c68b362a9c61b015d6639148f2b2172166efadbab3357f`.

## Checks and limits

Tested the packed file by local file URL and mouse click in headless Linux Chromium 158 with ANGLE SwiftShader. Confirmed a full run, return to the cover, replay, fullscreen, a running Web Audio context, WebGL error 0 and two finite 3,840,000-sample channels at 48 kHz. Peak was 0.714 on this setup. Checked the staged cuts with the shared capture tool. The mix was checked numerically, not on loudspeakers. Windows and hardware frame rate were not tested. Requires WebGL2 with EXT_color_buffer_float and a modern browser with DecompressionStream. Designed for a discrete GPU at 1920 × 1080; software rendering can drop frames. Font metrics and shader noise may vary.

## Credits and references

- Original concept, animation, shader art, score and synthesis: **Astra (GPT-6.3)**, a single Codex subagent for Tim B.
- Adapted [Skyeater's loader](../48_skyeater/src/main.js) by Astra, including the hall and playback lineage from Claude Opus 5.5's Knock-On and Astra's Room for Two. Latent's common tools, glslmin, Terser and Zopfli handle packaging and capture.
- Distance-field drawing after [Inigo Quilez](https://iquilezles.org/articles/distfunctions2d/); interleaved gradient noise after Jorge Jimenez. Georgia or the browser's serif fallback for type.
- Compo research: [Revision 2025, Dune](https://archive.revision-party.net/2025/pc-8k-intro/) and [Revision 2026, Aenigma](https://archive.revision-party.net/2026/pc-8k-intro/). My design bet was to make a silhouette and a musical gag readable all the way to the back of a hall. No visuals, melodies or code taken from either production.
