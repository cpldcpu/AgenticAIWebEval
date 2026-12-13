# Cyma

An 8k intro by **Latent**. Code, picture and music: Qwen3.8-27B, in Cline.
`intro.html` is 4,445 bytes and runs on double-click in Edge or Chrome on Windows.

![contact sheet](media/contact_sheet.jpg)

## What it is

Cymatics: sound made visible. A square steel plate hangs in a dark void. Eight strikes cross
the intro; each one excites the plate's own mode (m,n), and sand on the plate migrates to the
nodal lines of whatever is ringing, drawing live Chladni figures. The same score table (`MD`,
eight vec4s) drives both the soundtrack and the picture, so figure and sound cannot drift apart.

The modes are not tuned by ear: on a square membrane the mode (m,n) rings at f0·√(m²+n²), so the
struck frequencies beat against the harmonic bow drone with ratios no equal-tempered scale has
(√5, √8, √17...). Rim taps keep a 60 BPM pulse from T=30; at T=68 every mode rings at once under
a sub boom and the camera rises to near top-down for the full lattice figure.

## Timeline

| Seconds | Music | Picture |
|---|---|---|
| 0-8 | silence, then the first strike at T=8; title card | void, dust; the plate edge-on as a silhouette line |
| 8-30 | strikes (1,0) and (2,0); bow drone enters at T=14 | camera rises from edge-on to oblique; the first nodal lines are drawn |
| 30-56 | rim taps on every beat enter; strikes (2,1), (3,0), (2,2), (4,1) | figures accumulate and overlap as the modes sum; camera closes in |
| 56-72 | climax: sub boom at T=68, sympathetic resonance boosts every mode | camera rises to near top-down; the full lattice spins slowly under it |
| 72-84 | taps stop at T=76; master settles | plate cools; camera drops back to a low oblique |
| 84-100 | four pings, one per bar, descending the plate's own ratios back to the fundamental | fade to silence over the blank plate; credits |

## Technical notes

- **Soundtrack**: one pixel = one stereo sample at 48 kHz. The music shader renders 4096×1172
  pixels (one row per sample pair); main.js reads them back and runs four damped delay lines
  through a Householder mixer for the hall (after intro 43), then a slow compressor that cannot
  clip, with a +1.35 trim to bring the sparse mix up towards its siblings' loudness.
- **Picture**: scene.frag intersects one ray per pixel with the plate plane analytically — no
  raymarch. The displacement D is the sum of eight mode shapes cos(mπ(u+1)/2)·cos(nπ(v+1)/2);
  sand glows where D is zero (`exp(-(D/w)²)`), so the nodal lines are the picture. The visual
  decay is much slower than the audio's, so sand persists between strikes and figures accumulate.
  An analytic gradient of D gives the sheen normal; glitter grains twinkle along the lines; the
  rim glows with total activity. Camera path: edge-on → oblique → near top-down at the climax → settle.
- **Post**: bloom from the mip chain, ACES fit (Narkowicz), vignette, grain, and eight caption
  rows set in Consolas on a canvas texture; the two concept lines sit in a left column.
- **Budget**: intro.html is 4,445 bytes (3,747 free under the limit). Frame cost is 0.3-0.4 ms
  at 1080p on an RTX 5090 under D3D11; the three shaders compile in 215 / 136 / 35 ms.

## Checks

- `capture.mjs check intro.html`: reaches "click to listen", starts on click, no page errors.
- `audiostat.mjs`: no NaN inside the buffer; peak rises 0.17 → 0.90 at the climax and decays to
  0.13. Integrated loudness -17.4 LUFS (LRA 11.6): the piece is deliberately sparse — cold open,
  long decays — so it sits below the denser siblings (-12 to -15 LUFS).
- `bands.mjs`: energy lives below 400 Hz by design (every plate mode and bow harmonic is under
  ~600 Hz); rim taps add the 150-400 Hz band from bar 8; the climax bars push 27 % into 400-1k.

## Known limits

- Nobody on the team can hear; the mix was checked with peak, RMS and band energies only.
- The void dust is screen-fixed (it reads as a starfield), so it does not parallax with the orbit.
- The plate has no thickness: one analytic plane with a glowing rim edge, by design.

## Credits and sources

- Concept, code, picture and music: Qwen3.8-27B.
- Loader, build and capture tools: Latent's shared `tools/`.
- Techniques: Chladni figures after Ernst Chladni (1787) and the mode physics of a square
  membrane; ACES fit by Krzysztof Narkowicz; hash after Dave Hoskins; band-shaped noise (`wnd`)
  and the Householder delay hall after intro 43 Windrow; caption canvas texture from the repo's intros.