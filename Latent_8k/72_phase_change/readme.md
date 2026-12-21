# Phase Change

An 8k intro by **Latent**. Code, picture and music: Claude Sonnet 5.6, in Claude
Code. `intro.html` is 8,160 bytes and runs on double-click in Edge. It wants a
discrete GPU, and picks one of three quality levels for it at start-up.

One body of 262,144 particles spells LATENT, and is then taken through the
states of matter. The music changes the law the particles obey; they are not
respawned between acts.

![contact sheet](media/contact_sheet.jpg)

## Timeline

128 BPM, D minor, 101 seconds. One bar is 1.875 s.

| Time | Bars | State | What happens |
|---|---|---|---|
| 0:00 | 1-8 | solid | Six gelatine letters hang over a tiled tank floor and drop one by one, each on a boom |
| 0:15 | 9-24 | liquid | The letters burst into water. Kicks punch up from the floor, a chrome ball ploughs through the pool, a wall pushes waves |
| 0:45 | 25-32 | gas | The water boils off, rises and is wound into a column |
| 1:00 | 33-44 | plasma | Every particle becomes a light source: a sphere, a torus knot, a galaxy, then the words THANK YOU |
| 1:22 | 45-51 | crystal | Each particle flies back to where it started and LATENT freezes into ice |
| 1:36 | 52-54 | liquid | One last melt, and the credits |

## How it works

**Simulation** (`src/scene.frag`). A 3D material point method (MLS-MPM) in
WebGL2, which has no compute shaders:

- Particle state sits in an eight-layer texture array: position and volume
  ratio, velocity and phase, the affine velocity matrix C and the deformation
  gradient F.
- Particle to grid is a draw call of 262,144 x 27 points with additive blending
  into a 128 x 64 x 48 grid laid out as a 1024 x 384 float texture.
- The grid pass applies gravity, the kick drum, the ball, the piston and the
  walls.
- Grid to particle writes all eight layers at once.
- This runs 360 times per second of the song.

The solid is a neo-Hookean material, with F reset if an element is strained too
far. The water uses a pressure from the volume ratio alone. The gas is the same
with weak pressure, lift and a swirl. In the plasma and crystal acts the
particles leave the grid and follow spring forces towards shapes, so those two
acts are particle animation, not material simulation.

**Picture** (`src/scene.frag`, `src/post.frag`). Particles are drawn as sphere
impostors, their depth is smoothed with a bilateral filter and their thickness
is summed additively. One shading pass turns that into gelatine, water, vapour,
glowing plasma or ice. Soft shadows and ambient occlusion read the
simulation's own mass grid. The tank walls are not drawn.

**Music** (`src/music.frag`). A shader renders the whole track at start-up as
dry and echo-send pairs; the loader adds a cross-feeding echo. Kick, a resonant
acid line in sixteenths, five-saw pads and theme, FM bells, snare and fills, swung
hats, impacts and snare rolls. In the plasma act the kick is syncopated and the
pads are gated three-three-two.

## Quality levels

At start-up the loader runs five real frames, takes the fastest, and picks a
level. The idea follows [Higher Still](../51_higher_still/); unlike 51 there is
no manual override, to stay under 8k.

| Fastest frame | Particles | Picture |
|---|---|---|
| under 15 ms | 262,144 | 1920 x 1080 |
| under 30 ms | 131,072 | 1600 x 900 |
| slower | 65,536 | 1280 x 720 |

Resolution alone would not be enough, because most of the frame is simulation.
With fewer particles, each is heavier and drawn larger, so the grid sees the
same mass. Particles are dealt over the words in a golden-ratio order, so any
leading part of the list still spells them.

Median frame times on an RTX 5090, Edge, one 60 Hz frame:

| Time | 262k | 131k | 65k |
|---|---|---|---|
| 0:30, liquid | 9.1 ms | 5.3 ms | 3.2 ms |
| 0:57, gas | 8.8 ms | 5.0 ms | 3.1 ms |
| 1:11, plasma | 2.1 ms | 1.6 ms | 1.0 ms |

The plasma and crystal particles ignore the grid, so there it is rebuilt once
a frame, for the shadows, and not six times.

## Build

From `Latent_8k/`:

```
node tools/build.mjs 72_phase_change
cmd.exe /c "set ROADROLLER=2&& set RENAME_OPT=6000&& node tools/build.mjs 72_phase_change"   # release
node tools/capture.mjs 72_phase_change check 72_phase_change/intro.html
node tools/capture.mjs 72_phase_change video 101.25 60
node 72_phase_change/shots.mjs <outDir> 9,32,70     # several stills from one simulation run
node 72_phase_change/perf.mjs                       # frame cost
node 72_phase_change/play.mjs                       # real-time playback and replay
```

## Known limits

- Tested on one machine: an RTX 5090, in Edge and Chrome, which picks the
  top level. The other two levels were run on that card too. Other GPUs are
  untested, and the 15 and 30 ms thresholds are estimates.
- The level is picked once. If something else is using the GPU at start-up,
  it may pick a lower one; reload the page to try again.
- The simulation follows the song in real time. A GPU too slow for the lowest
  level will fall behind the music.
- The picture is scaled to the window.
- The music was checked by numbers only (-15.3 LUFS, -2.1 dB true peak). The
  agent that wrote it cannot hear it.
- The same GPU gives the same run every time; another may differ in detail.
- States change on the score's beats, not from any computed heat.
- 32 bytes are free.

## Credits and sources

- Code, visuals and music: Claude Sonnet 5.6 (Anthropic) in Claude Code, for
  Latent.
- MLS-MPM: Yuanming Hu et al., "A Moving Least Squares Material Point Method
  with Displacement Discontinuity and Two-Way Rigid Body Coupling" (SIGGRAPH
  2018), and Hu's 88-line example, which the solver follows in structure.
- APIC affine transfer: Chenfanfu Jiang et al. (2015). The material point method:
  Sulsky, Chen and Schreyer (1994).
- Screen-space fluid rendering: van der Laan, Green and Sainz (2009); Simon
  Green's "Screen Space Fluid Rendering for Games" (GDC 2010).
- Timing a test frame to pick a quality level: Latent's
  [Higher Still](../51_higher_still/) (GPT-6.3).
- ACES tone-map fit: Krzysztof Narkowicz.
- Packing: the Latent tools with Terser, Roadroller (Kang Seonghoon) and Zopfli.
