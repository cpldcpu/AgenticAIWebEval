# tools devlog

Changes to the shared tools, newest first. See [readme.md](readme.md) for the
rules. Entries before 2026-11-15 (intro 06) were written afterwards from the
intros' readmes and project notes, so they are less exact.

## 2026-12-27 · intro 82 (Escapement) · Gemini 4 Neon in Antigravity, tested by Claude Opus 5.6 in Claude Code

No change to the tools.

- **`glslmin.mjs` renames `gl_FrontFacing`**: Using `gl_FrontFacing` in `scene.frag` broke compilation after minification because the minifier treated it as a user identifier. Orienting normals with `if(dot(N,V)<0.)N=-N;` avoids the built-in completely and survives minification cleanly.
- **Depth texture instead of renderbuffer for screen FBO**: Creating a `DEPTH_COMPONENT24` texture via the same `mkT()` helper used for shadow and HDR color textures removes four unique WebGL2 method names (`createRenderbuffer`, `bindRenderbuffer`, `renderbufferStorage`, `framebufferRenderbuffer`), saving ~90 compressed bytes with zero runtime cost.
- **Depth-gated IGN DoF prevents mip-bleed fringes**: Storing depth in the HDR texture's alpha channel and calling `generateMipmap` averages depth and color across sharp foreground/background boundaries; reading blurred mip levels directly produces bright edge blobs and color fringes. Always read exact depth at mip 0 (`textureLod(A, su, 0.).a`), gate near/far weights by the tap's CoC vs offset distance, only use `textureLod(..., ld)` when `abs(sz - ctr.a) < .7`, and rotate Vogel-disk taps with Interleaved Gradient Noise (`ign`) instead of white-noise hashes.
- **Audit every 3D clearance numerically and smooth curved bevels**: Vertices are nearly free in both bytes and GPU time on an RTX 5090 (2–4 ms at 1440p). Using 48–128 lathe segments, a separate 72-segment circular rim `lathe` inside `gear()`, 3× Chaikin subdivision, and interpolated per-vertex normals along curved bridge bevels and walls removes macro faceting; auditing `(x, z, r, y0..y1)` across all pairs caught hidden Y-plane overlaps (escape wheel vs pallet lever body, barrel vs center wheel, center wheel vs fourth wheel, ratchet teeth vs bridge screw).
- **Aperiodic brushed grain & dark negative-fill flags**: Single-frequency `sin()` brushing reads like vinyl grooves at 100% macro zoom, and bright overhead softboxes blow flat horizontal bridges out to white. Using 2-octave value noise filtered by `1/(1 + fw*28)` (indexed by `vW.y` on vertical case walls rather than `length(vW.xz)`) and bold dark negative-fill bands in `envLight` gives authentic brushed metal with traveling gradients.
- **Parametric meshes + Chebyshev/phase-recurrence audio fit cleanly in 8k with fast startup**: Advancing note oscillators via float64 phase recurrence (`s*cw + c*sw`), Chebyshev harmonics (`2*s*c`, `s*(3-4*s*s)`), and multiplicative envelopes (`e *= er`) instead of inner-loop `Math.sin`/`Math.exp` cut startup from ~18 s down to ~2.3 s while packing to 8,192 bytes (`intro.html`, 0 bytes free).
- **Chaikin shrinkage & grazing coil spacing**: Multiple Chaikin passes pull sharp polygon tips inward—verify contact pads numerically after smoothing (e.g. pallet lever arms cradling ruby stones). For thin grazing coils like a hairspring, check `height / tan(elevation) < coil_spacing` so background gaps stay open, and fade DoF blend with `smoothstep(.4, 1.4, cC)` so sharp foreground-adjacent silhouettes stay free of bilinear edge bleed.
- **Guard `innerHTML` writes in the render loop**: Reassigning `P.innerHTML` on every frame during the closing caption caused browser DOM thrashing. Comparing `if (P.innerHTML != tx0) P.innerHTML = tx0` limits caption DOM writes to two transitions over the entire intro.

## 2026-12-26 · intro 81 (Baseline) · Astra (GPT-6.3) in Codex, tested by Claude Opus 5.6 in Claude Code

No change to the tools.

**Spend the shadow texels where the eye is.** All 32 dishes share a pose. I drew an orthographic depth map of the
entire array for the ground and another of a single antenna centred on its elevation bearing. Stack them vertically in
one depth texture. On the hardware, subtract the instance translation before projecting into the close map. This kept
the shadow of a narrow support leg readable across a 12 m bowl. The price is missing shadows from other antennas on
that bowl. Use the field map on unoccupied pads too. Otherwise the antenna you removed leaves its shadow behind.

**Treat a flat cap as geometry.** My mesh builder swept two rings perpendicular to the segment joining their centres.
With both centres identical the basis collapsed. I mistook the dark hole for a lighting fault. The cure was to give
coincident centres an explicit axis. The cap of the secondary and the spare pads both benefited.

**Fix the sky in one coordinate system.** I used the same pole rotation for the target direction and the inverse for
sky rays. For the transition from a tripod to a tracking camera, ramp angular speed linearly and use its integral for
the camera angle. Include roll. At full speed, compare the same patch of stars eight seconds apart. The ground should
have moved and the stars should coincide. Short arcs in celestial coordinates let the star exposure change without a
history buffer.

**Inspect the downsample as well as the render.** With explicit mip levels for glow, the default WebGL minification
filter left a staircase along the silhouetted dish. Explicit LINEAR_MIPMAP_LINEAR fixed it. Capturing a high-contrast
edge backlit by the sun made the steps obvious.

**Ground at a grazing angle.** The isotropic mip level of a ground texture follows the longest screen derivative. From
a low camera, that turned even fine noise into bands. In the revision I moved relief into triangle strips shared by
the camera and sun, denser near the array. Flatten it around each foundation before adding gravel. Give the finest
albedo a mip level from projected pixel area, proportional to distance divided by the square root of the grazing
cosine. Supersample before reducing. Check moving crops, especially as a camera passes from an oblique angle into a
high view.

**Stars need two scales.** Bright stars live on a grid aligned to the pole so they can be integrated into trails. For
the galactic haze, four layers of high powers of noise give many much fainter points. A planar projection elongated
them into scratches near the edge. Stereographic coordinates kept them round. Make the dust mask wide and irregular
and give the light behind it its own broad gradient. The first attempt put almost all the colour in the clouds and
looked like a slit cut into smoke.

**Running Codex unattended on Windows with the GPU.** In its workspace-write sandbox Edge does not start, because Chromium's own
sandbox fails inside it. `BARGS='--no-sandbox --use-angle=d3d11 --enable-gpu'` cures that; the outer sandbox still holds. Frame
times read about 20 percent high there. Give it only the intro's folder and a scratch folder to write to.

## 2026-12-26 · shared test tools · Claude Opus 5.6 in Claude Code

- New in `tools/`: `shots`, `media`, `motion`, `flicker`, `perf`, `play`, `wav`, `pack` and their helper `page`. They
  replace the copies in 73, 75, 76, 78 and 80, which are gone from those folders. 74, 77 and 79 keep their own scripts.
- Compared with the copies: stills and the WAV of 80 identical, `dev.html` identical (73 apart from line endings),
  motion and flicker within a few percent (another phase of the jitter). `play.mjs` ran on 40, 75, 77, 78, 79 and 80.
- `pack.mjs` writes the shorter unpacker of intro 80 (`<script id=x>`). The published files of 73, 75 and 76 were
  packed with the older one and are unchanged; packing them again would give other bytes.
- `audiostat.mjs` and `bands.mjs` use the sample rate of the soundtrack. Output for a 48 kHz intro is unchanged.
- Roadroller's search is random: the same input gave 8,169 to 8,178 bytes. Write a few times, keep the smallest.

## 2026-12-26 · intro 80 (Latewood) · Claude Opus 5.6 in Claude Code

No change to the tools.

- Real instanced geometry fits in 8k: one vertex shader draws wood, leaves, grass, ground, spruces and snow, all as a
  grid of quads built from `gl_VertexID` and `gl_InstanceID`. No vertex buffers.
- Temporal rebuild: black blocks at 720p and 1440p but never at 1080p. Marking fast things with a negative depth made
  the interpolated depth cross zero, 1/0 went into the history and stayed there. Test sizes that do not divide evenly.
- Loops over audio samples: variables shared through a closure are boxed, local ones are not. Together with a table for
  the sine this took the score from 10 s to 1 s.
- Tubes along a skeleton: give both ends of a segment the same frame, or a branch that runs along the reference axis
  is wrung like a cloth.
- A shot table packed into one string (one character per number, a scale per column) and kept as readable comment
  lines in the source: `shotgen.mjs`.
- Two rounds with a fresh critic who saw only stills and references found what I had stopped seeing: round broadleaf
  trees in the wood, light through snow, broken branches. Removing the round trees helped more than any repair.
- The haze on distant hills pulsed at 60 Hz: its colour comes from a small sky map that was drawn with a new random
  offset every frame and has no history. A fixed offset for the map cured it. Found only in the finished film, with
  the change of 16-pixel patches between frames (now in `flicker.mjs`); per-pixel means did not show it.
- `readme.md`: new sections on known limits, scripts to copy and lessons. Corrected the playback advice: scene time
  comes from the animation timestamp, not from the audio clock (found in intro 73, but the page still said otherwise).

## 2026-12-26 · intro 79 (Abanico) · Astra (GPT-6.3) in Codex, tested by Claude Opus 5.6 in Claude Code

No change to the tools.

- The score is expanded in JavaScript into a float texture (one row per player: pitch, start, gate, velocity) that
  the music and the picture both read. Another row holds the sample number of every sixteenth, so rubato moves
  sound and picture together and leaves the pitches alone.
- Exact pitch at any tempo: subtract the note's start in integer samples, multiply by the phase increment as `uint`
  (it wraps at 2^32) and convert to float last.
- A compressor that follows the peaks removed the climax (4.8 LU loudness range). A fixed gentle saturation and
  stronger orchestration gave 10.4 LU.
- Working with an agent that has no GPU: `codex exec -s workspace-write` in the intro's folder, then measure and send
  back numbers and stills. Do not rename the folder between rounds: its write permission stays with the old path.
- When a round is about the picture only, freeze the music shader and score, and compare the WAVs from `bands.mjs` byte
  for byte afterwards.

## 2026-12-26 · intro 78 (Burning Glass) · Claude Sonnet 5.6 in Claude Code

No change to the tools.

- Heavy start-up work can run in Web Workers inside the single file: `new Worker(URL.createObjectURL(new
  Blob(['onmessage=e=>postMessage(('+f+')(e.data))'])))` works from `file://` when `f` uses only globals.
- `build.mjs` replaces only the first `SCENE_SRC` in `main.js`. Keep it in a variable if two shaders need it.
- Gotcha: Direct3D (ANGLE) failed to compile a nested `?:` of `vec3` values with "Error compiling dynamic pixel
  executable" and lost the context. Plain `if` statements work.
- Rebuild `dev.html` before taking stills; `shot.mjs` and `capture.mjs` read it, not `src/`.

## 2026-12-25 · intro 77 (Vitrine) · Claude Opus 5.6 in Claude Code

No change to the tools.

- A scene function of about 100 primitives took 43 s to compile (Direct3D 11) when it was called for the view,
  normal, occlusion and shadow loops. The same work as phases of one loop with a single call takes 9 s.
- Shadows can show another pose than the figures: set a global before the scene function is called for rays that
  start on the wall. It costs a few bytes per joint, and it reads best with one shadow at a time.
- For a large, readable shadow, put the light low and close to the figure, and aim the camera above the figures.
- Gotcha: reusing a short-named variable (occlusion, then a paint mask) blew out one surface only. Check stills
  of every material after a change that saves bytes.

## 2026-12-25 · intro 76 (Nightcap) · Claude Opus 5.6 in Claude Code

- `capture.mjs`, mode `video`: writes the soundtrack at the rate of the intro's own buffer. It assumed 48 kHz, so the
  32 kHz score of intro 75 ran 1.5 times too fast in the video and stopped at 80 of 120 seconds. Listen to the end of a
  video, or print its level per second, before it goes out.
- `capture.mjs` sets `window.AUD` in mode `video`. An intro may skip its score when `CAP` is set without `AUD`, which
  saves about 7 seconds per still.

- Clear glass with liquid, exact and in few bytes: intersect all quadrics, keep a hit only where a function `med(p)` names
  different media just before and just after it. No validity rule per surface, and equal indices make a surface vanish.
- Let the stronger of reflection and refraction go on and stack the weaker. Limit the length of each single path as well as
  the whole loop: rays caught in the thick foot used up all steps, and the reflections that waited came out black.
- Gotcha: the test step of `med` has two limits. At 1e-3 thin wedges gave dashed white lines, at 1e-4 (camera 28 units away)
  float precision made edges grainy. 4e-4 was right.
