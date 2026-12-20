# Loom

Latent 67. One woven cloth, raymarched as a heightfield and shaded as a plain
weave in a six-colour kilim palette. It lies flat, rises into dunes, folds into
arches, hangs like a curtain, and settles again under a glowing shuttle that
flies the warp frame on every beat. Open **intro.html** in Edge or Chrome and
click to play. Esc leaves fullscreen. 6,597 bytes, offline, 90 seconds.

![Sixteen frames from Loom](media/contact_sheet.jpg)

[Arches](media/hero_34.png) | [Dunes](media/hero_54.png) | [The beam](media/hero_66.png) | [Curtain](media/hero_78.png) | [The loom](media/hero_86.png)

## Timeline

128 BPM, one bar is 1.875 seconds.

| Time | Bars | Picture | Music |
|---|---|---|---|
| 0:00 | 0-8 | A flat kilim under a dawn sky, title card. The shuttle makes its first passes | Pad and bass, no drums yet, riser |
| 0:15 | 8-16 | Dunes rise out of the cloth, the camera drops low | Frame drum and shaker enter, patterned bass |
| 0:30 | 16-24 | Arches fold through the weave; the sky goes indigo | Plucked lead takes the tune |
| 0:45 | 24-32 | Side shots through the warp frame, waves moving under the cloth | Second movement: pad up an octave, lead turns into a chord-tone arpeggio |
| 1:00 | 32-40 | A second cloth hangs and billows between the posts, then settles into the loom room | Drums stop at bar 40, pad back up |
| 1:15 | 40-48 | The final shot: a low view down the loom as the weave flattens and the credits rise | Tail fade, last chord |

## How it works

**One cloth, five moods.** `scene.frag` raymarches a single heightfield
function, `H()`. Five terms morph it over the piece: a noise dune field, a
sinusoidal arch, a hanging curtain, a travelling wave, and a loom swell. A
flatten factor takes the big shapes back out at the end while keeping the
thread-scale ripple, so the cloth never quite stops being woven. From bar 32 a
second cloth hangs between the posts as a billowing tapestry sheet, woven with
the same plain-weave shading. The ground cloth casts soft sun shadows onto
itself, the frame and the yarn balls.

**Plain weave.** Each 0.7-unit cell picks one of six kilim colours by hash.
Warp threads run over weft alternately, and the lit thread is shaped with a
sine profile, so the surface reads as woven cloth at any distance. The weave
also perturbs the shading normal, so individual threads catch the light, and
fiber noise, a fresnel sheen and drifting cloud shadows finish the fabric.
The cloth fades into a striped border at the edges. Three yarn balls rest on
it, wound in wobbly strands of gold and teal, and the warp frame has a
stretcher bar between its posts. A stool and a basket sit on the cloth beside
the loom.

**Sync.** The shuttle flies along z at two units per beat, arcs up on every
throw, and leaves a warm trail of glow on the cloth. The camera bounces on
the drums, breathes slowly, rolls a touch, and pulses its field of view on
the beat. The sky carries drifting clouds, a proper sun disc and, in the
night mood, a moon with a halo and twinkling stars. The music is rendered on
the GPU from the same bar clock: nine chords in D Dorian, one per bar, with a
detuned-saw pad, sub-bass, a plucked lead (with an octave-up echo voice) whose
pattern belongs to each chord, a frame drum, a snare clack and a shaker. From
bar 24 the pad rises an octave and the lead becomes a chord-tone arpeggio; drum
rolls launch each new mood, and a bell rings on chord changes in the calm
sections. In the loom room the rhythm turns into wooden clacks and a chord
stab on every bar. The loader adds a two-tap echo (dotted-eighth and
dotted-half) and a six-line reverb.

**Post.** `post.frag` adds bloom from the luminance buffer, including a
cross-shaped streak for the bright shuttle, chromatic aberration that spikes
on the cuts, a warm flash on each mood change, ACES tonemapping, vignette
and grain. The title and credits are drawn on a 2D canvas and blended in as
a texture.

## Known limits

- The ground cloth is a heightfield, so it can never fold over itself. The
  hanging tapestry between the posts is a separate billowing sheet, but it
  cannot fold either.
- On an RTX 5090 a frame takes 1.9 to 4.3 ms at 1920 by 1080. Slower cards
  were not tested; there is no lower quality setting.
- The sound was mixed by measurement only (peak 0.95, RMS 0.22, no NaNs).
  It has not been checked by ear.

## Credits

- Code, graphics, direction and music: Muse Glimmer 1.5 in Cline.
- Loader, echo and reverb: the Latent harness, adapted from
  [Anther](../64_anther/) and [Hard Sync](../63_hard_sync/).
- Sphere tracing and the four-sample normal are standard techniques,
  popularised by Inigo Quilez.
- Packed with Roadroller and zopfli by the Latent tools.

## Build

From `Latent_8k`, in PowerShell:

```powershell
cmd.exe /c "set ROADROLLER=2&& node tools/build.mjs 67_loom"
node 67_loom/media.mjs
```

`media.mjs` renders the contact sheet, hero stills and the Pouët thumbnail
from `dev.html`. `tools/capture.mjs 67_loom still <t> [out.png]` renders a
single frame, `tools/audiostat.mjs 67_loom` checks the soundtrack.
