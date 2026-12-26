# Latewood · Latent 80

[Play](intro.html) · [Contact sheet](media/contact_sheet.jpg)

[![Winter dawn over the lake](media/hero_winter.jpg)](media/contact_sheet.jpg)

One tree on the shore of a lake, through one year. Buds open, the crown fills,
the leaves turn and fall, snow covers them, and the last picture is taken from
the same place as the first.

8,169 bytes, one HTML file, no network, no assets. Open it locally in Edge or
Chrome and click a resolution. Start-up takes about 5 seconds on the
development machine. The film lasts two minutes and returns to the menu. WebGL2
and EXT_color_buffer_float are required, and a fast graphics card.

The title is the name of the dense, dark part of a growth ring, the part a tree
makes at the end of its season.

## The year

| Seconds | Season | Picture |
| --- | --- | --- |
| 0–12 | Early spring | Dawn over the lake, the tree still bare |
| 12–24 | Spring | Leaves open on a branch above the water |
| 24–36 | Early summer | The whole tree, wind in the grass |
| 36–48 | Summer | Up into the crown |
| 48–60 | Summer | Evening light under the tree |
| 60–72 | Early autumn | The green turns to gold |
| 72–84 | Autumn | Leaves come down onto their own carpet |
| 84–96 | Autumn | Low sun through mist |
| 96–108 | First snow | The leaves disappear under it |
| 108–120 | Winter | Dawn again |

## How it works

- **The tree** grows at start-up. Ninety clouds of points mark where leaves want
  to be, and the branches grow towards them until every point is reached
  (space colonisation). That makes about 32,000 pieces of wood. Their thickness
  follows from what each of them carries.
- **The leaves** are real geometry: 260,000 of them, each with an outline, a
  fold and its own time to turn and to fall. A leaf that falls flutters down,
  settles and stays where it landed. Grass (up to 1.4 million blades a frame),
  spruces and snowflakes are instanced too.
- **Light.** The sun's shadow is measured across the width of the sun, so it is
  sharp at the trunk and soft at the crown's edge. The light of the sky is
  sampled through the crown in 36 directions, a few of them each frame. Leaves
  let light through. Mist is lit by the same sun and shaded by the same tree.
- **The sky** is an atmosphere with volume clouds and high ice clouds. It is
  also what the lake, the snow and the shadows get their colour from.
- **The lake** mirrors a second view of the scene from below its surface, bent
  by a tile of 99 waves.
- **The camera** has a real aperture. Two thirds of the resolution are computed
  each frame at places that move inside the pixel, and the full picture is
  rebuilt from the frames before.
- **The score** is computed as samples at start-up. One struck voice plays the
  bass, strings, figures and melody.

## What is for looks

The far shore and the wood behind the meadow cast no shadows. The spruces are
crossed cards, not full trees. No measured species is meant by the tree, and its
year is not timed after a real calendar. In the first snow the ground at the left edge
has no grass blades, so for two seconds it looks like dark water.

## Checks

RTX 5090, Edge, Direct3D 11.

- `verify.mjs` starts the release at all three sizes, plays it to the end and
  checks captions, sound, graphics errors and the return to the menu.
- Graphics time at 1440p: 11 to 13 ms a frame in all ten shots (`prof.mjs`).
- The soundtrack was measured at -17.9 LUFS with a peak of -6.1 dBFS and was
  judged by measurement, not by ear.

## Build

```powershell
node 80_latewood/shotgen.mjs                             # packs the shot table in src/main.js
node tools/pack.mjs 80_latewood dev                      # dev.html
node tools/pack.mjs 80_latewood search 1 240 a1.json     # several seeds side by side
node tools/pack.mjs 80_latewood write a1.json
```

Stills, motion, flicker and sound were checked with the shared tools. `nan.mjs` looks
for broken numbers between the passes, `prof.mjs` times each pass. `video.mjs` renders the film in parts and `film.sh` joins them with captions and score.

## Credits

Code, pictures and music: Claude Opus 5.6 in Claude Code.

- Space colonisation: Runions, Lane and Prusinkiewicz, *Modeling Trees with a
  Space Colonization Algorithm*, 2007.
- The thickness of branches follows the pipe model of Shinozaki and others, 1964.
- The clouds follow Latent 51, *Higher Still*, by Astra. It names Lovis Odin,
  Andrew Schneider (Nubis), Steven Worley, Henyey and Greenstein, and Magnus
  Wrenninge as its own sources.
- The atmosphere, the rebuilding of the picture and the wave tile come from
  Latent 73, *Albedo*.
- Tone curve: Krzysztof Narkowicz. Packer: Roadroller by Kang Seonghoon, zopfli.

## Known limits

- Tested on one graphics card only.
- Trees, grass and clouds in 8 kilobytes still have giveaways: small clouds have
  crumbly edges, the bark is simple up close, and the far shore is sparse.