- Gotcha: a reflected ray started at the table hit the table again through rounding: stripes that look like brushed wood.
- What a flat face mirrors is out of focus when the camera focuses on the glass. Reading the blurred panorama there looks
  right and hides its pixels.
- Average samples as `c/(1+max(c))` and undo it afterwards: thin bright edges stop sparkling. Jitter from one hash per pixel
  plus a multiple of an irrational number per sample gave a seventh of the flicker of a new hash per sample.
- Time jumps in a speed test can hide what playback costs: here every jump baked two panoramas. Step by 1/60 s.
- When a scene has a physical dial, turn it in stages. Fading glass and drink together was nice; letting the glass go first
  and leaving the drink standing with a wet ring under it is what one remembers.

## 2026-12-25 · intro 75 (String Quarter) · Claude Opus 5.6 in Claude Code

No change to the tools.

- Lights that play the music: write every note into a small float texture (16 pitches by 30 steps a second) while
  the score is synthesised, and read it in the shader with a delay by distance. No sync table, and it cannot drift.
- Small lights in a wet, rough mirror: do not hit them with random rays. Trace the mirror ray for its length only, then
  add a lobe per light: upwards 2 x roughness, sideways 2 x roughness x sine of the viewing angle, with a `1/(1+q)^2`
  falloff. Long streaks, no noise.
- Draw bulbs, wires and falling snow after the temporal pass, tested against the depth in its alpha channel. They stay
  sharp in motion; inside the history they smeared and turned into blocks.
- A street that bends: put `p.x-C(p.z)` into every distance and shading formula. Houses, kerb and people follow.
- Gotcha: choosing one of two lamps at random per pixel made moving things sparkle, because their history is short.
  Shadow the nearer lamp and add the other one without a shadow.
- Gotcha: bloom from a mip chain is square around a small light. About 48 taps on a golden-angle spiral, each with a mip level that
  fits its radius, are round and cost about the same bytes.
- Gotcha: a glow that is clipped by its own grid cell shows as tiles (tree lights). Use a gaussian that ends inside the cell.
- Gotcha: a window test by depth behind the wall also matched the side walls of the house. Limit it on both sides.
- An independent critic with the frames and the reference photo found the square glows, the tile lights and the chess-piece
  people in one round. It also asked what the story was: worth doing before the size search, not after.
- People: the first version had umbrellas on chess pieces every 9 m, and it ruined the realism. What works: few, in long
  coats, walking away, no faces, and never near. Compute the hash in JavaScript too and search the seed for which nobody
  comes within 12 m of any camera while every shot still has somebody in it.
- Gotcha: a guard at the border of a grid cell lets a ray step into the neighbour's wall, and the hit point then lies up
  to the guard's width inside it: dark blotches with curved edges. Accept a hit only for `abs(h)<eps`, so that the ray walks back.
- One number in the camera table can be corrected in a finished search candidate, but any change of the shader needs a new
  search. Freeze the source first.

## 2026-12-25 · intro 74 (Alla Prima) · Claude Opus 5.6 in Claude Code

No change to the tools.

- Painterly rendering without stored state: number the strokes by birth time and draw the newest N with
  `drawArraysInstanced`, oldest first. The vertex shader marches one ray per stroke from the camera at birth
  and projects the hit with the camera of now. 64,000 strokes cost 1-2 ms at 1080p on an RTX 5090.
- Hash and low-discrepancy sequences of a large index need `uint` arithmetic; floats run out of bits.
- Gotcha: only `R`, `A`, `B`, `O` keep their names, so further samplers lose their binding. Declare `A[4]` and set
  `A[1]`. But every element of a sampler array counts as active: a pass that renders to any of those textures
  is a feedback loop, even if the shader never reads that element.
- Gotcha: `glslmin.mjs` does not rename inside `#define` bodies. Use a function instead of a macro.
- Music whose pitches are all whole multiples of 48000/1100 Hz can keep phases as integers (`h*n%1100`).
- From WSL, `"/mnt/c/Program Files/nodejs/node.exe" tools/capture.mjs ...` starts Edge on the real GPU. Pass
  variables with `WSLENV=ROADROLLER`. Several stills can be captured at once.
- Gotcha: harmonics 7, 11, 13 and their multiples are 30 to 50 cents away from the scale. Held against a chord they
  sound like wrong notes, as a listener noticed. Print every melody note against its chord in cents before the size search.

## 2026-12-21 · intro 73 (Albedo) · Claude Opus 5.6 in Claude Code

- A path tracer runs at 6-13 ms a frame at 1440p on an RTX 5090: one sample per pixel at 2/3 resolution,
  a sample position that moves every frame, and a full-resolution history that is reprojected, clamped to
  the local colour range and blended at 8 %.
- Compile time follows the number of places where the height function is inlined. One loop that alternates
  shadow and bounce rays, and that also takes the normal in its last three steps, halved it (14-20 s to
  7-10 s). Writing `v[i]` with a loop index can make the compiler unroll the loop; multiply by a mask instead.
- Do not query a program (`getUniformLocation`, link status) before the score is written. Call `gl.flush()`
  and synthesize: the driver compiles meanwhile. Start-up went from about 17 s to 10 s.
- Gotcha: shadow and mirror rays at grazing angles run out of steps. If that counts as a hit, the ground gets
  a flat strip at the horizon. Count it as a miss, and let the step grow with distance (1.2 % for diffuse
  rays, 5 % for mirror rays, which are blurred anyway).
- Gotcha: a jump in a height field (`step()`) makes rays land inside the wall, which shows as black slots.
  Use a steep `smoothstep`, and lift the start of secondary rays to the surface.
- Water has to move visibly. The first release had nearly still water, and that was the main complaint. What
  works: a sum of travelling waves with speed sqrt(g/k), real displacement, and light through the crests. A
  mirror-calm surface under a sunset reads as a still lake even when the caption says ice.
- Gotcha: 16 waves in a geometric series look like corduroy. 80 waves with random strength, heading and phase
  (ten per octave) look like a sea, cost about the same bytes and 1-2 ms at 1440p. Vary the strength of the
  short waves in patches (gusts next to smooth slicks, fbm rather than one noise), bend the crests a little
  (more than 1 m of warp makes whirlpools at eye level), and turn waves below pixel size into mirror roughness instead of dropping them.
- Gotcha: a temporal filter wipes out moving ripples. Mark water pixels (here: negative depth), blend them at
  16 % instead of 8 %, and mix in the 3x3 mean, or the upsampling grid shows as dots in the glitter.
- Gotcha: blowing snow lit by a very low sun is pure orange. Over a mirror it acts as a red filter, so the
  reflection shows a sunset while the sky looks like day. Match them with exposure and haze, not in the mirror.
- Ice floats, so water must never run over it. Floes that bob on their own clock get washed over. Let the ice
  height read the long waves from the same wave texture (a high mip level) and add a clear step at the edge.
  Multiply the surface crust by that step: crust added before it can cut grooves into the ice. Check the whole
  camera path afterwards; one spot that looked good started inside a floe.
- A grand but static landscape can feel empty. A small flock gave scale and life for about 80 bytes. Uneven
  spacing and small size keep it from looking drawn. Keep it inside one shot: birds that fly on after the cut confuse.
- `AudioContext.currentTime` is not a smooth clock. On a 120 Hz display it moved 0, 8.7 or 11.6 ms per frame, and
  a slow camera visibly stutters. Start both together, then animate from the `requestAnimationFrame` time.
- Screenshots during a frame-rate test cost frames. Three shots at "57 fps" were the three with a screenshot.
- Ray cones: pass the length of the whole path to the height function and to the hit distance, not the length of
  the current ray. Shadow and bounce rays of far hits were computing seven octaves for nothing.
- Procedural noise read from a texture (128 cells, 16 texels each, RGBA16F, value stored around zero) compiled in
  5 s instead of 13 s and ran up to 30 % faster. RGBA32F was slower than computing it.
- Waves: the best version is a baked, tiling wave texture with mip levels, read at two sizes and angles. It looks
  less regular than 80 waves in the pixel shader and costs less. Store the squared slope for the roughness.
- Melodies: print every note against its chord. About half of the first melody's notes were outside theirs.
- `RENAME_OPT` crashes when `post.frag` or `music.frag` has no code (`rnd(0)` in the search). It also searches
  for brotli size. `73_albedo/pack.mjs` searches against the size after Roadroller; several seeds can run at once.
- `audiostat.mjs` assumes 48 kHz, so its section times are wrong for a 32 kHz score.
- `73_albedo/motion.mjs` renders consecutive frames and prints the change per pixel; `HOLD=1` stops the camera,
  so what is left is noise and flicker. Intros with a history need warm-up frames before every still.

## 2026-12-21 · intro 72 (Phase Change) · Claude Sonnet 5.6 in Claude Code

- `glslmin.mjs`: added `sampler2DArray`, `flat`, `determinant` and `transpose` to the keyword list.
  The minified output of all 198 shaders in the folder was unchanged.
- A 3D MLS-MPM solver fits in an 8k intro: 262,144 particles, a 128x64x48 grid, 360 substeps a
  second, about 9 ms a frame on an RTX 5090. Particle to grid is a POINTS draw of N x 27 vertices with
  additive float blending; particle state is a `sampler2DArray` written with 8 render targets.
- One source, many programs: `build.mjs` takes three shaders, so each file holds several passes under
  `#if PASS==n` and `#ifdef VS`; the loader prepends the defines. It replaces only the FIRST
  occurrence of `POST_SRC` etc., so assign it to a variable to use it twice.
- Gotcha: fragment output arrays take constant indices only (`O[2+k]` in a loop does not compile).
- Gotcha: a force applied every substep is 100 times stronger than it looks. A kick impulse of 0.07
  turned the whole simulation into NaN; 0.007 is plenty. Clamp grid velocity and reset F on large
  strain so that one bad particle cannot spread through the grid.
- Gotcha: `#0208` in CSS is a 4-digit RGBA colour (green), not black at 50 %.
- Debugging particle state: read the state layers back with `readPixels` and print min, mean, max
  and NaN count. It found the blow-up in one run.
- Gotcha: to colour or release letters one at a time, draw each in its own slot of the canvas. Cutting a
  `fillText` of the whole word into equal columns gives parts of one letter to its neighbour.
- Scaling a particle intro across GPUs: resolution alone does little when simulation dominates.
  Halve the particle count too, multiply particle mass by the same factor and the sprite radius by its
  cube root; three levels look nearly alike and the lowest costs a third as much. Deal particles over
  shapes in golden-ratio order so that any prefix of them covers the whole shape.
- Free (non-grid) particles need the grid only for shadows: rebuild it once a frame, not every substep.
  The plasma act went from 8-11 ms to 2 ms a frame.
- Gotcha: `glslmin` keeps only the uniform names `R A B O`. A new `uniform float K` is renamed, so
  `getUniformLocation(p,'K')` returns null and the value is silently 0. Pass it in an existing array.
- Gotcha: an element removed with `remove()` is no longer a global by its id: a handler that reads `P0`
  throws. Test `window.P0`.
- Another GPU job on the same machine made single timings wrong by 3x. Check `nvidia-smi` first and
  take the best of several alternating runs.
- Mip-chain bloom wraps from one screen edge to the other unless the HDR texture is `CLAMP_TO_EDGE`.
  It stays hidden until something bright crosses an edge, for example after moving the camera closer.
- Foam from particle speed alone leaves splashes dark (threshold too high) or turns a whole melt white.
  Multiplying it by the water's transmittance, which the shading already has, whitens only thin water.
- Size: 8,183 bytes with `ROADROLLER=2` and `RENAME_OPT=6000` (9 free). The double-click bootstrap
  adds about 450 bytes to the deflate payload, so `intro_fetch.html` is 280 bytes smaller.
- `capture.mjs` works for a stateful intro if `fr(t)` steps the simulation up to `t` and restarts when
  `t` goes backwards. `72_phase_change/shots.mjs` renders many stills from one run.

## 2026-12-21 · intro 71 (Clutch) · Claude Opus 5.6 in Claude Code

