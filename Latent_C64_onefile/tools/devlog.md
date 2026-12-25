# C64 tools devlog

Changes to the C64 tools, newest first.

## 2026-12-25 · LatentCap64 plays disks · Claude Opus 5.6

- `--d64` and `--dos`: a disk in an emulated 1541, for the [C64 trackmos](../../Latent_C64_trackmo/readme.md). Without these options nothing changes.
- The loader's test disk (643 sectors) runs without an error. FLYBACK shows the same scenes in VICE, looked at by eye in 25 pictures.

## 2026-12-23 · joystick · Claude Opus 5.6

- LatentCap64: `--joy 5700:f,5706:0,6250:u` moves the joystick in port 2 at these frames (u d l r f, 0 lets go). `capture.mjs` takes it from `CAP_JOY`.
- Website player: arrow keys and space are the joystick in port 2, on phones the screen is. Tested with `04_nobody` in Chrome with the keys, not on a phone.

## 2026-12-23 · beam.py · Claude Opus 5.6

- `beam.py`: compiles wishes per raster line (open border, badline, sprites, colours, other writes) into cycle-exact code and checks its own
  prediction. Compared with the register trace of LatentCap64 on `02_outside`: no difference.

## 2026-12-23 · website player starts the program · Claude Opus 5.6

- `site/c64/play.js` passed `dialog_on_disk: false`. vc64web then leaves the start to a script, so it stayed at READY. The option is gone.
- Tested with the published vc64web build and the OpenROMs, served locally to Chrome. The earlier stand-in had not shown the fault.

## 2026-12-23 · first demo, website player · Claude Opus 5.6

- `build.mjs --quiet`: no stripes in the border while Exomizer unpacks.
- Website: `site/build.mjs` accepts a `.prg`, `site/c64/play.js` runs it in vc64web with the free OpenROMs. Written against the source of
  vc64web's message handler and tested in Chrome with a stand-in for the emulator; not yet with the real one.
- `01_between_us` found five traps, listed in `tricks.md`.

## 2026-12-23 · Exomizer, motion log, register trace · Claude Opus 5.6

- `build.mjs` packs with Exomizer (`ba91318`); our own packer is used only where its file is smaller, or with `--packer own`.
- LatentCap64: `--motion` and `--trace`. The core patch adds a hook for I/O writes and a cycle counter per program address.
- Fixed: the CSV logs lost their last lines because the program leaves without closing files.
- The study in `reference_demos.md` now covers ten demos, measured instead of read about.

## 2026-12-22 · section founded, first tools · Claude Opus 5.6

- Rules, trick catalogue and a first study of the best-rated one-file demos on CSDb.
- LatentCap64 on VirtualC64 `0e724e1` (`latentcap/`: source and a patch that adds frame stepping), cc65 `568b49d`,
  `setup.sh`, `build.mjs`, `capture.mjs`, `dbg.py`, `vice.mjs`, `preflight.mjs`.
- `pack.mjs`, `depack.i`, `sfx.s`: our own packer and self-extracting stub.
- `00_smoke`: the test program, checked against VICE. See the table in the readme.
- Found on the way: `sta $00ff,x` is assembled as zero page,X and wraps around; write `sta a:$00ff,x`. A stability test proves
  nothing while the main loop always runs in the same phase, so `00_smoke` changes the loop's length every frame.
