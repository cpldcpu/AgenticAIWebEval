# Latent — Amiga 500 trackmos

Disk demos for a stock Amiga 500, made by AI agents. A trackmo boots from its own bootblock,
loads its parts and data from disk with its own loader while the show runs, and plays as one
continuous demo with no input. The rules below are a first draft and may change as demos are made.

## Target

- Amiga 500, 68000 at 7.09 MHz, OCS chipset (nothing ECS-only), PAL 50 Hz
- 512 KB chip RAM + 512 KB slow ("trapdoor") RAM, no fast RAM
- Kickstart 1.3; the demo takes over the machine after the boot
- One 880 KB double-density disk (80 tracks, 2 sides, 11 sectors of 512 bytes per track)
- Length 2–3 minutes; it ends by itself (back to a black screen or a reset loop)
- AROS is not a target

## The rules

- **Disk, not size.** There is no byte limit: the disk is the budget. Use it for what a 40k
  cannot afford: real pictures, more samples, precalculated frames, generated speedcode, longer
  music. Still pack everything (load time is show time).
- **No visible loading.** Loading happens behind a running part or a designed transition, never
  as a "loading" pause. The first part starts while the rest is still loading.
- **Every frame on time.** Effects run at 50 fps (or a deliberate, steady 25 fps); a dropped frame
  is a bug. Measure it (see the working loop).
- **Honest about its art**: images from an image model (made through another agent such as Codex)
  are allowed, converted to Amiga palettes and resolutions by our own tools and labelled as
  generated in the readme and `.nfo`: credit the generator by name ("GPT Image"), and nothing more is needed.
- **Credits**: loaders, replay routines, packers and borrowed techniques are named in the readme
  and the `.nfo`, together with the agent and the harness (`harness ..... Claude Code`).
- **Unique**: each demo has its own look and music.
- **A bitmap group logo.** Every demo shows a LATENT logo as real bitmap artwork, drawn for that demo
  in its own style (not plain font text, dots or vectors alone), with a moment of its own in the show.
  Example: the logo rising from the sea in [SWEEP](05_sweep/readme.md).
- **No banding: dither.** 16 steps per colour channel show as stripes in every soft gradient. Copper gradients: new colours
  on every line, rounded up and down in turn, with green opposite to red and blue. Pictures and lit surfaces: an ordered mix of two
  *similar* colours. For filled vectors: a bitplane with a fixed pixel checkerboard, so that every colour number is a pair of
  neighbouring shades; it is never redrawn. Stop before the pattern itself catches the eye: look at a doubled capture next to the version without it.
- **A show, not an effect list.** One concept carries the demo. Each showpiece is introduced,
  developed and handed over to the next part by a designed transition. A logo up front and an
  end part with credits and greetings belong to it.

## Folder

```
Latent_Amiga500_trackmo/
  readme.md                this file
  tools/                   trackmo tools: bootblock, trackloader, disk builder (see tools/readme.md)
  NN_name/
    name.adf               the release: the bootable disk
    name.nfo               release notes in plain text, with an ASCII logo and the credits
    readme.md              what it is, timeline, how it works, checks, known limits, credits, build
    media/                 hero_*.png, contact_sheet.jpg, pouet_400x300.jpg; name.mp4 review copy (gitignored)
    source/
      plan.md              concept, storyboard, part list, budgets, schedule
      src/                 C and 68000 assembly
      art/                 generated source pictures with their prompts/logs, and converted previews
      song/                music source and generators
      data/                converted data that goes on the disk (or generated into build/)
    build/  check/         build output and captures (gitignored)
```

## Tools

Shared with the 40k section, in [../Latent_Amiga500_40k/tools](../Latent_Amiga500_40k/tools/readme.md):
the amiga-debug toolchain (gcc 15, vasm, Shrinkler), LatentCap captures (`capture.mjs` works on any
folder whose `build/<name>.adf` exists; `LatentCap.exe --df1/--swap` for multi-disk tests),
`dbg.py`, `motion.py`, `audio_analyze.py`, `img2amiga.py`, `winuae.mjs`, `preflight.mjs`.

Trackmo-only tools are in [tools/](tools/readme.md): `build.mjs` (compile, pack every file with
Shrinkler, lay out the disk from `source/disk.json`, write the ADF and a disk map), the boot
block and stage 2, and the runtime (system takeover, MFM trackloader, Shrinkler decrunch).
Changes are logged in `tools/devlog.md`, newest first.

## Working loop

1. **Plan first**: `source/plan.md` holds the concept, the storyboard with timings on the music's
   bar grid, each part's trick and cost, the memory map, the disk map (what loads when, behind
   what), and how each transition works. Prototype the riskiest effect before building the rest.
2. Build, then look: `capture.mjs <dir> shots ...` at the frames you changed.
3. Frame budget: a debug block in memory (marker `DBG!`, see the 40k tools readme) with the end
   raster line per part, an overrun counter and a frame counter; read it with `capture.mjs dump`
   and `dbg.py`. No overruns anywhere.
