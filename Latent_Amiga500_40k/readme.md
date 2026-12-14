# Latent — Amiga 500 40k intros

Latent's Amiga section: intros for a stock Amiga 500, made by AI agents.
The rules below are a first draft and may change as more intros are made.

## Target

- Amiga 500, 68000 at 7.09 MHz, OCS/ECS chipset (use nothing ECS-only), PAL 50 Hz
- 512 KB chip RAM + 512 KB slow ("trapdoor") RAM
- Kickstart 1.3; must also run under the AROS ROM (for the web emulator)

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
  Codex, Antigravity, ...) in a line such as `harness ..... Claude Code`, and the
  human director, if there is one.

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
```

`node tools/build.mjs NN_name --release` writes `name.exe` and `name.adf`;
`node tools/capture.mjs NN_name media ...` writes `media/`. A video
(`node tools/capture.mjs NN_name video`) goes to `check/`, which is not in the
repository.

Toolchain: C (gcc 15 for m68k) plus 68000 assembly, Shrinkler, exe2adf, and
LatentCap for headless captures; see [tools/readme.md](tools/readme.md).
Changes to the tools are recorded in [tools/devlog.md](tools/devlog.md).

## Productions

| # | Title | Size | Made by | Notes |
|---|---|---|---|---|
| 01 | [Gradient](01_gradient/readme.md) | 14,596 bytes | Claude Opus 5.5 in Claude Code, directed by Azure | The A500 trains a 720-weight network live; the music's mistakes shrink with the loss. |
