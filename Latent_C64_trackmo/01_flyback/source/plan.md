# FLYBACK: plan

**Idea:** a ride on the electron beam of your television. In a picture tube two coils bend the beam, one sideways and one up and down, and their fields add up. The main effect does the same: colour = P(h[x] + v[y]).

This is a prototype in one file of about 15 KB: the opening and six pictures of the main effect. It has no loader, no real music (only a simple beat), no designed transitions, and no readme, `.nfo` or media.

## The slow beam

The display is off, so the whole television picture has the border's colour. Thick raster lines are drawn one after the other, fade like phosphor, and get thinner and faster until they are an even glow. The sound is a sawtooth with the frequency of the lines. The times are calculated beforehand by [beam.py](gen/beam.py); the display code counts every cycle.

## Two coils, one sum

- Every one of 192 raster lines is a badline and shows line 0 of a character row. `$D018` chooses one of 8 screens x 8 character sets: that is `v[y]`. The codes on the screens hold `h[x]`. A second group of 8 screens is the hidden buffer.
- A line has 20 cycles left. Three register writes fill them: `$D018`, `$D011`, `$D021`.
- For a new picture 320 codes and 192 values are calculated. The curves are `A + D*t + phase`, or a walk through a table in any step.

| Picture | h | v | Pictures per second |
|---|---|---|---|
| Bars that turn | x sin a | y cos a | 25 |
| Rubber | two waves | a wave | 25 |
| Rays | log x | -log y | 25 |
| Tube | x² - 2 x cx | y² - 2 y cy | 16.7; the rings move by turning three colours |
| Shadow mask | cos kx | cos ky | 25 |
| Ball | x², limited | y², limited | 25 |

## Known before

- Rotating raster bars: Uncensored by Booze Design (2014).
- Colours mixed from red, green and blue lines: Colors by Lethargy (2026). Not used here.
- Badlines on every line with one screen and character set per line: our own Between Us.
- We found no slow beam with afterglow, and no engine that makes all of these pictures from one sum. That is a search on the web, not a proof.

## Checked

- 81 frames of the main effect: the first write is on the same cycle in all of them.
- Flashing: at most 16 % of the picture changes more than three times within a second.
- Not checked: a second emulator, a real C64, the 6569. The 8565 shows grey dots where the beam's line changes its colour.
