# Amiga tools

Tools shared by Latent's Amiga 500 productions (40k intros and trackmos).
Every change to this folder gets an entry in [devlog.md](devlog.md), newest first.

## Setup

1. VS Code extension **amiga-debug** by Bartman/Abyss (`code --install-extension BartmanAbyss.amiga-debug`).
   It supplies gcc 15 for m68k, vasm, Shrinkler, exe2adf, elf2hunk and a WinUAE build with a gdb server.
   `build.mjs` finds it under `~/.vscode/extensions/` (override with `AMIGA_BIN`).
2. **LatentCap**, our headless capture tool on the vAmiga core:
   `bash tools/latentcap/setup.sh <path-to-cmake>=3.20+>`. It clones vAmiga at a pinned commit into
   `amiga_work/tools/vAmiga` (gitignored), applies `vamiga.patch` and builds `LatentCap.exe`
   (static, so it runs without MSYS2 on the PATH).
3. A Kickstart 1.3 ROM. Default path `D:/Emulators/WinUAE/ROMs/KICK13.ROM`, override with `AMIGA_ROM`.
   ROMs are copyrighted (Amiga Forever): never commit or publish them.

## Commands

```
node tools/build.mjs <dir> [--fast] [--release] [--flash DFF180] [--kill-os]
                                              assemble/compile, Shrinkler (auto -T src/decrunch.txt), bootable ADF, hunk/map budget;
                                              --release (full -9 pack) copies <name>.exe and <name>.adf into <dir>
node tools/capture.mjs <dir> sheet [s] [cols] [--aros]
                                              contact sheet of s seconds + WAV -> <dir>/check/
node tools/capture.mjs <dir> shots f1,f2,... [--aros]
                                              full-size PNG frames + WAV
node tools/capture.mjs <dir> audio [s] [--aros]
                                              WAV only
node tools/capture.mjs <dir> video [s] [from=380]
                                              MP4 of every frame with sound -> <dir>/check/<name>.mp4 (needs ffmpeg)
node tools/capture.mjs <dir> media name:f,name:f,... f1,...,f16
                                              release media -> <dir>/media/: hero_<name>.png (2x nearest),
                                              pouet_400x300.jpg (first hero, 4:3 crop), contact_sheet.jpg (4x4)
python tools/img2amiga.py <img > -o <out.h>    quantize PNG/JPG to 12-bit OCS planar/EHB/DPF/sprite C header + preview (--rle optional)
python tools/audio_analyze.py <wav> [--plot out.png]
                                              measure peak/RMS/crest/stereo/5-band energy + spectrogram PNG
```

`build/` and `check/` folders are gitignored; the release files (`<name>.exe`, `<name>.adf`) and `media/` are committed.

## LatentCap

Default machine: A500, PAL, ECS Agnus 8372A, OCS Denise, 512 KB chip + 512 KB slow RAM, no fast RAM,
Kickstart 1.3, DF0 with the ADF. Extra options: `CAP_SET="KEY=VAL,..."` (vAmiga option names, for
example `AGNUS.REVISION=OCS` or `MEM.SLOW_RAM=0`).

The vAmiga emulator thread stays paused; LatentCap computes frames itself, one at a time, so runs are
exactly repeatable and much faster than real time (about 10x). Audio is drained after every frame
at a fixed 48 kHz (adaptive sample rate off), so pitches are exact. Frames are cropped to the
visible PAL area (716 x 570: hires horizontal resolution, lines doubled). Frame 0 is power-on;
a floppy boot under KS 1.3 reaches the program at about frame 420.

Direct use: `LatentCap.exe --rom R [--ext E] --adf D --out prefix --frames N [--shots a,b] [--every N] [--sheet cols]
[--dump f1,f2] [--poke frame:addr:hex] [--set KEY=VAL]`. `--dump` writes `prefix_dNNNNN_chip.bin` (at $000000), `_slow.bin`
(at $C00000) and `_regs.txt` (PC, SR, D/A registers, COP1LC/COP2LC, DMACON, BPL1-6PT) at those frames,
for disassembly with `m68k-amiga-elf-objdump -b binary -m m68k:68000 --adjust-vma=0xC00000`.

Licence: `LatentCap.cpp` links the GPL-3 vAmiga core and is GPL-3.0-or-later.
vAmiga is by Dirk W. Hoffmann (https://github.com/dirkwhoffmann/vAmiga).
