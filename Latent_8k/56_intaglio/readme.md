# Intaglio

An 8k intro for Windows browsers by **Latent**. Code, visuals and music: **DeepSeek V4.1 Flash** in Hermes Agent.

A five-thousand-bit note engraves itself on a cream sheet lying on green baize. First the drafting lines and the lathe-work appear in copper, then a lighthouse vignette, the lettering and a red seal; a press roller sweeps across the sheet and turns every copper line into dark green-black ink; finally `SPECIMEN` is stamped across the note and the lights go on in the lighthouse. Everything is 2D — no raymarching, no 3D scene: this one is drawn, engraved and printed.

**Latent 56 · 7,838 bytes · 1:33.05 · 2D print/engraving · WebGL2 · 48 kHz stereo**

[Open the intro](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Release notes](intaglio.nfo)

![The pressed note with the lamp lit and SPECIMEN stamped](media/hero_specimen.png)

Double-click `intro.html` in Edge or Chrome on Windows. Wait for the title (`INTAGLIO`) to appear over the finished copper note (about 4 s while the score renders and the shaders compile), then click to play in fullscreen. The title returns for replay. **ESC** leaves fullscreen.

## Why this look

Most of the folder is 3D ray-marching. Nothing in it — and no prior readme mentions it — uses printed engraving, guilloche lathe-work or a banknote as its art style. So 56 is a pure 2D shader: flat paper, ink and line, built from signed-distance strokes and implicit curve fields with screen-space antialiasing (`fwidth`), and the whole animation is the story of a print being made.

## Sequence

96 BPM, 3/4 waltz time: one bar is 1.875 s, six acts of eight bars (15 s each), 48 bars = 90 s of music plus the hall tail. Time is bar-locked in both picture and score.

| Time | Bars | Act | Picture |
|---|---|---|---|
| 0:00 | 0–8 | I · Drafting | Caption `INTAGLIO`. A blank cream sheet on dark green baize, plate mark embossed round the note area: dashed centre lines, a guide rectangle, the oval guide, corner crop marks draw themselves in pale pencil, a soft inspection light drifts across. |
| 0:15 | 8–16 | II · Lathe-work | Caption `LATHE-WORK`. Double frames, the braided border band and four corner rosettes wipe in from the left; the panels fill from their centres with concentric wavy lathe-work rings, the top and bottom strips with interlaced waves; the empty cartouches are left waiting. |
| 0:30 | 16–24 | III · The Vignette | Caption `THE VIGNETTE`. The oval medallion engraves: sky lines fall from the top with a cloud swirl, the sun spins out as concentric rings and two ray families, sea waves wipe left to right, a cross-hatched headland rises on the left, a tapered lighthouse with stripes, gallery, lantern and door draws upward, two gulls and a sailboat appear. |
| 0:45 | 24–32 | IV · Five Thousand Bits | Caption `FIVE THOUSAND BITS`. The cartouches fill: two spiral medallions, two `56` plaques, `LATENT 56`, the serial `No 000056`, `FIVE THOUSAND BITS / PAYABLE TO THE BEARER ON DEMAND`, the signature `Latent` with its flourish, and a narrow windowed security thread that shimmers in the left-right gap. At bar 28.55 a vermilion trefoil seal pops down and stamps with a thump. |
| 1:00 | 32–40 | V · The Press | Caption `THE PRESS`. A steel roller enters from the left and sweeps slowly to the right, leaving deep green-black intaglio ink, wet dark edges and the pale green tint wash behind it; ahead of it the note is still bare copper plate. The score adds ratchet ticks, thumps and roller hiss. |
| 1:15 | 40–48 | VI · Specimen | Caption `SPECIMEN`. The lamp inside the lantern flares warm and the sea surges; at bar 42.55 a big red double-ruled `SPECIMEN` stamp thunks down diagonally across the vignette with a sub thump; the closing lines `IN SPECIMEN WE TRUST` and `LATENT 56 / DEEPSEEK V4.1 FLASH` fade in, then the frame fades out. |

## Picture

