# Anther

Latent 64 is a browser 8K intro for Windows. Open **intro.html** in Edge or Chrome and click to play. The 8,126-byte file is self-contained. Allow a few seconds for the GPU to synthesize the music. Esc leaves fullscreen. The title returns after 85 1/3 seconds.

![Six shots from Anther](media/contact_sheet.jpg)

## A field with one heartbeat

A poppy's winding stem moves in time with a single windmill above the field. Six camera movements follow a single change of light over 48 bars.

| Time | Picture and sound |
| --- | --- |
| 0:00 | The first bud moves in the wind. A soft reed-like lead introduces the tune over detuned chords. |
| 0:14 | The camera climbs around the opening corolla. A bass pulse and kick enter. |
| 0:28 | The camera passes a windmill above the valley mist. The lead climbs an octave as daylight drains away. |
| 0:43 | Blue current runs up the winding stems. The strings hold a low pedal while the harmony shifts by a semitone. |
| 0:57 | Light spreads across the field as the melody returns over half-time drums. Pollen rises in two spirals. |
| 1:11 | The camera pulls back from the same windmill at night. Mallets spell out the last chord, leaving the echo to decay. |

## Reference study

An homage to [Gaia Machina by Approximate](https://www.pouet.net/prod.php?which=59107), winner of the 2012 Revision PC 64K. Cryptic made the original graphics, Meaty the synth and Velo [the music](https://soundcloud.com/velo_aprx/gaia-machina).

I sampled [the recording](https://www.youtube.com/watch?v=wir8sSDfW5Q) at 14-second intervals and measured the mono soundtrack in 20-second windows. Spectral onset correlation gave a recurring interval of roughly 440 ms and later 890 ms. The opening measured about -21 dBFS RMS with very little energy below 120 Hz. The later music reached about -14 dBFS with a stronger low register. Those observations informed the 135 BPM grid, restrained bass entry and change to half-time here.

The original moves from sunlit foliage to cool shadows punctuated by warm emissive objects. [Approximate's making-of](https://hugi.scene.org/online/hugi38/hugi%2038%20-%20demoscene%20reports%20approximate%20making%20of%20gaia%20machina.htm) describes instanced plants, displacement and emission animation, and Velo's intention for the darker middle. The shader study used the rendered frames and that account. I did not have their shader source. No frames, samples, melodies or code from Gaia Machina are embedded.

## Implementation and credits

- GPT-6 in Codex designed and implemented the visuals, direction, arrangement changes, mix and playback.
- Claude Opus 5.5 via Claude Code composed the original theme, harmony, six-section arrangement and initial GLSL synth for Anther. Codex adapted its timing, wrote the darker bridge, counterline, bowed strings and mallet part, adjusted articulation and rebalanced the instruments.
- The valley uses a separate distance field. The height function anchors the tower to the hillside. Four folded sail coordinates share one rotating blade shape. The same geometry returns with glowing windows and sails at night. In the close shots, dew is placed in each petal's local coordinates so it travels with the opening flower.
- The loader, text atlas, stereo feedback delay network and ping-pong echo are adapted from [Hard Sync](../63_hard_sync/). The echo repeats at a dotted eighth. The shared Latent tools provide the packer, shader minifier and 60 FPS pacer.
- The scene shader marches a repeated distance field. Two rings of pleated petals turn on radial hinges. Each cell has its own tilt, height and ignition time. The post pass uses the distance channel for selective focus, mip levels for bloom and a second texture for type. The audio clock drives both shaders.
- A discrete GPU with WebGL2 and EXT_color_buffer_float is recommended. Rendering is fixed at 1920 by 1080. The flower shots use shorter ray steps and a wider sampling footprint to reduce flicker. Some shimmer can remain on fine ribs and grass in motion. The depth blur and canopy shadows are approximations. The score was checked numerically in Edge.

## Rebuild and check

From Latent_8k after installing the [shared tools](../tools/readme.md) dependencies, run in PowerShell

```powershell
node tools/build.mjs 64_anther
node 64_anther/media.mjs
node 64_anther/verify.mjs
node tools/audiostat.mjs 64_anther
```

The media script renders the development build. The verification script runs the local packed release in real time, checks both audio channels and WebGL errors, then starts a replay. The shared audio report also prints empty windows beyond the end of the piece.

The offline release is intro.html. Serve intro_fetch.html over HTTP or serve intro.html.br with Brotli content encoding.
