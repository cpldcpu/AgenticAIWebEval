# SLOWER: plan

A zoom through space, then through time, and all the way back.

| field (50 a second) | what | trick | disk meanwhile |
|---|---|---|---|
| 0 | Eyes closed: noise. A LATENT logo that exists only in motion; the noise stops and it is gone. Then it glows as a bitmap | noise moving up inside a mask, down outside | pictures 0 to 8 |
| 768 | The eye opens, blinks; the title | window edges changed on every line; sprites | the rest of them |
| 1632 | The dive: iris, pupil with a galaxy, island, glass | zoom, 50 Hz | none |
| 2688 | The glass breaks, time slows down | vector pictures, 25 Hz | the glass; 0 and 1 again |
| 2990 | Time stands still, a front of light comes down | Copper colours on every line | the same |
| 3456 | Time runs back, the glass is whole | | the rest of the glass |
| 3936 | Back out to the eye; it closes at 4896 | the dive's data and score reversed | none |
| 5088 | Credits in the noise, end at 6240 | | the credits |

Pictures: made with Google's Antigravity CLI (agy), `source/art/agy`; `journey.py` lays them into each other, `tools/align.py` measured the places.

## Prototypes (done, December 2026)

| | zoom | frozen glass |
|---|---|---|
| folder | `11_slower/source` | `11_slower/glass/source` |
| pictures a second | 50 | 25 |
| what | 320 x 200, 32 colours, two doublings in and out | 42 splinters, 300 drops, a mirroring table |
| missing or late pictures, LatentCap | 0 | 0 |
| WinUAE | every checked picture right to the pixel | 0 late pictures |

**The zoom.** Three stored pictures a doubling. Each gives four more, narrower ones (15 steps a doubling, 4.7% each): the blitter moves up to
105 strips, first strip of a word with A and D, the others with A, C, D. Within a step, shifts (BPLCON1) changed inside the line drop 0 to 15
pixels, and the modulo skips lines. `zoom.py` makes the data, `tools/exact.py` compares captures with the calculated picture.

**Rule for a shift inside a line** (5 planes, moves in a row from WAIT $41, DDFSTRT $30): move s has G = 32 * (s / 3) + (10, 22, 34)[s % 3].
Going from shift d to d - 1 loses the pixel at the first column >= G that is d - 1 modulo 16. For d = (10, 6, 2)[s % 3] it leaves a gap
of a word instead: never use that. LatentCap and WinUAE agree on all slots compared.

**The glass.** ORIGAMI's player; the drops are a fifth plane, one byte a drop and picture. They are plotted while the blitter fills.

## Limits found

- The most a line can lose is 15 pixels, so a doubling needs 15 steps, not 8.
- Building a step takes 12 to 33 fields next to the display. A doubling cannot take much less than about 4.5 seconds, and there is little
  time left for music and disk. To gain some: a lower picture, or fewer Copper moves in the line.
- The disk: a doubling is 207 KB raw. Dithered pictures pack badly: about 169 KB with zlib. With the glass (208 KB) and
  music about three doublings fit on one disk. Playing them backwards costs nothing. Ways out: pictures that cheat in scale (a planet in a drop),
  a dither that packs better, 16 colours, a second disk.
- The stand-in picture is the room of ONE TAKE (GPT Image). The real journey needs its own pictures that fit into each other.

## The dive (done as a prototype, 2026-12-22)

- Nine stored pictures, three doublings. `wpack.py`/`unpic.asm`: words down the columns of a plane, 497 KB for 622 KB; 16 fields a picture
  instead of 43 with the byte unpacker. Speed 14 (of 256 a step): 16.5 s one way, 0 pictures not ready, 7 captures right to the pixel.
- Memory: 7 packed pictures and the packed 0 and 1 in the place of 7 and 8 for the way back. Free: 78 KB chip, 71 KB slow.