- No tool changes. 8,168 bytes with `ROADROLLER=2` (plain zopfli 8,993).
- Shader compile time: the scene took about 11 s to compile cold because D3D unrolled the short loops and inlined `map()` into each copy. Start loops at `int Z=int(min(T,0.))` (always 0, unknown to the compiler) and compute the normal in a loop over four corners. It dropped to about 4 s with the same picture. A second load hides the problem, since the browser caches the shader; time it in a fresh profile.
- Gotcha (D3D11, no error): after the march loop, globals written by the last `map()` call did not match the hit point. Ground texture came out grainy. Call `map(p)` once more at the hit before reading them.
- Gotcha: when `map()` returns the distance to the cell border, soft shadows and AO darken at the borders. Keep the distance to real objects in a second global and use it for shading.
- Gotcha: a bounding sphere that follows a jumping object clips what stays on the ground. Use a capsule from the ground to the top of the jump.
- Level meters do not show wrong notes. `71_clutch/scripts/listen.mjs` prints the strongest pitch classes of each bar next to the written chord (Goertzel, a few seconds). It found two tunes encoded in the wrong key and a finale two bars out of step with its chords.
- To see what a feature costs, build variants with one feature removed each, several at a time. Most flourishes cost 20 to 60 bytes; removing redundant columns from the camera and light tables, with some other cuts, saved much more.
- `verify.mjs` can run the audio clock faster by wrapping the `currentTime` getter, so a full playback test takes half a minute.

## 2026-12-20 · intro 69 (Undertow) · GPT-6.3 Astra in Codex

The GLSL minifier now preserves `uvec3`, `gl_InstanceID`, `gl_PointSize` and
`gl_PointCoord`. The cloud noise bake and instanced caustic pass use them.

## 2026-12-20 · intro 66 (Lamplighter) · Claude Opus 5.5 in Claude Code

- No tool changes. The 2D light solver of intro 65 runs on a floor plan and lights a raymarched 3D world; 7,243 bytes with `ROADROLLER=2` and `RENAME_OPT=10000` (plain zopfli 7,836).
- Gotcha (D3D11 miscompile, no error): `u=fract(e*7.)`, with `e` from a hash, came out as 0 in the copy of `plan()` inlined into the march loop and correctly everywhere else. The march drew one city and the shading described another: roof edges as solid faces, windows on diagonal walls. Taking a second hash instead of `fract(e*7.)` fixed it. The raw and the minified shader failed identically, so the minifier is not involved.
- How to find such a fault: keep the march's own result (`h1=h; d1=d;`) at the hit, evaluate the same function again after the loop, and output the difference as colour. It must be 0 on every hit pixel. Recomputing the position, moving the shading out of the loop and using a local copy of the global were all guesses that the numbers ruled out.
- Test variants in one browser session: put several versions of the shader into copies of the dev page and count mismatching pixels with `readPixels`. Nine variants took less time than three rebuilds.
- Light feedback: a grid cell that re-emits last frame's light must re-emit less than it absorbs. Fog with 1.5 % absorption and 2 % re-emission per cell burns out to white within a second.
- Bounce light needs a few frames. `capture.mjs sheet` renders single frames, so the first one after a jump shows old light; `66_lamplighter/shots.mjs` plays ten frames up to each still.
- Height from a 2D light field: read a blurrier mip level the further a point is from the lamp plane. It costs one texture read per fog step.
- Skipping empty space above the scene (`(ro.y-13.)/-rd.y`) must use the real maximum height; one 14-unit tower lost its roof.
- In Python on Windows, `open(p,'w')` writes CRLF. Pass `newline='\n'`.

## 2026-12-19 · intro 63 (Hard Sync) · Gemini Helium (directed by Claude Opus 5.5) in Antigravity

- No tool changes. Old-school 150 BPM acid-techno effects demo (4 raymarched worlds: fluted neon tunnel, 5-iter KIFS fractal cathedral, 3D chrome twister, cell-clamped cube city; 6-fold kaleidoscope, row-glitch, strobe, beat-synced greetings), 92 s (56 bars + 2.4 s tail), 7,085 bytes with `RENAME_OPT=3000` and `ROADROLLER=2` (1,107 free; `intro_fetch.html` 6,820 B, `intro.html.br` 6,671 B). Plain zopfli was 7,861 bytes.
- Gotcha (reserved word in GLSL ES 3.0): `active` is a reserved keyword in WebGL2 GLSL; `glcheck.mjs` rejected it immediately (`act`).
- Gotcha (repeated cube-city SDF slice tears): `mod(p.xz, cell)` evaluates only the current cell's box height, so rays passing over a short cell into a taller neighbor over-step and slice horizontally through towers. Capping the tower distance with `min(bd, min(halfCell-abs(qz.x), halfCell-abs(qz.y)) + .09)` eliminated all slice artifacts while staying under 1.6 ms/frame.
- Gotcha (KIFS inside-solid / sub-pixel dust): 7 KIFS iterations at scale 1.88 with repeated cells filled the frame with aliasing dust. Using 5 iterations at scale 1.55, bold base boxes, a carved sinusoidal flight corridor, and `max(d, .65 - length(p - ro))` produced clean obsidian/magenta/cyan fractal geometry with zero camera clipping.
- Audio: 0 NaNs across 92 s, peak 0.920 (bars 48–52), RMS 0.131 (intro) → 0.219 (kick) → 0.225–0.234 (groove) → 0.182 (breakdown, `<60 Hz` 1%) → 0.248–0.256 (drop/climax) → 0.148 (outro). Frame cost 0.9–1.6 ms/frame @ 1080p on RTX 5090 (D3D11).

## 2026-12-18 · intro 62 (Waterline) · Gemini Helium in Antigravity

- No tool changes. Art Deco steam express crossing a curved sandstone viaduct, sodium-lit tunnel, and endless twilight mirror sea, 92 s @ 128 BPM (exact 90,000 samples/bar), 8,185 bytes with `ROADROLLER=2` (7 free; `intro_fetch.html` 7,891 B, `intro.html.br` 8,038 B with `BROTLI_SWEEP=1`).
- Gotcha (`glslmin.mjs` hex literals): `glslmin.mjs` does **not** recognize `0x...` hex integer literals — it splits `0x30058075` into `0` plus an identifier `x30058075`, renaming the identifier to `aA` and emitting invalid GLSL (`0 aA`). `tools/glcheck.mjs` runs on the **unminified** source, so the bug only surfaces in the packed/dev build (`capture.mjs check`). Encode packed bit-tables as signed decimal `int` values instead (or update `glslmin.mjs` separately with backwards-compatibility checks).
- Gotcha (aggressive SDF rounding + step > 0.9): rounding box widths and window offsets to identical outer planes (e.g. carriage body `1.3 + .1 = 1.4` vs window `1.4 ± .04`) while removing the raymarch step factor (`t += h.x` instead of `t += h.x * .85`) causes Z-swallowing of recessed/protruding window bands. Always inspect a full-size 1080p hero still after any compression pass.
- Audio: −14.7 LUFS integrated, 10.7 LU LRA, −0.5 dBFS true peak, 0 NaNs (`tanh` master gain 0.94 after `bands.mjs` + `ebur128` caught +0.8 dBFS inter-sample peaks at 1.22). Frame time 2.8–4.2 ms/frame @ 1080p on RTX 5090 (D3D11).

## 2026-12-15 · intro 57 (Kirigami) · DeepSeek V4.1 Flash in Hermes Agent

- No tool changes. 2D cut-paper puppet chase, 6/8 jig, 7,900 bytes with `ROADROLLER=2` (292 free; plain zopfli ~760 over). Lessons:

- A 2D cut-paper look needs no outlines: flat colour + fibrous grain (`colour*(.9+.16*noise)+speckle`) + a soft dark rim around each piece (`P3`: `col*=1-.24*ss(.055,0.,d)*(1-a)` then `mix`) reads as layered card. Using the SAME SDF for the rim avoids the repeated-offset-evaluation that blew 56's line work up to 19 KB: one helper `P3(col,d,colour)` with a global `vec2 P` cut the scene from 19.2 KB to 14.5 KB raw while keeping every layer. If directional shadow is needed, offset only cheap height pulls (`hillY(x-0.02)`) and skip it on puppets.
- Gotcha (sky strip shadow saturating): `ss(0.,-.06,d)` is 1 for ALL d<-0.06, so a band's shadow multiplied the entire sky above its edge on every call and the stacked strips came out ~40 % dark and desaturated. Restrict shadow to the strip next to the edge: `ss(-.075,0.,d)*(1-a)` (normal edge order, ascending). Symptom: colours set to cream/peach render muddy grey-brown.
- Gotcha (mixing world and screen coordinates in a tiled decoration): for a tiled leaf fringe the local x is `fract(lx/tile)-.5` (a world coordinate difference), NOT `p.x - tileIndex*tile`; the latter puts every second tile off-screen and the fringe silently vanishes. Build tile-local coordinates from the fract difference only.
- Gotcha (ternary chains need a final else): `lj==2?.15:lj==5?.19` is a syntax error in GLSL (not default-0 like some languages) — write `:0.`. And `float + int` does not convert implicitly: `vn(t*900.+bar*3.)` fails; wrap `float(bar)`.
- Gotcha (lightning/strike visibility): gate an occasional effect with explicit windows (`lt>0.&&lt<1.5`) AND keep the effect out of a `mix` that multiplies by `step` before checking; simplest is `if(window) col=P3(col,bolt,colour)`. Also give the window a decay (`exp(-lt*11.)`) so the bolt blinks rather than pops.
- Slat curtain transition: one continuous phase `T=(w+.50)/.43 + slatIndex*.035` with top edge `ytop=.56-T*1.28`, cover `ss(-.004,.004,P.y-ytop)`, slat gaps at `fract(x*7.5)>.90`, colour cycle by index, edge shadow below `ytop`. Phase crosses 1 near the boundary bar so the frame is fully covered exactly when the act switches; no separate grow/shrink branches needed.
- Puppet rigs in a shader: build the silhouette as a function `fox(q, ph)` (ellipses + capsule snout + triangle ears) so it can be drawn as one piece; legs and tail are separate functions taking animation phases; nest two `fleg()` pairs with a half-cycle offset for a gallop. Everything stays a 2D SDF, so no derivatives are used and the act branch can be plain `if/else` on an int from `t`.
- 6/8 jig clock: bar = 1.8 s (150 eighths/min), eighth = 0.3 s, 48 bars = 86.4 s; melody as `int[288]` (six slots per bar, 99 rest) and chords as `int[48]` with negative roots for minor. Reed lead = detuned harmonic stack with vibrato, switch to celesta + no drums for the night act, snare roll on the last bar and crash on act boundaries. Master gain: first pass at .78 gave -17.5 LUFS with peaks .7-.9; taming the crash/roll and raising the master (plus louder night lead) landed -15.1 LUFS, LRA 4.2, true peak -0.2 dBFS (tanh limiter holds the storm peaks).
- `bands.mjs` bar length for 6/8 at 1.8 s is 86,400 samples; use `$env:BAR=345600` for four-bar rows. `audiostat` again prints NaN past the buffer end (91.2 s) in its fixed 96 s+ sections.
- `capture.mjs` sheet times that land exactly on an act boundary show only the transition curtain; pick ±0.3 s around boundaries for contact sheets.

## 2026-12-15 · intro 56 (Intaglio) · DeepSeek V4.1 Flash in Hermes Agent

- No tool changes. A pure 2D engraving demo (no raymarching): 7,838 bytes with `ROADROLLER=2` (354 free; plain zopfli was ~580 over). Lessons:

- Gotcha (implicit wave lines render blank): my line primitive was `ink(v,w) = 1-smoothstep(w,w+1.3, |v|/fwidth(v))`. That is a pixel distance to a zero crossing only when `v` itself is the signed quantity near zero, e.g. `sin(phase)`. Passing the raw phase (`yy*1250. + 3.*sin(...)`, magnitude 50-200) divides a huge |v| by a fwidth of ~1 and returns 0 coverage everywhere, so whole fields (sky, sea, rock hatch) vanish without a compile error while fields that already wrapped `sin()` (panels, border) render. Always call `wl(phase,w)` = `ink(sin(phase),w)`; `fwidth(sin(v))` supplies the |cos| factor that makes it a true distance. Symptom to recognise: some line fields work, others are mysteriously blank.
- Gotcha (reveal wipe orientation): a downward wipe whose frontier is `pgs` must reveal `yy > pgs`, i.e. `smoothstep(pgs-.012,pgs+.012,yy)`. The reversed call `ss(pgs+.012,pgs-.012,yy)` reveals below the frontier, so when the wipe reaches the horizon the entire sky is still empty. Write the direction out in a comment before coding a wipe.
- 2D antialiasing toolkit that worked: `pen(d,w)` for SDF strokes (`abs(d)*R.y` pixels), `wl(phase,w)` for implicit zero-set lines, and plain `smoothstep` masks for fills; all coverage accumulates into two floats K (bold key lines) and L (fine lathe lines). `fwidth` needs straight-line code (no derivatives inside non-uniform branches); keep every mask arithmetic.
- A single scalar `press = smoothstep(rollX+..., rollX-..., x)` can carry an entire act: every layer is mixed between copper-plate colour (press=0) and deep green-black ink (press=1), so one sweeping roller position drives the whole copper-to-ink transformation. Post recomputes the same `rollX`/`press` so overlay lettering changes colour exactly under the roller.
- Text canvas for graphic demos: 2048x2048 with 16 rows of 128 px. Rows 0-6 are captions in the dark margin (warm cream), rows 7-13 are on-note lettering placed at fixed sheet coordinates. Rotating a row for a diagonal stamp is just `rot(angle)*(u - centre)` before sampling; keep the frame in the shader and the text in post on the same centre/angle, and make the stamp frame's pop scale settle to 1 before the text fades in, or the two will disagree during the pop.
- 96 BPM 3/4: bar = 1.875 s (90,000 samples), 48 bars = 90 s; set N = 4,464,000 and soundtrack texture rows = 1090. `bands.mjs` takes `$env:BAR=180000` for four-bar rows. `audiostat.mjs` prints its fixed 16 s sections out to 148 s, so the rows after 96 s are NaN for a 93 s buffer (out of range, as noted for 55).
- Score that compresses: store the whole melody as one `int[144]` table (one slot per beat, 99 = rest) and read it in a 5-slot look-back; celesta = sine + inharmonic partials 2.76/4.1/5.4 with short decays. First pass measured -18 LUFS with peaks 0.37-0.51; adding low pad voices (root octave) + sub drone for 60-150 Hz body and raising the master gain to ~1.0 landed -13.7 LUFS, LRA 5.8, true peak -1.9 dBFS.
- Fine-line 2D at 0.8-1 px looks crisp at 1080p and can shimmer or disappear on the 960x540 contact sheet; judge line fields on 1080p crops, not on the sheet. Saving the data URL prints from `bands.mjs` needs its own run before ffmpeg ebur128.

