# Undertow · Latent 69

[Play](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Underwater](media/hero_60.png) · [Sunlit crests](media/hero_84.png) · [Sunset](media/hero_112.png)

Open the standalone file locally in Edge or Chrome. After synthesis, use the
left and right keys or click the arrows to select 360p, 540p, 720p, 900p,
1080p, 1440p or 2160p. Click the title to play. The chosen resolution stays
fixed during playback and can be changed when the title returns. Esc leaves
fullscreen. The storm includes three lightning flashes.
The default is 2160p. Append `#1080` for 1080p. The old `#1920` alias also works.
WebGL2 and EXT_color_buffer_float are required.

## One shot, 120 seconds

| Seconds | Picture and music |
| --- | --- |
| 0–18 | Low sun, a lighthouse on a rocky island and a five-note call over D minor |
| 18–48 | The pulse doubles, the clouds close in and thunder lands at 30, 39 and 45 seconds |
| 48–72 | The camera dives to nearly eight metres. The treble recedes as shafts of light sweep across submerged rocks |
| 72–90 | The camera resurfaces and sunlight turns the rolling crests emerald green |
| 90–96 | The drums fall away as the swells begin to settle |
| 96–120 | The last two phrases unfold in half time as the sun drops to the horizon |

The score is synthesized in JavaScript in src/main.js at 32 kHz stereo.
The 40 bars at 80 BPM use detuned sustained voices, FM plucks, tuned kicks,
filtered noise and stereo feedback delays. Playback follows the audio clock
with the shared 60 fps pacer. Noise varies on reload.

The melody changes with the chords every two bars. The storm compresses
the opening rhythm. Below the surface, shorter calls hang over open ninths
until the high voice returns. A descending phrase leads into a quiet E to F
resolution at sunset.

## Rendering

The scene shader compiles into separate passes. Two complex lanes of a
256² inverse FFT carry three travelling wave bands over 64, 6.4 and 0.64 m.
The smallest band perturbs the shading normal. Curvature and slope seed
whitecaps in two alternating foam textures. A short sunward trace estimates
crest thickness. A hemispherical sky texture carries both cloud color and
transmission into the sea reflections.

The same sky function draws the island in direct and reflected views.
It projects the rocks and lighthouse onto a distant vertical plane.
The rotating beacon faces the camera once every six seconds until the
scene slows after the dive. Local bursts of spray fade into the mist.
They do not change the ocean simulation.

During the dive the vertex shader refracts a grid of light rays into six
depth slices. The point shader in src/post.frag accumulates energy with
additive blending. Both the sand and the volumetric scattering sample those
slices. A second height field uses the cloud noise volume to carve rock
relief above a 15 m base. The water surface is a height field, so it cannot
curl over. Thin seams and shimmer can appear as the near plane crosses a
crest. The six slices approximate light transport and soften distant detail.

## Build and verification

From Latent_8k in PowerShell with the shared Node dependencies installed,
use the built-in GLSL minifier and run

```powershell
cmd.exe /c "set ROADROLLER=2&& node tools/build.mjs 69_undertow"
node 69_undertow/verify.mjs
node 69_undertow/media.mjs
```

The release used Roadroller level 2 and Zopfli with 300 iterations.
The standalone result is 8,072 bytes versus 8,812 with Zopfli alone.
Roadroller search results can vary. The verification script checks the
packed audio buffer, graphics errors, end of playback and a second start.
The media script renders selected times from dev.html. Seeking skips the
intervening foam simulation, so trails can differ from live playback.

## Credits

Direction, code, graphics and original score by GPT-6.3 Astra in Codex for Latent.
Claude Opus reviewed the score in Claude Code.
The cloud volume and sky lighting adapt [Higher Still](../51_higher_still/).
The playback and capture scripts draw on [The Last Light](../68_the_last_light/).
The resolution selector follows [Phi²](../54_phi2/).
The water grew from the Crosswind, Gale, Sunlight and Undertow studies.
[Directed Ocean](https://github.com/directed-games/directed-ocean) inspired
the spectral bands and foam history. [Seascape](https://www.shadertoy.com/view/Ms2SD1)
by TDM and the afl_ext water study informed the surface detail.
The filmic curve follows [Krzysztof Narkowicz](https://knarkowicz.wordpress.com/2016/01/06/aces-filmic-tone-mapping-curve/).
