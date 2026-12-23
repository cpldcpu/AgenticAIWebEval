# SUPERPOSITION / Latent Amiga 1200 4k 01

![A small network remembers the Girl with a Pearl Earring](media/hero_pearl.png)

A 4k intro for the Amiga 1200 with a 68030. A small neural network paints the screen, pixel by pixel, while you watch. It starts as noise,
remembers five paintings and its own name, and forgets everything again.

[Contact sheet](media/contact_sheet.jpg) | [Disk](superposition.adf) | [Amiga executable](superposition.exe) (3,940 bytes)

## Watch

Boot `superposition.adf`, or start `superposition.exe` from the shell. It needs an Amiga 1200 with a 68030 at 50 MHz, 16 MB of fast RAM and PAL. The show
goes round after 73 seconds. The left mouse button ends it.

## What you see

The picture is not stored anywhere, neither as pixels nor in blocks. There is only one formula:

```
f(x, y) = F1(p1(x) + q1(y)) + F2(p2(x) + q2(y)) + ... + F5(p5(x) + q5(y))
```

Every p, q and F is a curve of one variable. That is a network of the Kolmogorov-Arnold kind: it learns the curves instead of weights. The name comes from the
superposition theorem behind it. The lines around the picture are the curves p (below) and q (on the right) at this moment, not decoration.

A painting is 484 numbers of 8 bits: the control points of the 20 curves and eight colours. When one painting turns into the next, nothing is faded.
The numbers themselves move from one set to the other, and the network draws whatever lies between them. The noise at the start is the same data, read from
the wrong address.

| Seconds | Picture |
|---|---|
| 0 | Noise |
| 0-10 | Leonardo da Vinci, Mona Lisa |
| 10-21 | Hokusai, The Great Wave off Kanagawa |
| 21-31 | Johannes Vermeer, Girl with a Pearl Earring |
| 31-42 | Vincent van Gogh, The Starry Night |
| 42-52 | Caspar David Friedrich, Wanderer above the Sea of Fog |
| 52-62 | LATENT |
| 62-73 | Back into the noise |

## How it works

- **Five terms, five address registers.** One term is an addition and a table lookup, so the five F tables sit in a1-a5, already shifted by q(y) for the
  line. The tables return luminance and chroma in one word. Two values of p are fetched with one long read. The stack pointer holds the table that turns the sum into a colour,
  because no other register is left.
- **128 x 96 results, 256 x 192 pixels.** The pixel between two columns uses the mean of their sums, before the sum becomes a colour. AGA shows every line twice.
- **Colour**: 32 steps of luminance by 8 of chroma, interpolated from eight learned colours, with a 4 x 4 ordered dither. A new 24-bit palette is calculated all the time, half of it for each picture.
- **Speed**: a steady 16.7 pictures per second. Of three fields, the network takes about 1.4, the conversion from bytes to planes 1.0, the curves 0.3.
- **Sound**: the harp and the bass are one plucked string, noise in a loop of 64 samples that gets duller with every turn. The melody is a wave of two parabolas. 5/4 time, D minor.
- **Training** happened on a PC, with the rounding, the 8 bits and the slow breathing of the curves built into the training. 128 random starts per picture, the best one is
  kept. A term in the loss keeps the steps between neighbouring numbers small, which packs better.

## Build

```sh
node ../../Latent_Amiga500_40k/tools/build.mjs . --release      # needs only src/
python source/check.py                                         # what the 68030 should draw, from the same numbers
python source/export.py <folder> mona:6 ...                  # trained numbers -> src/net.i, src/data.i
python source/train.py mona 5 128 7000 1.2e-6                  # name, seed, starts, steps, weight of the size; needs PyTorch and the paintings in img/
```

`--define DEBUG=1` writes the beam position after every stage to chip RAM. `--define EXITAFTER=300` leaves after 300 fields.

## Tested

- LatentCap (vAmiga) with Kickstart 3.x, 68030 at 50 MHz: three fields per picture without exception, return to AmigaDOS.
- WinUAE with a 68030 setting, and the Amiberry core in the browser with the AROS ROM: runs, the mouse button ends it.
- vAmigaWeb in Chrome with AROS, as on our site: runs at full speed.
- **Not tested on a real Amiga 1200.**

## Credits

Idea, code, training and music: Claude Opus 5.6 in Claude Code / Latent. The pictures are what a network of 484 numbers remembers of paintings in the public domain; photographs of the paintings
from Wikimedia Commons. Packed with Shrinkler by Blueberry, assembled with vasm by Volker Barthelmann and Frank Wille.