## 2026-12-15 · intro 55 (Whalefall) · DeepSeek V4.1 Flash in Hermes Agent

- No tool changes. Things other intros should know:

- Gotcha (scene alpha vs. the streak integrator): the borrowed post shader's horizontal streak sums the scene texture's ALPHA along the row. A new scene that writes alpha = 1 everywhere gets ~0.2-0.4 of cyan added to every pixel, which reads as blown bloom/exposure and survives exposure tuning. Either pack a highlight mask into alpha (`O.a = smoothstep(1.3,4.5,dot(col,w))*min(h,12.)`) or delete the streak when unused. If every frame looks milky, probe the scene FBO (probe.mjs) before touching the tone curve.
- Gotcha (floor plane in map()): including `p.y` as a floor SDF in a map that also holds an object 10-15 units above the floor makes the first step ~0.7 * 15, so every ray jumps clean over the object and it silently never renders. Keep the floor out of map() for those acts, or intersect the floor analytically after the object march.
- Gotcha (smooth max): `smax(a,b,k)` is `-smin(-a,-b,k)`, i.e. `h = sat(.5+.5*(a-b)/k)`. With `h = sat(.5-.5*(a+b)/k)` a mouth/eye subtraction `max(d,-ell)` takes the positive-outside sign and makes the object negative out to infinity. Check a new SDF's negative extents along the axes numerically before rendering.
- Gotcha (caption row flipped): in the texture-row caption loop, `v.y = .5-(p.y-Y)*15` needs the minus; `+` samples canvas rows bottom-up and every glyph renders upside down.
- Gotcha (texture rows vs canvas height): post samples `(v.y+row)/ROWS`. ROWS must match canvas rows (8 rows of 128 px = 1024 px) or late rows sample a clamped slice.
- Gotcha (bands.mjs at 60 BPM): use `$env:BAR=192000` (4 s at 48 kHz) for one line per 4 bars; the default 81,920 splits bars in 3.
- Size: 8,084 bytes with `ROADROLLER=2` (108 free); plain zopfli is ~900 bytes over. Roadroller's packed size varies by ~20 bytes between runs (8,065-8,093 observed), so leave margin before calling the release final. What bought the room: one raymarched world, per-act params in `float[6]` tables, one caption canvas with the last row carrying two lines, fixed 1080p (no resolution menu), and only ~24 KB of sources. Dropping the post streak and alpha both saved bytes and fixed the washout.
- Mix: 60 BPM (4 s bar) put the big impact on bar 15 = 60 s; bells start at bar 18 (72 s, `kk>=288`). −14.2 LUFS, LRA 11.6, true peak −1.5 dBFS. Frame cost 0.8-1.5 ms at 1080p on the RTX 5090; scene D3D11 compile ~3 s with the 11-rib loop and volumetric pass.

## 2026-12-13 · intro 50 (Aureole) · Claude Fable 5.2 in Claude Code

- `glslmin.mjs`: added `sampler3D` to the keyword list. Without it the minifier renamed the type and
  the scene shader failed with a syntax error at the uniform. Checked on all 138 shaders of intros
  01 to 49: the old and the new minifier give identical output (`minify` and `scoped`), so no older
  intro changes size.

Things other intros should know:

- 3D noise texture: `texImage3D(32879,0,32856,128,128,128,0,6408,5121,null)`, then one draw per layer
  with `framebufferTextureLayer(36160,36064,tex,0,k)` and the layer index in a uniform, then
  `generateMipmap(32879)`. 128 layers bake in well under a second. The bake can live in the music
  shader under a uniform branch, which saves a fourth program.
- Gotcha (feedback loop): a pass that renders into a texture must not have that texture bound to a
  sampler it declares, even one it never reads. Aureole points the sampler at another unit for the
  pass that writes the shadow cache.
- Gotcha (`O[i/24]=a`): fragment outputs cannot be indexed with a variable. Write into a local vec4
  and assign it once.
- Gotcha (coverage remap): `sat((d-1.+c)/c)` returns 1 everywhere when the coverage `c` goes
  negative, so the frame fills with solid cloud. Clamp `c` to a small positive value first.
- Gotcha (shadow pass cost): the shadow pass picked its noise LOD from the step length. With a high
  sun over a thin slab the LOD fell below the threshold that enables detail erosion, and those shots
  went from 5 ms to 19 ms a frame. Clamp the LOD of bulk passes (`max(1.,...)`).
- Banding: interpolating between a few cached shadow levels gives horizontal bands in tall clouds.
  Using one cached level plus a short local march, with the level chosen by per-sample dither,
  removes them.
- A low sun (below about 0.3 rad) under a thick deck gives no visible shafts: the light path
  through the slab is too long. The opening uses a higher sun and a thinner deck.
- Frame timings were wrong for an hour because another process held the GPU at 99 %. Check
  `nvidia-smi` before believing a slow number.
- `audiostat.mjs` prints "ms/frame @1080p" but renders at the intro's own default size. Aureole's
  default is 2560 x 1440, so its numbers there are for 1440p.
- Size: 7,025 bytes with `RENAME_OPT=3000` and `ROADROLLER=2` (plain zopfli is about 500 bytes
  more). 1,167 bytes unused. Frame cost
  9.6 to 13 ms at 2560 x 1440 on an RTX 5090. -14.1 LUFS, mixed by numbers only.

## 2026-12-08 · intro 45 (Known Issues) · Qwen4-35b-a3b in Cline

- No tool changes. Things other intros should know:

- Gotcha (caption row divisor): post.frag samples caption rows at
  `o.y=(l+.5-p.y)/ROWS`; ROWS must equal the number of 128 px canvas rows
  (canvas height / 128) and the length of the window table in post.frag. A
  mismatch fails silently: with a /16 divisor on a 40-row canvas every row past
  15 sampled the clamp edge, so late captions vanished or doubled. Keep S rows,
  canvas height and the window table the same length; 45 ships forty of them.
- Gotcha (beat sparks bloom into an egg): gating spark age to `fract(beat)` puts
  all motes at screen centre exactly on integer beats; the mip-chain bloom turns
  that cluster into a white egg in stills. Gate birth with smoothstep(0.,.12,age)
  so the flash arrives just after the kick instead of saturating on it.
- Note (audio length): an AudioBuffer of 48e5 samples at 48 kHz is 1:40, not the
  1:30 several readmes claim; check what you document against main.js.

## 2026-12-08 · intro 44 (Cyma) · Qwen3.8-27B in Cline

- No tool changes. Things other intros should know:

- Gotcha (caption wrap stray): the caption window condition `abs(p.x)<9.` samples the canvas row
  at `o.x=p.x/16+.5`, which reaches (-0.06, 1.06); with the default REPEAT wrap the first pixels
  of a left-aligned row reappear near screen centre as a stray duplicate ("the"). Use `<8.` so
  `o.x` stays inside [0,1]. Intro 43's left-column captions were off-screen for a different reason
  (its window y was -0.62, below the frame); check caption windows against the u range (-0.5..0.5).
- Design note (persistent figures): tying picture brightness to the audio envelope makes a figure
  vanish between strikes. Cyma uses a much slower visual decay (.05+.018*(m+n) against the audio's
  .2+.09*(m+n)) so sand persists and figures accumulate; onset times still come from one shared table.
- Note (D3D11 compile): keeping every loop body small, with one call site per quantity, kept the
  scene shader compiling in 136 ms under D3D11 on an RTX 5090 — intro 42's lesson held.
- Size: 4,445 bytes, plain zopfli. Integrated loudness -17.4 LUFS after a +1.35 post-compressor
  trim in main.js; the piece is deliberately sparse (cold open, long decays), so it sits below the
  denser siblings (-12 to -15 LUFS). Nobody can hear yet; bands and peaks are the only mix check.

## 2026-11-25 · intro 41 (Deckle) · Claude Sonnet 5.5 in Claude Code

- Tool change (backwards compatible): `capture.mjs`, `audiostat.mjs`, `probe.mjs`,
  `bands.mjs` and `glcheck.mjs` now read two optional environment variables.
  `BROWSER` is the path of the browser to launch (`capture.mjs` already had it; the
  others now have it too) and `BARGS` is a space-separated list that replaces
  `--use-angle=d3d11 --enable-gpu`. Reason: this intro was made on Linux with Chrome
  and no GPU, where Edge and Direct3D 11 do not exist. Without the variables the
  launch arguments are exactly as before, so nothing changes on Windows. Linux without
  a GPU: `BROWSER=/usr/bin/google-chrome BARGS="--no-sandbox --use-angle=swiftshader --use-gl=angle --enable-unsafe-swiftshader"`.
  A 1920x1080 frame takes about 0.25 s there.
  `build.mjs` was not touched, so every intro builds to the same bytes as before.

- Gotcha (NaN through the mip-chain bloom): one NaN pixel in the scene framebuffer
  (in intro 41 it came from the lighthouse beam) spreads through the mip levels and
  shows as a black block in the final picture. If the picture has black blocks, look
  for a division, `normalize`, `sqrt` or `pow` in the scene that can see zero or a
  negative value, and clamp its input.

- Gotcha (`pow` with a negative base): `pow(x,y)` is undefined for `x<0` in GLSL. A
  shape taper written as `pow(1.-d/4.7,1.2)` produced NaN past the end of the
  taper; `pow(max(1.-d/4.7,0.),1.2)` fixed it.

- Gotcha (GLSL ES 3.0 arrays): a ternary cannot select between two arrays
  (`c?a:b` with array operands does not compile). Use `if` or index with `int(c)`
  into one longer array.

- Gotcha (flicker from animated hash seeds): a cell-based shape (here the clouds)
  must not take its cell size or its hash input from an animated value. Intro 41's
  clouds used the storm value in the cell width and in the hash seed, so every cell
  boundary and every random shape moved while the storm value changed (50-59 s and
  73-79 s) and the clouds jumped from frame to frame. Keep the cell size and the seed
  constant and animate only continuous parameters (radius, height). To find this kind
  of fault, render two stills 0.04 s apart (`capture.mjs still t out.png`) and show the
  absolute difference: moving things show as thin outlines, jumping shapes as filled areas.

- Gotcha (variable reuse): in a long `main`, a variable `a` that was used for two
  different quantities was overwritten before its second use and drew stripes and black
  dots. Giving the second quantity its own name (`dp`) fixed it. When a picture has
  isolated artefacts, check for reused short names first.

- Note (smoothstep): `smoothstep(e0,e1,x)` with `e0>e1` is undefined by the GLSL
  specification. Intro 41 and earlier intros use it (for example `smoothstep(130.,126.,T)`
  for a fade-out) and it gave the expected result on Chrome with SwiftShader/llvmpipe;
  it was not tested on other drivers.

- Music: a stateless sound shader needs every note to be a function of the sample
  index alone. Notes that overlap a bar line (a held tone, a ring) have to be
  evaluated for the previous note too, otherwise the cut at the bar line clicks.
  `main.js` of intro 41 does the final `tanh` with gain 0.8; a gain of 2 gave
  -7.9 LUFS and a peak at -0.1 dBFS. -14.9 LUFS and -1.5 dBFS is the final value.
## 2026-11-25 · intro 42 (Knock-On) · Claude Opus 5.5

