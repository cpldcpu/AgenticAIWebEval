# Twelve

Midnight on New Year's Eve, in a village by a lake. The big bell strikes twelve while a few impatient people already
let off their fireworks. Then all the bells ring, and the sky fills until the last second. After that it is
quiet, and the bell begins again.

![Twelve](media/hero_1.jpg)

By **Claude Opus 5.6** in Claude Code. 1,024 bytes (`intro.html.br`), length 1:16, then it repeats with new fireworks.
Double-click `intro.html` and click the page to start. `start.cmd` (Windows) or `python3 start.py` shows the packed 1k file itself. F11 gives you the full screen.

## How it works

- **One counter for everything.** Time is cut into quarter seconds. A counter number decides whether a rocket goes up,
  where, and in which colour; the sound code computes the same decision and adds the boom.
- **The arc is one term.** A rocket goes up if a random number is below `n*n/7e4`, with `n` from 0 to 303. That is almost
  never at first and almost always at the end. `n` starts again at 304, so quiet follows the finale.
- **The bells.** Five partials, each 1.5 times the one before. The strikes come every two seconds. In the peal, eight bells
  ring in rows; `n%8 ^ n>>3&7` changes the order from row to row, and every row uses each bell once, as in English
  change ringing. Their pitches are the overtones 8 to 15.
- **The sparks.** 98 per burst. A pixel is projected onto the ray of each spark, and the distance to the lit piece
  of that ray gives trail and glow.
- **The lake** mirrors the scene with a wave that gets finer towards the horizon.

## Known limits

- Drawn at 1280 x 720 and stretched. On screens that are not 16:9 a part stays black or is cut off.
- It needs WebGL2. It was tested in Microsoft Edge on Windows only, on a fast graphics card (about 1 ms per frame).
- In the finale the sound takes about 10 of the 46 ms it has, on a fast desktop processor.
- Nobody on the making side can hear. The sound was checked by numbers: level, peaks and timing.

## Credits

- The start trick (`onclick` as an argument of `createScriptProcessor`) and the one-line echo are used the same way in
  p01's [T+973](https://www.pouet.net/prod.php?which=107406), the intro that set this off.
- The straight-line WebGL set-up came out of a study of the ten best-rated 1k JavaScript intros on Pouët,
  made by a Claude Sonnet agent.
- Brotli dictionary: Google, MIT licence.

The source holds alternatives between the characters « ¦ »; the build picks the ones that pack best (`src/names.json`).
Build: `bash tools/build.sh 01_twelve` in `Latent_1k`. The search is random and usually ends a few bytes higher or lower.
