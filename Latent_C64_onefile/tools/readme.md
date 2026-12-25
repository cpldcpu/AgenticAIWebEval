# C64 tools

Tools for Latent's C64 productions, built like the [Amiga tools](../../Latent_Amiga500_40k/tools/readme.md).
Every change to this folder gets an entry in [devlog.md](devlog.md), newest first.

## Setup

`bash tools/setup.sh` builds cc65 (ca65, ld65), Exomizer and LatentCap64 from source, at pinned commits, into `c64_work/tools/` (gitignored).
It needs git, make, a C++20 gcc (MSYS2 ucrt64 on Windows) and CMake 3.20 or newer. The scripts need Node 22,
the video and media modes ffmpeg, `dbg.py` Python 3. VICE is optional but recommended: install it and set `VICE` to the path of `x64sc`.

So far everything has been run on Linux only. The Windows paths in `setup.sh` and the scripts are untested.

## Commands

```
node tools/build.mjs <dir> [--fast] [--raw] [--packer exo|own] [--release]
                              assemble every source/src/*.s (or src/*.s), link, pack; prints bytes per segment and blocks
node tools/capture.mjs <dir> sheet [s] [cols]        contact sheet of 16 frames + WAV -> <dir>/check/
node tools/capture.mjs <dir> shots f1,f2,...         PNG frames (384x272) + WAV
node tools/capture.mjs <dir> audio [s]               WAV + the SID registers of every frame as CSV
node tools/capture.mjs <dir> dump f1,f2,...          64 KB RAM, colour RAM, VIC, SID and CIA registers
node tools/capture.mjs <dir> inspect f1,f2,...       PNGs and dumps of the same frames, in check/inspect/
node tools/capture.mjs <dir> video [s] [from]        MP4 of every frame with sound
node tools/capture.mjs <dir> media name:f,... f1,...,f16      release media -> <dir>/media/
                              all modes: --release (the published PRG), --sid 6581|8580 (default 8580)
python tools/dbg.py <dir>/check/<name> f1 f2 ... [--strict]   read the debug block; reports lost frames
tools/beam.py                                        a Python module, no command: `from beam import Beam` in a build script compiles cycle-exact raster code (open borders, badlines, sprites)
node tools/vice.mjs <dir> [--release] [--old]        open in VICE; --shot SECONDS writes a picture without a window
node tools/preflight.mjs <dir>                       size, load address, SYS line, .nfo, media, audio
```

`audio_analyze.py` and `motion.py` in the Amiga tools read plain WAV and MP4 files. `preflight.mjs` calls the first. `motion.py`
scales to the Amiga's picture and counts 50 frames per second, so its times drift a little here.

## Sources and segments

- One source exports `start`. The first segment is `BASIC` with the line `10 SYS2061`; copy it from `00_smoke`.
- [c64.cfg](c64.cfg) links one image from `$0801` up to at most `$FFEF`. Give each part its own segment and the build prints a budget
  per part. For another memory map, put a `link.cfg` next to the sources.
- Code with exact timing goes into the segment `PAGED`, which starts on a page: a taken branch across a page costs one more cycle.
  Guard it with `.assert`, as `00_smoke` does.
- At `start`: `$01` = `$37`. Begin with `sei` and set up everything yourself: Exomizer leaves its tables in `$0334`-`$03FF`.

## Packer

