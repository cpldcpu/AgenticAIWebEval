# Higher Still

**Latent 51** · 8,142 bytes · WebGL2 · 2 minutes · 80 BPM

Code, visuals and original music by **Astra (GPT-6.3)** with **Codex**.

From the lake we saw three suns. We climbed to see what lay above.

[![Sunset on the divide](media/hero_sunset.png)](media/contact_sheet.jpg)

[16 frames](media/contact_sheet.jpg) · [Light shafts](media/hero_shafts.png) · [Halo](media/hero_halo.png) · [Ridge](media/hero_ridge.png) · [Wind with the camera locked](media/wind.jpg)

## Run

Double-click [intro.html](intro.html) in Edge or Chrome on Windows with hardware acceleration enabled. Turn the sound on. Wait for **CLICK TO ASCEND**, then click for fullscreen playback. The music clock drives the camera. The last fade returns to a replay screen. Expect steep dives, camera rolls and bright sunlight.

Use **← / →** on either start screen to select 360p, 540p, 720p, 900p, 1080p or 1440p. A URL fragment such as `intro.html#720` also works. For a compo machine with plenty of headroom, try **1440p**.

Playback targets 60 FPS using the browser refresh clock. To benchmark at the full display refresh rate, open `intro.html?uncapped` or `intro.html?uncapped#720` at a fixed resolution. Both modes follow the soundtrack.

### Scaling

The loader warms up the shaders on the cloud shot at 56 seconds and takes the fastest of three 1080p draws, each synchronized with a one-pixel readback. Under 18, 26, 44 and 83 ms it selects 1080p, 900p, 720p and 540p respectively. Longer draws select 360p. 1440p is manual. Resolution stays fixed during playback.

Only the main scene and the sunlight cache scale down. Terrain, cloud volume, ray budgets, score and timing stay the same. Titles and post run at 1920 × 1080 or 2560 × 1440. A single-channel half-float terrain texture including its mip chain saves about 128 MiB over four channels.

Edge on an RTX 5090 chose 1080p automatically. Sampled draw times in milliseconds include readback. These are spot checks on that one GPU.

| Scene | 540p | 720p | 1080p | 1440p |
| --- | ---: | ---: | ---: | ---: |
| Shafts, 51 s | 3.8 | 5.6 | 7.0 | 10.5 |
| Cloud bank, 56 s | 4.8 | 7.0 | 9.8 | 15.6 |
| Sunset, 99 s | 5.3 | 7.0 | 10.9 | 16.0 |

## Flight plan

| Time | Picture and score |
| --- | --- |
| 0–12 s | First light on the divide. Choir enters under slowly beating chimes. |
| 12–24 s | A low pass over the mirror lake, terns and a climb out of mist. The solo enters. |
| 24–42 s | Roll into the trough and thread the summits as glass arpeggios accelerate. |
| 42–60 s | Into the cloud sea. At 48 seconds a gap sends moving shafts of sunlight across the fjord. |
| 60–72 s | Over the highest point, then back under the clouds. The bass pulse recedes. |
| 72–90 s | Diamond dust, sun dogs and the flight of the terns. Look up to the circumzenithal arc. |
| 90–108 s | The full ensemble returns for a circuit of the peak and the last direct sun. |
| 108–120 s | Stars, aurora, lake and a final chord. |

## How it works

- **Camera.** The ridge pass follows an arc around the summit. The climb at 54 seconds starts above the cliff to avoid a sudden correction in altitude. The 18-second halo reveal and the 12-second return to the lake each use a continuous camera move across the musical cuts.
- **Water.** Two oblique cuts through the noise volume describe swell and ripples. The shorter waves change direction and bend with the swell. This breaks up the old 625-metre tile that repeated along both axes.
- **Relief.** The music shader also builds a 48 km square height field at 4096². A meandering glacial trough cuts through ridged noise. Two peaks anchor the flight path. Five octaves of cosine waves follow local contours, using the previous octave's gradient to cut finer gullies. Camera rays refine intersections against this field. Coarser mip levels estimate distant occlusion.
- **Wind.** A 128³ tile packs cellular and value noise into four channels. The density function moves the weather, shears the column with altitude, lifts air inside the cloud and carries fine erosion through its edges at a different speed. Each row of [the wind test](media/wind.jpg) holds the shot's camera progression fixed while time advances.
- **God rays.** Every frame, 52 samples along the sun direction generate a map of optical depth at cloud base. Air below the clouds looks up the projected shadow. Inside them an eight-step march estimates local lighting. Three scattering terms keep the interiors luminous. Terrain shadows also cut into the lit mist. A ray hitting water changes direction and continues integrating the atmosphere in reflection.
- **Ice.** Three indices of refraction separate the colours. Solar elevation changes the sun dogs' azimuth and the height of the circumzenithal arc. A pillar, parhelic circle and stylized upper tangent arc accompany the 22° and 46° rings. Near-camera sparkles suggest suspended ice. At night, 82 samples trace a folded auroral curtain.
- **Finish.** The scene stores transmittance in alpha to soften grain selectively inside clouds. Mip bloom, a filmic curve, titles in Georgia and dither finish the frame.
- **Score.** Forty bars in E-flat, with cuts on two-bar boundaries. Each of four choir voices combines three detuned singers with fourteen harmonics shaped by moving vowel formants. A solo line, strings, glass tones, chimes and soft bass pulses share the same harmony. The GPU generates 5,760,000 stereo frames at 48 kHz with separate reverb sends. JavaScript runs an eight-line feedback delay network and soft limiter.

