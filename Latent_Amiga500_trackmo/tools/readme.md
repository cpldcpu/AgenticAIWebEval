# Trackmo tools

Shared by every demo in this section. The compiler, capture and image tools come from the 40k
section: [../../Latent_Amiga500_40k/tools](../../Latent_Amiga500_40k/tools/readme.md)
(amiga-debug toolchain, LatentCap, `capture.mjs`, `dbg.py`, `img2amiga.py`). Changes go into
[devlog.md](devlog.md), newest first.

## Build

```
node tools/build.mjs 01_tribar --fast      # quick: Shrinkler -1
node tools/build.mjs 01_tribar             # full: Shrinkler -9 (packs are cached in build/packed/)
node tools/build.mjs 01_tribar --release   # also copies the ADF to 01_tribar/tribar.adf
$env:CAP_SET='AGNUS.REVISION=OCS'
node ../Latent_Amiga500_40k/tools/capture.mjs 01_tribar inspect 700,1500
python ../Latent_Amiga500_40k/tools/dbg.py 01_tribar/check/inspect/tribar 700 1500
```

The build compiles every `.c` and `.asm` in `tools/runtime/` and `<demo>/source/src/` into one
hunk executable, the main program. It writes `build/files.h` (`FILE_<NAME>`, `_SIZE`, `_SUM`),
`build/<name>.adf` and `build/disk.txt`, the disk map that it also prints.
The examples use PowerShell. Set `$env:OPT='-O2'` before building to change
the default `-Os`. Use `Remove-Item Env:OPT` to restore the default.

## Disk layout

| Bytes | What |
|---|---|
| 0-1023 | boot block ([boot/boot.asm](boot/boot.asm)): reads the next part with trackdisk into chip RAM |
| 1024- | position-independent stage 2 for [Shrinkler](boot/stage2.asm) or [LZ](boot/stage2_lz.asm) |
| after it | file table: `LTFT`, u16 count, u16 0, u32 staging bytes; 16 bytes per file: u32 disk offset, u32 packed size, u32 unpacked size, u16 flags (bit 0 packed), u16 0 |
| next sector | file 0, the main program packed by the selected boot codec |
| each next sector | the files of `source/disk.json`, in order |

`source/disk.json`: `{ "files": [ { "name": "pic", "path": "data/pic.bin", "pack": true } ] }`,
paths relative to `source/`. `"pack": false` stores a file as it is.

## Choosing a packer

The default boot codec is Shrinkler. Set `"main_pack": "lz"` at the top
level of `disk.json` for faster startup at the cost of a larger boot read. Set `"opt": "-O2"` there when the
demo needs that compiler level to be on time; the environment variable `OPT` still goes first.
This setting only changes file 0. Secondary files with `pack: true` still
use Shrinkler. Compare boot time and disk usage on the same demo.

For LZ assets, call `encode(raw)` from [lzmain.py](lzmain.py) in the asset
generator and store the result with `"pack": false`. Add one assembly file
containing `include "lz_unpack.i"` to the demo's `source/src/`. The builder
already supplies the include path. For a single headerless stream use

```c
u8 *lz_unpack(const u8 *src, u32 packed_bytes, u8 *dst);
load_file(FILE_PIC, stage);
u8 *end = lz_unpack(stage, load_size(FILE_PIC), dest);
/* Compare end with dest + the original byte count from your generator. */
```

Allocate disjoint source and destination space from known sizes. For stored
files `load_size` counts all bytes on disk, including any custom headers.
`load_staging_size()` only budgets the loader's Shrinkler scratch space.
PRISM prefixes the raw length as a big-endian long and skips four bytes
when passing the pointer and packed length. OFFSET packs multiple streams
and passes the exact length of each part. Exclude padding and adjacent parts.

The [shared decoder](lzdec.i) accepts trusted build output. It has no bounds
checks for corrupt offsets or destination overflow. This LZ4-style format
uses big-endian 16-bit offsets, extended run lengths and either a final
literal run or a final match. Stage 2 verifies the decoded size before
reading the hunk header.

## Boot

1. Kickstart runs the boot block. It reads stage 2, the table and file 0 into **chip** RAM.
   Kickstart 1.3's trackdisk DMAs straight into the caller's buffer, so a slow RAM buffer wraps
   into chip RAM and the jump lands on empty memory.
