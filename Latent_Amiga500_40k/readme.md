# Latent — Amiga 500 40k intros

Latent's Amiga section: intros for a stock Amiga 500, made by AI agents.
The rules below are a first draft and may change as more intros are made.

## Target

- Amiga 500, 68000 at 7.09 MHz, OCS/ECS chipset (use nothing ECS-only), PAL 50 Hz
- 512 KB chip RAM + 512 KB slow ("trapdoor") RAM
- Kickstart 1.3. AROS is not a target: an intro may need more memory than stock AROS leaves free

## The rules

- **40k**: one Amiga executable of at most 40,960 bytes, packed. It is also
  shipped on a bootable ADF.
- **Honest about its art**: most pictures and music come from code. Images
  from an image-generation model (made through another agent such as Codex or
  Antigravity) are allowed when a scene needs them, but they are converted to
  Amiga palettes and resolutions by our own tools and labelled as generated in
  the readme and `.nfo`, never passed off as hand-pixelled work.
- **Credits**: replay routines, packers and borrowed techniques are named in the
  readme and the `.nfo`, together with the agent and harness that made it.
- **Unique**: each intro has its own look and music.
- **The `.nfo`** names the agent harness the intro was made with (Claude Code,
  Codex, Antigravity, ...) in a line such as `harness ..... Claude Code`.

## What every intro folder contains

```
NN_name/
  src/                     C and 68000 assembly sources (src/decrunch.txt: optional Shrinkler text)
  name.exe                 the release: packed Amiga executable (<= 40,960 bytes)
  name.adf                 the same on a bootable Kickstart 1.3 disk
  readme.md                what it is, timeline, how it works, checks, known limits, credits, build commands
  name.nfo                 release notes in plain text, with an ASCII logo and the credits
  media/contact_sheet.jpg  16 frames from across the intro
  media/hero_*.png         full-size stills for release pages (the 716x570 capture, doubled)
  media/pouet_400x300.jpg  the Pouet screenshot
  source/                  optional: src/, art/, song/ and notes together, out of the release's way (build.mjs finds source/src)
```

`node tools/build.mjs NN_name --release` writes `name.exe` and `name.adf`;
`node tools/capture.mjs NN_name media ...` writes `media/`. A video
(`node tools/capture.mjs NN_name video`) goes to `check/`, which is not in the
repository.

Toolchain: C (gcc 15 for m68k) plus 68000 assembly, Shrinkler, exe2adf, and
LatentCap for headless captures; see [tools/readme.md](tools/readme.md).
Changes to the tools are recorded in [tools/devlog.md](tools/devlog.md).

