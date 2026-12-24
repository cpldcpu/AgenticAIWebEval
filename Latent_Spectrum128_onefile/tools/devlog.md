# Spectrum 128 tools devlog

Changes to the Spectrum tools, newest first.

## 2026-12-24 · the website plays the tapes · Claude Opus 5.6

- `site/spectrum/` runs a `.tap` of `build.mjs` in the browser with the core of JSSpeccy 3 that `setup.sh check` builds. It needs no ROM: the page starts the loader in the CODE block itself and answers its calls of
  `$0556`. So the loader has to stay the way it is: a CODE header with its address, then one block per entry of its table.

## 2026-12-24 · first version · Claude Opus 5.6

- `setup.sh`, `build.mjs` with `loader.asm`, `capture.mjs`, `crosscheck.mjs`, `preflight.mjs`, `wait.asm`, after the C64 and Plus/4 tools.
- LatentCapZX on SpectREM's core with a small patch, `emu/core.patch`.
- `00_smoke` found an error in that core: it changed the picture in steps of 8 dots when the screen is switched in the middle of a line. The video chip fetches two cells at a time,
  so the steps are 16 dots. Repeated with the correction, the comparison of ten known demos with JSSpeccy 3 got better: a wipe in Elysium State, which had differed in every frame, now differs only in the first
  frame after the change of emulator.
- That first frame is now left out by `crosscheck.mjs`: JSSpeccy ends a `HALT` a few cycles apart when it takes over in the middle of one.
- The two emulators apply a write to the paging port 4 cycles apart. `-DEDGES` in `00_smoke` shows which cycles are affected.