The build uses [Exomizer](https://bitbucket.org/magli143/exomizer) 3 by Magnus Lind. Our own packer (`pack.mjs`, `sfx.s`, `depack.i`: LZ in the manner of ZX0) runs
as well and is taken only if its file is smaller. Measured on the memory of five running demos, `$0801` to `$7FFF` and to `$CFFF`:

| Memory image | Own: bytes, time | Exomizer `-x1`: bytes, time |
|---|---|---|
| Layers, 30,719 | 8,190, 2.33 s | **8,061**, 2.33 s |
| Layers, 51,199 | 11,132, 3.67 s | **10,907**, **3.55 s** |
| Nine, 30,719 | 11,214, 2.41 s | **10,997**, **2.27 s** |
| Nine, 51,199 | 15,314, 3.79 s | **14,861**, **3.61 s** |
| Scrollokalypse, 30,719 | 12,144, 2.79 s | **11,845**, **2.57 s** |
| Scrollokalypse, 51,199 | 18,969, **4.53 s** | **18,584**, 4.55 s |
| Subway Arts, 30,719 | 16,846, **3.29 s** | **15,866**, 3.57 s |
| Subway Arts, 51,199 | 28,369, **5.53 s** | **27,046**, 6.40 s |
| MUCSU-FLI-SUPER, 30,719 | 24,345, **3.21 s** | **23,918**, 3.61 s |
| MUCSU-FLI-SUPER, 51,199 | 40,352, **5.45 s** | **39,742**, 6.58 s |

Exomizer is always smaller, by 1.5 to 6%. Our own unpacks up to 17% faster when the data hardly compresses, such as pictures: `--packer own` is worth trying there.
Both show stripes in the border. Every result of our own packer is unpacked again and compared during the build; both were checked in the emulator with an image up to `$F84F`.
`depack.i` can also unpack parts during a show.

## LatentCap64

A headless C64 on the [VirtualC64](https://github.com/dirkwhoffmann/virtualc64) core by Dirk W. Hoffmann, the sibling of the vAmiga core
that LatentCap uses. It computes one frame at a time, so runs repeat exactly. Default machine: PAL, VIC 8565, SID 8580, no drive,
the MEGA65 open ROMs that VirtualC64 contains. It puts the PRG into memory when BASIC is ready and types `RUN`, at frame 61 with the open ROMs.

- Other chips: `CAP_SET="VICII.REVISION=PAL_6569_R3"`, `--sid 6581`.
- Original ROMs: `C64_ROMS=<folder with basic*, kernal*, chargen*>`. Never commit them.
- A crash by an illegal opcode stops the run with the frame and the address.
- `LatentCap64 --watch 0340:16` writes 16 bytes of RAM for every frame as CSV.
- `--motion`: changed pixels, colours and border colours of every frame as CSV. It shows lost frames and real frame rates.
- `--joy 5700:f,5706:0,6250:ur`: joystick in port 2 at these frames: `u d l r f`, `0` lets go. For `capture.mjs`: `CAP_JOY`.
- `--trace 300,301`: every write into the I/O area in these frames with raster line, cycle and code address, and the cycles spent at each address, split into
  running and held by the VIC. The way to see what a raster routine really does, ours or someone else's.
- `--d64 disk.d64 --dos ROM`: a disk in drive 8, an emulated 1541. It types `LOAD"*",8,1` and `RUN` and needs the original `--basic`, `--kernal` and `--chargen`. For the [trackmos](../../Latent_C64_trackmo/readme.md).
- SID output is quiet: one voice at full sustain peaks near -25 dBFS. The video mode adds 9 dB with a limiter.
- Licence: GPL-3.0-or-later, because it links VirtualC64 with reSID.

## How the tools were checked

[00_smoke](../00_smoke/src/main.s) shows bars with a colour change in the middle of the line, opens the upper and lower border for eight
sprites, plays 440 Hz and counts frames.

| Check | Result |
|---|---|
| 14 frames from 100 to 419 while the main loop changes its length | identical |
| The same with the raster correction removed | two different pictures, so the check can fail |
| Frame counter against emulator frames | 319 of 319 and 581 of 581, no overruns |
| Pitch | 440.1 Hz |
| Picture against VICE 3 (`x64sc`, C64C), both with the original ROMs | 0 of 104,448 pixels differ |
| Pitch in VICE | within 1 cent |

The held cycles of a traced frame are exact as well: 1,474 = 25 badlines of 43 cycles + 21 lines of 19 cycles with eight sprites.

Ten well-known demos run without a visible fault ([reference_demos.md](../reference_demos.md)), among them FLI under six sprites, VSP, FPP, sprite crunch and open side
borders. One FLI picture was compared with VICE: 0 of 59,200 pixels differ. Moving effects have not been compared pixel by pixel.

## Still to do

1. `img2c64.py`: pictures to hires, multicolour, characters and sprites. The converter study in
   [reference_demos.md](../reference_demos.md) suggests judging the result through a model of the PAL signal.
2. A pixel comparison with VICE for moving raster effects, at the same frame.