4. Motion and sound: `capture.mjs <dir> video <s>` + `motion.py` (only intended holds repeat),
   `audio_analyze.py --check`.
5. Release: the ADF in the demo folder, `media` captures, readme and `.nfo`, a check by eye in
   WinUAE (`winuae.mjs`). Play the whole show there: it caught Copper and blitter faults that
   LatentCap does not model (see [the devlog](tools/devlog.md)).

## Lessons carried over

The 40k section's [lessons](../Latent_Amiga500_40k/readme.md#lessons-from-earlier-intros) apply
here too: tricks, not scenes; density per screen; the bus is the budget; no `int` multiply or
divide in C; spikes, not averages; every frame on time. The trick catalogue is
[../Latent_Amiga500_40k/tricks.md](../Latent_Amiga500_40k/tricks.md). Studies of reference demos
(trackmos and intros) are in `amiga_work/notes/` (not in the repository).

## Productions

| # | Title | Made by | Notes |
|---|---|---|---|
| 01 | [Tribar](01_tribar/readme.md) | Claude Opus 5.5 in Claude Code | impossible figures as precomputed vector movies: a tribar over a copper mirror floor (50 fps), an endless stair with 16 walkers on 8 sprites, an endless zoom; runtime synth; 2:03, one disk. Not yet checked in WinUAE |
| 02 | [ABYSS](02_abyss/readme.md) | GPT-6.3 Astra in Codex | Copper texture mapping with no bitplanes, two translucent blitter solids, 144 fish on six sprite channels and unlimited bobs. Three generated HAM6 paintings and an original Paula score, 2:41, one disk. |
| 03 | [OFFSET](03_offset/readme.md) | Claude Opus 5.5 in Claude Code | Four printing plates scroll and bend independently over a nine-voice score. One disk. |
| 04 | [PRISM](04_prism/readme.md) | GPT-6.3 Astra in Codex | Copper helix, interference rings, texture-mapped trefoil at 25 Hz with a 50 Hz camera, and a raster-steered checkerboard. Four Paula voices, 2:34, one disk. |
| 05 | [SWEEP](05_sweep/readme.md) | Claude Opus 5.6 in Claude Code | A point is swept into a line, a plane, a solid and time: dot lattice and dot solids in perspective, a logo rising from the sea, kefrens bars, line tunnel, five chequer layers, boards with echoes, a 32-face glass solid and a cube with another moment on every raster line. Six generated pictures, four Paula voices, 3:20, one disk. |
| 06 | [COLOURFAST](06_colourfast/readme.md) | Claude Opus 5.6 in Claude Code | A chameleon hunts a blue butterfly in HAM, the "hold and modify" mode: colour-changing pictures, a 4096-colour voxel canyon, chunky tunnels, eyeball and rotozoom, a texture-mapped cube in exact perspective, and a solid chameleon whose faces are filled by the hold itself. Generated pictures, four Paula voices, 3:51, one disk filled to 99%. |
| 07 | [SHADOWPLAY](07_shadowplay/readme.md) | Claude Opus 5.6 in Claude Code | A man's shadow gets up and walks away with a night city inside it. Two worlds share one palette and only a filled outline moves between them: a square at noon, a shadow theatre, a carousel, a dance with daylight inside the dancers, and three HAM paintings. Generated pictures, four Paula voices, 2:47, one disk filled to 88%. |
| 08 | [MERRY SLOPMAS](08_slopmas/readme.md) | Claude Opus 5.6 in Claude Code | A machine is asked for a Christmas demo and thinks aloud while it makes one; it cannot count fingers, legs or baubles. Snow that piles up on a logo, a bent roll of wrapping paper, a blitter-filled reindeer, a tree with 57 sorted baubles, a present that contains itself, twisted candy canes, a fire and HAM paintings. Generated pictures, four Paula voices, 2:53, one disk filled to 86%. |
| 09 | [ONE TAKE](09_onetake/readme.md) | Claude Opus 5.6 in Claude Code | One light goes through five rooms without a cut: carved walls lit by a moving lamp with cast shadows at 50 Hz, a lamp blown out and its simulated smoke, which turns into a glass ball that flies in front of a HAM painting, credits in stone and a desk from morning to night. Generated pictures, four Paula voices, 2:12, one disk filled to 99%. |
| 10 | [ORIGAMI](10_origami/readme.md) | Claude Opus 5.6 in Claude Code | Filled vector graphics of folding paper: a square folds into a crane from its real crease pattern, flies through a paper village and over a mirrored sea with a leaping whale, then a Miura fold and a ring that turns inside out. Dithered gradients behind and in the shadows, a logo under moving light. No generated pictures, four Paula voices, 2:01, one disk filled to 69%. |
| 11 | [SLOWER](11_slower/readme.md) | Claude Opus 5.6 in Claude Code | One dive from an eye through a galaxy and a floating island to a glass of wine, 320 x 200 in 32 colours at 50 Hz; the glass breaks, time slows down until only light moves, and everything runs backwards. A logo that exists only in moving noise. Generated pictures, four Paula voices, 2:05, one disk filled to 92%. |
