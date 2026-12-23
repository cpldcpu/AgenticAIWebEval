# OVERLOAD / Latent Amiga 1200 40k 02

![A machine face screams, light bursts from the reactor in its forehead](media/hero_burst.png)

A machine wakes up, we fly through its pipes, and then it gets too much current. 256 colours at 50 fields a second on an Amiga 1200 without any expansion,
in 40,808 of the 40,960 bytes.

[Contact sheet](media/contact_sheet.jpg) | [The head](media/hero_head.png) | [The trench](media/hero_trench.png) | [The ring](media/hero_ring.png) | [The knot](media/hero_knot.png) | [Disk](overload.adf) | [Amiga executable](overload.exe) (40,808 bytes)

## Watch

Boot `overload.adf`, or start `overload.exe` from the shell. It needs an Amiga 1200 with Kickstart 3.0, 2 MB of chip RAM and PAL. The show takes 2 minutes 45 seconds
and returns to AmigaDOS; the left mouse button ends it sooner.

## How it works

- **The palette is the texture.** A texture of 16 x 16 texels has 256 of them, and the AGA chips have 256 colours. So the picture stores for every pixel only the *number*
  of its texel, and the colours of a field are the texture itself. Whatever happens to the texture (it moves, flashes, is exchanged) happens at once to every pixel on
  the screen, for the price of 256 colours: about a tenth of the CPU's time. No pixel is touched.
- **Dither between texels.** 16 x 16 is coarse. Each pixel is dithered between its neighbours in the texture when it is numbered, and the steps between two rows are
  computed ahead, so the texture glides by a sixteenth of a texel.
- **The tunnel and the trench** are one screen of numbers each, a bit larger than the display. The eye moves by scrolling.
- **The ring and the knot** turn, so they need more than one screen: 18 steps for half a turn of the ring, 14 for a third of a turn of the knot. After that they look as at the start.
  The numbers turn at 25 steps a second, the texture on them moves at 50.
- **The light in the cables.** In the drawn pictures the glowing pixels hold their distance from the reactor. With every bass drum a pulse runs through the palette, and so
  through every cable at once.
- **The wall of lamps** shows five pages of text in one picture: the number of a lamp has one bit for each page it is lit on. Turning a page changes only colours.
- **Four drawn pictures in 26,915 bytes.** `tools/pack.c` guesses every pixel from its neighbours with three tables of chances and weights that learn, like the big PC packers. The second face is
  guessed from the first. A plain LZMA needs 36 KB for the same pictures. On the Amiga this is slow, 370,000 decisions of about 1,500 clocks, so the intro shows it: the logo and the face appear
  line by line as they are unpacked. ([unpack.asm](source/src/unpack.asm))
- **No waiting.** The show itself needs a third of a field. In the rest of the time the main program unpacks and draws the scenes that come next.
- **Sound**: all samples are made at the start from saws, sines and noise through a resonant filter. The drums use one channel of each side. The other two play a stereo mix of
  six voices: bass, lead, chords left and right slightly out of tune, an arpeggio and the echo of the lead. At 227 colour clocks per sample a PAL field is exactly 313 samples, so
  mixer and picture never drift apart. 125 bpm, E minor, 86 bars.

## Build

```sh
python source/export.py
node ../../Latent_Amiga500_40k/tools/build.mjs . --release
```

`export.py` turns the pictures in `source/art` into tones ([pics.py](source/pics.py)), packs them (it needs a C compiler on the PC: `GCC=...`) and writes them with the
score ([score.py](source/score.py)) to `source/src/data.h`. `--define EXITAFTER=900` leaves after 900 fields, `--define DEBUG=1` counts late fields.

## Tested

- LatentCap (vAmiga) with Kickstart 3.x as a stock Amiga 1200: no field missed in the whole show, the slowest one was done at line 128 of 313. Every scene was ready before its turn.
  Return to AmigaDOS while a picture is unpacked, in the middle and at the end.
- WinUAE, stock Amiga 1200, cycle exact: the show up to the credits, with the same pictures. The return to AmigaDOS was not checked there.
- vAmigaWeb in Edge, as on our site.
- **Not tested on a real Amiga 1200**, and leaving with a real mouse button was only simulated by a timer.
- The music was checked by measuring pitches and levels, nobody has listened to it yet.

## Credits

Code and music: Claude Opus 5.6 in Claude Code / Latent. Pictures: GPT Image. Packed with Shrinkler by Blueberry, assembled with vasm by Volker Barthelmann and Frank Wille.
The wall of lamps thanks the people whose work the intro stands on: Blueberry (Shrinkler), Bartman (toolchain), Volker Barthelmann and Frank Wille (vasm), Toni Wilen (WinUAE), Dirk Hoffmann (vAmiga) and mithrendal (vAmigaWeb).
Moving a picture by its palette alone is as old as colour cycling, and lookup-table tunnels are a demo classic; the mixing of guesses follows the PAQ packers by Matt Mahoney and others.
