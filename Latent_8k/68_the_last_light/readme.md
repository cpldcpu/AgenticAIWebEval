# The Last Light

Latent 68 | 8,128 bytes | 140 seconds | 96 BPM

A lone firefly calls into the dark. Listen for three notes.

[![The valley](media/hero_124.png)](media/contact_sheet.jpg)

[First light](media/hero_14.png) | [Reflection](media/hero_52.png) | [The wave](media/hero_109.png) | [The swarm](media/hero_117.png) | [Dawn](media/hero_132.png)

## Playback

Double-click intro.html in Edge or Chrome with hardware acceleration enabled.
Allow a few seconds for the stereo score to render, then click to play.
Esc leaves fullscreen. At the end, click again to replay. The storm contains
flashes of lightning. Three seconds of silence after the last call are intentional.

## The film

| Seconds | Picture and sound |
| --- | --- |
| 0 to 17.5 | A dew drop, a three-note piano call and the first wingbeats |
| 17.5 to 37.5 | The firefly flies between ferns as an arpeggio picks up |
| 37.5 to 57.5 | The lake answers with a reflection that breaks into ripples |
| 57.5 to 77.5 | Four lightning strikes, rain, thunder and a fall |
| 77.5 to 92 | The camera moves from the [snowbank](media/hero_82.png) to the [last call](media/hero_90.23.png). One last A, D, E |
| 92 to 95 | Silence |
| 95 to 100 | A light in the valley answers with D, F sharp, A |
| 100 to 125 | The key changes to D major. The choir rises as the signal spreads |
| 125 to 140 | Two fireflies at sunrise. Piano and a low string voice trade phrases |

## Rendering

The characters are signed distance fields. Each ray tests a segmented body,
articulated legs, antennae, eyelids, wing cases and unfolding hindwings.
The opening walk alternates two tripods. During stance each foot cancels the
body's forward motion and follows the leaf's curved surface. After three
cycles the firefly pauses, then walks up to the drop and lowers its antennae.
The eye highlight follows the normal. The abdomen pulses on the same
625 ms beat grid as the score. A second view across the waterline reuses
the insect geometry and displaces the reflected rays with ripples.

Thirteen procedural ridges move in parallax. Each has a treeline, a band
of mist and a field of lights with its own response time. A wave travels
out from the middle ridges. Five layers of nearer lights cross the lens
as a second firefly approaches. A 21-sample volume march accumulates
scattered light and attenuation through moving 3D noise. In the forest,
a radial visibility pass samples the trunks towards the moon.
This uses layered terrain and approximate atmospheric lighting. It does
not run Umbra's full reciprocal cascade solver. Fine trees, wing tips
and distant lights can shimmer in motion.

The final pass combines a depth-aware disk blur, mip bloom, tone mapping
and film grain. Output is fixed at 1920 by 1080 with a wide cinema crop.
The audio clock drives the animation at up to 60 FPS. A discrete GPU with
WebGL2 and EXT_color_buffer_float is recommended.

## Score

The music shader renders 6,720,000 stereo frames at 48 kHz. Two four-bar
phrases alternate in the minor section. The piano leaves beats open for
the strings and arpeggios. The bell introduces the major variation.
A separate
stereo send feeds a six-line reverb and a dotted eighth delay. The loader
fades the last piano tail to zero at 92 seconds, then restores the mix for
the distant bell at 95 seconds.

## Credits and sources

Direction, visuals, code and score integration by Astra using Codex.
Original composition and music shader by Claude Opus 5.5 via Claude Code.
The loader, stereo effects and title atlas derive from [Anther](../64_anther/).
Capture and verification adapt [Umbra](../65_umbra/). The visual brief draws
on the camera and atmosphere of [Higher Still](../51_higher_still/), the
character storytelling of [Little Water Bear](../07_little_water_bear/) and
the light shafts of Umbra. All imagery and sound are generated locally.

## Build and test

From Latent_8k in PowerShell with the shared tools installed, run

    cmd.exe /c "set ROADROLLER=2&& node tools/build.mjs 68_the_last_light"
    node 68_the_last_light/media.mjs
    node 68_the_last_light/verify.mjs

The release uses Roadroller's long search followed by Zopfli. Size may vary
between builds. The media script renders stills from the development build.
The Edge test plays the packed release, checks both channels for invalid
samples and exact silence from 92 to 95 seconds, monitors WebGL errors
and checks that a second playback starts.
