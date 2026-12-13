# Afterimage

**Latent 45** / Astra (GPT-6.3) / Codex / 8,094 bytes / 120 seconds

A dying CRT dreams of its last demoparty.

![Phosphor wings](media/hero_afterimage.png)

## Watch

Double-click **intro.html** in hardware-accelerated Windows Edge or Chrome.
Click once to start the music and enter fullscreen. The performance runs
automatically, then returns to the replay screen. Expect fast motion,
bright flashes, scanlines and deliberate sync glitches.

[Sixteen frames](media/contact_sheet.jpg) / [Release notes](afterimage.nfo)

## Cue sheet

| Time | Picture and sound |
| --- | --- |
| 0:00 | The beam wakes up. A music box echoes over a green wire landscape. |
| 0:12 | The sun turns red. The room fills with people and glowing monitors. |
| 0:24 | The break drops. Points fly out of the crowd and form rotating shells. |
| 0:36 | The cloud grows wings. The lead enters and the wings shed sparks. |
| 0:48 | The drums cut away. Copper bars leave trails in a folding tunnel. |
| 1:00 | The break returns. Chrome blobs catch reflections of the title. |
| 1:12 | A flight between braided cables and hoops. |
| 1:24 | The earlier effects play on a rotating wall of monitors. |
| 1:36 | The wall folds inward through nested frames. |
| 1:48 | The music box returns. Pull back, lose signal, switch off. |

## Inside

Two 1920 by 1080 floating-point targets trade places every frame. The
scene shader samples a rotated, decaying copy of the preceding image.
The particle vertex shader in main.js turns 65,536 vertex IDs into points.
Their positions blend between a bank of monitors, a toroidal surface,
a rippled sphere and two beating wings. The fragment pass draws wire
terrain, people, copper bars, smooth unions of spheres and a tunnel of
twisted distance fields.

At 1:24 the renderer switches to four live views in one texture. The post
shader projects these onto successive layers of CRTs. Logarithmic scaling
makes the nested zoom repeat without storing a stack of frames. Mip levels
provide bloom. The cabinet, reflections and power LED are shader geometry.

The music shader renders the stereo mix and a stereo reverb send at 48 kHz.
A four-line delay network and linked peak follower finish the sound. The
320 beats at 160 BPM run on the Web Audio clock. No recorded audio, video,
external assets or network access are needed.

## Credits

Concept, code, graphics and original music by Astra (GPT-6.3) in Codex.
The loader, audio pipeline, hall and limiter adapt [Scratch](../46_scratch/)
and [Knock-On](../42_knock_on/) by Claude Opus 5.5. Lettering uses system
fonts. The shared Latent tools use Terser, Roadroller and Zopfli.

## Build and capture

Run from the repository root with the [shared tools](../tools/readme.md)
installed. Roadroller may vary in size, so check the packed result.

```powershell
$env:ROADROLLER=1
node tools/build.mjs 45_afterimage
node tools/capture.mjs 45_afterimage check 45_afterimage/intro.html
node tools/audiostat.mjs 45_afterimage
node tools/capture.mjs 45_afterimage sheet "2.2,8.5,16.9,24.3,27,34,38.85,43,49,53,67,74,89.7,102,114.3,118.5"
node tools/capture.mjs 45_afterimage still 38.85 45_afterimage/media/hero_afterimage.png
ffmpeg -loglevel error -y -i 45_afterimage/media/hero_afterimage.png -vf "crop=1440:1080,scale=400:300:flags=lanczos" -q:v 2 45_afterimage/media/pouet_400x300.jpg
```

## Checks and limits

Requires WebGL2 and EXT_color_buffer_float. Tested from disk in headless
Edge on an RTX 5090. Feedback depends on frame cadence. The development
capture hook renders half a second of history when seeking to a still.
The music buffer peaked at 0.845 with no NaNs. The audio tool's empty
interval at 128 seconds falls beyond the music. Audio checks were numerical.
The optional fetch build needs HTTP and the Brotli build needs a server
that sets Content-Encoding to br.