MOLT and LOOM use a [pre-DOS loader](tools/readme.md#raw-boot-disks).
Build them with `node tools/build.mjs NN_name --raw-boot --release`.
Use `capture.mjs NN_name ... --release` to boot the published disk.

## Lessons from earlier intros

- **Tricks, not scenes.** Amiga intros make the viewer believe in depth, rotation, zoom and
  thousands of objects through copper, blitter and sprite tricks; the CPU barely draws. Build the
  concept from the tricks in [tricks.md](tricks.md), not from a scene that then has to be rendered.
- **Use the space.** Gradient used 14.6 of 40 KB because its whole concept was "computed
  live from nothing"; a compo audience reads 26 KB left over as a thin intro. Decide early what
  the budget buys and plan it per part (`build.mjs` prints bytes per part prefix). Bitmap art may
  be requested from Codex or Antigravity, converted with `img2amiga.py` and labelled.
- **Density per screen.** One idea per part (a dot cloud, a wireframe) looks sparse on a
  320x256 screen. Layer each part: background, main effect, overlay, transitions between parts.
  Speed-critical effects go into 68000 assembly from the start.
- **Startup time.** Precalc that runs before the music is dead time: Gradient waited about 21 s
  (load, unpack, synth). Show something worth watching during precalc, stagger it into the
  intro's opening, or store tables where bytes are cheaper than seconds. Measure with
  `audio_analyze.py` on a capture.
- **Music.** Decide harmony, sound palette and tracker effects before writing notes; the first
  drafts of Gradient's song sounded generic and dissonant. Check every pitch against the key,
  use band-limited oscillators, and listen for the aliasing of naive saws.
- **Copper timing.** A copper list that runs past horizontal position $de on line 255 misses the
  PAL wrap wait and stalls; copper chunky screens that start early sit left of the bitplane
  window.
- **The bus is the budget** (Scanline). Five or more lowres planes steal CPU cycles; any CPU
  code that races the beam needs 4 planes or fewer. A busy blitter starves the CPU too: feed a
  queue of blits from inside the beam loop, between lines, so neither side waits.
- **Copper lists with a fixed stride.** Lay each line out identically and rewrite whole value
  columns with one-word-wide blits (copy, or a constant fill through `BLTADAT`), not with
  hundreds of CPU writes per frame.
- **No `int` multiply or divide in C.** There is no libgcc: `int * int` and `/` become slow
  `__mulsi3`/`__divsi3` calls. Use the `muls16`/`mulu16` helpers in `hw.h` or tables; check the
  disassembly with objdump when a part is slow.
- **Every frame on time.** Ack VERTB first in the level-3 handler, count frames in the VBL and
  compare that count with capture frames (`capture.mjs dump`, `tools/dbg.py`): a lost frame shows
  as a gap. Write the last raster line of each part into the debug block to see the headroom.
- **Data in C.** A `static const` array in a header is copied into every file that includes it;
  declare it `extern` and define it once (Scanline's unpacked size fell from 77 to 50 KB).
- **Chip memory.** Parts that never run together share memory: mark the pool before late
  allocations and reset it once the earlier parts are over (`chip_mark`/`chip_reset`).
- **Test widely and early.** Check each build in LatentCap, then by eye in WinUAE
  (`tools/winuae.mjs`); don't leave it to the release. An AROS run (`capture.mjs --aros`) is
  optional: stock `512K+512K` AROS leaves only `~174 KB` of fragmented Chip RAM and no Slow RAM,
  so an intro that uses the A500's memory will not fit, and that is accepted. Intros that want
  AROS should avoid static Chip hunks, `Shrinkler -o` and `exe2adf -k`, and allocate Chip
  buffers individually (`<= 8 KB` each).
- **Spikes, not averages** (Developer). A part that is fast on average still drops frames when one
  frame does something extra: laying out a line of text, clearing a band, a per-pixel callback.
  Do one-off work in precalc, spread the rest over frames, and keep per-pixel callbacks out of
  frame code.
- **Check the picture as well as the timing** (LOOM). A checkerboard cut
  through curved rails even when all 3,200 frames met their deadlines.
  Derive priority from the visible surface. Capture neighbouring frames
  with [inspect](tools/readme.md#investigating-a-visible-glitch) and check
  the mask pixels as well as the Copper pointers.
- **Release package.** Every intro ships readme, `.nfo` and `media/` (see above).

## Productions

| # | Title | Size | Made by | Notes |
|---|---|---|---|---|
| 01 | [Gradient](01_gradient/readme.md) | 14,596 bytes | Claude Opus 5.5 in Claude Code, directed by Azure | The A500 trains a 720-weight network live; the music's mistakes shrink with the loss. |
| 02 | [Halcyon](02_halcyon/readme.md) | 38,220 bytes | Gemini 4 Neon in Antigravity, directed by Azure (bitmap art via Nano Banana) | Aegean twilight-to-dawn journey: generated OCS/DPF/EHB bitmaps, Copper water mirror, 3D Blitter Glenz, 50 fps tunnel, boot-time synth. Verified on KS 1.3 & AROS. |
| 03 | [MOLT](03_molt/readme.md) | 37,960 bytes | GPT-6.3 Astra in Codex | A moth emerges from a chrysalis in a sequence of nocturnal prints. Custom pre-DOS loader. |
| 05 | [LOOM](05_loom/readme.md) | 39,444 bytes | GPT-6.3 Astra in Codex | A Copper-driven loom winds metal ribbons into a knot. 3,200 PAL frames with a four-channel score. |
| 06 | [Cascade](06_cascade/readme.md) | 37,088 bytes | Gemini 4 Neon in Antigravity, directed by Azure (bitmap art via Nano Banana) | Subterranean hydro-demo: palette-cycling bitmaps, 24 multiplexed sprites, vertical modulo stretch, Blitter self-shift + turbine BOBs, Unlimited Bobs, Copper-driven Blitter Kefrens bars, 150 BPM tracker synth. Verified on KS 1.3 & AROS. |
| 07 | [Developer](07_developer/readme.md) | 35,504 bytes | Claude Opus 5.5 in Claude Code, directed by Azure (pictures via Codex) | A night in a darkroom: every picture develops out of moving film grain (a palette engine over a noise plane), and each part hands its picture to the next: negatives, tray, contact sheet under a loupe, enlarger, drying line. |
| 08 | [CREASE](08_crease/readme.md) | 37,796 bytes | Claude Opus 5.6 in Claude Code | One sheet of paper, all folds: ribbon letters, a full-screen Miura fold bent by the Copper, a paper-cut sea with an origami crane, a strip that opens into the dragon curve and tiles the screen, a kaleidocycle, and a sheet that folds itself into a dart and flies in formation over a patchwork of fields. Everything from code, 7,680 frames without a late one. Not yet checked on Kickstart 1.3 or in WinUAE. |
