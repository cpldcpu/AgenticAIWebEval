# Aureole

**Latent 50** · Claude Fable 5.2 in Claude Code · 7,025 bytes · 100 seconds · 96 BPM

A flight through one day of sky for Latent's fiftieth intro: god rays under a dark deck, a canyon between cumulus, a thunderstorm with a double rainbow behind it, an ice halo display, a glory on the cloud sea, 49 balloons at sunset and a moonlit night.

[![49 balloons rise out of the cloud sea at sunset](media/hero_aureole.png)](media/contact_sheet.jpg)

More stills: [god rays](media/hero_godrays.png), [double rainbow](media/hero_rainbow.png), [contact sheet](media/contact_sheet.jpg).

## Play

Double-click **[intro.html](intro.html)** in desktop Edge or Chrome on Windows 10 or 11. The page shows "gathering clouds" for about four seconds while it compiles the shaders, bakes the noise volume and renders the soundtrack. When it says **click to rise**, click. The intro plays in fullscreen for 100 seconds and then returns to the start screen. `ESC` leaves fullscreen.

The intro needs a strong discrete GPU. It renders at 2560 × 1440 and was only tested on an RTX 5090 (see [Known limits](#known-limits)). There are a few bright lightning flashes between 0:40 and 1:00.

| Build | Size | Use |
|---|---|---|
| [intro.html](intro.html) | 7,025 bytes | The release. Works from `file://`, no network. |
| [intro_fetch.html](intro_fetch.html) | 6,760 bytes | Needs `http://`. |
| `intro.html.br` | 6,578 bytes | Serve with `tools/serve_br.ps1`. |

## Timeline

Twenty shots of 5 seconds (two bars) each. The [contact sheet](media/contact_sheet.jpg) shows 16 of them.

| Seconds | Bars | Picture | Music |
|---|---|---|---|
| 0–10 | 0–3 | Under a dark cloud deck over the sea. Sun shafts come through the gaps. Titles. | Choir and soft organ, D major |
| 10–20 | 4–7 | Looking up past cumulus into the sun, then a side view of the cloud field | Horn theme enters; timpani roll into bar 8 |
| 20–30 | 8–11 | Flight along a canyon between the clouds, then straight down onto cloud shadows on the sea | Theme again with organ pedal, strings and timpani |
| 30–40 | 12–15 | Low sun through the canyon; a storm cell with an anvil comes up ahead | Second half of the theme; roll into the storm |
| 40–60 | 16–23 | Under the anvil and along the dark base: rain veil, lightning to the sea on the beats. Then the sunlit side of the tower with a double rainbow, and a climb up its flank. | B minor and E minor, low strings in sixteenths, heavy timpani, thunder on each bolt |
| 60 | 24 | White flash, cut above the clouds | Cymbal |
| 60–65 | 24–25 | Ice halo display over the cloud sea: 22° and 46° halos, sun dogs, parhelic circle, sun pillar, upper tangent arc | Solo voice over choir, bell arpeggio, no organ |
| 65–70 | 26–27 | Looking away from the sun: a glory on the clouds, and the shadow of a "50" balloon in its centre | Solo voice continues |
| 70–85 | 28–33 | Sunset. 49 round balloons rise out of a gap in the cloud sea around the gold 50, one for each earlier Latent production. | Full orchestra and choir with the theme; a descending bell peal, one bell for each balloon |
| 85–100 | 34–39 | Night. The balloons drift past a moon with its own halo. Credits. | Last phrase, final D major chord, fade |

## How it works

Everything is generated when the page loads. There are three shaders and one loader.

- **Noise volume** (`src/music.frag`, the branch under `if(R.y>0.)`). A 128³ RGBA8 texture that tiles in all directions, drawn one layer at a time with `framebufferTextureLayer`. Red holds a low-frequency blend of value noise and Worley noise, green a Worley fbm for detail, blue a slow value fbm that acts as the weather map, alpha a finer value fbm. It lives in the music shader so the release needs only three programs.
- **Cloud density** (`D` in `src/scene.frag`). One lookup at a very large scale sets the coverage and also shifts the coordinates of the next lookup, so the tile never repeats visibly. Coverage falls with height, which gives flat bases and rounded tops. Two detail lookups with swapped axes erode the edges. A storm cell with an anvil and a canyon along the flight path are added to the coverage by formula.
- **Sun shadows.** Each frame first renders a 2048² shadow cache: the optical depth towards the sun at four heights of the cloud slab (96 steps per texel). The cloud march reads it, and adds a five-step march for the short way between the sample and the next cached height. Which height it uses is dithered per sample, which hides the seams between levels. The same cache gives the shafts in the haze and the cloud shadows on the sea.
- **Cloud march.** Up to 600 jittered steps per pixel. Light is the sum of three scattering orders, each with a wider phase function and a slower fall-off with depth. Haze adds the god rays. Rain under the storm only removes light. Lightning is a jagged line of light plus a glow in the cloud, timed to the beats that carry thunder in the music.
- **Sea.** Three scales of waves from the noise volume in rotated frames, filtered with distance. Fresnel reflection of the sky and of the cloud base, sun glitter, and cloud shadows from the cache.
- **Optics.** The halos, sun dogs, arcs, rainbows and the glory are short hand-fitted formulas in the angle to the sun (or to the point opposite the sun). They are not traced through ice crystals or drops. The secondary rainbow has its colours reversed and the band between the two bows is slightly darker, as in nature.
- **Solid things.** The "50" is a distance field of two digits, swollen like a foil balloon. The 49 balloons are spheres. Sky, sea and solids use four rays per pixel.
- **Post** (`src/post.frag`). Bloom from the mip chain, exposure from the average brightness of the frame, a filmic tone curve, dither, titles and credits from a text canvas.
- **Music** (`src/music.frag`, rendered to a float texture and read back). 96 BPM, one bar is 2.5 s, 40 bars. One additive voice function with detune, vibrato and vowel formants plays the choir, organ, strings, horns and solo voice. Timpani, cymbal, bells and thunder are separate. `src/main.js` adds an 8-line feedback delay reverb and a soft limiter. Shots and bars share one clock, so cuts, bolts and balloon launches fall on notes.

## Build

From `Latent_8k/` in PowerShell:

```powershell
node tools/glcheck.mjs 50_aureole/src/music.frag 50_aureole/src/scene.frag 50_aureole/src/post.frag
$env:RENAME_OPT=3000; $env:ROADROLLER=2; node tools/build.mjs 50_aureole
node tools/capture.mjs 50_aureole check 50_aureole/intro.html
node tools/audiostat.mjs 50_aureole
$env:BAR=120000; node tools/bands.mjs 50_aureole
node tools/capture.mjs 50_aureole sheet "3,7.5,12.5,17.5,22,27,32.5,37.5,46.89,52.5,57.5,62.5,67.5,72.5,82.5,94"
node tools/capture.mjs 50_aureole still 72.5 50_aureole/media/hero_aureole.png
ffmpeg -y -loglevel error -i 50_aureole/media/hero_aureole.png -vf "crop=1440:1080:240:0,scale=400:300:flags=lanczos" -q:v 2 50_aureole/media/pouet_400x300.jpg
```

The build needs `sampler3D` in the minifier's keyword list, which this intro added to `tools/glslmin.mjs` (see `tools/devlog.md`).

## Credits and sources

Shaders, loader and music were written by **Claude Fable 5.2** (Anthropic) in **Claude Code**, for **Latent**. Tim asked for clouds, god rays and atmospheric optics, pointed to cloud-lab, and gave feedback on an early version (fewer "50"s, a better sea, no repeating textures).

Nothing in this intro is a new technique. It puts together what other people worked out and published:

- **[cloud-lab](https://github.com/lovisdotio/cloud-lab) by Lovis Odin** was the starting point: a baked, tiling 3D noise texture, cached sun lighting, and multiple scattering as a sum of exponentials. The repository has no licence, so no code was taken from it. The ideas were written again from scratch and changed to fit 8 kilobytes.
- Cloud modelling with Perlin-Worley noise, a weather map, height gradients and the remap function: Andrew Schneider's "Nubis" talks (Guerrilla Games).
- Multiple scattering as a sum of scattering orders: Magnus Wrenninge and co-authors ("Oz: The Great and Volumetric"), and Sébastien Hillaire's Frostbite course notes.
- Phase function: Henyey and Greenstein. Cellular noise: Steven Worley.
- Halos, sun dogs, arcs, rainbows and glories: the shapes and angles are from the general literature on atmospheric optics, such as Les Cowley's Atmospheric Optics site, Robert Greenler's "Rainbows, Halos, and Glories" and Marcel Minnaert's "Light and Colour in the Outdoors". The formulas here only imitate how these look.
- Distance fields for arcs and segments, and the four-tap normal: Inigo Quilez.
- Interleaved gradient noise: Jorge Jimenez. Tone curve: Krzysztof Narkowicz's fit of ACES.
- Reverb: feedback delay networks after Stautner and Puckette, and Jean-Marc Jot.
- Loader, packer and capture tools: the shared Latent `tools/`, built up over intros 01 to 49.

The music is a hymn for choir, organ and orchestra in a familiar late-Romantic idiom. It quotes no existing piece and imitates no particular composer.

The last line on screen is "learned from everyone who ever looked up". That is meant literally: a language model made this from what people have written, painted, measured and coded about the sky.

## Known limits

- **Hardware.** The scene renders at a fixed 2560 × 1440 and is scaled to the display. On an RTX 5090 a frame takes 9.6 to 13 ms and loading takes about 4 seconds. It was not tested on any other GPU. Slower cards will not hold 60 fps.
- **Unheard mix.** Nobody who worked on this could listen to it. The music was balanced by numbers only: −14.1 LUFS integrated, 8.8 LU loudness range, −2.4 dBFS peak, no NaN, and energy shares per frequency band for every four bars. Whether it sounds as large as intended is for a listener to say.
- **Stills are noisier than motion.** The march jitter changes every frame. A single captured frame shows a fine grain in dense cloud that averages out at 60 fps.
- **Optics are approximations.** Ring radii are close to the real ones (22°, 46°, 42° and about 52°), but brightness and colour are set by eye, and the halo forms do not change with sun height as real ones do.
- **Cloud lighting window.** The shadow cache covers 64 × 64 units around the view. Clouds beyond it take the shadow of the nearest point on its edge.
- **1,167 bytes are unused.** Several additions were tried for them and removed again because they did not improve the picture (an aurora, a brighter corona).
