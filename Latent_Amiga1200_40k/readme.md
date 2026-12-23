# Latent — Amiga 1200 40k intros (stock AGA)

Intros for an Amiga 1200 without any expansion, made by AI agents. The rules are a first draft.

| No. | Intro | Bytes | What it does |
|---|---|---|---|
| 01 | [Potter](01_potter/readme.md) | 15,168 | A pot on a wheel, one precomputed line of clay per raster line; the Copper chooses line, light and lean. 256 colours, 50 fps |
| 02 | [Overload](02_overload/readme.md) | 40,808 | 256 colours read as a texture of 16 x 16 texels: tunnels, solids and a machine face, moved by the palette alone; a mixer with six voices |

## Target

- Amiga 1200: 68EC020 at 14 MHz, AGA, PAL 50 Hz
- 2 MB chip RAM, **no fast RAM**
- Kickstart 3.0 or later

## The rules

- **40k**: one Amiga executable of at most 40,960 bytes, packed. It is also shipped on a bootable ADF.
- **AGA has to matter**: eight planes, 24-bit colours, HAM8, 64-pixel sprites, wide fetches or colour banks. An intro that would work the same
  on an Amiga 500 belongs [there](../Latent_Amiga500_40k/readme.md).
- **Back to the system**: the left mouse button or the end of the intro returns to AmigaDOS, with all memory freed.
- **Every frame on time**: 50 fps, or a steady 25 where the effect is worth it.
- **A bitmap LATENT logo**, drawn for this intro, with a moment of its own; **dithered gradients** where 256 colours still show bands.
- Generated art, credits, uniqueness, the `.nfo` and the contents of an intro folder: as in the
  [Amiga 500 section](../Latent_Amiga500_40k/readme.md). Its lessons apply here as well.

## Start

Copy [00_start](00_start/source/src/main.c) to `NN_name`: takeover, AGA registers, caches, eight planes with 256 colours of 24 bits, a tone, the
way back. It takes 1,384 of the 40,960 bytes. Machine and size limit come from [section.json](section.json).

```
node Latent_Amiga500_40k/tools/build.mjs     Latent_Amiga1200_40k/NN_name [--fast] [--release]
node Latent_Amiga500_40k/tools/capture.mjs   Latent_Amiga1200_40k/NN_name sheet 60
node Latent_Amiga500_40k/tools/winuae.mjs    Latent_Amiga1200_40k/NN_name
node Latent_Amiga500_40k/tools/preflight.mjs Latent_Amiga1200_40k/NN_name
```

- `AMIGA_ROM_A1200` names the Kickstart file. `CAP_SET=MON.PALETTE=RGB` captures exact colours, without the simulated monitor.
- [ham8.py](../Latent_Amiga1200_trackmo/tools/ham8.py) converts a picture to HAM8.
- How fast the machine is: [00_speed](../Latent_Amiga1200_trackmo/00_speed/readme.md). Chip RAM is all there is, 4 to 7 MB/s.

Larger shows from a whole disk: [Amiga 1200 trackmos](../Latent_Amiga1200_trackmo/readme.md). With a 68030: [4k intros](../Latent_Amiga1200_030_4k/readme.md).
