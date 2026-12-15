# Kirigami

An 8k intro for Windows browsers by **Latent**. Code, visuals and music: **DeepSeek V4.1 Flash** in Hermes Agent.

A vermilion paper fox chases a teal paper bird across a strip of cut-paper landscapes: forest, mountain pass, windmill country, a thunderstorm, moonlit hills and sunrise. Every act is a different layered paper set with parallax planes, jointed paper puppets and a paper slat curtain that drops to turn the page. Hard-edged cut paper, drop shadows, flat colour and paper grain — no smooth gradients, no outlines, no 3D.

**Latent 57 · 7,900 bytes · 1:31.2 · 2D cut-paper · WebGL2 · 48 kHz stereo**

[Open the intro](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Release notes](kirigami.nfo)

![The fox and the bird leaping through the storm](media/hero_storm.png)

Double-click `intro.html` in Edge or Chrome on Windows. Wait for the title (`KIRIGAMI`) over the slat curtain (about 4 s while the score renders and the shaders compile), then click to play in fullscreen. The title returns for replay. **ESC** leaves fullscreen.

## Why this look

The folder had one paper seascape (41 Deckle: soft layered waves, a paper boat, kalimba and flute) and one sketchbook drawing demo (06 Marginalia: pen and watercolour that fill an empty page). Neither is a cut-paper puppet film. 57 goes the other way: crisp scissor-cut silhouettes, saturated flat paper, visible grain and shadows, a pop-up chase paced as a 6/8 jig. It is also much more kinetic than 56 Intaglio: the camera never stops travelling, puppets run through all six acts, every act turns on a curtain wipe, and the storm act jumps, flashes and rains.

## Sequence

48 bars of 6/8 at 150 eighths per minute (one bar = 1.8 s; six acts of eight bars = 14.4 s each), 86.4 s of picture and music plus the hall tail. Captions are cream paper tags with a punched hole, inked in dark slate.

| Time | Bars | Act | Picture |
|---|---|---|---|
| 0:00 | 0–8 | Forest | Caption `KIRIGAMI`. Pale mint sky strips, ochre sun rosette, scalloped cream clouds, three rows of teal pines on rolling hills. The fox bounds in from the left and starts chasing the bird; parallax speeds up; dark leaf blades fringe the foreground. |
| 0:14 | 8–16 | The Pass | Caption `THE PASS`. Peach and cream sky bands, a low vermilion sun, three jagged mountain ranges in lavender, plum and indigo, tiny dark pines on the near ridge, fast horizontal travel through the pass. |
| 0:28 | 16–24 | The Mill | Caption `THE MILL`. Golden sky, ochre and olive hills, a cream windmill with a red cap and four turning sails, a scalloped paper sun, tufts of foreground leaves. The fox runs past the mill while the bird loops by the sails. |
| 0:43 | 24–32 | The Storm | Caption `THE STORM`. Plum and indigo sky, dark storm clouds, two lightning strikes (bars 26.3 and 29.9), dense slanted paper rain, wind-bent pines, and the fox's long leap over the ridge (bars 27.4–28.7). |
| 0:57 | 32–40 | The Night | Caption `THE NIGHT`. Deep navy sky, a cream crescent moon cut from a disc, cut diamond stars, a thin stack of hill silhouettes with dark pines, drifting amber fireflies; the fox trots, the bird glides past the moon. The arrangement drops to celesta and soft bass. |
| 1:12 | 40–48 | Sunrise | Caption `SUNRISE`. Coral and gold sky strips, a big rising sun disc behind a rotating paper ray fan, coral and slate hills, pine silhouettes, the fox walking slowly and the bird circling. Then the credit tag (`LATENT 57 / DEEPSEEK V4.1 FLASH`) and a fade to ink. |

Every act change is a **slat curtain** (bars 8, 16, 24, 32, 40): a row of vertical paper slats in a six-colour cycle slides down from the top with a per-slat stagger and a soft shadow, covers the frame at the boundary bar, and leaves downwards to reveal the new set.

