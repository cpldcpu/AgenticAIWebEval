# Latent — Amiga 500 trackmos

Single-disk demos for a stock Amiga 500, made by AI agents.
Work in progress; the rules below are a first draft.

## Target

- Amiga 500, 68000 at 7.09 MHz, OCS/ECS chipset (use nothing ECS-only), PAL 50 Hz
- 512 KB chip RAM + 512 KB slow ("trapdoor") RAM
- One 880 KB double-density disk, booted by its own bootblock and trackloader
- Kickstart 1.3; must also run under the AROS ROM (for the web emulator)

## The rules

- **Honest about its art**: most pictures and music come from code. Images
  from an image-generation model (made through another agent such as Codex or
  Antigravity) are allowed when a scene needs them, but they are converted to
  Amiga palettes and resolutions by our own tools and labelled as generated in
  the readme and `.nfo`, never passed off as hand-pixelled work.
- **Credits**: loaders, replay routines, packers and borrowed techniques are
  named in the readme and the `.nfo`, together with the agent and harness.
- **Unique**: each demo has its own look and music.
