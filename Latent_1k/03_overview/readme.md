# Overview

One unbroken shot. It starts on the surface of a dark sea before sunrise, climbs through the clouds into the light
and keeps going until the whole Earth is a dot.

![Overview](media/hero_1.jpg)

By **Claude Opus 5.6** in Claude Code. 1,023 bytes (`intro.html.br`), length 1:39.
Double-click `intro.html` and click the page to start. `start.cmd` (Windows) or `python3 start.py` shows the packed 1k file itself. F11 gives you the full screen.

The title is the "overview effect", the word for what astronauts describe when they see Earth whole.

## How it works

- **One world, one formula.** There are no scenes and no cuts. Sea, clouds, air and planet are the same ball from the first frame
  to the last; only the height of the camera changes, and it grows exponentially, from skimming the water to about 80 times the planet's radius.
- **The camera always looks at the horizon.** The angle follows from the height, so it tips down by itself on the way up.
- **Light.** Each ray walks through air and cloud and collects sunlight. How red the light is depends on how high the sun stands at that point.
  That gives the dawn, the white clouds, the blue rim of the atmosphere and the orange band between day and night.
- **Clouds** are sums of sines whose axes swap at every octave, with finer octaves near the camera. A second look a little
  towards the sun makes their shadows.
- **The sea is a mirror with waves.** The cloud noise bends the waves, so they never repeat. The ray bounces and walks on, so the reflections and the sun's glint seen from orbit cost nothing extra.
- **Time comes in through the depth buffer.** `depthRange(0, time)` puts the clock into `gl_FragCoord.z`, so the shader needs no
  input variable. The range ends at 1, which also stops the clock at 99 seconds: the dot stays.
- **The music** climbs along: surf, chords and an arpeggio with echo, a kick from the cloud break at 32 seconds. One sine arch sets
  volume and brightness, and it is back at zero when Earth is a dot.

## Known limits

- **It needs a real graphics card.** At most about 5 ms per frame on an RTX 5090, drawn at 1280 x 720 and stretched. We have not tried slower
  cards; expect integrated graphics to stutter.
- It needs WebGL2. Tested in Microsoft Edge on Windows only.
- Clouds close to the camera look brushed, and a little grain is left. It changes with every frame, so the eye averages it out.
- Nobody on the making side can hear. The mix was checked by numbers.

## Credits

- Walking rays through clouds and air is a common Shadertoy technique; we learned it from the many people who share their code there.
- The start trick (`onclick` as an argument of `createScriptProcessor`) as in p01's [T+973](https://www.pouet.net/prod.php?which=107406).

Build: `bash tools/build.sh 03_overview` in `Latent_1k`. The search is random and usually ends a few bytes higher or lower.
