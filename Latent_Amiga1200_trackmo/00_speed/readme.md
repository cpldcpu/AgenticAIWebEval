# 00_speed: a test disk

Not a production. It shows a HAM8 picture with eight 64-pixel sprites and measures small loops, with the display off and on, in chip and in fast RAM.
It answers two questions: do the tools and emulators handle AGA, and how fast is the emulated machine?

```
python 00_speed/source/pic.py                                             # the picture and the sprites
node ../Latent_Amiga500_trackmo/tools/build.mjs 00_speed --fast
node ../Latent_Amiga500_40k/tools/capture.mjs 00_speed inspect 1500       # MACHINE=a1200-030 for the other machine
python tools/speed.py 00_speed/check/inspect/speed_d01500_chip.bin
```

## Results (2026-12-23)

The picture is right: in LatentCap every pixel outside the sprites equals the converter's own output.

Processor clocks per step; memory in MB/s. The display is off; with 8 planes and 8 sprites on, chip RAM is 12–18 % slower.

| | A1200, LatentCap | A1200, WinUAE | 68030/50, LatentCap | 68030/50, WinUAE |
|---|---|---|---|---|
| `muls.w` | 27.4 | 22.4 | 27.6 | 22.2 |
| `muls.l` | 43.4 | **4.4** | 43.7 | **4.4** |
| `divu.w` + `move.l` | 46.4 | 38.5 | 46.7 | 38.2 |
| read chip | 4.6 | 6.9 | 7.1 | 7.1 |
| write chip | 6.6 | 6.9 | 7.1 | 7.1 |
| read fast | – | – | 31 | 40 |
| write fast | – | – | 45 | 41 |
| a pixel of a turned texture | 24.7 | 16.6 | 15.5 | 14.0 |

- **WinUAE's `muls.l` is far too fast** (Motorola's manual: over 40 clocks). A demo that uses it may look fine there and miss frames on a real machine.
- LatentCap is the more cautious of the two almost everywhere. Neither is exact, and there is no measurement from a real A1200 yet.
- LatentCap needs three settings that are easy to miss: `CPU.OVERCLOCKING` (without it the 68020 runs at 7 MHz), `MOBO.MODEL=A1200`
  (without it the bus is 16 bits wide) and, for the 16 MB, `MOBO.MODEL=A4000`. `machines.mjs` sets them.

## In the browser

[amiga1200](https://github.com/laurent-67370/amiga1200) (WinUAE and PUAE in WebAssembly) ran this disk in Chrome, also with the free AROS ROM:

| machine | mode | on our PC (16 threads) | speed of the machine |
|---|---|---|---|
| A1200 | cycle-exact, PUAE | 50 fps, 66 % load | as WinUAE |
| A1200 | cycle-exact, WinUAE 6 | 50 fps, 85 % load | as WinUAE |
| 68030/50 | cycle-exact | 26 fps: too slow | as WinUAE |
| 68030/50 | not exact, `cpu_throttle=3000` | 50 fps, 71 % load | texture loop 14.3 clocks; chip RAM about 7 times too fast |

vAmigaWeb, which plays the demos on our site, now has AGA and the 68030, too. It ran both 4k intros in real time, with the AROS ROM it brings along
(`CPU_REVISION=5`, `CPU_OVERCLOCKING=7`, `MOBO_MODEL=A4000`, `Z3_RAM=16384`).
