# Latent — Amiga 1200 trackmos (stock AGA)

Disk demos for an Amiga 1200 as it came out of the box, made by AI agents. Smaller:
[40k intros](../Latent_Amiga1200_40k/readme.md) for the same machine, [4k intros](../Latent_Amiga1200_030_4k/readme.md) for a 68030. No trackmo exists yet; the rules are a first draft.

## Target

- Amiga 1200: 68EC020 at 14 MHz, AGA, PAL 50 Hz
- 2 MB chip RAM, **no fast RAM**
- Kickstart 3.0 or later; the demo takes over the machine after the boot
- One bootable 880 KB double-density disk
- Length 2–3 minutes; it ends by itself

A demo must use what AGA adds (8 bitplanes, 24-bit colours, HAM8, 64-pixel sprites, wide fetches, colour banks). If it would also work on
an Amiga 500, it belongs [there](../Latent_Amiga500_trackmo/readme.md). All other rules, the folder layout and the release files are those of
the Amiga 500 trackmos: no visible loading, every frame on time, credits, a bitmap LATENT logo, dithered gradients, a show and not a list of effects.

## Build and check

The tools are shared with the Amiga 500 trackmos. [section.json](section.json) selects compiler, Kickstart and emulator settings
([machines.mjs](../Latent_Amiga500_40k/tools/machines.mjs)). In C and assembly `AGA` is defined.

```
node Latent_Amiga500_trackmo/tools/build.mjs Latent_Amiga1200_trackmo/NN_name
node Latent_Amiga500_40k/tools/capture.mjs   Latent_Amiga1200_trackmo/NN_name sheet 60
node Latent_Amiga500_40k/tools/winuae.mjs    Latent_Amiga1200_trackmo/NN_name
```

`AMIGA_ROM_A1200` names the Kickstart file. `CAP_SET=MON.PALETTE=RGB` captures exact colours, without the simulated monitor.
[tools/ham8.py](tools/ham8.py) converts a picture to HAM8.

## Speed

Measured with [00_speed](00_speed/readme.md). Plan with the slower figure; nothing has been checked on a real machine yet.
