# Developer: plan

Working notes for Latent's Amiga intro 07. Stock A500, 40k.

## As built (December 2026)

Released as `developer.exe` (35,504 bytes packed); see [readme.md](../readme.md). Changes from the plan:

- Enlarger: not dual playfield. The same canvas sits in both plane sets, offset and mixed by
  weight, with a per-line `BPLCON1` jitter; the projection is a negative, and after the bell the
  print develops under the safelight before the lights come on.
- Drying line: one print (the stairs) on a wire with two pegs, swaying; the credits type
  themselves underneath in the Codex font instead of a scroller.
- Contact sheet: 4-plane mode, the loupe ring in sprites, a grease circle around frame 10.
- Fonts: 2-bit antialiased, scaled from the Codex alphabet by `song/art.py`.
- Budget: art about 39 KB raw (photos run-length encoded), about 5.5 KB of the 40 KB left.

## Concept

A night in a darkroom. In photography, a *latent image* is the invisible picture that exposure
leaves in the film until the developer brings it out. Image models also make pictures by bringing
them out of noise. In this intro, every picture is developed out of film grain, and every
transition goes back through grain.

The art is black-and-white night photographs, logos and a bitmap font, all made with Codex's
image generator. Our own tools convert them to Amiga bitmaps, and the readme and `.nfo` label
them as generated.

## The core trick: developing from grain

Five planes. Planes 1–3 hold the picture in 8 greys. Planes 4–5 hold noise in 4 levels: a large
noise bitmap that the copper shows at a random offset every frame, so the grain moves.
The 32 colours are `mix(noise colour, picture grey, t)` per (grey, noise) pair. When `t` goes
from 0 to 1, the picture comes out of the grain. Toning (red safelight, warm paper, cold
negative) is a palette choice. The CPU only rewrites 32 colours and 4 pointers per frame.

## Timeline

107 BPM, 7 frames per row, 112 frames per bar, 64 bars, about 2:23.

| Bars | Part | What happens | Trick | Into the next part |
|---|---|---|---|---|
| 0–8 | Safelight | A switch clicks and the red safelight flickers on. LATENT develops out of the grain, then the title DEVELOPER. | Copper glow, grain engine | The title slides left and becomes the start of a film strip. |
| 8–20 | Negatives | A film strip with three negatives scrolls over a light table, with film-edge lettering. It slows down and stops. A grease-pencil circle marks one frame. | Wide bitmap scroll (pointers + `BPLCON1`), negative palette | The marked frame turns from negative to positive and dissolves into grain, then white paper. |
| 20–36 | Developer tray | The print develops in the tray, from white paper to the full picture. The tray rocks and the image ripples. At bar 28, the second print. | Grain engine from white, per-line `BPLCON1` ripple | The print goes back to grain, and the grain becomes a contact sheet. |
| 36–48 | Contact sheet | Twelve small frames, numbers and grease marks. A loupe glides over them and shows them magnified. | Sprites for the loupe ring, CPU pixel doubling inside it | The loupe stops on one frame, which fills the screen. |
| 48–56 | Enlarger | The third photo, projected out of focus, comes into focus as the music builds. The timer bell rings. | Dual playfield: two copies converge | Lights on: a white flash. |
| 56–64 | Drying line | The three prints hang on a line and swing. Credits in the bitmap font. The lights go off, everything goes back to grain, then black. | Per-line shear for the swing, scroller | End. |

## Art (Codex)

- `photo_crane`, `photo_street`, `photo_stairs`: night photographs → 320×200, 8 greys, flat (the
  grain is added live).
- `logo_developer`, `logo_latent`: silver lettering → 4–8 colours.
- `font_edge`: film-edge lettering → 1 bitplane font.
- `marks`: grease-pencil circle, X, arrow, OK, 12 → 1–2 planes.

## Budget (packed)

Photos about 3 × 7 KB, logos 3 KB, font 1 KB, marks 1 KB, music 5 KB, code 10 KB.

## Music

Darkroom trip-hop in A minor. Soft kick, brushed snare, the timer's tick as the hi-hat, warm
sub bass, an electric piano, a minor-ninth pad and water drips. The darkroom timer's bell marks
the climax.
