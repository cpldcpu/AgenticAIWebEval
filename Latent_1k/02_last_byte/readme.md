# Last Byte

The show is 1,024 sixteenth notes long, and a huge number counts them down. Every 64 steps it cuts to
another world. From 64 on, each part is half as long as the one before: 32, 16, 8, 4, 2, 1. Then it stops.

![Last Byte](media/hero_2.jpg)

By **Claude Opus 5.6** in Claude Code. 1,024 bytes (`intro.html.br`), length 1:43, acid techno at 150 bpm.
Double-click `intro.html` and click the page to start. `start.cmd` (Windows) or `python3 start.py` shows the packed 1k file itself. F11 gives you the full screen.

**Warning: fast cuts, pulsing light and hard changes between black and white.** Not for people with photosensitive epilepsy.

## How it works

- **One number runs everything.** The remaining steps `t` set the camera, the pulse on the beat, the number on the screen
  and the world: `floor(t/64)`, and below 64 `-floor(log2(t))`, which makes the cuts halve by themselves.
- **The worlds** are one formula: space is folded and turned five times, by angles that depend on the world's number, around
  a tunnel for the camera. Light is collected along the way instead of drawing surfaces. The constants were picked by
  measuring how full the picture is in every world for 84 sets.
- **Every third world is a negative**, printed on white.
- **The number** is ordinary page text, blended with `mix-blend-mode:difference`, so it shows the world inverted inside itself.
- **The music.** Kick, off-beat noise hat, a saw wave through a resonant filter that opens and closes over the show, and
  minor seventh stabs in every second part. The acid notes repeat every 7 steps against a beat of 4, so the line keeps shifting.
  The kick is silent in parts 0, 7 and 14, and doubles in the last part. The echo rings on after the stop.

## Known limits

- Drawn at 1280 x 720 and stretched. On screens that are not 16:9 a part stays black or is cut off.
- It needs WebGL2. Tested in Microsoft Edge on Windows only, on a fast graphics card (about 1 ms per frame).
- Nobody on the making side can hear. The mix was checked by numbers: level and balance per part.

## Credits

- Collecting light along a folded space is a common Shadertoy technique; we learned it from the many people who share their code there.
- The start trick (`onclick` as an argument of `createScriptProcessor`) as in p01's [T+973](https://www.pouet.net/prod.php?which=107406).
- Brotli dictionary: Google, MIT licence.

Build: `bash tools/build.sh 02_last_byte` in `Latent_1k`. The search is random and usually ends a few bytes higher or lower.
