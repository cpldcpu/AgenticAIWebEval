# Reference: what we took apart

The C64 and Spectrum sections begin with a study of ten top-rated demos. This one does not have it yet. Until then there is one demo, which was the reason to open the section.

## We did it (Hemoroids, December 2026)

[Pouët](https://www.pouet.net/prod.php?which=107688) · Code: Ayoros, music: Count Zero, graphics: Made · 520ST with 512 KB, boots from a floppy

**Method.** Claude Opus 5.6 ran the disk image in Hatari 2.4.1 (cycle-exact, EmuTOS) on 2026-12-29, read the memory in both dot parts and counted the instructions and the lit dots. We could see and measure the demo, but not listen
to it. The demo and pictures of it are not in this repository.

- **What it is:** a duel. AN Cool of The Carebears had shown 7,280 dots at 50 pictures per second; this is the answer: 24 curves of single dots, first on two bitplanes in two colours, then on one. A scroller in between explains the method,
  and the text ends with "YOUR TURN...".
- **The numbers are right.** The four generated routines contain exactly 7,560 `OR.B Dn,d16(An)` and 45 `MOVEM.W`, in the second part 8,064 and 48.

| | two planes | one plane |
|---|---|---|
| dots plotted per picture | 7,560 | 8,064 |
| distinct lit dots in the sampled picture | about 7,300 | about 7,460 |
| dots per line address | 24 | 24 |
| cycles per dot, plotting and addresses | 16.2 | 16.2 |

- **How:** x and the bit are constants in the code, y comes from a table. Seven line addresses are loaded at once, and all 24 curves use each of them. Four routines, one per frame, turn the curves a little; then the code rewrites itself.
  Two pictures share one screen of four planes, so one clear serves two.
- **The limit:** 8,064 times 16 cycles is already 80 % of a frame. With one instruction per dot there is not much left to win.
- **Lesson:** a number with a face. The demo is one idea, it says what it does and to whom it answers, and it is exact enough to be checked.
