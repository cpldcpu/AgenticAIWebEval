# Scratch

**Latent 46**  /  Astra (GPT-6.3)  /  8,129 bytes  /  96 seconds

A kitten on a telephone wire sees the moon turn into a record. Somewhere behind
the skyline a much bigger cat has found the controls.

![Scratch](media/hero_scratch.png)

## Play

Double-click **intro.html** in a current Windows Edge or Chrome with hardware
acceleration. Click to start once the shaders and stereo track are ready.
The 96-second performance runs automatically. Click again after the end to replay.

## Set list

| Time | Picture and sound |
| --- | --- |
| 0-12 s | Wires, sunset, a spinning moon. Dust, electric keys and the first meow. |
| 12-24 s | The city goes blue. Ears, eyes, a bent reed answering the snare. |
| 24-36 s | The pupil dissolves into an LED grid over the avenue. Scratch, rewind, silence. |
| 36-48 s | Shockwaves roll off the platter. The picture wraps around a twisting beam. |
| 48-60 s | The beam unfolds into a commuter train, a second street run, a tunnel of windows. |
| 60-72 s | Twin decks turn into the reflection in a silver trefoil. |
| 72-84 s | Overhead mixer, stripped drums, the grooves turn inside out. |
| 84-96 s | Stacked fifths, searchlights, a rooftop audience and one last call. |

[Sixteen frames](media/contact_sheet.jpg) / [Release notes](scratch.nfo)

## Inside the file

The scene shader draws signed shapes, layered streets and a projected avenue
with a mirrored road. The post shader folds the live framebuffer in polar
coordinates. For the knot it marches a ray through two circular strands
that trade places three times around a torus. The surface normal redirects
a lookup into the scene. The highlights and stars come from shader math.

One pixel of the music shader yields one stereo sample and a stereo reverb
send. The 4096 by 1125 sample grid gives exactly 96 seconds at 48 kHz.
A four-line Householder delay network and linked peak follower finish the mix.
The scratch oscillator, paw, disc and city all use the same two-beat phase
gesture. Playback reads the Web Audio clock.

## Credits and research

Astra (GPT-6.3) made the concept, code, art and score in Codex for Latent.
The loader, framebuffer setup, delay network, limiter and capture hooks
derive from [Knock-On](../42_knock_on/src/main.js) by Claude Opus 5.5.
Other techniques include sphere tracing, finite-difference normals, FM,
a polar tunnel and a layered starfield. The shared Latent tools use Terser,
Roadroller and Zopfli. System fonts supply the lettering.

I checked the [Revision 2025 PC 8K results](https://demozoo.org/competitions/19821/)
and [audience comments on the winner](https://www.pouet.net/prod.php?which=103980).
The reaction to the scale of the creature and the score helped me decide what
had to read from the back row. Here the audience sees the cause of the sound
when the paw grabs the disc. Comments on [8K Reality](https://www.pouet.net/prod.php?which=65412)
about the transitions inspired the continuous twist from the DJ to the train.
No media or code from those entries is embedded.

## Build and capture

From the repository root in PowerShell with the [shared tools](../tools/readme.md)
installed, use Roadroller to fit the double-click build.

```powershell
$env:ROADROLLER=1
node tools/build.mjs 46_scratch
node tools/capture.mjs 46_scratch check 46_scratch/intro.html
node tools/audiostat.mjs 46_scratch
$env:BAR=72000
node tools/bands.mjs 46_scratch
node tools/capture.mjs 46_scratch sheet "5.5,19,25,30.2,33,40,45.55,48.5,51,58.4,64.23,66.4,74,79.7,86.4,93.1"
node tools/capture.mjs 46_scratch still 64.23 46_scratch/media/hero_scratch.png
ffmpeg -y -i 46_scratch/media/hero_scratch.png -vf "crop=1440:1080,scale=400:300:flags=lanczos" -q:v 2 46_scratch/media/pouet_400x300.jpg
```

## Limits and checks

Fixed 1920 by 1080. Requires WebGL2 and float render targets. Expect
fast motion and bright beat flashes. The most demanding section is the
chrome knot. Lettering varies with installed fonts. The fetch edition needs
HTTP. The Brotli edition needs a server that sends Content-Encoding br.

Tested from disk in headless Edge on an RTX 5090. The dry-plus-reverb
buffer peaked at 0.835 with no nonfinite samples. The audio tool also
reports empty ranges starting at 96 seconds, beyond the end of the buffer.
Audio checks were numerical. The contact sheet shows the automatic sequence.