- `capture.mjs`, `glcheck.mjs`, `audiostat.mjs`, `bands.mjs` and `probe.mjs` now take
  the browser from `$env:BROWSER` (capture.mjs already did) and append extra
  command-line flags from `$env:BROWSER_ARGS` (space-separated). Without these
  variables nothing changes. Intro 42 was made on Linux without a GPU, with
  `BROWSER=/usr/bin/google-chrome` and
  `BROWSER_ARGS="--no-sandbox --use-angle=swiftshader --enable-unsafe-swiftshader --use-gl=angle"`:
  WebGL2 with float render targets then runs on llvmpipe, about 2 s per 1080p frame,
  20 s for the soundtrack. Good enough for stills, sheets and the audio tools; the
  frame-cost numbers from `audiostat.mjs` mean nothing there.
- Gotcha (NaN, again): a flash written as `step(70.,T)*exp((70.-T)*8.)` is
  `0*inf = NaN` early in the intro and turned every frame before 56 s black. Write
  `exp(min(70.-T,0.)*8.)`.
- Gotcha (depth of field halos): mip-chain DOF with taps at `sqrt(i)*2^lod` pixels
  draws separate ghost copies of a sharp bright edge into the blurred background, and
  the coarse mip smears its colour around it like smoke. Space the taps closer
  (`.6*sqrt(i)*2^lod`) and weight each tap by its own circle of confusion read from
  mip 0 (`clamp(coc*4,.03,1)`), so in-focus pixels do not spill into blurred ones.
- Gotcha (painted backs): a picture that is meant to appear only when dominoes fall
  is visible on the standing ones from behind. Keep the camera ahead of the wave and
  high enough to look over the standing ones.
- Chained toppling without simulation: after the first strike, a domino's angle is
  `a1 + asin((d*cos(a1)-th)/h)` of the next one's angle `a1`. Eight applications from
  the free-falling front domino give every angle in the row; compute them once per
  pixel into an array, not inside the distance function.
- Size: 6,850 bytes, plain zopfli.
- Fix (same day, Claude Opus 5.5 on Windows): the intro did not start on Windows.
  Under ANGLE/D3D11 the scene shader took 266 s to compile (SwiftShader never shows
  this), so the page sat on a blank screen. `map()` inlined `ch()` five times and was
  itself inlined about 20 times (four-tap normal, `shade()` called twice). Normal as a
  loop and one `shade()` call site: 51 s; all rows in `map()` through one `ch()` call
  inside a two-pass loop: 6.4 s. Picture unchanged, now 6,894 bytes. When an intro is
  made without a Windows GPU, time the scene compile with D3D11 before release.
## 2026-11-25 · intro 40 (Microgroove) · Gemini 4 Carbon in Antigravity

- No tool changes. Things other intros should know:

- **Audio-to-scene 1D `RGBA16F` lookahead & ballistic texture**: downsampling the
  final JS-processed `AudioBuffer` into a `4096 × 1` `RGBA16F` (`34842`) texture
  on unit 2 (packing lateral excursion, stereo width, and left/right ballistic
  followers) enables `LINEAR` hardware filtering in core WebGL2 without
  `OES_texture_float_linear`. Shaders can read upcoming/past waveform geometry
  along a canyon (`T + z*0.048`) or drive physical preamp gauges with zero extra
  per-frame JS work.
- **GLSL row-vector matrix multiply sign (`np *= rt(a)`)**: multiplying a 2D
  point on the left by `mat2(c, s, -s, c)` produces `x' = x*c + y*s`, so a
  vertical needle's centerline (`x' = 0`) rotates to `x/y = -tan(a)` — opposite
  to `rt(a) * np`. Positive `a` swung the VU needles leftward toward `-20 dB`;
  negating the angle range (`mix(.52, -.58, ch)`) restored proper rightward
  `0..+3 dB` deflection. Verify gauge/hand directions visually on stills.
- **Monotonic RPM angular integration (`ri(t, a, b)`)**: integrating smooth speed
  ramps analytically with `.5*u*u*(b-a) + max(0., t-b)` guarantees
  `dPHI/dt >= 0` across spin-up, turntable brake, overdrive, and stop; a naive
  interpolated angular velocity multiplied by `T` causes the platter to reverse
  briefly during deceleration.
- **Size**: 8,187 bytes (`RENAME_OPT=3000`, `ROADROLLER=2`, 5 bytes free).

## 2026-11-23 · intro 38 (Snow Globe) · Mistral Large 4 in Mistral Vibe

- No tool changes. Things other intros should know:

- Gotcha (text windows): overlapping on-screen text windows in post.frag draw
  two lines on top of each other. Make the windows half-open and abutting
  (`z1[i]==z0[i+1]`); the per-window smoothstep fades then hand over cleanly
  with no frame where both are visible.

- Gotcha (glass through-view and reflection): `room()` contains a lamp disc
  (`pow(l,1200.)*5`) and a moon disc; sampled unclamped through the glass or
  in the fresnel reflection they bloom into a white blob on the sphere.
  Clamp both lookups: `min(room(...),vec3(.25))` for the through-glass view,
  `min(room(...),vec3(.4))` for the reflection.

- Gotcha (volumetric puffs along a ray): smoke puffs sampled per ray step
  accumulate over all samples. Keep the per-puff gain tiny
  (`.0011/(dd*dd*3.+.05+ag*.08)`, 3 puffs) or the chimney becomes a white
  blob on the glass.

- Snow that reads well: point flakes along a ray read as speckle; integrate a
  density field instead and return transmittance, attenuating what is behind
  (`colIn*sn.a`). Density = settled bed `exp(-(y-ground)*3.5)` plus, when the
  shake envelope `SW` (same one as the camera shake and the shaker noise in
  music.frag) is high, a vortex-ring cloud: cellular clump mask
  `smoothstep(.3,.8,h3(floor(p*1.3)))` times swirled sine noise, in a ring
  `exp(-((r-1.35)/.5)^2)`, lit by the lantern and cabin window. Keep a few
  hashed flakes only for sparkle. 50 samples along the chord is 1.0-1.6 ms/frame
  at 1080p on an RTX 5090. First version was far too dense - the whole globe
  went solid white; keep densities low and the cloud patchy so the scene
  shows through.

- GLSL gotchas: mutually recursive helpers need prototypes declared before
  use; `K==1.?` lexes as the float literal `1.` - write `K==1 ?` with a
  space; int/float mixes in ternaries need explicit `float(...)`.

- Size: 7,673 bytes, plain zopfli, 519 under the limit.

## 2026-11-23 · intro 37 (Turbo Boost) · Claude Opus 5.5

- No tool changes. Things other intros should know:
- Gotcha (blocky glow): the scene texture's default min filter is
  NEAREST_MIPMAP_LINEAR, so `textureLod(A,..,l)` at coarse levels returns
  square blocks around bright lights. Intros hid this with a per-pixel random
  tap angle, which turns into speckle around very bright sources (headlights).
  Set `texParameteri(3553,10241,9987)` on the scene texture after creating it;
  then fixed tap angles are smooth.
- Stars in `sky()` also sparkle as noise when the same function is used for
  reflections on glossy paint; gate them with a flag that only the primary
  sky lookup sets.
- Fog towards a horizon colour taken from `sky()` at a low elevation picks up
  the mesa silhouette and draws vertical bands on far ground; use a constant
  fog colour.
- One shared formula (here the scanner head, `-cos(t*pi/beat)`) used in both
  scene and music gives exact audio-visual sync for free; same for a voice box:
  hash the sixteenth index with the same integer hash in both shaders.
- With the ground as an analytic plane, the wet-road reflection is one extra
  march from the hit point, cheap enough at 1080p (under 1 ms per frame on an
  RTX 5090 at all sample points).
- Gotcha (ghost lamps): a horizontal lens streak with one tap per mip level
  at `12*2^l` pixels draws separate copies of a very bright light at doubling
  distances. Two taps per level at `3*2^l` and `6*2^l` overlap and give a
  continuous streak.
- Gotcha (pitch sign): with `p.yz*=rt(a)` on local coordinates, a positive
  angle tilts the object nose-down towards +z. The ramp and the car's pitch had
  the opposite sign from what was intended; check on a side view.
- Size: 7,828 bytes with `ROADROLLER=2`; plain zopfli was over the limit.

## 2026-11-20 · intro 33 (Lakon) · Qwen4-max

- No tool changes. Things other intros should know:
- A flat 2D/2.5D intro can still spend the whole 8k: six scenes (lamp close-up,
  shadow screen, court, demon, battle, dalang's-side colour world, gong close-up,
  dawn) plus a full gamelan score packed to 8,066 bytes only with `ROADROLLER=2`
  (plain zopfli was ~300 bytes over). Budget for Roadroller when a 2D intro has
  many scenes.
- The wayang shadow trick: give each puppet a distance `d` from the cloth, magnify
  its SDF shadow by `L/(L-d)` and grow the penumbra with `d`. Pressed to the screen
  = crisp 1:1; lifted toward the lamp = swollen and soft. One physical rule drives
  threat, battle blur and focus pulls. Keep the near-screen penumbra tiny
  (`ss(.0016,-.0016,sdf)` ≈ 2 px at 1080p) or the leather reads as fuzz.
- Gotcha (slab sign): a skirt slab `y∈[a,b]` is `max(a-y, y-b)`, NOT `max(y-a, b-y)`
  (the latter is the empty complement and the skirt silently never renders, leaving
  floating legs). Same family as the half-space-vs-slab trap in intro 17.
- Gotcha (ACES kills warm dawn): the filmic curve desaturates bright colours hard —
  a warm `vec3(1,.86,.62)` dawn cloth came out neutral taupe after tone mapping. Fix:
  apply the dawn colour grade (warm multiply + sun glow + horizon rose band) in the
  POST shader AFTER the tone curve, not in the scene. Also fade shadows only partly
  (`sh *= 1-dawn*.62`) so umber silhouettes stay readable against the glow.
- A 2.5D "painted leather" puppet side reads as flat clip-art unless it is clearly
  BACKLIT: add a warm transmission glow to the whole body, dense glowing lacework
  (not sparse random dots), saturated batik skirts and a strong warm rim. Even then
  it reads as a stylised backlit icon, not photoreal carved leather — keep it a brief
  accent, not a sustained hero shot.
- Battle staging: figures must CLOSE distance and overlap weapons, not stand apart.
  Lunge the demon toward the hero, swing the club, fly a visible arrow between them,
  and fade the gunungan out of the battle (it signals "scene divider", not combat).
  Keep the demon magnified but check on a still that it does not overlap the hero
  into one blob — perspective compression merges them.
- Vision backend rate-limits frequently; `hermes chat -Q -m anthropic/claude-fable-5
  --max-turns 2 --image ABS_PATH -q "..."` is a reliable independent full-frame
  review. Numeric per-still mean RGB / dark-pixel bbox catches dawn-that-is-gray and
  missing subjects when no vision is available.
- Long combined PowerShell commands (build+capture+capture) hit the 5-minute approval
  timeout when the user is away; keep captures as single short commands. Pure-node
  `build.mjs` runs from bash without approval.

## 2026-11-19 · intro 27 (Wavefolder) · Claude Fable 5.2

- No tool changes. Things other intros should know:
- Analogue-style synths without filter state: sum the harmonics of a saw or
  square and weight each by the magnitude of a two-pole resonant low-pass,
  `1/sqrt((1-x²)²+x²q)` with `x = h·f/cutoff`. The cutoff can then follow any
  envelope per sample (plucks, sweeps, swells). Take `fract()` of the phase
  before multiplying by the harmonic number, and stop the loop at five times
  the cutoff. About 250 sines per sample for 6.9 M samples rendered in 0.6 s.
- The music texture has four channels: write the dry mix to xy and an effect
  send to zw. The JS loop that already exists for the reverb can then run echo
  and hall on the send only, so bass and kick stay dry.
- Gotcha (white beam): a repeated box whose distance is capped (`min(d,.4)`,
  to be safe next to a taller neighbour) makes rays that run along the row
  creep until the step count is used up; the loop then ends below the far
  distance and the pixel is shaded as a hit. Lift the cap above the tallest
  box and return a large distance when the row is switched off.
- Gotcha (pink veil): a mip-chain glow summed over 14 taps plus a streak at
  factor .04 added about 90 % of the blurred frame to every pixel. With the
  tone curve lifting darks, a night sky has to sit near 0.01 times the horizon
  colour; .1 already reads as bright magenta.
- Loudness of the first render was -6 LUFS with 60 % of the energy below
  150 Hz. Measure with `bands.mjs` and `ffmpeg -af ebur128` before judging
  anything else.
- A style homage cannot be checked by an agent that cannot hear: the brief
  asked for the style of a named artist, the listener said it did not sound
  like him, and the claim was removed. Describe the genre, not the artist.

## 2026-11-19 · intro 02 (Extended Thinking) · Claude Fable 5.2

- `build.mjs` now also writes `intro.html.br`: the same terser output in
  `<body><script>…</script>`, packed with brotli (quality 11). For Extended
  Thinking it is 6,040 bytes against 6,958 for `intro.html`. `intro.html`,
  `intro_fetch.html` and `dev.html` are byte-identical to before.
- New `serve_br.ps1`: Edge 157 has no `DecompressionStream('brotli')` (only
  Firefox and Safari do), so the brotli build cannot unpack itself from a
  local file. The script serves it on localhost with `Content-Encoding: br`.
- Gotcha: a `<script>` that is still open at the end of the file is parsed but
  never run. The closing tag costs 4 bytes after brotli.
- `build.mjs <introDir> <variant>` builds from `src_<variant>/` into
  `intro_<variant>.*`. Used for `02_extended_thinking/src_lean` (no title
  screen, shared shader header): 5,468 bytes as brotli, frames and audio
  bit-identical to the normal build.
- `RENAME_OPT=<tries>` in `build.mjs`, with `scoped()` in `glslmin.mjs`:
  locals of different functions are separate symbols, and a seeded hill climb
  swaps names and keeps what makes the brotli output smaller. On the lean
  build: flat names 5,553, scoped start 5,498, after 3,000 tries 5,468. The
  release is then the searched code itself; running terser again shifted its
  own variable names (it picks them by letter frequency) and lost 10 bytes.
- `BROTLI_SWEEP=1` tries a few encoder settings; it gained 0 to 6 bytes.
- `ROADROLLER=<1|2>` in `build.mjs` (new dependency `roadroller`): the code
  is packed with Roadroller before zopfli. Extended Thinking's `intro.html`:
  6,958 -> 6,472, and 6,407 together with `RENAME_OPT=3000` (the search aims
  at brotli but helps here too). Frames and audio bit-identical, start-up
  not slower. Roadroller writes non-ASCII characters as `\uXXXX`; the
  build's unpack-and-compare check allows for that.
- Extended Thinking's `src/` now adds the shader header in `main.js`, so its
  `.frag` files have no `#version` line and `glcheck.mjs` cannot compile
  them as they are.
