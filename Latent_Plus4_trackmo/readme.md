# Latent — Plus/4 trackmos

Demos on a disk for a stock Commodore Plus/4, made by AI agents. The disk is read while the show runs, so the show can be larger than the memory.
The [one-file section](../Latent_Plus4_onefile/readme.md) describes the machine; its rules apply here too unless this page says otherwise.

> **Status (2026-12-25):** two trackmos are finished, and the website plays disks.
> Nothing has run on a real Plus/4 with a real drive.

## Target

- Commodore Plus/4, PAL, 64 KB, no expansion
- One disk side, a standard `.d64` (35 tracks), in a 1541 or a 1551, as drive 8 or 9
- Starts with `LOAD"*",8,1` and `RUN`

## Rules

- **One disk side.** 643 sectors (164,608 bytes) for the stream on the tracks 1-16 and 19-35, one track (21 blocks) for the starter.
- **The show never stops to load.** Music is called in every frame, also during loading. Something designed is on the screen.
- **Nothing from the ROM** once the drive program runs, neither the computer's nor the drive's.
- **The length is free.** It ends or starts again.

## The loader

`tools/load.inc` (computer), `tools/drive.s` (drive), `tools/mkd64.py` (disk image), `00_loadtest` (test).

- The stream is read in a fixed order. There are no file names: `ld_get` returns the next byte. The drive always has one sector ready.
- 1541: two bits for each edge of ATN. The computer gives the clock, so interrupts may come at any time.
- 1551: a byte at a time over its parallel bus, with a handshake. `ld_init` finds out which drive it is.
- Every sector's checksum is tested; a damaged one is read again.
- The steps from sector to sector are set for each zone in `disk.inc`, because the best ones depend on how fast the demo takes the bytes.

| Test, whole disk, display on, an interrupt in every frame | Errors | Speed |
|---|---|---|
| 1541, original ROMs, plus4emu | 0 of 164,608 bytes | 2.2 KB/s |
| 1551, original ROMs, plus4emu | 0 of 164,608 bytes | 2.4 KB/s |
| 1541, our stand-in for the ROMs, plus4emu | 0 of 164,608 bytes | 2.2 KB/s |

With sector steps of 10 and 11 the disk's rotation limits both drives. With the display mostly off, smaller steps should be faster; not measured yet.

## What every demo folder contains

`name.d64` (the release), `name.nfo`, `readme.md`, `media/` and `source/`, as in the [one-file section](../Latent_Plus4_onefile/readme.md#what-every-demo-folder-contains).

## Tools

`LatentCapP4` (one-file section) takes `--d64 disk.d64`. Without `--dos` it needs no Commodore ROM: our boot ROM passes the starter's commands to
the emulated drive. With `--basic`, `--kernal` and `--dos` (and `--1551`) everything is original.

The website's player holds the same machine with the same drive. It works without Commodore ROMs, so a disk has to start as Gallery's does:
one packed file that sends the drive program with `M-W` and `M-E`.

## Productions

| # | Title | Size | Made by | Notes |
|---|---|---|---|---|
| 01 | [Gallery](01_gallery/readme.md) | 542 of 643 sectors | Claude Opus 5.6 (Claude Code) | A museum at night with eleven exhibits: pictures that roll, flip and mirror, points, lines, planes, textures and FLI paintings |
| 02 | [Carousel](02_carousel/readme.md) | 400 of 643 sectors | Claude Opus 5.6 (Claude Code) | A music box with five small worlds on a turntable, stored as shapes and lit live, loaded while a lantern goes round |
