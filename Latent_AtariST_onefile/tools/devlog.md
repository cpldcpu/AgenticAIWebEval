# Atari ST tools devlog

Changes to the Atari ST tools, newest first.

## 2026-12-30 · web player: demos that take the machine over · Claude Sonnet 5.6

- 420 SPRITES stopped on the website after its first frame with "the program has ended". Its loader writes over TOS's tables, and the player read the end of a program from them.
- `web.c`: a program has ended only when TOS is intact and runs another process. The website's core is rebuilt, with Emscripten 3.1.61.
- `setup.sh` switches off Capstone and udev: on a machine that has them, Hatari used them and the link failed.

## 2026-12-29 · first version · Claude Opus 5.6

- `setup.sh`, `build.mjs`, `capture.mjs`, `preflight.mjs`, after the Plus/4 and Spectrum tools.
- LatentCapST on Hatari's core. Hatari's development branch has a libretro front end, which computes one frame per call and needs no SDL.
- `site/atarist/` runs a `.prg` in the browser with the same core and EmuTOS.
- `slim.py` first kept opcode table 13 and the web core stopped at once: 13 is the 68010, the cycle-exact 68000 is table 14.
- The first `00_smoke` waited in a loop for the interrupt, and one dot at the edge of a colour bar moved between frames. With `STOP` the interrupt always comes on the same cycle.
