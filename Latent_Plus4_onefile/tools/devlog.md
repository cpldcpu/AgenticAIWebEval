# Plus/4 tools devlog

Changes to the Plus/4 tools, newest first.

## 2026-12-24 · build · Claude Opus 5.6

- `build.mjs`: no border stripes while unpacking any more. A demo can bring its own effect in `src/unpack_enter.txt` and `src/unpack_effect.txt`.
  The option `--quiet` is gone. The effect has to be tiny: the unpacker runs in the stack page.

## 2026-12-24 · preflight · Claude Opus 5.6

- `preflight.mjs` takes the Python for the audio check from `PYTHON`. The check failed only because the default Python had no numpy.

## 2026-12-24 · first version · Claude Opus 5.6

- `setup.sh`, `build.mjs`, `capture.mjs`, `vice.mjs`, `preflight.mjs`, after the C64 tools.
- LatentCapP4 on plus4emu's TED core, with our own boot ROM. Two faults found by comparing with VICE and the original ROMs:
  the beam drifted in the lines after the vertical sync, and the smoke test's tone was sharp because the TED divides by 1023 − N, not 1024 − N.
- Website player `site/plus4/`: the same machine compiled to WebAssembly.