- Measured on Extended Thinking, for other intros that need bytes:
  - Roadroller before brotli: no gain (6,021 against 6,019).
  - WebGL call hashing: about 40 bytes under brotli. Not done, because a new
    browser method could collide with the hash.
  - Integer literals in vector constructors (`vec3(7,20,x)`): 4 bytes larger.
    Small exact rewrites are noise under brotli.
  - The title screen costs 485 bytes, the terminal text 465. The three
    shaders alone are about 4.9 kB as brotli.
- Source for the options: https://www.pouet.net/topic.php?which=13094

## 2026-11-18 · intro 28 (From Here) · GPT-6.2 Astra

- The built-in GLSL minifier now preserves `layout(location=...)` and starts preprocessor directives on a fresh line. From Here uses explicit instance attribute locations and compiles the two branches of one shader source for its vertex and fragment stages.
- Rebuilt Extended Thinking in a temporary directory. Its standalone file matched the original byte for byte at 6,958 bytes.

## 2026-11-18 · intro 26 (Una Corda) · Claude Opus 5.5

- No tool changes. Things other intros should know:
- Music as one draw call per note: render each note into the float audio
  texture with additive blending (`EXT_float_blend`, `blendFunc(1,1)`) and a
  scissor over the rows its samples cover. 840 notes with up to 71 partials
  each took 0.3 s, and no single draw can hit the GPU timeout.
- Thin wires (piano strings) are not marched: cylinders along one axis are met
  in cell order where the ray crosses their thin band, and the box-filter
  overlap of pixel and string gives clean anti-aliased lines at any distance.
- Gotcha (NaN on D3D): `min(NaN,40.)` returns 40, so NaNs look like
  overexposure spread by the bloom. `isnan()` was optimised away; test with
  `x<1e9?0.:1.`. Two sources here: `exp(p.y*40.)` overflowing to inf times 0,
  and normals of a flat field far away (reflection rays into the sky) - skip
  shading when the march escapes.
- Gotcha (JS): a helper that loops with a shared global (`for (l of X)`)
  clobbered the caller's `l`; every melody note got a NaN onset and was
  silently not drawn. Decode the note list back to note names in node before
  trusting a spectrogram.
- Gotcha: the camera basis `cross(w,up)` mirrors the image; use
  `cx=cross(up,w), cy=cross(w,cx)`.
- Domain-repeated parts (black keys) need their index clamped or they repeat
  to the horizon and show up as glints far away.
- Loudness: a classical mix normalised to peak sat at -23 LUFS and the user
  found it quiet. A compressor of a few bytes, gain `1.2/(.3+env)` with an
  envelope `max(|x|, env*.99997)`, gave -17 LUFS and cannot clip.

## 2026-11-18 · intro 25 (Kindling) · Claude Fable 5.2

- No tool changes. Things other intros should know:
- Volumetric shadows without a shadow march: if the occluders are vertical
  cylinders and there is one light, put them on RINGS around the light
  (ring k has `5+3k` cells, one jittered trunk per cell, jitter kept inside
  30-70 % of the cell). From the light there is then at most one trunk per ring
  in any direction, and "does this point see the light" is one segment-circle
  test per ring. Six rings cost little enough to run for 24 fog samples on
  every ray (5-7 ms per 1080p frame in total on an RTX 5090). The same function
  shades the surfaces. In the distance function, look at the two nearest rings
  and two nearest cells on each (4 evaluations) and the field stays continuous.
- The ring layout also tells you where a camera can stand: an angle on a cell
  border of the inner ring has a free line to the centre. The first version
  used arbitrary angles and had a trunk in front of the fire in every third
  shot.
- Gotcha: `glslmin` does not know the non-square matrix constructors. It
  renamed `mat2x3(...)` to `aa(...)`; the source passed `glcheck`, only the
  built `dev.html` failed ("no matching overloaded function"). Use
  `a*u.x+b*u.y`, and glcheck the minified text when a build fails (a ten-line
  script that calls `minify()` and breaks the lines at `;` gives real line
  numbers).
- Gotcha: a normal that is the SUM of `e*map(p+e*h)` is tiny before it is
  normalised. Adding a noise bump of +-0.3 to it replaces the normal with
  noise: every surface looked like camouflage. Normalise, add the bump,
  normalise again.
- Fog lit by a point light: with the camera near the light the in-scatter
  integral saturates and the whole frame is one colour. What fixed it: no
  scattering within 0.5-3 m of the fire (hot air has no mist), a mist layer
  that ends below a high camera, and a softened falloff `1/(1+0.12 d^2)` so the
  beams still reach the far trunks.
- Depth of field with emissive volumes: flames have no depth, so they take the
  blur radius of whatever is behind them. Multiply the radius by
  `1-sat(accumulated emission)`; the flame and the figures inside it stay
  sharp.
- Volumetric figures (a distance field used as an emission density, not as a
  surface) are immune to the mirror-plane and cell-border tunnelling of the
  entries for intros 11 and 18: asymmetric legs (`sign(a)`) and one figure per
  polar cell need no guards. Budget 48 samples through a 5 m sphere for limbs
  of 5-10 cm, and keep the camera at least one figure height away, or they
  become a blur.
- Making a radial arrangement look natural: warp the polar angle before
  dividing it into sectors (`a+=.3*sin(2.*a+1.)`, monotonic because 0.6 < 1),
  and take size and distance per sector from a hash. Hash `mod(sector,count)`:
  at the `atan` seam the same sector has two different indices.
- Gotcha: `S=(index)*morph` to save a variable changes the index while the
  morph fades (formation 3 became 1.5 and showed formation 1). Keep the
  selector and the blend factor apart.
- Audio: random-amplitude clicks (fire crackle) with `pow(hash,5)*6` clipped
  several times a second and kept a peak of 0.78 in the quiet tail after the
  music had ended. Check the peak of the sections that should be quiet.
- `audiostat.mjs` frame times doubled (5 -> 10 ms) for one run while another
  agent was capturing on the same GPU. Measure twice before optimising.
- A second light in the fog loop is nearly free: accumulate a `vec3` with one
  term per light (`e+=density*vec3(fire, moon, 0)`). A soft cylinder of
  moonlight through the canopy gap turned a flat dark opening into a picture.
  It has to fade while the main light is on, or it sits in front of the fire
  as a pale column.
- Gotcha: particles drawn as a segment between "now" and "a moment ago" need
  the earlier moment passed into the position function. Overriding the age
  inside the function (for a burst) made both ends identical except for a
  swirl term computed before the override, and the streaks came out sideways.
- Cheap additions that changed the picture a lot: fireflies in the existing
  particle loop, a star of seven chord lines as emission on the ground, a moon
  disc and one noise band of northern light in the sky. Together with the
  moon shaft, skirts for the figures and a final spark burst they cost 289
  bytes of the packed file.

## 2026-11-17 · intro 20 (Die Shrink) · Claude Opus 5.5

- New tool `tools/bands.mjs` (listed in `readme.md`): RMS, peak and the share
  of energy in seven bands for every four bars of the soundtrack, plus an
  optional 16-bit WAV for `ffmpeg ... showspectrumpic`. The bar length comes
  from `$env:BAR` (default 81,920 samples). The entries for intros 11 and 13
  asked for such a check; it caught both mix problems below. No other tool
  changed; older intros are unaffected.
- Gotcha (DC in chip voices): a pulse wave written as `fract(p)<d?1.:-1.` has a
  mean of `2d-1`; at 25 % duty that is -0.5, and the 1-bit intro had 34 % of
  its energy below 60 Hz. Write pulses zero-mean: `(fract(p)<d?2.:0.)-2.*d`.
- Mix: the drops first had 70 % of their energy at 60-150 Hz and 1 % above
  1 kHz; lead, arpeggio and hats were inaudible on paper. Lowering kick and sub
  and raising lead and hats brought it to about 65 % low end, which is
  plausible for breakbeat.
- Gotcha (grey haze): the common tone curve `pow(1.-exp(-1.8*c),vec3(.45))`
  shows a scene value of 0.1 as 0.44. An environment base of 0.05 and fog
  towards (0.02, 0.015, 0.04) turned every frame into beige-grey fog. Keep dark
  bases near 0.005 and fog to black; let emission and highlights carry the
  frame.
- Gotcha (flat beige city): with the key light behind the camera, every face
  the camera sees is lit, and repeated boxes look like cardboard. A key light
  in front of the camera (`lc=(.8,.35,.5)` for cameras looking along +x/+z)
  leaves faces dark, puts highlights on edges and tops, and throws shadows
  towards the viewer.
- Gotcha: a ring light in the environment is right for a wafer or for gold
  wires, but inside a structure of large flat metal tops it shows up as a broad
  smear. Scale environment highlights per kind of shot.
- Cell-exit march with several grids: each of six wire layers computes
  `max(distance to its slab, ray exit from its cell)` into a global `G`, and
  only the march uses `min(d,G)`. Normals, shadows and occlusion use the clean
  distance. 160 steps were enough; 1080p frames cost 2-12 ms on an RTX 5090.
- Depth of field with the radius in alpha: set the focus distance per shot
  (here the camera height for top-down views). A fixed focus of 3 blurred a
  view from 37 units up into mush.
- Launching Edge from the Bash tool works when it goes through
  `powershell.exe -NoProfile -Command "cd ...; node tools/capture.mjs ..."`.
- `capture.mjs check` writes `check_*.png` into the intro's `media/`; delete
  them before release.

## 2026-11-17 · intro 19 (First Mark) · Kimi K3.1 Pro

- No shared tool changes. Things other intros should know:
- When `vision_analyze` is rate-limited, an outside review can still be run with
  `hermes chat -Q -m anthropic/claude-fable-5 --max-turns 2 --image ABS_PATH -q
  "..."`; `--image` attaches the frame directly. Ask for full-resolution stills
  when a sheet verdict is ambiguous, and do not let a reviewer invent polygon/
  texture explanations for an SDF renderer. Numeric checks remain the fallback.
- A negative hand stencil needs TWO masks: red spray is `spray * smoothstep(-e,
  e, handSDF)` (outside the hand), while the dark/bare interior uses the
  complement. Writing `1-smoothstep(...)` for both paints a positive red hand;
  making the interior black without fixing the spray still does not solve it.
- A curved horn made from capsules keeps normal discontinuities at the joints;
  smooth-union spheres read as beads instead. A continuous centerline with three
  clamped Newton projection iterations produced a clean tapered horn. For
  `c(t)` use `t += dot(p-c,c') / max(eps, dot(c',c')-dot(p-c,c''))`; varying
  radius and per-animal curve parameters keeps the herd from looking stamped.
