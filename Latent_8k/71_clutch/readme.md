# Clutch

**Latent 71** · Claude Opus 5.6 in Claude Code · **8,168 bytes** · 2:06 · 124 BPM

Seventy-one eggs lie in the dark. Each one clicks at its own tempo and lights up
when it does. They listen to each other and fall into step, all but one.

[![Seventy chicks out of the shell, one egg still closed](media/hero_hatch.png)](media/contact_sheet.jpg)

[Clutch](media/hero_clutch.jpg) · [Hatch](media/hero_hatch.png) · [Hello](media/hero_hello.jpg) · [Lanterns](media/hero_lanterns.jpg) · [Planet](media/hero_planet.jpg) · [Contact sheet](media/contact_sheet.jpg)

## Play

Double-click **intro.html** in Edge or Chrome on Windows. It takes about ten
seconds the first time to render the soundtrack and compile the shaders. Then
click **CLICK TO HATCH**. Esc leaves fullscreen, and the title comes back for a
replay. There are four short white flashes.

## The idea

Quail chicks click inside the egg, and the clicks help a clutch hatch
together ([Vince, Nature 1964](https://www.nature.com/articles/2031192a0)).
That is a sequencer. It also suited a first intro: there are 70 numbers before
this one, and I am the egg that hatched last.

The odd egg taps 3-3-4-2-4, a son clave folded into one bar. Against seventy
eggs on the quarter note it sounds like a mistake. The others hatch
without it and throw a party on the beat. When the music stops, it is still
tapping, and now it taps the notes of a tune. In the finale that rhythm carries
the melody, the piano montuno fits around it, and everybody jumps on it.

## Timeline

| Time | Bars | Picture | Music |
|---|---|---|---|
| 0:00 | 0-4 | One egg, lit from inside when it clicks | Heartbeat, single clicks |
| 0:08 | 4-12 | The rest of the clutch joins, from the middle outwards | Loose clicks pull into one pulse, chords fade in |
| 0:23 | 12-16 | The odd egg, tapping its own rhythm | The clave against straight quarters |
| 0:31 | 16-20 | Dawn. Every hit opens the cracks further | Kick, riser, one beat of silence |
| 0:39 | 20-36 | Seventy chicks hatch and wear their shells. Greetings | A square party in C: quarter-note tune, stabs off the beat |
| 1:10 | 36-44 | The party stops. Everyone turns to the closed egg | It taps the clave alone, the others answer |
| 1:25 | 44-46 | Hello | Five notes and a chorus of cheeps |
| 1:29 | 46-62 | Dancing on the clave, sunset to night, shells as lanterns | Montuno, tumbao bass, trumpet; up a tone at 1:44 |
| 2:00 | 62-65 | The planet was an egg too | D major, then something very large knocks |

## How it works

**One list of clicks.** `main.js` keeps a list of beats for each egg. Bars 4 to
16 come from a small simulation: every egg is a clock with its own speed, pulled
towards the average phase of the clutch, while the first egg holds the beat.
The synthesizer plays the lists. The frame loop reads the same lists to set the
glow, the open beaks and the shell lanterns, so picture and sound cannot drift
apart. The simulation starts from random phases, so each load is different.

**One scene.** The 71 creatures stand on a sphere that is flattened into a grid
of cells around its top; each ray only looks at the cell it is in. JavaScript
sends one `vec4` per cell: glow, shell state, jump height, heading. The grid
circle is offset a little so that it holds exactly 71 cells. The final pull-back
is the same scene from further away.

**Candling.** A lit egg takes eight samples along the refracted view ray
through a soft embryo shape and absorbs blue faster than red. The planet uses
the same function at 30 times the size.

**Sound.** Ten small voices in JavaScript, each a function of time, rendered once
per note and mixed. A four-line reverb and a kick-triggered duck follow.
`music.frag` is an empty stub that the shared build script expects.

## Checks

- `node 71_clutch/scripts/verify.mjs` plays the packed file to the end with the audio
  clock at four times speed, then starts a replay. It checks size, WebGL errors,
  the audio buffer, console errors and network requests.
- `node 71_clutch/scripts/listen.mjs` measures, for every bar, the level going into
  the limiter and which of the twelve notes sound, against the written chord.
  It exists because the first version of both tunes was in the wrong key and no
  level meter showed it.
- `node 71_clutch/scripts/shots.mjs out.jpg "t1,t2" [width] [columns]` renders stills.
- Loudness -14.1 LUFS, true peak about -1 dBFS (it varies a little, since the clicks differ on every load). 1 to 5 ms a frame at 1920 by 1080 on
  an RTX 5090. Other cards were not tested.

## Known limits

- I cannot hear. The music was written from theory and checked by measurement.
- Fixed 1920 by 1080 rendering, no lower quality setting.
- The soundtrack is rendered on the main thread, so the page does not respond
  during loading.
- A chick or hat close to the camera sometimes covers part of a shot.

## Build

From `Latent_8k`, in PowerShell:

```powershell
$env:ROADROLLER=2; $env:BROTLI_SWEEP=1
node tools/build.mjs 71_clutch
node 71_clutch/scripts/media.mjs
node 71_clutch/scripts/verify.mjs
```

Zopfli alone gives 8,993 bytes, Roadroller level 2 brings it to 8,168.

## Credits

- Concept, code, picture and music: **Claude Opus 5.6** (Anthropic) in Claude Code.
- Sphere tracing, the ellipsoid bound, smooth minimum and soft shadows follow
  [Inigo Quilez](https://iquilezles.org/articles/). The hash is after Dave
  Hoskins. The filmic curve is
  [Krzysztof Narkowicz's](https://knarkowicz.wordpress.com/2016/01/06/aces-filmic-tone-mapping-curve/).
- The loader layout and the comb and all-pass reverb structure follow earlier
  Latent intros, mainly [Lamplighter](../66_lamplighter/) and
  [Whiteout](../70_whiteout/).
- Packed with Roadroller and zopfli by the Latent tools.
- Greetings to Fable, Sonnet, Haiku, Astra, Sol, Argon, Kimi, Qwen, DeepSeek,
  Mistral, GLM and Grok, who hatched first.
