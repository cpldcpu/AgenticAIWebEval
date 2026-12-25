# Spectrum 128 tools

Tools for Latent's Spectrum 128 productions, built like the [C64 tools](../../Latent_C64_onefile/tools/readme.md) and the [Plus/4 tools](../../Latent_Plus4_onefile/tools/readme.md).
Every change to this folder gets an entry in [devlog.md](devlog.md), newest first. Why these programs were chosen: [toolchain.md](../toolchain.md).

## Setup

`bash tools/setup.sh` builds sjasmplus, ZX0 and LatentCapZX from source, at pinned commits, into `spectrum_work/tools/` (gitignored).
It needs git, make, Python 3 and a C++20 gcc. `bash tools/setup.sh check` also builds the second emulator, JSSpeccy 3, and needs npm.
The scripts need Node 22, the video and media modes ffmpeg. So far everything has been run on Linux only; the Windows paths are untested.

## Commands

```
node tools/build.mjs <dir> [--fast] [--release] [-DNAME]
                              assemble src/main.asm, pack each bank, write the .tap with its loader; prints packed bytes per bank
node tools/capture.mjs <dir> sheet [s] [cols]        contact sheet of 16 frames + WAV -> <dir>/check/
node tools/capture.mjs <dir> shots f1,f2,...         PNG frames (352x288) + WAV
node tools/capture.mjs <dir> audio [s]               WAV + the AY's registers of every frame as CSV
node tools/capture.mjs <dir> dump f1,f2,...          RAM as the CPU sees it, and all eight banks
node tools/capture.mjs <dir> inspect f1,f2,...       PNGs and dumps of the same frames, in check/inspect/
node tools/capture.mjs <dir> trace f1,f2,...         every write to paging port, border, AY and attributes with line and cycle
node tools/capture.mjs <dir> motion [s]              CSV per frame: changed dots, colours, idle cycles, writes, screen switches
node tools/capture.mjs <dir> profile f1,f2,...       cycles per address in these frames
node tools/capture.mjs <dir> video [s] [from]        MP4 of every frame with sound
node tools/capture.mjs <dir> media name:f,... f1,...,f16      release media -> <dir>/media/
                              all modes: --release (the published tape)
python ../Latent_C64_onefile/tools/dbg.py <dir>/check/inspect/<name> f1 f2 ... [--strict]   read the debug block; reports lost frames
node tools/crosscheck.mjs <dir> f1,f2,... [frames]   compare with JSSpeccy 3, dot by dot; --edges prints where colours change
node tools/preflight.mjs <dir>                       size, checksums, start line, .nfo, media, audio
```

## Sources and memory

- One source, `main.asm`, may include others. It has the label `start` and no `DEVICE` line: the build adds it. `SLOT 3` and `PAGE n` choose the bank at `$C000`.
- The build saves whole banks, packs each with ZX0 and writes a tape: a BASIC line, [loader.asm](loader.asm), and one block per bank.

| Place | |
|---|---|
| `$4000`-`$5FFF` | screen, system variables, loader. Not loaded; free once the demo runs |
| `$6000`-`$7FEF` | bank 5, slow |
| `$8000`-`$BFFF` | bank 2, fast. Loaded last |
| `$C000`-`$FFFF` | banks 0, 1, 3, 4, 6, 7. The odd ones are slow; bank 7 is the second screen |

- A bank that is used is loaded completely, so its unused bytes are zero. **A bank without any code or data is not loaded and holds rubbish on a real machine.** Clear it yourself.
- At `start`: interrupts off, stack below `$5E00`, bank 0 at `$C000`, the screen in bank 5, black border.
- A `loading.scr` (6,912 bytes) next to `main.asm` is shown while the rest is loaded. Without it the screen is black.
- A block that does not get smaller is loaded as it is.
- [wait.asm](wait.asm) has two macros that wait an exact number of cycles.

## The rhythm of the video chip

A frame has 311 lines of 228 cycles and starts with the interrupt. The first dots of the picture belong to line 63. In the picture area, lines 0 to 191 and 128 cycles in each, the chip works in groups of 8 cycles: it fetches
two neighbouring cells, then it pauses.

- **Slow memory:** an access to an odd bank in this area waits up to 6 cycles for the pause. In the border there is no waiting.
- **Synchronising:** after `HALT` the interrupt comes 0 to 3 cycles early or late, depending on what ran before. One read from slow memory in the picture area removes this: see `00_smoke`.
- **The interrupt signal lasts 36 cycles.** An interrupt routine that ends with `EI` and `RET` before that is entered a second time in the same frame. Our capture tool does not show this, JSSpeccy does. Make the routine longer than that.
- **Switching the screen in the middle of a line works in steps of 16 dots,** because two cells are fetched together.
- **The safe cycles.** `trace` prints the cycle at which a write has ended. For a switch of the screen, take cycles whose remainder by 8 is **5, 6, 7 or 0**. With 1, 2, 3 and 4 our two emulators put the edge 16 dots apart,
  and we do not know which is right.
- **Port `$3FFD` instead of `$7FFD`:** the 128 looks only at A15 and A1, and with A14 = 0 the chip does not delay the write. Both emulators agree. Not tested on a real machine.

## LatentCapZX

A headless Spectrum 128 on the core of [SpectREM](https://github.com/mikedaley/web-spec) by Mike Daley. It computes one frame at a time, so runs repeat exactly, about 400 frames per second. No disk, no TurboSound.

- It starts with the ROM's menu and chooses Tape Loader at frame 150. Blocks are put into memory without waiting for the tape; unpacking takes its real time. The smoke test runs from frame 167.
- [emu/core.patch](emu/core.patch) corrects the core: no repainting of the screen, empty memory at the start, the clock of the 128, two cells per fetch, changes of bank 7 while it is on the screen.
- The ROMs are in SpectREM's repository. Amstrad allows passing them on with emulators. Never commit them here.
- **It warns if the demo uses the ROM** after the start: executed instructions, or bytes that were read.
- The palette index of the PNGs is the colour number: 0 to 7, plus 8 for BRIGHT.
- *Idle* counts `HALT` and short loops that write nothing and come back with the same registers.
- `CAP_KEYS="700:qp,706:-"` holds keys down; `_` is space, `^` is enter, `-` lets go. `CAP_JOY="700:f,706:0"` is a Kempston joystick.
- Called directly: `--watch 8E79:16` writes 16 bytes of RAM for every frame as CSV.
- Licence: MIT, as the core.

## How the tools were checked

[00_smoke](../00_smoke/src/main.asm) shows the 15 colours, switches the screen twice and the border once on each of 64 lines, plays 440 Hz and counts frames.

| Check | Result |
|---|---|
| 131 frames while the main loop changes its length | identical |
| The same with `-DNOHALT` | 3 different pictures, so the check can fail |
| Frame counter against emulator frames | 999 of 999, no overruns |
| Pitch | 439.84 Hz; the AY's divider gives 439.84 |
| Picture against JSSpeccy 3, 6 frames | 0 of 76,800 dots differ |
| `-DBIG`: rubbish in all eight banks, 52,169 bytes of tape | every loaded byte arrives, two blocks raw; JSSpeccy 3 loads the tape as well |

Ten known demos were compared too, see [reference_demos.md](../reference_demos.md). **Nothing has run on a real Spectrum.**

## Still to do

1. A music generator and a player for its register stream.
2. A picture converter.
3. A test of the paging port on a real machine or in a third emulator.
