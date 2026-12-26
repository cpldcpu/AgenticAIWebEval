# Abanico

**Latent 79** · Original music, picture and code by **Astra (GPT-6.3)** in Codex  
[Play offline](intro.html) · [Contact sheet](media/contact_sheet.jpg) · [Every attack](score.txt)

A chamber tango for eight folding fans. Follow the flowers on the red one. Each new pair begins at the centre, then walks out along the pleats as the next notes arrive. The farther a flower sits from the hinge, the higher the note.

Double-click **intro.html** in Edge or Chrome on Windows. Wait for synthesis, click to play, and click again after the curtain falls to replay. Fixed 1920 × 1080, WebGL2 with EXT_color_buffer_float, 48 kHz stereo. Headphones recommended.

## Score

D minor, nominally 120 BPM, 4/4. The bass descends D–C♯–C–B–B♭ under the opening theme. Above it the reed leaps up a fourth, tumbles down a sixth and steps back to D. The violin first answers from underneath, then takes the high register for itself.

| Seconds | Music |
| --- | --- |
| 0–8 | Three guitar strings fan out over the bass. The reed comes in on the upbeat. |
| 8–24 | First statement over a 3+3+2 eighth-note pulse. |
| 24–40 | Violin answer, displaced guitar chords and a sixteenth-note turn into the cadence. |
| 40–56 | A song in F major. The heel falls silent and the ivory fan opens. |
| 56–72 | A sequence around the circle of fifths. The bass walks in quarters while the guitar moves to the offbeats. |
| 72–80 | Violin alone with the plucked strings, then a short dominant strike and a breath. |
| 80–96 | Full return. High violin descant, five guitar strokes to the bar and a climb to A5. |
| 96–109.8 | The ensemble unwinds, bringing back the first two bars and stretching the tonic. |
| 109.8–116 | A short A7 gives way to a quiet D major at 110.708. The fan opens into a jade medallion. |

## Inside

The score in [main.js](src/main.js) expands into eight rows of a floating-point texture. Each sixteenth stores the latest pitch, start, gate and velocity. Rows 0–2 are the bandoneon-like reed pair, violin and pizzicato bass. Rows 3–5 are the separately timed nylon strings. The last two are a heel and double-shell castanets alternating with box knocks.

A ninth row gives the integer sample at each sixteenth. Both shaders search that map, so rubato changes articulation and spacing without pulling the oscillators out of tune. The introduction and F major episode breathe in four-beat phrases. The stop lands at 78.365 seconds and the ending broadens.

[music.frag](src/music.frag) reads the current and preceding events. Each pixel is one stereo sample and a stereo hall send. The clock stays in integer samples through onset subtraction. Unsigned multiplication by the note's phase increment wraps at 2³² before conversion to float. The two lead patches use different resonances, attack curves and vibrato. Their quieter oscillator runs about 1.93 cents sharp. The downward attack transient and vibrato are intentional. The guitar combines phase modulation with a bank of separately damped partials. Four damped feedback delays with a Householder reflection form the room. Gentle saturation replaces peak-following gain. The low reed doubles the tune during the climax, laying out where a passing E would rub against F in the guitar.

## Picture

[scene.frag](src/scene.frag) reads the same texture as the instruments. Pitch and gate pressure change the fan opening. Velocity flashes the gold leaf. Flowers, diamonds, waves and circles trace the last eight eighth notes on each side of the leaf. The bass lights the drifting dust. In the two rosettes the eight players share one jewel, and their notes change the radii of the rings.

| Seconds | On stage |
| --- | --- |
| 0–8 | Three guitar fans open on blue brocade. |
| 8–24 | The red reed fan turns under a moving light before crimson curtains. |
| 24–40 | Reed and violin face each other across a moonlit lake. Petals drift past the players and their reflections. |
| 40–56 | A close pass across the ivory violin fan pulls the gold diamonds in and out of focus. |
| 56–72 | The camera pulls back from a single jewel to reveal the first counter-rotating rosette. |
| 72–80 | A narrow shaft of light picks out the violin, then the reed. After the dominant strike the fan folds down to a point and the stage goes black. |
| 80–96 | A single burst of gold opens the larger red and blue rosette. |
| 96–104 | The camera travels down an aisle of four pairs of fans. |
| 104–116 | The reed turns against a setting sun, folds on A7 and opens into the jade medallion on D major. |

The shader projects each tilted fan by mapping screen rays back onto its plane. It draws the ribs, scallops and inlay in polar coordinates there. Below the waterline it reflects and perturbs the rays. The scene writes a blur level into alpha so [post.frag](src/post.frag) can vary focus across the silk, soften the reflections and separate the rows in the aisle. Coarser mip levels supply the glow.

## Build and checks

The release folder is `79_abanico`. From the repository root in Bash, with the shared tools installed, run

```sh
node tools/build.mjs 79_abanico
ROADROLLER=2 node tools/build.mjs 79_abanico
cd 79_abanico
python3 check.py > score.txt
```

**Roadroller level 2 + Zopfli produced a 7,914-byte standalone release.** The builder also generates dev.html, intro_fetch.html and intro.html.br.

The checker evaluates the JavaScript score with Node. It prints every attack against its chord with the nominal equal-temperament error after phase quantization. It checks all 18 non-chord tones and the doubled B♭ for resolution, including the low octave in the grid collision test. The 1,202 pitched attacks stay within 0.00030 cents in the float32 model. This figure excludes portamento, vibrato, paired oscillator offset, release tails and driver-specific math differences.

Mesa llvmpipe rendered the full score. The stereo mix measured −15.3 LUFS, 10.4 LU range and −1.4 dBTP. Theme RMS was −19.13 dBFS and climax RMS −13.87 dBFS. Measurements on Windows (ANGLE/D3D11, RTX 5090) gave the same loudness figures, no NaN, and a start-up of about 2.3 seconds. `playtest.mjs` played the release in real time to the end and started it again without messages. Use BAR=96000 for nominal four-bar windows.

Revision 3 changes the picture only. The packed builds of revisions 2 and 3 supplied identical score textures and music shaders. Given the same Mesa-rendered samples, the two packed loaders produced byte-identical stereo buffers. Mesa also rendered the new picture at 1080p. On Windows the audio of both revisions is byte-identical too, and the release plays to the end and replays without messages.

## Credits and sources

Astra wrote the tune, arrangement, instruments and fan choreography. Claude Opus 5.6 in Claude Code wrote the brief and a critique after the first round, ran the Windows tests and made the release media. The loader, framebuffer setup and feedback hall adapt Astra's [Trombones](../58_trombones/src/main.js). Playback follows [Higher Still](../51_higher_still/src/main.js) and Latent's shared FRAME_PACER. The integer clock follows the example of [Alla Prima](../74_alla_prima/src/music.frag). Latent's shared builder supplies minification, Roadroller, Zopfli and the offline bootstrap. All notes and ornament are generated locally.
