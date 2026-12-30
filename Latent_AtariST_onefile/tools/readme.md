# Atari ST tools

Tools for Latent's Atari ST productions, built like the [Plus/4 tools](../../Latent_Plus4_onefile/tools/readme.md) and the [Spectrum tools](../../Latent_Spectrum128_onefile/tools/readme.md).
Every change to this folder gets an entry in [devlog.md](devlog.md), newest first.

## Setup

`apt install binutils-m68k-linux-gnu`, then `bash tools/setup.sh`. It builds LatentCapST from source, at pinned commits, into `atarist_work/tools/` (gitignored) and needs git, cmake, make and gcc.
`bash tools/setup.sh web` also builds the website's core. It takes `emcc` from the PATH (tested with Emscripten 3.1.6 from Ubuntu) or downloads Emscripten 3.1.61 itself, which built the current core.
The scripts need Node 22, the video and media modes ffmpeg, the audio check Python with NumPy. So far everything has been run on Linux only.

## Commands

```
node tools/build.mjs <dir> [--release] [--disk] [-DNAME=V]    assemble, link, relocate; checks file size and memory
node tools/capture.mjs <dir> sheet [s] [cols]        contact sheet of 16 frames + WAV -> <dir>/check/
node tools/capture.mjs <dir> shots f1,f2,...         PNG frames, 416x276 with borders + WAV
node tools/capture.mjs <dir> audio [s]               WAV + the YM2149's registers of every frame as CSV
node tools/capture.mjs <dir> dump f1,f2,...          the 512 KB of RAM
node tools/capture.mjs <dir> motion [s]              CSV per frame: changed dots, colours, address of the screen
node tools/capture.mjs <dir> check [s]               new pictures per second, late pictures, missed music calls
node tools/capture.mjs <dir> marks label,... [s]     raster lines on which the CPU passes these labels
node tools/capture.mjs <dir> video [s] [from]        MP4 of every frame with sound
node tools/capture.mjs <dir> media name:f,... f1,...,f16      release media -> <dir>/media/
                              all modes: --release (the published program)
node tools/preflight.mjs <dir>                       size, memory, relocations, .nfo, media, audio
```

`CAP_KEYS="700:14,704:-14"` presses and releases keys, as the ST's scan codes in hex: 39 is space, 14 is T. `ST_TOS=file` uses another TOS.

## Sources

- One source, `source/src/main.s`, may include others. It is GNU as: `--register-prefix-optional`, comments with `|`, hexadecimal numbers as `0x12`, local labels as `1:` and `1b`.
- Code and data go into `.text`, the rest into `.bss`. The build links the program at two addresses; the long words that differ are the ones TOS has to relocate. So absolute addresses must be long words on even places.
- `build/<name>.map.json` has the offset of every label. `marks` reads it.
- `--disk` writes a 720 KB floppy with the program in `AUTO`.

**The meter.** Keep four words behind the text `DBG!` in memory: pictures drawn, pictures late, music calls, and one of your own. `check` compares them between the middle and the end of the run and fails if a picture was late or
a call is missing. `00_smoke` has a small example.

## LatentCapST

A headless 520ST on the core of [Hatari](https://github.com/hatari/hatari), with its cycle-exact 68000, about 1,000 frames per second. It drives the libretro front end that is part of Hatari's sources, so it needs no SDL. Runs repeat exactly.

- It starts EmuTOS 1.3 (192 KB, GPL), which is in [site/atarist](../../site/atarist/license.md). The program runs from frame 85. Atari's TOS is copyrighted: never commit it.
- The video chip and the CPU start in "wakestate" 3, Hatari's default. A real ST has four of them, and demos that open borders have to cope with all.
- [emu/machine.c](emu/machine.c) is the machine, shared by the capture tool and the website. [emu/slim.py](emu/slim.py) removes the other processors from the web build: 2.5 MB instead of 16, 0.7 MB when sent compressed.
- Licence: GPL-2.0-or-later, as Hatari.

## How the tools were checked

[00_smoke](../00_smoke/src/main.s) shows the 16 colours, changes the background on 64 lines with timer B, plays a tone and counts frames.

| Check | Result |
|---|---|
| Frames 400, 401 and 1000 | identical |
| Tone | 439.75 Hz; the YM's divider gives 439.76 |
| `check` | no late picture, no missed call |
| `check` with `-DSLOW=1` | reports late pictures and fails, so the check can fail |
| MY TURN in the web core and in LatentCapST, frame 1500 | identical |
| The floppy image of MY TURN in Hatari 2.4.1 with the 512 KB EmuTOS | starts, no late picture |
| Player page in Chrome | sound never ran dry; restart, exit and keys work |

Both emulators are Hatari, in two versions. An independent second emulator and **a real ST are still missing.**

## Still to do

1. A packer. The limit is meant for packed files; so far programs are stored as they are.
2. A picture converter.
3. A comparison with an independent emulator, as the Spectrum section has it.
