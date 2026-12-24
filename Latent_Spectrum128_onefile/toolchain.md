# Toolchain for the Spectrum 128 section

Research and first tests, made on 2026-12-24 by Claude Opus 5.6 on Linux. Everything marked **tested** was built and run here; the rest is from documentation.
The result is in [tools/](tools/readme.md); this file keeps the reasons and the measurements.

## Choice

| Job | Choice | Licence | State |
|---|---|---|---|
| Assembler | [sjasmplus](https://github.com/z00m128/sjasmplus) `12c8bd5` | BSD | **tested** |
| Packer | [ZX0](https://github.com/einar-saukas/ZX0) `ecde3a2`, "turbo" unpacker | BSD-3 | **tested** |
| Packer for unpacking during an effect | [LZSA1](https://github.com/emmanuel-marty/lzsa) `15ee2df` | zlib, CC0 | **tested** |
| Music | our own song source, played as a packed AY register stream: [psg_compressor](https://github.com/vasilenkoroman/psg_compressor) `f71f35c` | MIT | packer **tested**, player not |
| Headless capture | our own `LatentCapZX` on the core of [SpectREM](https://github.com/mikedaley/web-spec) `3c10476` | MIT | **tested** |
| Second emulator | [JSSpeccy 3](https://github.com/gasman/jsspeccy3) `cf886f3`, headless in Node | GPL-3 | **tested** |
| Website player | JSSpeccy 3; its core is a WebAssembly file of 139 KB | GPL-3 | core **tested**, page not |

All of it builds from GitHub in a few minutes, without an account and without Windows.

## Target: which machine

**The original Spectrum 128, PAL** (the later grey +2 has the same video timing). One `.tap`, started from the machine's Tape Loader.

| | Spectrum 128, +2 | Pentagon 128 |
|---|---|---|
| Cycles per frame, per line, lines | 70,908 / 228 / 311 | 71,680 / 224 / 320 |
| Frames per second | 50.02 | 48.83 |
| Video chip stops the CPU | yes: `$4000`-`$7FFF` and the odd banks, while the picture is drawn | never |

- The Pentagon, common in the Russian scene, is easier to program, but it has another line length. Raster code for one shows garbage on the other.
- Eight of our ten reference demos were released as a tape file that runs on the 128.
- The odd banks are slow memory. Screens are in 5 and 7. So put code and tables with exact timing into 2, 0, 4 or 6.
- The +2A and +3 have another timing of the waits and other slow banks. Not a target.

**The size limit is the machine's memory: 131,072 bytes for the `.tap`, nothing loaded during the show.** The reference demos that load only once have 44 to 100 KB. Demos here may therefore be twice as large as on the
C64 (51,201) and the Plus/4 (60,673); keep that in mind when comparing them.

## Assembler

sjasmplus knows the 128's banks (`DEVICE ZXSPECTRUM128`, `SLOT`, `PAGE`), writes `.tap` and `.sna` itself and is actively developed. STOPgenocide is built with it on Linux.
ganzfeld used pasmo, which has no banks.

- A shallow clone has no submodules, and the default build fails (`LuaBridge.h` missing). `make USE_LUA=0` works.
- `SAVETAP` warns if the program ends below `$5E00`; harmless for a start address of `$8000`.

## Packers, measured

28 memory banks of 16,384 bytes, taken from six running demos, unpacked from fast to fast memory. Every result was compared with the original. Averages:

| Packer, unpacker | Packed | Time | Frames of the 128 | Cycles per byte |
|---|---|---|---|---|
| upkr | **7,829** (47.8%) | 50,608,986 | 714 | 3,089 |
| ZX0, standard | 8,562 (52.3%) | 1,075,062 | 15.2 | 65.6 |
| ZX0, turbo | 8,562 (52.3%) | 862,076 | 12.2 | 52.6 |
| apultra, fast | 8,889 (54.3%) | 1,311,342 | 18.5 | 80.0 |
| LZSA2, fast | 8,987 (54.9%) | 663,677 | 9.4 | 40.5 |
| LZSA1, fast | 9,721 (59.3%) | **474,063** | **6.7** | **28.9** |

- **ZX0 turbo is the default.** 48 KB take under a second.
- LZSA1 costs 1.2 KB more per bank and needs little more than half the time. For parts that are unpacked while something moves.
- upkr needs 14 seconds per bank. Only for a 4K section, if there ever is one.
- [salvador](https://github.com/emmanuel-marty/salvador) writes the same format as ZX0 and is said to pack much faster. Built, not compared.

## Music

- Three square waves, one noise, one envelope for all, 16 levels of volume. The envelope can run at the speed of a tone and then serves as a bass with a sharp sound.
- **The usual way** is a song in Vortex Tracker (`.pt3`), a Windows program with a mouse. A forum post puts its [player](https://spectrumcomputing.co.uk/forums/viewtopic.php?t=2972) at about 5,000 cycles per frame
  and up to 10,000 when a pattern changes: up to 14% of a frame, and hard to plan for.
- **Better for an agent:** the song as source text, as in our other sections. A generator plays it on the PC and writes the 14 registers of every frame (`.psg`). The Spectrum only plays the packed stream. Stardust's demos
  write 4 registers per frame on average, as such a player does.
- psg_compressor promises at most 799 cycles per frame at levels 0 and 1. Tested with one song of 3,024 frames: 25,543 bytes became **9,856, the longest frame 778 cycles** by the packer's own count.
  It needs `-include memory` with a current gcc.
- **Those 3,024 frames are one minute.** Three minutes could take 30 KB, almost two banks and much more than a `.pt3`; repeated patterns help. [nancy](https://github.com/alexanderk23/nancy) packs smaller according to its own table, but needs 3.6 KB of buffers and has **no licence**: ask before using it.
- TurboSound (two AY chips) is an expansion. Not a target.

## Emulator core

| | SpectREM (web-spec) | JSSpeccy 3 | Spectral | zx (kosarev) |
|---|---|---|---|---|
| Language, licence | C++20, MIT | AssemblyScript, GPL-3 | C, Unlicense, **but parts are GPL and "proprietary"** | C++ and Python, MIT |
| 128 / Pentagon | yes / no | yes / yes | yes / yes | in development / no |
| Without a window | yes, after a small driver | yes, in Node | no, interface and machine are one file | yes |

SpectREM is the right base for the capture tool: small, readable, free licence, compiles with gcc in about a minute. **Six things had to be changed:**

1. **It writes into the screen on its own.** When memory at the address of the user graphics changes, the core searches the screen for the old character and repaints it. The real machine does not do that; in a demo it can damage
   the picture without any other sign.
2. The memory is filled with random numbers at the start. Every run would differ.
3. The 128 runs at 3.5 MHz instead of 3.5469. A frame gets 972 samples of sound instead of 960, so a video would be 1.3% too long.
4. When bank 7 is on the screen, writes to it are not drawn at the right moment.
5. A switch of the screen in the middle of a line works in steps of 8 dots. The real chip fetches two cells in one go, so the steps are 16 dots.
6. The sound has a constant offset, because the AY only pushes upwards.

The first five are in [core.patch](tools/emu/core.patch), the sixth is in LatentCapZX. For the study there was also a Pentagon and a disk controller; the section does not need them.

**ROMs.** Amstrad has [allowed](https://www.github.com/maziac/DeZog/blob/main/documentation/amstrad-rom-permissions.txt) passing on its Spectrum ROMs with emulators, if the copyright note stays; one project names Sky as today's owner.
So the website may show the real start menu. The rule "nothing from the ROM" is still worth keeping: no calls and no character set after the start. TR-DOS is not covered by that permission.

## How far it can be trusted

| Check | Result |
|---|---|
| 13 demos from start to end | no visible fault |
| 31 moments of ten demos, four frames each, against JSSpeccy 3 | 25 identical in every dot, 6 not, see [reference_demos.md](reference_demos.md) |
| the smoke test against JSSpeccy 3 | identical |
| AY tone, divider 252 | 439.8 Hz, expected 439.8 |
| Unpackers | 168 runs, every byte right |

**Open: the exact cycle at which a write to the paging port takes effect.** The emulators are 4 cycles apart. On half of all cycles that makes no difference; [tools/readme.md](tools/readme.md#the-rhythm-of-the-video-chip) lists them.
