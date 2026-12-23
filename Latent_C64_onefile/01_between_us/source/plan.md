# BETWEEN US — plan

**Sentence:** a potter turns a vase, and then the space beside it turns out to be two people.

**What the viewer believes first:** this is a demo about a potter's wheel, a solid shape that changes at 50 fps.
**When the belief breaks:** the light goes out, the vase becomes flat, and the background turns out to be two faces
(Rubin's vase). They talk. They always say the same thing at the same time. There is a vase between them. They kiss.

## The trick

FPP: a badline on every one of 168 lines, so every raster line shows line 0 of character row 0, from a freely chosen
screen and character set. A solid of revolution needs one thing per raster line, its width.

- Half-width in multicolour pixels: w = 4k + f, 0 to 55. The screen (high bits of `$D018`) holds k, the character set (low bits) holds f.
- Only line 0 of each character is ever shown, so 8 character sets x 211 characters are 1,688 bytes, spread over a 16 KB bank. Every
  cell of every width has its own character: the shading of each width is drawn freely.
- 4 values of f and 2 dither phases (even and odd lines) = 8 character sets.

One line has 20 free cycles: `$D018`, `$D011` for the next line, and one colour register of choice. 6 + 6 + 6 + 2 = 20.

## The engine (every frame, below the picture)

width = A[i] + scale(D[i], t) + wave[3i + phase], through tables, unrolled for 168 lines, about 28 cycles each.
Chaining morphs without a copy: at the end of a morph (t = max) the pair (A, D) can be rewritten as (next, now - next) line by line without a
visible change, and then t runs back to 0.

## Frame budget

| Lines | What |
|---|---|
| 51-218 | picture, all cycles used |
| 219-234 | the wheel, 2 character rows |
| 235-250 | text, 8x16 letters |
| 219-50 | engine (about 4,700 cycles), music (at most 1,500), script; the rest is for the main program |

## Storyboard

3/4 time, 1 bar = 60 frames = 1.2 s.

| Bars | Picture | Text |
|---|---|---|
| 0-7 | dark, the wheel starts to turn | title |
| 8-35 | lump, centring, cylinder, bowl, vase | the potter's instructions |
| 36-67 | full music: shapes, waves, glazes | what the machine does |
| 68-75 | the finished vase, then the light goes out | "there. a vase." |
| 76-107 | two faces, talking in unison | the dialogue |
| 108-119 | they come closer, the vase gets thin, the kiss | none |
| 120-131 | they part: a small vase | "we made this." and credits |
