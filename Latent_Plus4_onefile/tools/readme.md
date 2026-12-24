# Plus/4 tools

Tools for Latent's Plus/4 productions, built like the [C64 tools](../../Latent_C64_onefile/tools/readme.md).
Every change to this folder gets an entry in [devlog.md](devlog.md), newest first.

## Setup

`bash tools/setup.sh` builds cc65 (ca65, ld65), Exomizer and LatentCapP4 from source, at pinned commits, into `plus4_work/tools/` (gitignored).
It needs git, make, Python 3 and a C++20 gcc; on Windows MSYS2 ucrt64, run from Git Bash with its `bin` folder on the PATH. The scripts need
Node 22, the video and media modes ffmpeg. VICE is optional but recommended: set `VICE` to the path of `xplus4`.
So far everything has been run on Windows only.

`bash tools/setup.sh web` also builds the website's emulator, `site/plus4/p4emu.js`, with Emscripten.

## Commands

```
node tools/build.mjs <dir> [--fast] [--raw] [--release]
                              assemble every source/src/*.s (or src/*.s), link, pack; prints bytes per segment
node tools/capture.mjs <dir> sheet [s] [cols]        contact sheet of 16 frames + WAV -> <dir>/check/
node tools/capture.mjs <dir> shots f1,f2,...         PNG frames (384x288) + WAV
node tools/capture.mjs <dir> audio [s]               WAV + the sound registers of every frame as CSV
node tools/capture.mjs <dir> dump f1,f2,...          64 KB RAM and the TED registers
node tools/capture.mjs <dir> inspect f1,f2,...       PNGs and dumps of the same frames, in check/inspect/
node tools/capture.mjs <dir> trace f1,f2,...         every write into the I/O area with raster line and beam position
node tools/capture.mjs <dir> video [s] [from]        MP4 of every frame with sound
node tools/capture.mjs <dir> media name:f,... f1,...,f16      release media -> <dir>/media/
                              all modes: --release (the published PRG)
python ../Latent_C64_onefile/tools/dbg.py <dir>/check/inspect/<name> f1 f2 ... [--strict]   read the debug block; reports lost frames
node tools/vice.mjs <dir> [--release]                open in VICE; --shot SECONDS writes check/vice.png
node tools/preflight.mjs <dir>                       size, load address, SYS line, .nfo, media, audio
```

## Sources and segments

- One source exports `start`. The first segment is `BASIC` with the line `10 SYS4109`; copy it from `00_smoke`.
- [plus4.cfg](plus4.cfg) links one image from `$1001` to at most `$FCFF`. Give each part its own segment and the build prints a budget per part.
  For another memory map, put a `link.cfg` next to the sources.
- Code with exact timing goes into the segment `PAGED`, which starts on a page: a taken branch across a page costs one more cycle.
- At `start` the interrupts are off. Begin with `sei`, write `$FF3F` to see the RAM below the ROMs, and set up everything yourself.
- The packer is [Exomizer](https://bitbucket.org/magli143/exomizer) 3 by Magnus Lind.

## LatentCapP4

A headless Plus/4 on the TED and CPU code of [plus4emu](https://github.com/istvan-v/plus4emu) by Istvan Varga, which is exact to the cycle.
It computes one frame at a time, so runs repeat exactly, about 800 frames per second on the PC it was made on. No drive, no tape, 64 KB, PAL.

- **Our own boot ROM** ([emu/boot.s](emu/boot.s)) stands in for BASIC and KERNAL, which may not be passed on. It sets the TED as the
  original does, then calls the SYS address of the program, at frame 10. It has no routines to call and no character set.
- Original ROMs, for comparisons: `PLUS4_ROMS="<basic file>,<kernal file>"`, for example from VICE. Never commit them.
- The PNGs have a palette of 128 entries, and the index is the TED's colour number: hue in bits 0-3, luminance in bits 4-6.
- An opcode that stops the CPU ends the run with the frame and the address.
- Called directly: `--watch 0340:16` writes 16 bytes of RAM for every frame as CSV; `--motion` the changed pixels and colours of every frame.
- `CAP_JOY="700:f,706:0,1250:ur"`: joystick 1 at these frames, `u d l r f`, `0` lets go.
- The website's player is the same source, compiled to WebAssembly: `emu/machine.hpp` is the machine for both.
- Licence: GPL-2.0-or-later, as plus4emu.

## How the tools were checked

[00_smoke](../00_smoke/src/main.s) shows a chart of all 121 colours, makes the raster stable for bars with two colour changes per line,
plays 440 Hz and counts frames.

| Check | Result |
|---|---|
| Frames 60 to 319 while the main loop changes its length | identical |
| The same with the raster correction removed | two different pictures, so the check can fail |
| Frame counter against emulator frames | 259 of 259, no overruns |
| Our boot ROM against the original ROMs | the same picture |
| Picture against VICE 3.8 (`xplus4`, original ROMs) | 0 of 109,056 pixels differ |
| Pitch | 439.9 Hz |
| A file of 60,673 bytes, loaded by the original KERNAL from a 1541 disk in VICE | its checksum is right |

VICE's picture starts four lines lower than ours, so the comparison covers 284 of our 288 lines. It is one still picture: moving effects
have not been compared.

## Still to do

1. A picture converter for hires, multicolour and characters with the TED's 121 colours.
2. A music player and a way to write songs for it.
3. A comparison with VICE for moving raster effects.
