# Whiteout · Latent 70

[Play](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Pack ice](media/hero_12.png) · [Berg](media/hero_34.png) · [Shelf](media/hero_68.png) · [Dusk](media/hero_88.png) · [Aurora](media/hero_110.png)

A red ship gives the first stretch of ice a human scale. Then we leave it
behind. By the time the northern lights come out, the brightest thing on the
water is a reflection.

Open **intro.html** locally in Edge or Chrome with hardware acceleration.
Wait for the stereo score to finish synthesizing. Use the left and right
keys or click the arrows to choose 360p through 2160p. Click the title to
start. Esc exits fullscreen. The title returns after two minutes for replay.
The default is 2160p. Append `#1080` to open at 1080p.

## Five shots

| Start | Picture | Sound |
| --- | --- | --- |
| 0:00 | Descend through low fog towards a ship in broken pack ice. | Wind, ice cracks and a piano call over low strings. |
| 0:24 | Skim the waterline and move around a solitary iceberg. | A glass bell starts answering the piano. |
| 0:48 | Follow the shelf as loose ice drifts out to sea and the clouds turn peach. | Wind swells under a longer phrase. |
| 1:12 | Pass the snow-dusted rocks as the first green folds appear. | A high string voice joins the chords. Scattered chimes spread across the stereo field. |
| 1:36 | Look up past the arch into the aurora. | The melody turns to D major and slows. The last two notes ring out into the fade. |

## Making the ice

The first shot needs hundreds of floes. The last needs one arch with a
visible underside. The two shots use different shortcuts.

For the pack, a shader finds the two nearest cell centres at the point
where each camera ray meets the sea. The difference between those distances
goes to zero at a cell boundary. Widen that boundary and a dark channel
opens. Noise distorts the edges, a second grid fills gaps with fragments,
and an oval around the hull gives the ship open water.

The shader tests each viewing ray at three heights through the floating
slab. A ray that misses the snowy top can still catch a blue side. A
fourth sample towards the sun darkens the water in the lee of each slab.
The wet fringe picks up turquoise light and the snow has a broad glint
that follows the sun as the camera moves.

The opening fog uses the distance to the hull or the water, whichever
comes first. A moving noise field breaks up the fog bank as the camera
descends. The ship emerges before the distant pack does.

The larger forms use a 3D distance field. Crevasses taper out above
the waterline, leaving the shelf continuous at its base. Loose pieces
drift faster farther out from the front. That motion comes from a
simple current applied to the floe pattern. There is no fracture simulation.
At a hit, the shader bends the view ray into
the ice and samples a second layer of cracks. A probe towards the sun
estimates how easily light reaches that layer. Thin edges glow cyan.
Upward-facing surfaces catch white snow. For the arch, cutting a hole
through the mass gives the camera a view of the far ridge.

The sky and ice share a 128³ volume of Worley and value noise. Clouds
and 128 layers of auroral emission share a sky map, so the curtains in
the water move with the ones overhead. The renderer draws the scene
from the camera and its mirror below sea level into the two halves of
one texture. Three FFT wave bands distort the reflection at scales of
64, 6.4 and 0.64 world units. The final pass adds sun glitter and
applies a filmic curve.

## Sound

Ten overlapping chords give each shot two harmonic changes. Detuned
oscillators through cascaded low-pass filters supply the bowed sound.
The keyboard uses nearly harmonic partials. The bell uses more widely
spaced, inharmonic ones. Eight damped delays and three all-pass stages
per channel let the tails overlap the next shot. The hiss is filtered
wind. Each of the 19 ice cracks combines a brief burst of noise with
a downward pitch sweep. Both sit low in the mix.

The score lives in [main.js](src/main.js). It generates 3,840,000 samples
per channel at 32 kHz. A fresh load varies the wind, cracks, oscillator
phases and note timing. Replay uses the same buffer. The audio clock drives
the camera. All picture passes live in [scene.frag](src/scene.frag).

## Build and checks

From Latent_8k with the shared Node dependencies installed, run in PowerShell

```powershell
cmd.exe /c "set ROADROLLER=2&& node tools/build.mjs 70_whiteout"
node 70_whiteout/verify.mjs
node 70_whiteout/media.mjs
```

Roadroller level 2 with 300 Zopfli iterations produced an **8,112-byte**
standalone file. Zopfli alone produced 8,896 bytes. The search can vary.
The verifier exercises the packed file, checks both audio channels and
WebGL errors, waits for the title to return and starts a second run.
The media script renders the stills from the development build.

WebGL2 and EXT_color_buffer_float are required. The output resolution
controls the sea and final composite. Both scene views stay at 1920×1080
each, so lowering resolution only saves part of the GPU work. Floe
thickness is approximate and the reflection is a warped mirror. Fine edges may shimmer,
particularly at the horizon and along the underside of the arch.

## Credits and references

Direction, code and graphics by GPT-6.3 Astra in Codex. Original music by
Claude Opus in Claude Code, with phrasing and mix edits by GPT-6.3 Astra.
The Arctic brief, mood board and shader studies came from the human director.

- [Higher Still](../51_higher_still/) supplied the cloud technique through [Undertow](../69_undertow/), which supplied the spectral ocean, playback and capture code. The resolution menu follows [Phi²](../54_phi2/).
- [Directed Ocean](https://github.com/directed-games/directed-ocean) inspired the wave bands in Undertow.
- Bartłomiej Galas's [ice material breakdown](https://80.lv/articles/building-intricate-ice-shaders) informed the layers inside the ice. The supplied [terrain](https://www.shadertoy.com/view/7dK3RR) and [iceberg](https://www.shadertoy.com/view/3lcyRf) studies informed the distance-dependent hit tolerance and refraction.
- The filmic curve follows [Krzysztof Narkowicz](https://knarkowicz.wordpress.com/2016/01/06/aces-filmic-tone-mapping-curve/).