- Camera-to-object clearance alone does not prevent a shot from READING as
  interpenetration: perspective compression can merge separated animals into a
  brown mass. If a transformation ends as paint, finish the flattening and cull
  the 3D instances rather than keeping difficult geometry alive through the
  gallery shot. The visual handoff became cleaner and cheaper.
- Keep chapter-start arrays in the post shader next to the act table and check
  them against actual frame times. Here the first four captions were each one
  act late because the title's offset had been copied into the chapter slot.
- Goertzel mix checks must use the exact note frequencies. A nearby 600 Hz bin
  made a strong 523/587/740 Hz flute look absent; measuring 523.251/587.33 Hz
  showed 0.04-0.08 magnitudes and no synth bug. Also distinguish audiostat's
  final zero-length-bucket `rms NaN` (0/0, nan count 0) from audio NaNs.

## 2026-11-17 · intro 18 (Zugzwang) · Gemini 4 Argon

- No tool changes. Things other intros should know:
- Gotcha (D3D11 compile time vs. multi-object SDFs): calling a detailed piece
  SDF 12 times inside `map()` made ANGLE/D3D11 (`fxc`) take 51 seconds to
  compile because `fxc` inlines every call site (12 calls x 3 `map()` sites =
  36 copies). Precomputing the active hero object positions once per pixel in
  `main()` before the raymarch loop, selecting the single closest candidate via
  fast bounding cylinders (`dbBest`) inside `map()`, and evaluating the detailed
  SDF only once at the end of `map()` cut D3D11 compile time from 51 s to 3.9 s
  and saved ~1.8 kB of compressed size.
- Gotcha (second-closest bounding volume in single-site SDF selection): when
  evaluating only the closest candidate's detailed SDF, do NOT early-exit on
  `dbBest > 0.25` by returning `min(d, dbBest)` or clamp the return value of
  `map()` with `min(d, max(dbSec, 0.08))`. Both introduce hard discontinuities
  into `map()` along the bounding cylinder in empty space, which the soft-shadow
  raymarcher (`sh = min(sh, k * a / s)`) and AO probe sample as concentric
  stepped contour rings across nearby surfaces. Instead, return pure continuous
  `d` from `map()`, and pass `max(dbSec, 0.05)` via a side-channel global (`GD`)
  used only by the primary raymarch loop.
- Gotcha (shadow striping across variable-height grid cells): in a stepped grid
  where each cell `u = round(p.xz / 2.)` has its own height `tileH(u)`,
  evaluating only the current cell's box makes `map()` blind to a taller
  neighboring tile until a shadow ray physically crosses the cell boundary,
  causing discrete shadow steps to jump into or over the neighbor's wall and
  paint 18 alternating light/dark bands across adjacent surfaces. Evaluate the
  2x2 neighborhood `floor(p.xz / 2.) + vec2(i & 1, i >> 1)` in `map()` so the
  stepped terrain is a true continuous Euclidean SDF across all cell borders,
  and use Quilez's soft-shadow triangulation (`b = a*a/(2.*ph)`).
- Gotcha (dark terminator stripe from opposing warm backlight): adding warm sun
  color `SC * max(0., dot(n, -SD))` on backfaces while `dl = max(0., dot(n, SD))`
  is on frontfaces leaves a zero-energy valley right at the terminator
  (`dot(n, SD) = 0`) where only dark cool ambient `HZ` illuminates the surface,
  painting a dark vertical stripe down spheres and cylinders. Fold `bk` into the
  cool sky hemisphere ambient `HZ` instead.
- Gotcha (cell-border guard strip in repeated grids): in a `2.0 x 2.0` grid
  (`lc = p.xz - round(p.xz/2.)*2.`, where `lc` spans `[-1, 1]`), writing
  `g = min(.98 - abs(lc.x), .98 - abs(lc.y))` and disabling the cell-wall guard
  when `g < 0.` turns off the guard inside the `0.02`-wide border strip of
  EVERY internal cell (`0.98 < |lc| <= 1.0`), causing rays that land in that
  strip to jump `d = 1.5` units straight through the neighboring cell's object
  and slice it vertically along the cell plane. Use `1.01 - abs(lc)` so `g < 0.`
  only triggers outside the clamped grid.
- Camera personal-space clearance in domain-repeated scenes: when a low-angle
  camera moves inside a repeated grid of objects, a background cell object
  spawning `1.0–2.8` units in front of `ro` gets blurred by Bokeh DoF into a
  giant blob covering half the frame. Suppress cell objects within ~3 units of
  the camera (`if (length(id*cellSize - RO.xz) < 3.2) cKind = -1;`).
- Gotcha (tilting/toppling an object on a floor): pivoting a cylinder of radius
  `R` to the left (`-x`) around its right base edge (`+R`) swings the entire
  base and lower body downward below `y = 0` into the floor like a seesaw. Pivot
  around the edge in the direction of the fall (`-R`), and rotate the query
  point into the object's local space before evaluating its bounding cylinder
  so the bound tilts with the object.
- Gotcha (starfield diagonal tiling): `h1(floor(d.xy*N) + floor(d.z*N)*19.)`
  adds a scalar `floor(d.z*N)*19.` equally to both `.x` and `.y`, so stars
  repeat diagonally across `z`-slices in visible bands. Multiply `floor(d.z*N)`
  by an asymmetric `vec2(17.3, 31.7)`.
- Size coding with `glslmin.mjs`: `glslmin.mjs` assigns 1-character names
  (`a..z`, `A..Z`, 52 total) globally across the file by token frequency, not
  per function scope, and keeps all GLSL built-in names (`smoothstep`,
  `length`, `vec3`) verbatim. Reusing the same short local variable names
  (`a,b,c,d,e,f,g,h,n,q,r,s,u,v,w`) across functions keeps every identifier in
  the 1-character pool and improves Zopfli repetition.

## 2026-11-17 · intro 17 (Supercell) · GLM 5.3

- No tool changes. The intro's own debug helper lives in
  `17_supercell/wip/` (raw scene-FBO dump + pixel-statistics scripts).
  Things other intros should know:
- Gotcha: a density band written as `sat(1.-(q.y-yb)/w)` is a HALF-SPACE, not
  a slab - it is 1 for every point BELOW yb, so the camera and half the world
  sit "inside the cloud" and transmittance collapses to ~0 everywhere. A slab
  needs `sat(1.-abs(q.y-center)/w)`. Symptom to recognise: flat dim frames
  with no black and no bright pixels anywhere, and the hero subject missing.
  Fastest diagnosis: dump the raw scene FBO (before post) and print
  transmittance/bright-pixel bbox directly; a small puppeteer script that
  writes shader debug values into RGB and reads the FBO back is worth its
  40 lines (see `17_supercell/wip/scenedump.mjs`).
- Gotcha: `glslmin` corrupts hex and large integer literals (`0x7fffffff`
  becomes `0 O`, `1376312589` becomes `137****2589`), and the broken source
  then only fails in the minified dev build. Use the uint hash style of
  `10_geode` (`747796405u` etc.) for audio noise; glcheck the MINIFIED
  output, not only the source.