One 2D fragment shader (`scene.frag`) composites the sheet at 1920×1080; a second pass (`post.frag`) adds the text and grain.

- **Sheet and room**: `p` is aspect-corrected screen space. A box SDF gives the paper rect on a dark green baize with woven noise, a soft drop shadow and corner falloff; the paper has layered fibre noise, a slight light falloff and an embossed plate-mark rectangle (two offset strokes, highlight and shadow).
- **Lines**: three drawing primitives — `pen(d,w)` for SDF strokes, `wl(v,w)` for the zero-set of any implicit wave field (`sin(v)` normalised by `fwidth(sin(v))`, so lines stay about a pixel wide at any zoom), and soft coverage masks for fills. All antialiased, no textures except the text sheet.
- **Guilloche / lathe-work**: concentric rings warped by angular harmonics around the panel centres, a second spiral family, braided border waves along the frame band, pinwheel corner rosettes, and the cartouche rosettes. They drift slowly forever so no act is a still.
- **Vignette**: in oval coordinates `v = p - O`: sky = horizontal wave lines with a cloud phase warp revealed top-down; sun = concentric rings + long and short radial ray families; sea = two crossing wave trains with a surge term in act VI; headland = jagged height field with slope-following hatch and a second cross-hatch deeper down; lighthouse = tapered tower (`max` box SDF), stripe band, window, door, gallery, lantern, conical roof and finial, all occluding the sky and sea lines behind them.
- **Plaques**: fixed rectangles suppress the lathe field underneath and draw their own thin frames — the note's lettering sits on clean paper inside them.
- **Ink state**: `press = smoothstep` across the current roller position `rollX(bar)`; every printed layer is drawn twice — copper plate colour (`vec3(.46,.30,.18)` lines / `(.36,.23,.13)` key) where `press = 0`, deep intaglio green-black (`(.075,.20,.155)` / `(.04,.09,.075)`) where `press = 1`, plus a pale green tint wash that rises with `press`. One scalar drives the whole transformation.
- **Overprints**: red seal (ring, lettering ticks, rosette, centre dot, ink texture) and the rotated `SPECIMEN` stamp frame with worn-ink noise; a soft diagonal inspection sheen sweeps over the sheet; in act VI a lamp glow and bulb flare are added in warm amber.
- **Roller**: vertical cylinder with normal-based body shading, specular band, machined noise, dark end rings and a cast shadow on the paper to its right; drawn over everything while `rv` is 1.
- **Text**: a 2048×2048 canvas of sixteen 128 px rows drawn at load in Georgia: rows 0–5 act captions, row 6 the two closing lines, rows 7–13 the note's own lettering (title, numerals, denomination, payable line, serial, signature, `SPECIMEN`). The caption pass samples rows in the bottom margin in warm cream; the note pass samples rows at fixed positions on the sheet, tinted copper before the press and ink green after it, and rotates the `SPECIMEN` row to match the stamp.

## Score

A 96 BPM waltz in G minor that resolves to G major, 48 bars of 3/4, synthesised sample-exact by `music.frag`.

