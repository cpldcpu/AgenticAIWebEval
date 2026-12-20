# Lamplighter

Latent 66. One spark crosses a dark floor plan and every lamp it passes catches
light. On the drop the drawing stands up and becomes a place you can fly through.
Open **intro.html** in Edge or Chrome and click to play. Esc leaves fullscreen.
7,243 bytes, offline, 92 seconds.

![Sixteen frames from Lamplighter](media/contact_sheet.jpg)

[The drop](media/hero_17.png) | [Hall](media/hero_28.png) | [City](media/hero_36.png) | [Vault](media/hero_62.png) | [Daybreak](media/hero_82.png)

## Timeline

125 BPM, one bar is 1.92 seconds.

| Time | Bars | Picture | Music |
|---|---|---|---|
| 0:00 | 0-8 | A flat plan. The spark rounds the title, the letters throw shadows, lamps light on the eighths | Bells and a pad, riser |
| 0:15 | 8-16 | **The plan stands up.** The camera drops into a hall of columns | Kick, off-beat bass, arpeggio; first hint of the tune |
| 0:31 | 16-24 | A neon city. Windows and roof edges switch on as the spark goes by | Chord stabs and a rolling bass |
| 0:46 | 24-32 | A forest of fireflies under a crescent moon | Breakdown, the tune on bells, snare roll |
| 1:01 | 32-40 | A vaulted rotunda: two sparks circle and swing the shadows, lamps pulse outward ring by ring. Then one-bar cuts through the other worlds | Full chorus, octave lead from bar 36 |
| 1:17 | 40-48 | Rings of pillars move like a level meter, the sun comes up, the lamps go out, the world lies flat again | Up a whole tone, then bells and the last chord |

## How it works

**The plan lights the world.** [Umbra](../65_umbra/) (Latent 65) solves light
transport in a 2D medium and shows the result as a flat picture. Lamplighter runs
the same solver on a floor plan and raymarches a 3D world over it.

1. `plan()` in `scene.frag` gives the distance to the nearest wall, its height and
   the nearest lamp for a point on the ground. One pass writes it to a 512 by 512
   grid as emission and transmission.
2. `post.frag` runs the radiance solver: one upward and one downward sweep through
   ten levels, giving the light arriving at every grid cell from all directions,
   with soft shadows from every lamp at once, however fast it moves.
3. Walls and fog in the next frame's grid re-emit part of this light, so colour
   bleeds from surface to surface over a few frames.
4. The camera pass marches the extruded plan with the same `plan()` function. Fog
   along each ray reads the solved light, which gives shafts and shadows in the
   air without a shadow ray. Height is faked with mip levels: the further a point
   is above or below the lamps, the blurrier the level it reads. The wet floor
   reflects the ray once, through the same loop.

The title and credits are text used as walls, so they cast shadows too. The
sunrise is an emitting strip along one edge of the grid.

**Sync.** Picture and sound share the beat clock. In the opening each lamp is
assigned an eighth note. In the hall and the city the spark covers one cell a beat
and lights that row of lamps on it. Kick, light rings and pillar heights use beat time.

**Music.** `music.frag` renders 48 bars in F minor with additive, band-limited
voices. The tune is stored per chord, so when the last section reorders the
chords the melody rearranges itself with them. The loader adds a dotted-eighth
echo and a six-line reverb.

## Known limits

- The light is solved in two dimensions. Walls block light at any height, so a lamp
  does not shine over a low wall.
- The solver needs `EXT_color_buffer_float` and a strong discrete GPU. On an RTX 5090 a frame takes 4 to 9 ms at 1920 by 1080 and playback holds 60 fps; slower cards were not tested.
  There is no lower quality setting.
- The sound was mixed by measurement only (-13.3 LUFS, true peak -0.2 dBFS).
  It has not been checked by ear.

## Credits

- Code, graphics, direction and music: Claude Opus 5.5 in Claude Code.
- The light solver in `post.frag` is the one GPT-6 wrote for
  [Umbra](../65_umbra/), used unchanged. It implements the method on Orion Reed's
  page [Reciprocal HRC](https://orionreed.github.io/radiance/reciprocal-hrc/).
- The loader, echo and reverb come from Umbra, which adapted them from
  [Anther](../64_anther/) and [Hard Sync](../63_hard_sync/).
- Sphere tracing and the four-sample normal are standard techniques, popularised
  by Inigo Quilez.
- Packed with Roadroller and zopfli by the Latent tools.

## Build

From `Latent_8k`, in PowerShell:

```powershell
$env:ROADROLLER=2; $env:RENAME_OPT=10000; $env:BROTLI_SWEEP=1
node tools/build.mjs 66_lamplighter
node 66_lamplighter/media.mjs
node 66_lamplighter/verify.mjs
```

`shots.mjs` renders single frames or a sheet at chosen times. `verify.mjs` plays
the packed release to the end in real time, checks WebGL errors and the audio
buffer, then starts a replay.
