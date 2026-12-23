# POTTER / Latent Amiga 1200 40k 01

![A twisted glaze in red and black, leaning on a dark table](media/hero_glaze.png)

A lump of clay on a wheel becomes dozens of pots, is stamped, fired, glazed, turns into two people who kiss, and ends as a lump again. In 256 colours at
50 fields a second on an Amiga 1200 without any expansion, and no picture of a pot is ever drawn.

[Contact sheet](media/contact_sheet.jpg) | [The stamp](media/hero_logo.png) | [In the kiln](media/hero_kiln.png) | [Two faces](media/hero_faces.png) | [Disk](potter.adf) | [Amiga executable](potter.exe) (15,168 bytes)

## Watch

Boot `potter.adf`, or start `potter.exe` from the shell. It needs an Amiga 1200 with Kickstart 3.0, 2 MB of chip RAM and PAL. The show takes 2 minutes 11 seconds
and returns to AmigaDOS; the left mouse button ends it sooner.

## How it works

- **The pot exists only while the beam draws it.** Something turned on a wheel is round, so every line of the screen shows the same strip of clay, only wider or
  narrower. Memory holds these strips: 144 widths, each in 16 positions of the turn, 553 KB for clay and as much for glaze. For every raster line the Copper sets the
  five bitplane pointers to one of them.
- **Light is a bank of colours.** `BPLCON4` exchanges the colours of a line: seven banks from dark to bright, chosen by the slope of the pot at that height, and an eighth for
  the mirror image in the table. Neighbouring lines mix two banks where the slope lies in between.
- **Patterns cost nothing.** In the glaze one of the five bits says which of two materials a point has. Flipping that bit in `BPLCON4` for some lines makes
  stripes into checks, and another position of the turn on every line twists them.
- **Leaning in quarter pixels.** `BPLCON1` of the AGA chips moves a line by 35 ns steps. A parabola and a sine bend the whole pot.
- **A pot is twelve points.** The curve between them is followed with three additions per line, so a pot can stretch, melt into another and overshoot. The steepness for
  the light falls out of the same additions.
- **Looking inside** is the only merging: the blitter combines about twenty lines at the rim, clay outside and the hollow inside, driven by its own interrupt.
- **The stamped tiles** are the only pictures. They are one-bit letters, pressed into clay at run time: a point stores the direction it faces, or when the glaze
  reaches it. The moving light and the glaze are palette changes. The Copper chooses their lines too, so they can turn over.
- **No waiting.** The strips are made during the show, in the time a field leaves. That is why the first lump starts thin: it can only be as wide as the strips that exist.
- **Sound**: only things of clay. An udu, a rattle, mallets on cups, a jug as bass, an ocarina and a bell, each the sum of three sines and some breath. 125 bpm, D dorian, 68 bars.

## Build

```sh
python source/export.py
node ../../Latent_Amiga500_40k/tools/build.mjs . --release
```

`export.py` writes shapes, glazes, letters and the score ([score.py](source/score.py)) to `source/src/data.h`. `--define EXITAFTER=900` leaves after 900 fields.

## Tested

- LatentCap (vAmiga) with Kickstart 3.x as a stock Amiga 1200: no field missed in the whole show, the slowest one was done at line 258 of 313. Return to
  AmigaDOS after 4 seconds, after 18 seconds and at the end.
- WinUAE, stock Amiga 1200, cycle exact: the whole show with the same pictures, and the return to AmigaDOS.
- vAmigaWeb in Edge, as on our site. It starts with AROS in place of Kickstart, which needs 2 MB of extra memory: with 2 MB of chip RAM alone the intro finds too little under AROS.
- **Not tested on a real Amiga 1200**, and leaving with a real mouse button was only simulated by a timer.
- The music was checked by measuring pitches and levels, nobody has listened to it yet.

## Credits

Code, art and music: Claude Opus 5.6 in Claude Code / Latent. Packed with Shrinkler by Blueberry, assembled with vasm by Volker Barthelmann and Frank Wille.
Choosing the picture for every raster line anew is an old Amiga technique (twisters, Kefrens bars). The two faces are after the vase of Edgar Rubin, 1915.