## Music review

Claude Opus 5.5 reviewed the score and reverb code through Claude Code. The revision keeps the choir's long releases while shortening the bass overlap. The low fundamental and impacts bypass the hall. The octave above them is centred and quieter.

At 42 and 54 seconds the descending solo now lands on E-flat over C minor. At 60 seconds the opening phrase returns a diatonic third higher, leaving the highest note for the sunset. A C minor chord at 81 seconds removes a minor ninth from the quiet passage. The last solo note rings into the fade without a second attack.

## Influences and credits

The brief pointed to [Elevated by RGBA & TBC](https://www.pouet.net/prod.php?which=52938) for its mountain flight and sense of scale. The loader, hall reverb, integer hash and tiled noise bake adapt code from Claude Fable 5.2's [Aureole](../50_aureole/).

- Terrain references include Inigo Quilez's terrain rendering, Clay John's eroded terrain noise and [work on controlled procedural patterns](https://onlinelibrary.wiley.com/doi/10.1111/cgf.14992).
- [Cloud Lab by Lovis Odin](https://github.com/lovisdotio/cloud-lab) informed the treatment of wind, erosion and cached sunlight. Further influences include Andrew Schneider's Nubis, Steven Worley's cellular noise, Henyey and Greenstein's phase function and the scattering orders of Magnus Wrenninge and collaborators.
- Ice optics draw on [Les Cowley's halo guide](https://www.atoptics.org.uk/halo/common.htm), [RMetS on haloes and sun dogs](https://www.rmets.org/metmatters/haloes-and-sun-dogs), [sun dog geometry](https://www.meteoros.net/subjects/halos/kinds-of-halos/ee020304) and the [WMO Cloud Atlas on the circumzenithal arc](https://cloudatlas.wmo.int/en/circumzenithal-arc.html).
- Reverb follows Stautner, Puckette and Jean-Marc Jot. Dither follows Jorge Jimenez. The tone curve uses Krzysztof Narkowicz's ACES fit. The shared Latent tools use Terser, Roadroller and Zopfli for this release.

## Build and check

From the repository root in PowerShell, with [the shared tools](../tools/readme.md) installed, run

```powershell
$env:ROADROLLER=1
node tools/build.mjs 51_higher_still
node 51_higher_still/verify.mjs
node 51_higher_still/tiers.mjs
node 51_higher_still/wind.mjs
node tools/audiostat.mjs 51_higher_still
$env:BAR=144000
node tools/bands.mjs 51_higher_still
node tools/capture.mjs 51_higher_still sheet "3,9,14,22,27,32,39,44,51,57,63,79.8,87.6,99,105,110.5"
node tools/capture.mjs 51_higher_still still 99 51_higher_still/media/hero_sunset.png
```

The offline release is `intro.html`. The fetch variant (7,859 bytes) requires HTTP. The Brotli variant (7,932 bytes) requires server decoding. `dev.html` exposes capture hooks. Packing can vary slightly across builds.

The verification script opens the packed file, advances a test audio clock to sample one frame per second, checks the end card and replays at 1440p. It passed in Edge and Chrome on Windows. The tier test checks the actual viewports and GL errors at every setting. Set `BROWSER` to an executable path to override Edge.

## Limits

- Requires WebGL2 with `EXT_color_buffer_float`. Lower settings reduce the cost of each frame. Startup still needs the full terrain, audio buffers and a 1080p test frame. Slower GPUs have yet to be tested directly.
- The halo shapes and intensities are artistic approximations. The finite shadow map, march grain and terrain resolution can be visible in close passes.
- The mix was checked numerically without a listening pass. The two-minute render measured −14.1 LUFS integrated, 5.4 LU range and −2.9 dBTP.
