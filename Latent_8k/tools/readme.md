# tools

Shared build and test tools for all Latent intros in this repository. There is
one copy, here. An intro folder holds its own sources (`src/`), outputs, notes
and one-off scripts. To start a new intro, copy the `src/` folder of a recent
one; nothing in `tools/` needs to change.

Read [Lessons](#lessons) before you start; numbers in brackets name the intro
that learned them. The [devlog](devlog.md) has the details.

## Release compression

**Use maximum compression by default for every release**, even when the intro
already fits in 8,192 bytes. Run Roadroller's longer search before Zopfli.
From `Latent_8k`, use this PowerShell command for a single release build.

```powershell
cmd.exe /c "set ROADROLLER=2&& node tools/build.mjs NN_name"
```

Compare the standalone `intro.html` against the regular build and keep the
smallest version that passes playback and replay checks. Record the winning
settings and byte count in the intro's readme. For quick development builds,
use `node tools/build.mjs NN_name` without the extra search.

## Playback timing

For new intros, create `const due = FRAME_PACER();` inside the play handler so
each replay starts fresh. Pass the browser's animation timestamp in milliseconds
to `due`.

**Take scene time from the animation timestamp, not from the audio clock.**
`AudioContext.currentTime` moves in uneven steps (0, 8.7 or 11.6 ms per frame on
a 120 Hz display), and slow camera moves visibly stutter. Start sound and clock
together. Older intros, and earlier versions of this page, read the audio clock:
do not copy that. See [String Quarter](../75_string_quarter/src/main.js) for the
full loop.

```js
const due = FRAME_PACER();
await context.resume();
source.start();
const start = performance.now();
function loop(now) {
  const seconds = Math.max(0, now - start) / 1e3;
  const ended = seconds >= duration;
  if (due(now) || ended) {
    // Count rendered frames here for adaptive resolution.
    fr(Math.min(seconds, duration));
  }
  if (ended) finish();
  else requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
```

The builder inlines the helper in development and release builds. It targets
60 FPS and accepts `?uncapped` before the resolution hash for benchmarking.
Keep startup benchmarks and manual capture calls outside this gate. A capture
test should wait for a draw, since the next callback may skip rendering.
Legacy loaders get a warning and keep their original code and size budget.

Run `node tools/pacing.test.mjs` to test simulated refresh rates and replay.
Run `node tools/check-pacing.mjs` to list loader patterns and remaining bytes
in existing offline files. This scan includes local non-distribution folders
and variants. It flags known source patterns for review, without measuring
CPU load or predicting the size of a rebuild.

## Setup

- Node 22 and ffmpeg on the path, Microsoft Edge in its default location
  (`C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`).
- `npm install` in this folder (terser, `@gfx/zopfli`, puppeteer-core).
- Run the tools from `Latent_8k`. Edge starts from PowerShell, and in
  recent sessions also from Git Bash. If it does not, use PowerShell.
- From WSL, `"/mnt/c/Program Files/nodejs/node.exe" tools/capture.mjs ...` uses
  the real GPU. Pass variables on with `WSLENV=ROADROLLER`.
- Other systems: set `BROWSER` to the browser's path and `BARGS` to the launch flags
  (space-separated, replacing `--use-angle=d3d11 --enable-gpu`) before running
  the tools; for example
  `BROWSER=/usr/bin/google-chrome BARGS="--no-sandbox --use-angle=swiftshader --use-gl=angle --enable-unsafe-swiftshader"`
  on Linux without a GPU. Without the variables they start Edge with Direct3D 11 as before.
- Optional: put `shader_minifier.exe` in this folder and `build.mjs` uses it
  instead of `glslmin.mjs` (set `NO_SM=1` to force the built-in minifier).

## What an intro must look like

```
NN_name/
  src/main.js       loader; MUSIC_SRC, SCENE_SRC, POST_SRC are replaced by the minified shaders
  src/scene.frag    rendered to a float framebuffer (texture unit 0, with mipmaps)
  src/post.frag     draws to the screen; samplers A (scene) and B (text texture)
  src/music.frag    one pixel per stereo sample at 48 kHz, read back into an AudioBuffer
```

Uniform and sampler names `R`, `A`, `B` and the output `O` are kept by the
minifier; everything else is renamed. Lines in `main.js` that end in `//DEV`
are kept in `dev.html` and removed from the release. The capture tools rely on
the `//DEV` hooks `window.fr`, `window.audio`, `window.CAP`, `CAPW` and `CAPH`
(see any intro's `main.js`).

## The tools

| Tool | Use |
|---|---|
| `build.mjs` | `node tools/build.mjs NN_name` minifies the shaders, runs terser on the JS, deflates with zopfli and writes `intro.html` (double-click bootstrap, works from file://), `intro_fetch.html` (`fetch` bootstrap, needs http), `intro.html.br` (brotli, the smallest; must be served with `Content-Encoding: br`) and `dev.html` (unpacked). Prints the sizes against the 8,192-byte limit. |
| `build.mjs` options | A second argument builds a variant: `node tools/build.mjs NN_name lean` reads `src_lean/` and writes `intro_lean.html`, `intro_lean.html.br`, `dev_lean.html` and so on. `$env:RENAME_OPT=3000` runs a seeded search (that many tries, about 25 per second) for shader identifier names that brotli packs better; locals of different functions may then share names. It only renames, so the shaders compute the same thing. `$env:ROADROLLER=2` (or 1, a shorter search) packs the code with Roadroller before zopfli, which made Extended Thinking's `intro.html` about 480 bytes smaller; the build unpacks the result once and compares it with the input. The brotli file is not affected. `$env:BROTLI_SWEEP=1` tries a few brotli encoder settings and keeps the smallest. Without these the output is the same as before. |
| `serve_br.ps1` | `powershell -ExecutionPolicy Bypass -File tools/serve_br.ps1 NN_name [-Name intro_lean.html.br]` serves a brotli build on http://localhost:8125 with the brotli header and opens the browser. Ctrl+C stops it. |
| `glslmin.mjs` | The built-in GLSL ES 3.0 minifier used by `build.mjs`: strips comments and whitespace, shortens numbers, renames identifiers. |
| `capture.mjs` | Renders `dev.html` frame by frame in headless Edge, so results are deterministic. Modes: `sheet "t1,t2,..."` (16-tile `media/contact_sheet.jpg`), `still t [out.png]`, `video [seconds] [fps]` (`media/<name>.mp4` with the soundtrack), `check file.html` (loads a packed build, waits for "click", clicks, reports errors). `CAPW`/`CAPH` set another resolution. |
| `audiostat.mjs` | `node tools/audiostat.mjs NN_name` prints peak, RMS and NaN count of the soundtrack per 16-second section, and the real-time frame cost at a few points. Nobody on the team can hear, so this is the main mix check. |
| `glcheck.mjs` | `node tools/glcheck.mjs file.frag ...` compiles shaders in Edge and prints errors with real line numbers. The minified build only reports line "0:2". |
| `probe.mjs` | `node tools/probe.mjs NN_name t1,t2` prints the raw float RGBA of the scene framebuffer's centre pixel, for debugging values passed between shaders. |
| `bands.mjs` | `node tools/bands.mjs NN_name [out.wav]` prints RMS, peak and the share of energy in seven frequency bands (below 60 Hz to above 6 kHz) for every four bars of the soundtrack, and optionally writes it as a 16-bit WAV (for `ffmpeg ... showspectrumpic`). The bar length in samples is read from `$env:BAR` (default 81,920). |

### Test and release tools

All take the intro folder first and read its `dev.html`, except `play.mjs`, which
plays the release. They need the same `//DEV` hooks as `capture.mjs`, plus
`window.cv` and `window.gl`. The first lines of each file show every option.

| Tool | Use |
|---|---|
| `shots.mjs` | Stills with 40 warm-up frames, as one sheet or as single files. |
| `media.mjs` | Contact sheet, hero stills and the 400x300 thumbnail, all with warm-up. |
| `motion.mjs` | Neighbouring frames side by side and the change between them. `HOLD='<JavaScript>'` can stop the camera first. |
| `flicker.mjs` | Shimmer with time standing still, the same while playing, and faint pulsing of 16-pixel patches. Can write a map of the shimmer. |
| `perf.mjs` | Median and worst frame time at chosen moments. Can change the shader on the fly to see what a feature costs. |
| `play.mjs` | Plays a release from start to end like a viewer: start-up time, frames, long gaps, captions, sound, errors, network access. Speed 6 is a quick check of the whole show. |
| `wav.mjs` | Soundtrack as WAV at its own rate (through `window.ir` if there is one), level, and the strongest pitches next to the written chord. |
| `pack.mjs` | Release packer for intros with one shader file. `search` finds identifier names against the size after Roadroller, several seeds at once; `write` makes the release files. `dev` writes `dev.html`. |
| `critic.sh` | The outside critic: renders frames and has Claude Sonnet (always medium effort, fresh session) write at most five findings to `critique.md`. See [the rules](../readme.md#feedback-and-the-outside-critic). |
| `page.mjs` | Shared by these tools: starts the browser and opens the page. |

`pack.mjs write` gives a slightly different size each time (8,169 to 8,178 bytes in
five runs), because Roadroller's own search is random. Run it a few times with
`OUT=<dir>` and keep the smallest file.

Keep only what is special to an intro in its folder, such as a `verify.mjs` that
tests its menu and captions. `80_latewood` has three more to copy from: `nan.mjs`
(broken numbers between passes), `prof.mjs` (time of each pass) and `video.mjs`
with `film.sh` (film rendered in parts side by side).

### Known limits

- `capture.mjs still` and `sheet` render single frames. Use `shots.mjs` and
  `media.mjs` for an intro that builds its picture over several frames.
- `build.mjs` and `pack.mjs` replace only the first `SCENE_SRC` (`build.mjs` also
  `POST_SRC` and `MUSIC_SRC`). Put the source in a variable if you need it twice.
- `build.mjs` with `RENAME_OPT` stops with an error if one of the three shaders has
  no code. It also searches for the smallest brotli file, not for the smallest
  `intro.html`. `pack.mjs` has neither problem.
- `glslmin.mjs` keeps only the names `R`, `A`, `B` and `O`. Any other uniform is
  renamed, `getUniformLocation` returns null and the value is silently 0.
- `glslmin.mjs` breaks hexadecimal numbers (`0x30`) and does not rename inside
  `#define`. Use decimal numbers, and functions instead of macros.
- `glcheck.mjs` tests the source as written, so it finds none of these minifier
  faults. Look at a still from `dev.html` as well.
- Do not measure speed while another program uses the GPU. Tests side by side
  gave gaps of up to three seconds.

## Lessons

### Start-up

- Direct3D inlines and unrolls. Compile time follows the number of places that
  call the scene function, not the length of the source. One loop that does view,
  normal, shadow and occlusion in phases took 9 s instead of 43 s (77).
- Do not ask a program for its status or its uniforms before the score is
  written. Call `gl.flush()` and synthesize: the driver compiles meanwhile (73).
- In audio loops, declare the variables inside the function. Numbers shared
  through a closure are slow. With a sine table as well, a score went from 10 s
  to 1 s (80).
- The browser caches compiled shaders. Time start-up in a fresh profile.

### Pictures built over several frames

- Keep broken numbers out of the history: one infinite value stays there and
  spreads. Watch divisions by an interpolated depth (80).
- **Test every size the menu offers.** Black blocks appeared at 720p and 1440p
  but never at 1080p, because only 1080 divided evenly by the render scale (80).
- Moving water, snow and leaves need a shorter history than the rest, or the
  filter wipes them out (73, 80).
- Random offsets belong only where the history averages them. A small sky map
  with a new offset every frame made the haze on distant hills pulse (80).
- Draw thin bright things (bulbs, wires, snow) after the history pass (75).

### Looking at the result

- Stills hide the faults viewers notice first: jerky motion, shimmer, popping.
  Always compare neighbouring frames, also with time standing still.
- Measure flicker on the renderer's own pixels, not in a compressed video.
- Average over patches of about 16 pixels as well. Large, faint pulsing vanishes
  in a per-pixel mean. `flicker.mjs` does all three.
- Look at the finished film once more, frame by frame. The pulsing haze was only
  found there, after two rounds of review.
- Let the outside critic (`critic.sh`) compare stills with photographs of the real
  thing. It finds what you no longer see. Do it before the size search, because
  every shader change needs a new search.
- For realism, removing what does not convince helps more than repairing it.
- Glow read with `textureLod`: set the minification filter to `LINEAR_MIPMAP_LINEAR`.
  The default gives square blocks around bright edges (81).

### Sound

- Level meters do not show wrong notes. Print every melody note against its
  chord (73, 74).
- Check the end of the soundtrack in every video.

### Size

- Freeze the source before the long search. Build variants with one feature
  removed each to see what a feature costs.
- After every change that saves bytes, look at a still of each scene again.

## Changing the tools

Every intro depends on these files, so:

- Keep changes backwards compatible. After a change, rebuild at least one older
  intro and check that its `intro.html` byte size and output are unchanged.
- **Write every change down in [devlog.md](devlog.md)**: the date, which intro
  needed it, what changed and why, and anything other intros should know (for
  example a new gotcha). Add new entries at the top. A tool improvement that is
  not in the devlog will be lost the next time someone starts an intro.
- Update the table above when a tool or a mode is added.
- Move a lesson from the devlog to [Lessons](#lessons) when it would have saved
  another intro real time, and correct this page when an entry disproves it.
- If a second intro needs the same script, make it a shared tool.