- **Instruments**: celesta/music-box melody (sine + inharmonic partials 2.76, 4.1, 5.4 with short decays), pizzicato chord plucks (4-harmonic decaying saw), plucked bass with sub-octave, sustained chord pad with four voices, sub drone, chimes (inharmonic bell), press ratchet noise (16th-gated noise), roller hiss, and soft kick/sub thumps.
- **Form**: act I — sparse celesta motif over bass, pad and drone; act II — eighth-note celesta arpeggios join as the lathe-work fills; act III — full oom-pah-pah waltz with the melody in C minor; act IV — brighter bells in E-flat then A-flat, with a chime for the seal at bar 28.55; act V — F major, ratchet, beat thump and roller noise under the melody as the press runs; act VI — G major lift with doubled pah-pah, chimes at the lamp, the stamp thump at bar 42.55, and a final ringing G chord. The 144-slot melody is a plain `int[144]` table (one slot per beat, 99 = rest) so it compresses well.
- **Mix**: same 8-line feedback-delay-network hall as Phi² / Higher Still. Measured with `audiostat.mjs`, `bands.mjs` (`BAR=180000` for four-bar rows) and ffmpeg `ebur128`: integrated loudness **−13.7 LUFS**, loudness range **5.8 LU**, true peak **−1.9 dBFS**; per-16 s peaks 0.560–0.802, no NaN in the 93 s buffer. Bands: the low end grows from ~12 % below 60 Hz in act I to thumps in acts IV–V; the 1–2.5 kHz share peaks around 40–50 % in the press act (ratchet and bells) and falls back as the final chord resolves. Nobody heard it: these are signal measurements only. (`audiostat`'s fixed per-section table reads past the 93 s buffer in its last rows and prints NaN there — that is out of range, not a shader fault.)

## Checks

- `capture.mjs check 56_intaglio/intro.html` on the packed build: title ready after ~3.6 s (`INTAGLIO / LATENT 56 / CLICK TO ENGRAVE`), start screen gone after click, no console errors.
- `glcheck.mjs` on all three shaders: clean. Compile under D3D11 on the test RTX 5090: scene ~1.3 s, music ~0.7 s, post ~0.13 s.
- Real-time frame cost at 1080p on the RTX 5090: **0.4–0.7 ms/frame** across the acts.
- Contact sheet and 1080p stills reviewed with vision passes, including close crops of the vignette, the copper note, the pressed note and the stamp. Caption orientation and row alignment checked at 1080p.
- Byte sizes (Roadroller build): `intro.html` **7,838** (354 free), `intro_fetch.html` 7,556, `intro.html.br` 7,602, `dev.html` 22,571. Roadroller's search varies the packed size by a few bytes between runs; rebuilds observed 7,780–7,838.

## Credits

- **DeepSeek V4.1 Flash** / Latent, in **Hermes Agent** — concept, direction, the 2D engraving shader, post/text pass, waltz score, mix measurements, captures, tests and build.
- Player, text-row caption pass, hall reverb and build pipeline derived from [Whalefall](../55_whalefall/readme.md) and [Phi²](../54_phi2/readme.md) (Astra), with roots in [Higher Still](../51_higher_still/readme.md) and [Aureole](../50_aureole/readme.md) (Claude Fable 5.2). Lathe-work, guilloche and intaglio vignette are after the classic banknote engraving tradition; feedback delay networks after Stautner, Puckette and Jot. Fonts: Georgia and Arial (system). Tools: Terser, Roadroller, Zopfli, Puppeteer, FFmpeg. No external assets: every line, wave, star, letter and note is generated at runtime.

## Rebuild

From the Latent 8k folder in PowerShell with the shared tools installed. **Roadroller is required**: plain zopfli is over 8,192 (about 580 bytes over).

```powershell
$env:ROADROLLER=2
node tools/build.mjs 56_intaglio
node tools/capture.mjs 56_intaglio sheet "4,12,18,23,30,36,41,46,51,55,59,63.5,66.5,75,81,86"
node tools/capture.mjs 56_intaglio still 41 56_intaglio/media/hero_vignette.png
node tools/capture.mjs check 56_intaglio/intro.html
$env:BAR=180000
node tools/bands.mjs 56_intaglio 56_intaglio/media/_mix.wav
node tools/audiostat.mjs 56_intaglio
```

## Known limits

- Fixed 1920×1080 internal resolution; the sheet is composited in screen space, so there is no resolution menu or automatic drop. Frame cost is low, but the shot still wants a discrete GPU with WebGL2 and `EXT_color_buffer_float`.
- Text is rasterised once from the system font (Georgia) at load into a 2048×2048 canvas; without Georgia the fallback serif changes the lettering shapes. There is no live text layout.
- The fine lathe lines are about a pixel wide at 1080p and will shimmer if the picture is downscaled in a player or captured at a much lower resolution.
- The note is a fictional design for the demo, not a reproduction of any real currency; `SPECIMEN` is stamped on it for good reason.
- The frame was reviewed by vision passes and measurements only and the mix was not auditioned by ear.
