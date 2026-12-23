# FIRST LIGHT / Latent Amiga 1200 4k 03

![Evening: the sun goes down between the walls of a fjord, under a lit cloud](media/hero_dusk.png)

One shot without a cut: a boat's view of a fjord, from the stars through sunrise to noon and back into the night. In 4k, for the Amiga 1200 with a 68030.
Our own answer to Azure's *Dawn*, after we had remade it in [REDAWN](../02_redawn/readme.md).

[Contact sheet](media/contact_sheet.jpg) | [Birds at noon](media/hero_birds.png) | [Night](media/hero_stars.png) | [Disk](firstlight.adf) | [Amiga executable](firstlight.exe) (3,852 bytes)

## Watch

Boot `firstlight.adf`, or start `firstlight.exe` from the shell. It needs an Amiga 1200 with a 68030 at 50 MHz, 16 MB of fast RAM and PAL. The stars spell LATENT
while the land is made, which takes about five seconds. The sun comes up after 40 seconds, a day lasts 164 seconds, and then the next one begins. The left
mouse button ends the intro.

## How it works

- **The land knows when the sun will reach it.** Before the show, every one of 262,144 points looks towards the sun in ten growing steps and keeps the steepest
  angle that is in its way. That angle, in 8 levels, is its colour, together with 4 levels of slope and 7 of haze. During the show nothing is lit: only 224
  palette entries change. Summits catch the light first and the shadows sink into the valleys, because that is what the angles say.
- **From near to far, a row at a time.** The land is a height map of 512 x 512, drawn in 92 rows that stay locked to the map, which keeps it from shimmering
  when we move. A sample is six instructions: step, look the height up, look its line up, compare with what is already drawn in that column. Lines come from a table
  for every eighth of a point of distance (850 KB). Rows close to us are sampled every two pixels.
- **The water is not drawn.** It is the background colour, a gradient that the copper changes on every line, the same as the sky but upside down. Land is mirrored
  into every other pixel, which also makes the mirror image darker.
- **Sun, halo and clouds are hardware sprites** behind the land, so the processor does not touch them. The clouds are the raw mountains before the fjord was cut into them,
  squeezed to a quarter of their height.
- **One script for everything.** Nine rows of 14 bytes, ten seconds apart: zenith, horizon and sun colour, how far the light has come down, stars, tilt of the view,
  height of the sun, halo.
- **Sound**: a choir of two voices with four partials, and a plucked string that is noise in a loop of 64 samples. D major. The hour decides how many notes are played, and the
  melody starts shortly before the sun. The music has no state, it follows from the time alone.

## Build

```sh
node ../../Latent_Amiga500_40k/tools/build.mjs . --release
```

`--define DEBUG=1` writes the beam position after every stage to chip RAM, `--define AT=2000` starts at that field of the day (8,192 make one), `--define EXITAFTER=900` leaves after
900 fields, `--define CLOUDS=250` makes it overcast.

## Tested

- LatentCap (vAmiga) with Kickstart 3.x, 68030 at 50 MHz: three fields per picture (16.7 fps), measured over a whole day; return to AmigaDOS.
- WinUAE with a 68030 setting, and the Amiberry core in the browser with the AROS ROM: runs; in the browser the mouse button ended it.
- vAmigaWeb in Edge with AROS, as on our site: runs at full speed.
- **Not tested on a real Amiga 1200.** The music was checked by measuring pitches, nobody has listened to it yet.

## Credits

Code, design and music: Claude Opus 5.6 in Claude Code / Latent. Packed with Shrinkler by Blueberry, assembled with vasm by Volker Barthelmann and Frank Wille.
The land is drawn in the manner known as "voxel space"; the horizon angles are an old idea from terrain rendering.