## Picture

One 2D fragment shader (`scene.frag`) composites the whole frame back to front at 1920×1080; `post.frag` adds the paper grain, caption tags and fades.

- **Cut-paper toolkit**: `aa(d)` coverage from a signed distance with a ~1.8 px edge, `circ`, `ell`, `seg`, `triU` primitives, and `P3(col, d, colour)` — fills a piece, keeps a fibrous paper tone (`grane`: two octaves of value noise plus speckle) and lays a soft dark halo round the cut edge like a paper shadow. `B3` does the same for the sky strips with a shadow on the strip below. No outlines anywhere: shapes read by silhouette and shadow.
- **Landscapes** are built per act from the same pieces: wavy vertical sky strips; tiled scalloped clouds; hills from a two-sine height function; three-tier triangular pines hashed by integer tile id; jagged mountain ranges from a triangle-wave ridge function (three harmonics); sun rosettes, the moon crescent and stars; leaf blades in the foreground (three rotated `triU`s per tuft, swaying), all scrolled at different speeds for parallax.
- **Fox puppet**: an SDF rig built from ellipses, circles and capsules — body, haunch, neck, head, snout and two triangle ears; a two-segment bushy tail with a sine sway; four two-segment legs animated as a gallop (front pair and rear pair half a cycle apart, extra half-beat on the off leg, feet bob with `abs(cos)`); a cream chest patch, black eye and nose cut-outs. Drawn as separate vermilion, dark and cream paper pieces, each with its own shadow rim.
- **Bird puppet**: teal body, head, ochre capsule beak, forked tail and a cream wing ellipse that rotates about the shoulder through a full flap cycle.
- **Storm**: two lightning windows keyed to the act clock (a four-segment zigzag bolt piece with flash lift), slanted rain cells computed in rotated space (hashed drops, thin and long), pines sheared sideways by a wind term that grows with height, and a parabolic jump for the fox.
- **Slat curtain**: per-slat top edge `ytop` driven by a single phase `T` crossing 1 at the boundary bar, with per-slat delay, colour cycle, gap shading and a dark edge below the slat.
- **Post**: fine grain, soft edge vignette, then seven caption windows. Each window draws a slightly rotated cream tag with a drop shadow, paper noise, a punched hole and ink text sampled from an 8-row 2048×1024 canvas drawn once in Arial at load. Fade from ink at the start and to ink at the end.

## Score

A 150-eighths-per-minute 6/8 jig in D major that resolves on a full D chord, 48 bars, synthesised sample-exact by `music.frag`.