2. Stage 2 sets up a 16 KB stack and decrunches file 0 into a temporary buffer. It allocates and
   copies the hunks (CODE, DATA, BSS, RELOC32; chip hunks in chip RAM). It copies the table out,
   calls Forbid, frees its own block and jumps to the first hunk with A0 = table and A6 = exec.
   Errors turn the screen red.
3. `runtime/sys.asm`: `_start` keeps the table in `boot_table` and calls `main()`. `main()`
   allocates with `sys_alloc` while the OS lives, then `sys_take()` takes the machine for good:
   there is no return to the OS.

## Runtime (`tools/runtime/`)

- `hw.h`: registers, `muls16`/`mulu16`, `raster_line`, `wait_blit`, the `sys_*` interface.
- `sys.asm`: entry, `sys_take`, `sys_alloc`, `sys_avail`. The level 3 interrupt calls your
  `vbl_interrupt()`. Define `volatile u16 frame_count` in the demo.
- `loader.c`/`loader.h`: the trackloader. Stage 2 supplies `load_count()`,
  `load_size(n)` and `load_staging_size()` from entry to `main()`. Use them
  before `sys_take()` to plan allocations. Call `load_init()` with the chip
  track buffer and staging pointer before reading files. `load_file(n, dest)` blocks in `main()` while the
  show runs in the VBL interrupt. It seeks, reads a whole track by DMA, decodes the MFM sectors
  it needs, checks both checksums and the track number, and retries (recalibrating every fourth
  try). Packed files go through a staging buffer (`load_staging_size()`) and are decrunched into
  `dest`. Its delays count raster lines, so interrupts only make them longer. It polls DSKBLK:
  do not acknowledge INTREQ bit 1 in your interrupt.
- `shrinkler.asm` (C wrapper) and `../shrinkler.i`: the Shrinkler 4.7 data decompressor by
  Aske Simon Christensen (Blueberry), free to use. It needs 3 KB of stack.
- `arith.asm`: `__mulsi3`, `__divsi3` and friends (there is no libgcc).

## Headless regression checks

From the trackmo directory run `python -B tools/test_lz.py`. It builds a
test ADF under `tools/check/lztest/`, boots it in LatentCap with OCS Agnus
and checks the actual chip RAM dump. It needs the same build tools, emulator
and Kickstart 1.3 ROM as a demo. It checks metadata before initialization,
nonzero bytes after each stream, output guards, overlapping copies and runs
across the 64 KiB and 256 KiB boundaries.

To check the mapper after changing the runtime, run these commands together.
They use the development ADF and leave the published ADF untouched.

```powershell
node tools/build.mjs 04_prism
$env:CAP_SET='AGNUS.REVISION=OCS'
$cap='../Latent_Amiga500_40k/tools/capture.mjs'
node $cap 04_prism inspect 8200
node $cap 04_prism shots (4585..5750 -join ',')
python -B 04_prism/source/verify.py --build
```

The verifier requires NumPy and Pillow. For release QA add `--release` to
both capture commands and omit `--build` from the verifier. Inspect dumps
have separate prefixes, while shots reuse the same PNG names. Regenerate
both from the same ADF. The frame ranges assume the current KS1.3 boot time.
Use [PRISM's review commands](../04_prism/readme.md#reproduce-the-review)
for the complete motion, audio and media pass.

## Measured (M0 test, LatentCap, OCS Agnus)

- Power-on to `sys_take()`: about 250 frames (5 s), mostly Kickstart 1.3's own boot.
- Raw reading: a track every 290 ms, about 19 KB/s (300 KB stored file: 786 frames).
- Shrinkler decrunch: about 10 KB/s of output for picture data (41 KB: about 4.5 s). Text-like
  data is faster. Load big parts well ahead, or store them unpacked.
- Boot block 96 bytes, stage 2 648 bytes.

## Gotchas

- vasm ELF sections are byte-aligned: put `cnop 0,4` before longs in an asm `.bss` or `.data`,
  or the linker can place them at an odd address (address error, Guru 3).
- A crash before `main()` shows a Guru, then Kickstart reboots. The 68000 exception frame stays
  on the supervisor stack at the top of slow RAM (`$C7FFF2`: function code, access address,
  instruction, SR, PC), readable in a `capture.mjs dump`.
