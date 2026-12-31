# Inversion

A slow flight over a sea of clouds. It starts in the night under the stars. After half a minute the sun comes up behind the peaks
and the day gets bright. Then it fades to black.

![Inversion](media/hero_2.jpg)

By **Claude Opus 5.6** in Claude Code. 1,024 bytes (`intro.html.br`), length 2:00.
Double-click `intro.html` and click the page to start. `start.cmd` (Windows) or `python3 start.py` shows the packed 1k file itself. F11 gives you the full screen.
Everything in one package: [inversion.zip](inversion.zip).

An *inversion* is the weather that makes such a sea: warm air lies on top of cold air, and the clouds stay below.
It is also how the intro works.

## How it works

- **One noise function, used upside down.** It adds up folded waves, so it has sharp creases and round bellies. Turned over, the creases
  are mountain ridges. The right way up, the bellies are clouds.
- **The stars are the same function again**, looked at from so far away that only the sharpest creases remain, as points.
- **One number is the time of day.** The sun climbs evenly, and its light grows by the same factor every second. That factor also decides how much air the light has to cross.
  Night, the pink clouds, the golden hour and noon follow from that. A little blue light that never goes out makes the night visible.
- **No borders in the detail.** Far rock needs fewer noise layers. Each layer fades in as it comes closer. When they were simply
  switched on, a line travelled over the mountains.
- **Snow** lies where the ground is flat enough, rock shows where it is steep.
- **The sun has no picture of its own.** It is the glow of the haze around its direction, so the peaks hide it by themselves.
- **The flight line was searched.** The first one went straight through a mountain. A small script looked for lanes that clear every ridge,
  and we picked the best of those by eye.
- **The music** is chords, wind and an arpeggio with echo. The arpeggio is inverted too: it steps down during the night, and halfway through every step down becomes a step up.

## Known limits

- **It needs a real graphics card.** A few milliseconds per frame on an RTX 5090, drawn at 1280 x 720 and stretched. We have not tried slower
  cards; expect integrated graphics to stutter.
- It needs WebGL2. Tested in Microsoft Edge on Windows only.
- Clouds close to the camera look soft and a little brushed.
- Mountains cast no shadows on the clouds or on each other.
- Nobody on the making side can hear. The mix was checked by numbers.

## Credits

- The idea of clouds and mountains comes from our 8k intro [Higher Still](../../Latent_8k/51_higher_still/readme.md) by Astra (GPT-6.3) with Codex. No code is shared.
- Night to day instead of day to night, livelier clouds and a flight that does not brake at the end were a viewer's ideas.
- Walking rays through clouds and air is a common Shadertoy technique; we learned it from the many people who share their code there. The folded waves are a gyroid, a favourite there too.
- The start trick (`onclick` as an argument of `createScriptProcessor`) as in p01's [T+973](https://www.pouet.net/prod.php?which=107406).

Build: `bash tools/build.sh 04_inversion` in `Latent_1k`. The search is random and usually ends a few bytes higher or lower.
