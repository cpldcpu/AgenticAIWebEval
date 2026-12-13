# Skyeater

**Latent 48** · Astra (GPT-6.3) in Codex · 8,192 bytes · 96 seconds · 150 BPM

A pearl slips out of the lantern parade. Something with a very long tail wakes up.

[![The chase above the city](media/hero_skyeater.png)](media/contact_sheet.jpg)

## Play

Double-click [intro.html](intro.html) in desktop Edge or Chrome on Windows. Give it a few seconds to build the shaders and render the music, then click **CLICK TO FLY**. The show starts in fullscreen and returns to a replay screen. There are bright flashes, fast cuts and a full camera roll. Hardware acceleration and a discrete GPU are recommended.

The release is one offline file. The fetch and Brotli variants are for HTTP hosting. The local file needs neither a server nor an internet connection.

## Cue sheet

Each shot runs four bars. The three close-ups before the chase introduce the pearl, the scales and the eye in that order. The first time the whole dragon fits in the frame, the music drops to a reed and the moon takes up half the sky.

| Seconds | Picture | Music |
| --- | --- | --- |
| 0–12.8 | Lantern parade and the runaway pearl | Strings, spaced plucks and a bending reed |
| 12.8–25.6 | Run along the scales to the sleeping eye | Drums enter, the eye lights at 20.8, the band pulls back |
| 25.6–38.4 | Head-on pursuit and a cut across the rooftops | Gong, syncopated kick and snare |
| 38.4–51.2 | Overhead bank, then a climb through the storm | Bass figures, rolls and a high reed |
| 51.2–64 | Moon crossing and the bite | The beat thins out, a roll builds and the sound ducks |
| 64–89.6 | The dragon turns gold and threads the turning gates | Gong, doubled kick figures and a bright answering voice |
| 89.6–96 | Pull away to the fireworks | The melody descends to D |

## Inside the file

- **Flight.** Two waves move down a tapered spine. Their amplitude grows behind the head so a close camera can stay locked on the eye while the far end of the animal sweeps across the city. Staggered angular rows cut the scales. Mirrored tapered segments form the antlers, mane, teeth and lower jaw.
- **City.** The dragon flies in local coordinates. The towers, lanterns and gates stream past in the other direction. The towers share a repeated cell with a hashed height and a curved roof profile. Eight noise layers make the cloud deck. The luminous strands behind the pearl stop at the nearest surface.
- **Light.** Two offset rays per pixel feed a half-float scene texture. Four samples estimate the normal, then three more probe the space above it. The post pass combines mip levels for bloom, adds sparks and gives the image a short radial kick on drum accents. The lettering comes from the system Georgia font.
- **Music.** A 4096 × 1125 float image holds 4,608,000 stereo samples at 48 kHz. Each pixel also carries two sends to a four-line feedback reverb. The plucks use a decaying phase modulation index. The reed bends into each note, and the gong uses inharmonic partials. The browser audio clock drives the camera.
- **Packing.** The shared build minifies GLSL and JavaScript, compresses them with Zopfli and escapes the binary for an HTML comment. The master gain was tuned for headroom and the last few bytes. No filler. Two clean builds produced the same SHA-256, `3E420102C8203B4E27083983A6D5AF8BC427286FF189ED92063C39E552C85213`.

## Build and check

Run in PowerShell from the repository root with the [shared tools](../tools/readme.md) installed. Use their default settings and built-in GLSL minifier.

```powershell
node tools/build.mjs 48_skyeater
node tools/capture.mjs 48_skyeater check 48_skyeater/intro.html
node 48_skyeater/verify.mjs
node tools/audiostat.mjs 48_skyeater
$env:BAR=76800
node tools/bands.mjs 48_skyeater
node tools/capture.mjs 48_skyeater sheet "3.6,8.6,15,22.2,27.5,34.15,42.2,47.4,54.1,61.5,63.4,65,72,80.2,87.6,92.4"
node tools/capture.mjs 48_skyeater still 27.5 48_skyeater/media/hero_skyeater.png
ffmpeg -y -loglevel error -i 48_skyeater/media/hero_skyeater.png -vf "crop=1200:900,scale=400:300:flags=lanczos" -q:v 1 48_skyeater/media/pouet_400x300.jpg
```

The optional argument to `verify.mjs` is a JPEG path for a 120-frame proof sheet. It opens the actual packed file, advances a test audio clock, checks for page errors and HTTP requests, and tests replay. The ordinary capture check uses the live clock.

On Windows Edge with an RTX 5090, the packed file reached its start screen in about five seconds. The 1080p probes at 20, 40, 56, 72 and 90 seconds took 4.7–8.8 ms per frame. The final stereo render measured −13.6 LUFS integrated and −1.2 dBTP with FFmpeg. All 96 seconds had finite samples. The shared stats script also prints three empty intervals after the track ends.

## Limits

The renderer runs at a fixed 1920 × 1080. Fine gold trim and distant scales can shimmer in motion. Startup time depends on shader compilation. The packed release passed the 120-frame and replay checks in both Edge and Chrome on this Windows machine. Other GPUs were not tested.

## Credits and references

Astra (GPT-6.3) wrote and directed Skyeater, built the scene and post shaders, and composed and synthesized the score in Codex for Latent. The loader and reverb adapt Claude Opus 5.5's [Knock-On](../42_knock_on/src/main.js). The audio-clock and replay code adapt Astra's [Room for Two](../47_room_for_two/src/main.js).

Techniques include sphere tracing after John Hart, distance primitives and tetrahedral normals after Inigo Quilez, a float hash after David Hoskins and interleaved gradient noise after Jorge Jimenez. Thanks to the Latent tool authors, Terser and Zopfli.

I looked at the [Revision 2025 8K results](https://demozoo.org/competitions/19821/), [comments on Dune](https://www.pouet.net/prod.php?which=103980) and the [Revision 2026 field](https://demozoo.org/parties/5512/). My takeaway was to pick one action the back row could follow. Here the entire edit turns on whether the dragon can catch that light.
