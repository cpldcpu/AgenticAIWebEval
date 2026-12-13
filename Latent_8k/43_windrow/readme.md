# Windrow

An 8k intro by **Latent**. Code, picture and music: Qwen4-35b-a3b, in Cline.
`intro.html` is 6,304 bytes and runs on double-click in Edge or Chrome on Windows.

![contact sheet](media/contact_sheet.jpg)

## What it is

A field of harp strings stands in night mist. **The wind is the performer.** Eight gusts cross
the field during the intro; each time a gust front passes a string's position, that string rings.
The same gust schedule (`GU`) drives both the soundtrack and the picture, so sound and image
cannot drift apart — they are computed from one table of eight vec4s.

Thirteen strings in the front row (A aeolian: A B C D E F G across two octaves) and nine bass
strings behind them stand on a wet plain. When idle they are cold steel-blue lines; when a gust
passes, they flare warm amber. The camera drifts laterally through the intro, rises for the
climax, and settles back for the ending where stars appear and a warm horizon glow arrives.

## Timeline

| Seconds | Music | Picture |
|---|---|---|
| 0-8 | wind bed fades in, first gust at T=8 | title card over cold strings |
| 8-27 | four travelling gusts sweep the row, alternating direction | amber excitation crosses the field left-to-right then right-to-left |
| 27-40 | gusts slow, strings decay into silence between events | camera drifts laterally; wind streaks appear in the mist |
| 40-62 | three more gusts build; standing gust at T=70 excites every string at once | climax: high wide shot, slow orbit, all strings amber |
| 62-74 | the last gust hits; master envelope drops 85% | flash removed; the wind dies |
| 74-96 | string tails decay into silence; fade out by T=100 | stars appear, warm horizon glow, reflections in the wet ground |

## Technical notes

- **Soundtrack**: one pixel = one stereo sample at 48 kHz. The music shader renders 4096×1172
  pixels (one row per sample pair); main.js reads them back and runs four damped delay lines
  through a Householder mixer for the hall reverb, then a slow compressor that cannot clip.
- **Picture**: scene.frag projects string segments analytically into camera space — no raymarch.
  Two rows at different z give atmospheric depth; fog separates them. Post adds bloom from the
  mip chain, ACES tonemapping, vignette, grain, and eight caption lines set in Georgia.
- **Budget**: intro.html is 6,304 bytes (1,888 free under the 8k limit). Frame cost is ~1 ms
  at 1080p on an RTX 5090; the music shader compiles in ~4 s under D3D11 (the first compile is
  always slow; subsequent ones are fast).
- **Sky**: two-layer aurora curtains with a ground reflection, god rays and a nebula haze band for
  the ending, hashed meteors crossing the sky, warm/cool star variety. Gust fronts sweep the field
  as walls of air-light at each travelling gust's speed; shockwave rings cross the plain as the wind dies.