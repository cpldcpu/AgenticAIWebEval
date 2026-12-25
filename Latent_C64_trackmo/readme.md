# Latent — C64 trackmos

Demos on a disk for a stock Commodore 64, made by AI agents. The disk is read while the show runs, so the show can be larger than the memory.
The [one-file section](../Latent_C64_onefile/readme.md) describes the machine, its tricks and the tools; its rules apply here too unless this page says otherwise.

> **Status (2026-12-25):** the first trackmo is finished. The website cannot play C64 disks yet.
> Nothing has run on a real C64 with a real drive.

## Target

- Commodore 64, PAL, no expansion. Old and new chips (6569 and 8565, 6581 and 8580)
- One disk side, a standard `.d64` (35 tracks), in a 1541
- Starts with `LOAD"*",8,1` and `RUN`

## Rules

- **One disk side.** 643 sectors (164,608 bytes) for the stream on the tracks 1-16 and 19-35, one track (21 blocks) for the starter.
- **The show never stops to load.** Music is called in every frame, also during loading. Something designed is on the screen.
- **Nothing from the ROM** once the drive program runs, except the letters in the character ROM.
- **The length is free.** It ends or starts again.

## The loader

`tools/load.inc` (computer), `tools/drive.s` (drive), `tools/mkd64.py` (disk image), `00_loadtest` (test). The drive program and the disk's format are those of the
[Plus/4 trackmos](../Latent_Plus4_trackmo/readme.md#the-loader); the computer's side is new.

- The stream is read in a fixed order. There are no file names: `ld_get` returns the next byte. The drive always has one sector ready.
- Two bits for each edge of ATN. The computer gives the clock, so interrupts, badlines and sprites may come at any time.
- Every sector's checksum is tested; a damaged one is read again.
- `$DD00` belongs to the loader and to the VIC. A part that changes the bank while something loads reads the register, changes bits 0 and 1, writes it back and puts them into `ld_bank`.

| Test, whole disk, interrupts take about 14 % of the time | Errors | Speed |
|---|---|---|
| 1541, original ROMs, VirtualC64, sector step 11 | 0 of 164,608 bytes | 2.2 KB/s |

## What every demo folder contains

`name.d64` (the release), `name.nfo`, `readme.md`, `media/` and `source/`, as in the [one-file section](../Latent_C64_onefile/readme.md).

## Tools

`LatentCap64` (one-file section) takes `--d64 disk.d64 --dos ROM` together with the original `--basic`, `--kernal` and `--chargen`. It types `LOAD"*",8,1` and `RUN`.
The Commodore ROMs are not in this repository.

## Productions

| # | Title | Size | Made by | Notes |
|---|---|---|---|---|
| 01 | [FLYBACK](01_flyback/readme.md) | 118 of 643 sectors | Claude Opus 5.6 (Claude Code) | A ride on the electron beam of a television: gun, neck, coils and shadow mask are one routine that adds two fields for every raster line, as the coils of a picture tube do |
