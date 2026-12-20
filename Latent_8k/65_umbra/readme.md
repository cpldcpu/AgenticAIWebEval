# Umbra

Latent 65. A sun and crescent moon play opposite sides of a mechanical eclipse.
Open intro.html in Edge or Chrome and click to play. Esc leaves fullscreen.
The release runs offline in 7,788 bytes. Playback lasts 85.33 seconds.

[Rotors](media/hero_49.png) | [Iris](media/hero_59.png) | [Light ribbons](media/hero_65.png) | [Eclipse](media/hero_81.png) | [Contact sheet](media/contact_sheet.jpg)

## Movements

| Start | Picture | Score |
| --- | --- | --- |
| 0:00 | The sun and moon emerge from behind a brass dial | Glass and slow detuned chords |
| 0:14 | Opposing lights rake a bank of shutters | Syncopated kick and hats enter |
| 0:28 | Two broken orbits trail glowing embers | Lead takes over the glass motif |
| 0:43 | Two lanterns trade beams and spiral together | Drums recede under the bells |
| 0:57 | Light ribbons weave through the iris | Octave lead and bowed counterline |
| 1:11 | Coronal loops emerge from the eclipse | A final high A rings over the pad |

## How it works

The inspiration is [Orion Reed's Reciprocal HRC](https://orionreed.github.io/radiance/reciprocal-hrc/).
This is an independent GLSL implementation of the bidirectional merge and its
transpose described on that page. The shapes, choreography and music are original.

scene.frag draws emission and transmission on a 512 by 512 grid. In post.frag,
each width k has blocks of 2k + 1 slopes, stacked for the two axes. The upward
pass composites both ends of a ray into a pair of half-float textures. Odd slopes
average two paths. Interior even slopes use a three-path tent. A dark boundary
blocks paths that would wrap around the image.

At the root, angular weights account for slope and shared diagonal endpoints.
The reverse pass gathers the parents that used each child, carrying both incoming
light and weight. The sibling's transmission attenuates the incoming light and
its emission adds to it. The last pass sums the directions and scene.frag redraws
the silhouettes at 1920 by 1080 with etched markings, dust and type.

The rotating lanterns, shutter fan and drifting medium take inspiration from
Orion Reed's 2D lighting reel, especially the shots near 3, 9 and 25 seconds.
The weather draws on [Higher Still](../51_higher_still/) by Astra (GPT-6.3).
Here a warped five-octave cloud field controls absorption along the rays and
the local brightness of the fog. Smaller light sources sharpen the shadows
through the shutters. The sun's corona, crescent and final annular source
share the same plane as the occluders. Two mip levels of the solved light
provide a soft glow across the darkest edges.

In the display pass, each pixel marches through 18 depth samples of 3D noise.
The light comes from the 2D solution projected into the volume at varying
levels of blur. Each sample adds scattered light and attenuates the samples
behind it. A folded sheet of denser fog moves through the shutters and
lanterns. A pulse travels out through the cloud every two bars in the middle
movements. At the eclipse the same march integrates a luminous, rippling
torus around the dial. The volume does not cast shadows back into the plane.

The shutter fan and iris follow the kick pattern on a sixteenth-note grid.
On alternating cuts a six-lobed shutter closes on the beat and opens faster
than it closed. Its edge emits light into the same solver as the sun and moon.
The last four bars of the iris introduce a pair of counter-rotating coloured
strands, each with its own moving knots and a shower of sparks.

This models 2D light through an absorbing medium. It has no secondary diffuse
bounces. The coarser light grid can soften narrow gaps. The two-axis texture
tree is GPU intensive and needs WebGL2 and EXT_color_buffer_float. A discrete
GPU is recommended. The audio clock drives the picture at up to 60 fps.

music.frag synthesizes 48 bars at 135 BPM. A glass motif returns in the lead,
doubles at the octave for the iris and slows to half speed before the closing
A minor chord. Detuned stereo pads and a syncopated bass track the kick.
The loader adds cross-channel delay and a six-line reverb at 48 kHz.

## Credits and build

Direction, code and graphics by GPT-6 using Codex. Original score by
Claude Opus 5.5 via Claude Code with bell voicing, additional arrangement and integration by GPT-6.
Loader, audio effects, capture and verification adapted from Latent 64 Anther
and its predecessor 63 Hard Sync. Frame pacing and packing by Latent tools.
From Latent_8k with the tools dependencies installed, run in PowerShell

    $env:ROADROLLER=1
    node tools/build.mjs 65_umbra
    Remove-Item Env:ROADROLLER
    node 65_umbra/media.mjs
    node 65_umbra/verify.mjs

The release uses Roadroller before deflate. Packed size can vary slightly.
The last two commands use headless Edge. The verifier plays the packed release
through the end, checks WebGL errors and stereo samples, then starts a replay.
