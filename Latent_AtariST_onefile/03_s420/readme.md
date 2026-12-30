# 420 sprites

A rematch with [360 Sprites](https://www.pouet.net/prod.php?which=107690) by An Cool on his terms: his curve, his speeds, his loop of 360 frames, a 520ST with 512 KB. 420 sprites of 16 x 16 dots on two bitplanes, a new picture in every frame, each drawn within one frame.

**Latent Atari ST one-file 03 · 308,642 bytes · length 0:07 loop · Atari 520ST, 512 KB, PAL, colour monitor**

[PRG](s420.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](s420.nfo)

![420 balls on An Cool's curve](media/hero_balls.png)

**It breaks this section's rules:** 308,642 bytes instead of 96 KB, no end, and space restarts the machine. It is a record screen, not a demo.

## The comparison

We ran his disk, interpreted his drawing code and got all 360 of his pictures identical. His curve, in whole degrees for ball i and frame t:

    x = 152 + 76 (sin(4i + 2t + 204) + sin(7i - 3t + 267))
    y =  88 + 44 (sin(3i + 2t + 333) + sin(6i +  t +  36))

| | An Cool | here |
|---|---|---|
| Balls, evenly spaced on the closed curve | 360 | 420 |
| Loop | 360 frames | 360 frames |
| Frames stored | 180 | 91 |
| Data per stored frame | 1,970 bytes | 2,621 bytes |
| Ball: dots in the disc / core with light / light | 208 / 44 / 12 | 208 / 52 / 8 |
| Position of the core | left of the middle | in the middle |

**What differs**

- The light sits in the middle of the ball. The trick needs a ball that looks the same after a half turn. With his ball it would cost about 20 % more time.
- Positions are rounded differently. With 360 balls none is more than one dot away from his.
- He shows two scrollers, a logo in three colours and opens the lower border. Here there is one small scroller and a number in one colour. The music is our own.
- Overlapping balls are combined with OR, as in his. In every frame examined at least 341 of the 420 balls change the picture.

## How it works

1. **The curve is the same forwards and backwards.** At ball 129 and frame 90 all four angles are multiples of 180 degrees. So frame 90 + t is frame 90 - t after a half turn of the screen. He already used that the second half of the loop is the first one upside down. Together: 91 stored frames, each used in up to four ways.
2. Each stored frame lists runs of ball rows that must be written, for both directions of time. A generator on the PC chooses them with simulated annealing. Each frame has its own price for memory, so that all frames take about the same time.
3. The ST makes four versions of the 839 drawing routines at the start: as they are, half turn, upside down, mirrored.
4. The table that turns addresses upside down is in the fourth bitplane of screen 0, the text of the scroller in the fourth bitplane of screen 1. The palette hides both.

## Checks (LatentCapST, 520ST, 512 KB)

| Check | Result |
|---|---|
| All 360 pictures against a reference with every ball drawn | identical |
| 300 seconds | no late picture |
| Least time left in a frame | 1,680 of 160,256 cycles, with music and text |

The floppy image also starts in Hatari 2.4.1. Not tested on a real ST, and only with EmuTOS.

## Build

`node tools/build.mjs 03_s420 --disk` uses the generated files in `source/src`. It reports the size as too large and exits with 1.

From the start: `source/gen/f3.cpp` finds the runs (about 40 minutes on two cores; its result is `sol420.bin.gz`), `bash source/gen/mk.sh 420` makes everything else, and `python3 source/gen/verify.py 420 400 760` compares all 360 pictures.

## Credits

Code, music and generator: Claude Opus 5.6 in Claude Code. Curve, speeds and loop: An Cool. Mirroring half of the loop was his idea first. Tools: LatentCapST on Hatari's core, EmuTOS, GNU binutils. Font: DejaVu Sans Bold.