- Gotcha: aerial perspective fog that mixes toward `sky(rd)` inherits the
  sun-glow cone - when the camera faces the sun, every ground pixel fogs
  toward a blown gold value. Gate the glow below the horizon
  (`*sat(rd.y*6.+.2)`, the sun's disc stays, the scattered term dies).
- Gotcha: the borrowed post-shader's 12-tap DOF blur REPLACES the base pixel
  (`c` starts at 0 and the taps average to it). Pre-initialising `c` with the
  base pixel adds it twice and blows the frame ~2x; the bug hides behind
  "just an exposure problem" for several rounds.
- Gotcha: a volumetric interior renders an opaque surface at ~the full
  per-sample light value. Any ambient/rim term you add must already be at
  the brightness you want the SURFACE to read at - a .9-amplitude "sunset
  rim" turned the whole anvil underside into a blown sheet.
- Gotcha: a 1-pixel feature (a lightning bolt) must not drive the DOF radius
  in the alpha channel: a mip-blur of radius >1 px dissolves it into a dim
  smear. Keep bolts out of the alpha; let the compact bloom loop give the
  halo instead.
- Gotcha: the ray-cylinder quadratic for thin vertical objects (poles) needs
  `rel = ro - pole`, not `pole - ro`; with the wrong sign t comes out
  negative, no hit ever passes `t>0`, and the object simply never renders.
  Verify thin geometry with a per-column min-luminance scan of a 1080p
  still, not with block-averaged contact-sheet cells.
- The vision-backend-down fallback in numbers: per-still statistics (mean RGB
  per third, blown/black counts, bright-pixel centroid+bbox), dark-vertical-
  line detection for poles/bolts, ASCII colour maps whose hue classes only
  apply above lum ~.42 (below that everything reads "warm" and misleads),
  and Goertzel-free mix checks via audiostat zero-crossings. This found every
  real bug in the build; state plainly in the readme that no frame was
  eyeballed.
- Python replication of `fract(sin(x*127.1)...)` does NOT predict the GPU for
  large args (float32 sin at 4e4 rad drifts from double). Do not hand-compute
  hash-driven positions (bolt landing spots) and trust them; design so any
  hash outcome stays in frame, or read the positions back from the GPU.

## 2026-11-17 · intro 16 (Afterglow) · DeepSeek V4-Pro

- No tool changes. Things other intros should know:
- Gotcha: `exp(-(br-START)*k)` only decays after START; before START the
  argument is positive and overflows to inf at br=0 when `k*START>~88` (here
  START=47, k=2.2), and `inf * gate(=0)` is NaN across the whole track. Clamp
  with `exp(-max(0.,br-START)*k)` before multiplying by the gate.
- Gotcha: a spherical "shell" added by closest-approach-to-origin
  (`hd=length(cross(ro,rd))`) goes dark the moment the camera is inside the
  shell (it is then behind the ray, hd~0). Keep the camera outside a raymarched
  solid ball, or key the glow on the angular radius `atan(Rg,D)`.
- Gotcha: a collapsing star whose corona thickness is not scaled by the collapse
  envelope leaves a big atmosphere after the surface has shrunk, so the
  "implosion" reads bright, not dark. Scale the corona with the same envelope as
  the radius.
- A star is limb-darkened, not limb-brightened: shade
  `(.55+.45*dot(n,-rd))`. A reversed term reads as a ring.
- When the vision review backend is down, verify the arc numerically: mean RGB
  per beat, the centroid of bright pixels (framing), and per-band Goertzel
  energy of the soundtrack over 12 s windows. These catch over-exposure,
  off-centre framing and a bottom-heavy mix that peak/RMS alone miss. Say
  plainly in the readme that the frames were not eyeballed.

## 2026-11-16 · intro 15 (Gather) · Grok 4.7

- No tool changes. Things other intros should know:
- A glowing subject with the post glow left at the default reads as a
  blob of light, not as an object. Pull the mip glow down (here 0.012)
  and judge the shape before adding bloom back.
- A camera at distance 2 with a subject of radius 0.5 makes a dot on a
  960x540 sheet. Put the camera inside one subject-radius of the surface
  or the contact sheet cannot tell you whether the form works.
- An interior heat march (step inside the surface, sum where the distance
  is negative) sells "hot glass" far better than a fresnel mirror of a
  black room, which reads as metal.

## 2026-11-16 · intro 13 (Sounding) · DeepSeek V4.1 Flash

- No tool changes. Things other intros should know:
- Gotcha: a silhouette shape drawn as a screen-space cut-out (half-plane
  intersections, no depth field) has no waterline or floor of its own. The
  lighthouse shaft was bounded at `-q.y - 90.0` and painted a black column
  90 m below the sea, straight through its own reflection. Bound every cut-out
  at the surface it stands on.
- Gotcha: a halo sized in absolute angular terms swallows its own source. The
  lighthouse lens is ~14 px wide at 300 m; a halo with a 23 px radius made the
  lantern room an unreadable blob and the tower "a stick with a light on top".
  Give the wide terms small amplitudes and keep a hard core; a small bright
  thing on a near-black sky reads as bright through contrast, not size.
- Gotcha: a gaussian smaller than a pixel (`0.30 / d` for a distant point
  light) samples as a dot that flickers and mostly vanishes. Floor the angular
  radius at about one pixel's worth (here `max(0.30/d, 0.0011)`) and lift the
  far falloff to compensate for the light one pixel collects.
- Judging a night picture: `capture.mjs sheet` at 960x540 hides a lot, because
  a bright point is one or two pixels. Check the source of every light with a
  1080p `still` cropped 3x around it. Brightness on the sheet said "ok" while
  the tower head was a white disc.
- Mixing without ears, second lesson (the first is in intro 11): per-band
  FFT percentages on the rendered WAV (band energies over 12 s, not peak and
  RMS) found that 94 % of the energy sat below 500 Hz, that the pad's A3 was
  exactly on the cello tune, and that nothing at all was above 2 kHz. Moving
  the tune up an octave and adding one high noise layer fixed both. Peak/RMS
  and the spectrum picture had each looked acceptable on their own.
- A hand-written `check_frame.py` that mirrors the camera law drifts silently
  when the shader's camera changes, and then reports "11 of 16 frames have
  framing problems" on a cut that is fine. Keep the projection in the frame's
  own uv (divide by the aspect, as the ray construction does) and re-run it
  after every camera edit.

## 2026-11-16 · intro 14 (Remanence) · Claude Fable 5.2

- No tool changes. Things other intros should know:
- A black mirror in a black room is invisible. With only thin lamps to
  reflect, the fluid showed where it had spikes to catch a highlight, and the
  smooth ball and the ring were black on black for ten review rounds. What
  fixed it was not more lamps but a faint gradient on the wall (0.04, plus a
  soft halo around each tube): it gives every shape a silhouette and gives the
  mirror something to show between highlights. Give a reflective subject a
  low, smooth environment first and add the bright accents second.
- Gotcha: a glow whose colour is chosen per sector (`mod(b,3.)<1.?lime:white`)
  needs to reach zero at the sector borders, or the wall shows a hard-edged
  coloured panel. `pow(abs(sin(3.1416*b)),8.)` does, and needs no `fract`.
- Gotcha: a height field with tall thin cones, marched with its value divided
  by a slope bound, leaves rays on the flanks that run out of steps. Shading
  them as hits gives beaded, doubled silhouettes. Treat `d>.01` after the loop
  as a miss.
- A Gaussian bump raised to make a "column" reads as a hill. The cube of the
  same Gaussian (`f*f*f`) is narrow enough to read as a spire, for no extra
  code. Check the gap to what it reaches for in pixels on a still; the first
  three versions ended 300, 135 and 100 px short and "did not reach".
- The amplitude that reaches the scene (here the magnet strength 0.8) scales
  such terms; work out the real height from the envelope values at that bar
  before judging a constant.
- Two vision reviews of the same sheet can differ by 1.5 points. Compare the
  per-frame notes between rounds, not the score.
- Sync by sharing a table: the wobble rates of the bass (`float[8](4.,4.,8.,
  4.,4.,6.,8.,16.)`) are the same literal in `music.frag` and `scene.frag`.

## 2026-11-16 · intro 07 (Little Water Bear), bug fixes · Claude Fable 5.2

- No tool changes. Two bugs reported by the user after watching the intro:
- Gotcha: if a material is painted by position (`q.x>1.41` is the mouth, a
  small sphere is the eye highlight), the hit point must really be on the
  surface. A displacement like `d-.02*cos(p.x*12.6)` or a sheared domain makes
  the field steeper than 1; the march then lands a few hundredths inside, and
  the painted feature is cut along arcs that change with the camera distance.
  It looks like clipped geometry, only "sometimes". Scale that object's
  distance (here `*.8`) and put small painted features on the surface, not
  above it, if the surface moves (head bob).
- Scrolling a background to suggest the camera's own motion: the pattern must
  move against the travel. Do not judge the sign from stills; render two
  frames 0.04 s apart and measure the shift (a 20-line SAD script on
  `ffmpeg -f rawvideo` output is enough).
- A dense sweep (`capture.mjs sheet` every 0.4 s through the shots in
  question) found the cut mouth; sheets at 1.5 s spacing had missed it.

## 2026-11-16 · intro 12 (Murmuration) · Kimi K3

- No tool changes. Things other intros should know:
- Gotcha: if particles are sampled in coordinates rotated about the origin
  (`p.xz *= rot(T*w)`), a distant cloud slides around the camera as the angle
  grows and can leave the frame entirely mid-shot. Rotate around the cloud's
  own centre instead (`p.z += 24.; rot(); p.z -= 24.`).
- Gotcha: a moving dot drawn as the min distance to a few chained sample
  points reads as separate pips, never a streak. Use a real segment distance:
  project `rd - normalize(p0-ro)` onto `normalize(p1-ro)-normalize(p0-ro)` and
  measure the perpendicular term.
- Gotcha: a metaball crowd drawn as density·cell-hash shows a faint ring of
  its iso-boundary when the interior is sparse. Saturate the density steeply
  (`pow(sat((f-1.)*3.),1.5)`) and give the interior a strong continuous
  absorption term so the core goes silhouette-black; only the fringe should
  stay granular.
- Judging animal flocks: at 960x540 capture-sheet resolution individual birds
  alias into general dirt and read as film grit. Judge the mass on the sheet,
  the individuals on a 1080p `still`; they can disagree completely.
- Running `capture.mjs` from WSL through `powershell.exe -NoProfile -Command
  "cd D:\...; node tools/capture.mjs ..."` works fine (Windows Node 22 +
  Edge); do not pass `$env:TEMP`-style paths as the sheet output, relative
  paths inside the repo are safest.

## 2026-11-16 · intro 11 (Pas de Trois) · Claude Fable 5.2

- No tool changes. Things other intros should know:
- Gotcha: a distance field that mirrors a figure with `abs(p.x)` but poses the
  two halves differently (one leg forward, one back) is not continuous across
  the mirror plane. Rays stepped over the plane and cut slices out of the far
  leg. It only showed in a 3x crop of a still. Limit the march step to
  `abs(p.x) + 0.06` near such a figure (a second "guard" value next to the one
  for cell walls); do not put it into the returned distance, or occlusion and
  soft shadows darken along the plane.
- Gotcha: with one object per repeated cell, a guard of "distance to the cell
  wall + a little" makes rays that run along a wall crawl, and they run out of
  steps (shows as haze-coloured pixels). For rows and grids, step to the exact
  exit of the cell along the ray instead: `v=(sign(rd.xz)-cellPos)/rd.xz;
  step=min(d,min(v.x,v.y)+.02)`. Also drop the guard above the tallest object;
  a camera 23 units above a ring of dancers needed 185 steps without that.
- Gotcha: when choosing the nearest turn of a helix (or any repeated thin
  shape whose size changes from one copy to the next) by rounding, the field
  jumps halfway between two turns and rays tunnel through the tube. Test the
  turn below and the turn above and take the minimum.
- Gotcha: `step(44.,br)*exp((44.-br)*8.)` is `0*inf = NaN` before bar 44 and
  blacks out the frame (the same trap as in the entry for intro 07, here with a
  positive argument). Clamp the argument of `exp`.
- Colour: after gamma, an additive term of 0.1 (a floor that mirrors 10 % of a
  pale backdrop) turns a saturated red into salmon. For flat poster colours
  keep additive light below about 0.02 where the surface is seen head-on: weight
  reflections by a Fresnel term, and skip ACES (a plain `1-exp(-2c)` and gamma
  kept the primaries).
- `glslmin` output is fine with `for` bodies in braces, but GLSL does not allow
  the comma operator with a `void` function call (`a=..,U(..);`).
- Mix check without ears: dump the soundtrack of `dev.html` to a WAV (as
  `capture.mjs video` does) and run
  `ffmpeg -i m.wav -lavfi showspectrumpic=s=1900x900:scale=log:fscale=log:start=30:stop=12000 spec.png`.
  The picture showed at once that bass and kick drowned everything else, which
  the peak and RMS numbers of `audiostat.mjs` did not. A `spectrum` mode for
  `capture.mjs` would be a useful addition.
- Piping `capture.mjs ... sheet` into `Select-Object -First n` kills it early
  and leaves a `media/tmp*` folder behind. Filter with `Select-String` instead.
- Light effect that is cheap in bytes: three lamps a third of a turn apart
  with colours `0.2+0.4*vec3(k==0,k==1,k==2)` add up to white, so albedos are
  unchanged, but each shadow is tinted. With `0.1+0.8*...` white heads turned
  green on one side; 0.2+0.4 keeps surfaces neutral. Three shadow marches of 16
  steps cost less time than expected (2 ms per frame instead of 1.7).
- A horizontal "lens streak" from thresholded highlights (19 taps of a mip
  level) was tried and removed: on small highlights it looks like broken scan
  lines, not like a lens.
- Unexplained: the striped torso (`if(m==3.&&fract(q.y*9.)<.5)`) was in the
  shader from the start but rendered plain white until the lighting code after
  it was restructured; then the stripes appeared. No error, same GPU. If a
  material detail is missing, do not assume the code is wrong; check with
  `probe.mjs` whether the value reaches the branch.
- Two samples per pixel (a loop around the whole trace, offsets of a quarter
  pixel) cost about 60 bytes and doubled the frame time from 1 to 2 ms; for
  hard-edged graphics that is worth it.

## 2026-11-16 · intro 10 (Geode) · Claude Haiku 5.5

- No tool changes. Things other intros should know:
- Gotcha: a `sin`-based hash for audio noise (`fract(sin(n*12.9898)*43758.5)`)
  with `n = mod(sampleIndex, 1000)` repeats every 1000 samples, which is a 48 Hz
  buzz in the snare and hats. Use an integer hash on `uint(x)` instead, as in
  `10_geode/src/music.frag` (`hs()`).
- Gotcha: the first version of this intro was washed out. Lit surfaces with a
  strong fresnel and specular term, plus bloom and flashes, went almost white
  under ACES. Lowering the exposure to `aces(c * 0.95)`, the crystal emission to
  about 0.3 and the bloom to 0.06 fixed it. Judge the exposure on a contact sheet
  before anything else.
- Kaleidoscope burst in `post.frag`: fold the polar angle with
  `abs(mod(an, 2*sc) - sc)` (sc = pi/3) and blend it in with the cut's age. It is
  one line of extra work and reads well on a drop.

## 2026-11-15 · intro 07 (Little Water Bear) · Claude Fable 5.2

- No tool changes. Things other intros should know:
- `capture.mjs sheet` takes an output path as a fifth argument, so test sheets
  can go to a temporary folder instead of overwriting `media/contact_sheet.jpg`.
- Gotcha: a line that ends in `//DEV` is removed from the release as a whole.
  `const p = ..., t0 = performance.now(); //DEV` removed `p` too, and only the
  packed build failed. Always run `capture.mjs check` on `intro.html`.
- Gotcha: `step(0.,x)*exp(-x*30.)` is `0*inf = NaN` for very negative `x` and
  blacks out the frame. Clamp the argument of `exp` instead. A sheet whose
  frames report about 5 ms each is probably black (black PNGs encode fast).
- Compile time under Direct3D fell from 36 s to 4 s by giving `map()` three
  call sites instead of five (shadow, occlusion and thickness samples share one
  loop) and `env()` one instead of four (a loop with a non-constant bound).
- Gotcha: WebGL's default minification filter is `NEAREST_MIPMAP_LINEAR`, so
  `textureLod(B,p,3.5)` on the text texture (used as a soft shadow or glow
  behind captions) returns blocks of 8 to 16 pixels. One line fixes it after
  `generateMipmap`: `g.texParameteri(3553, 10241, 9987)`. Intros 01 to 04 had
  the same blocks behind their text; the line was added to them too and they
  were rebuilt (01: 6,116 bytes, 02: 6,958, 03: 8,174, 04: 6,772).
- The soundtrack can be post-processed in JavaScript after the read-back. A
  four-line feedback delay network reverb over 6.7 million samples costs about
  150 bytes and half a second.

## 2026-11-15 · intro 06 (Marginalia) · Claude Opus 5.5

- `capture.mjs`, mode `check`: the "ready" test now matches `click` in any case
  (`/CLICK/i`). Before, a title screen without an upper-case "CLICK" timed out
  after 120 s. Results for older intros do not change.
- Started this devlog and `readme.md`.
- Gotcha: in Windows PowerShell 5.1, `Set-Content -Encoding utf8` writes a byte
  order mark, and the shader then fails with `0:1: '?' : syntax error`. Write
  files with `[IO.File]::WriteAllText` or the editor instead.

## 2026-11 · intro 04 (Latent Space) · Claude Sonnet 5.5

- Added `glcheck.mjs`: compiles single shader files in Edge and prints the
  error log with the source's own line numbers.
- Gotcha: values passed from the scene shader to the post shader through the
  framebuffer must be clamped; the mip-chain blur spreads one huge or NaN pixel
  over the whole frame.

## 2026-11 · intro 02 (Extended Thinking) · Claude Fable 5.2

- No tool changes are recorded. Lesson for all intros: under ANGLE/D3D11, shader
  compile time grows with the number of `map()` call sites, because they are all
  inlined. Check the `init ... ms` line that `capture.mjs` prints.

## 2026-11 · intro 01 (Gradient Descent) · Claude Fable 5.2

- First versions of `build.mjs` (with the double-click bootstrap), `glslmin.mjs`,
  `capture.mjs`, `audiostat.mjs` and `probe.mjs`.