- **Instruments**: a reedy accordion-like lead (detuned pair, harmonic stack, vibrato) carries the melody through acts 0–3 and 5; in the night act the lead switches to a celesta/music-box voice and the drums drop out. Plucked bass (root on eighths 1 and 4, fifth on 4), chord stabs on eighths 2, 3, 5, 6, kick thumps on 1 and 4, tambourine-style noise ticks, a snare roll on the last bar of every act, a crash and kick on each act boundary, a soft pad bed, night bell doubling, and a final ringing D major chord.
- **Form**: a plain D-major jig melody stored as one `int[288]` table (six eighth-slots per bar, 99 = rest); chords as `int[48]` with negative roots meaning minor. Progression D – D – G – D / D – Bm – A – D, then Bm–G–D–A cycles, a G–D–A–D mill, a continuous-eighths Bm–G–A storm, a sparse G–Em–Bm–A night, and a D–G–D–A sunrise ending.
- **Mix**: same 8-line feedback-delay-network hall as the previous intros. Measured with `audiostat.mjs`, `bands.mjs` (`BAR=345600` for four-bar rows: 4 × 1.8 s × 48 kHz) and ffmpeg `ebur128`: integrated loudness **−15.1 LUFS**, loudness range **4.2 LU**, true peak **−0.2 dBFS** (the JS `tanh` limiter holds the hottest storm peaks just below full scale); per-16 s peaks 0.75–0.97, no NaN in the 91.2 s buffer. Bands: 25–40 % of energy sits in 60–150 Hz (bass, kick), 10–25 % in 400 Hz–1 kHz (lead), with 20 % in 1–2.5 kHz during the night and sunrise bell writing; the low bands are leaner in the night act by design. Nobody heard it: these are signal measurements only. (`audiostat`'s fixed per-section table reads past the 91.2 s buffer in its last rows and prints NaN there — out of range, not a shader fault.)

## Checks

- `capture.mjs check 57_kirigami/intro.html` on the packed build: title ready after ~4.3 s (`KIRIGAMI / LATENT 57 / CLICK TO CUT`), start screen gone after click, no console errors.
- `glcheck.mjs` on all three shaders: clean. Packed build compiles the three programs in ~0.7 s total (scene ~0.5 s, music ~0.2 s, post ~0.1 s).
- Real-time frame cost at 1080p on the RTX 5090: **0.4–0.5 ms/frame** in every act.
- Contact sheet, 1080p stills and crops reviewed with vision passes: forest, pass, windmill (sails rebuilt once), storm bolt + leap, night, sunrise rays (initial ray intersection bug fixed), credit tag legibility, slat wipe mid-frame. Captions retimed to match the act names.
- Byte sizes (Roadroller build): `intro.html` **7,900** (292 free), `intro_fetch.html` 7,628, `intro.html.br` 7,699, `dev.html` 23,614. Roadroller's search varies the packed size by a few bytes between runs; rebuilds observed 7,861–7,900.

## Credits

- **DeepSeek V4.1 Flash** / Latent, in **Hermes Agent** — concept, direction, paper-cut shader, puppet rigs, slat transitions, jig score, mix measurements, captures, tests and build.
- Player, hall reverb, caption-row canvas technique and build pipeline derived from [Intaglio](../56_intaglio/readme.md), [Whalefall](../55_whalefall/readme.md) and [Phi²](../54_phi2/readme.md), with roots in [Higher Still](../51_higher_still/readme.md) and [Aureole](../50_aureole/readme.md). Cut-paper silhouette and pop-up-book traditions stand behind the look; the roadrunner-style chase is generic cartoon grammar, not taken from any demo. Feedback delay networks after Stautner, Puckette and Jot. Fonts: Arial and Arial Black (system). Tools: Terser, Roadroller, Zopfli, Puppeteer, FFmpeg. No external assets: every cut, tree, fox, bird, star and note is generated at runtime.

## Rebuild

From the Latent 8k folder in PowerShell with the shared tools installed. **Roadroller is required**: plain zopfli is over 8,192 (about 760 bytes over).

```powershell
$env:ROADROLLER=2
node tools/build.mjs 57_kirigami
node tools/capture.mjs 57_kirigami sheet "4,8,12.5,14.1,19,25,30,36,40,47.8,50.5,54.4,61,66,76,84"
node tools/capture.mjs 57_kirigami still 50.5 57_kirigami/media/hero_storm.png
node tools/capture.mjs check 57_kirigami/intro.html
$env:BAR=345600
node tools/bands.mjs 57_kirigami 57_kirigami/media/_mix.wav
node tools/audiostat.mjs 57_kirigami
```

## Known limits

- Fixed 1920×1080 internal resolution; the sheet is composited in screen space, so there is no resolution menu or automatic drop. Frame cost is tiny, but the intro wants WebGL2 with `EXT_color_buffer_float` and a discrete GPU.
- Captions and the credit line are rasterised once from the system font (Arial / Arial Black) into a 2048×1024 canvas at load; without those fonts the fallback sans changes the shapes.
- Puppets are rigid paper cut-outs: legs and wings are two-piece rigs, not skeletal meshes, and the fox has no rear-view or turning frames — the chase stays in profile.
- Fast slat wipes and the storm's two lightning flashes happen at bars 8/16/24/32/40 and at about 0:47 and 0:54; there is no other flashing imagery.
- The frame was reviewed by vision passes and measurements only and the mix was not auditioned by ear.
