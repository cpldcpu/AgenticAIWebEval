# Trackmo tools devlog

Newest first.

## 2026-12-27: 09_onetake, the glass ball

- A viewer saw that the ball did not show what was behind it: its view was turned upside down and moved only half as far as the ball.
  Real glass may do that, but it reads as a mistake. A lens in front of a picture should magnify the spot it covers.
- Such a lens must be drawn anew for every position. At half the rate the view jumps back and forth inside the ball.
- A map in two halves (even and odd lines) with two pointers costs no time and fits free memory that is in two pieces.
- `capture.mjs inspect --slop` now writes its own files (`_slop`); before, it overwrote those of the run with Kickstart 1.3.
- `09_onetake/tools/mem.py` lists the free memory blocks of a dump.

## 2026-12-23: 11_slower, no tool changes

- Test memory with the website's KickSlopStart too: it leaves about 9 KB less slow RAM than Kickstart 1.3, in other pieces. Ask
  `sys_avail(type | 0x20000)` for the largest piece, and let large data lie in several. Stage 2 gives 16 KB of stack; 3 KB are plenty.
- `gcc -flto` orders the program differently in every build: two builds are never the same file. Test the released ADF itself.
- Counters do not see everything: a picture that was unpacked before it had been loaded completely is "in time". Look at the whole show.
- A part that does not use sprites must switch their DMA off, or their pointers run on through memory and show as a stripe.
- Changing DIWSTRT/DIWSTOP on every line gives a window of any outline, but no line can be narrower than one pixel; a sprite covers that one.
- Player bug in `music.h`, also in 05 to 10: after switching a channel off it waits 5 lines, but Paula first ends its word, up to two steps of the old note
  (7.5 lines at period 847). Below about period 570 all is well; a lower note sometimes swallows the next one. Set `AUDPER` to 124 first, then wait for one old step and
  one short one. `11_slower/tools/notes.py` plays the score on the PC and compares every note with a recording.
- Colour numbers are free to choose: ordering a palette so that bitplane words repeat from line to line shrank dithered pictures by 16% with
  the same pixels (`11_slower/tools/order.py`). A distance table in the packer gave 1% more, a dither that prefers repeats 3 to 5% but streaks.
- A Copper list set in the vertical blank interrupt shows one field later. Do not draw into the old picture's memory before that.
- Dithered pictures: pack words down the columns of each bitplane. As small as LZ4 by bytes, and almost three times as fast to unpack.

## 2026-12-22: 10_origami, no tool changes

- Heavy drawing runs in a level-1 software interrupt below the vertical blank, so music and picture changes are never late, and
  `main()` keeps loading below both. Three screens absorb single slow pictures.
- The blitter changes BLTCON0/1 while it draws a line. Write both again for every plane of the same line.
- Check generated vector pictures by filling them on the PC and counting wrong pixels (`10_origami/tools/stray.py`).

## 2026-12-22: 09_onetake, the loader reads ahead

- `loader.c`: `load_ahead(second_buffer)` (another 13,600 bytes of chip RAM) starts the next track before the last one is decoded.
  Loading behind a busy show became about twice as fast. Keep the files on the disk in the order in which they are read.
  `load_idle` is a function called while the drive turns. Without these two calls the loader works as before; 01 to 08 were not rebuilt.
- One Copper list for a tall picture, in picture coordinates, entered at the first visible band: colours stay where they are while it
  scrolls, and only the raster lines change. Compare the entry point too, not only the first line, before skipping that update.

## 2026-12-22: 09_onetake prototypes, streaming reads in the loader

- `loader.c`: `load_part(file, sector, count, dest)` reads whole sectors of a stored file, `load_first(file)` gives its first
  sector on the disk. End each read on a track border (sector % 11 = 0), or a track is read twice. `load_file` behaves as before.
- Everything that the interrupt reads and `main()` writes must be `volatile`: `main()` never returns, so the compiler may
  put off a plain store for ever.

## 2026-12-22: 08_slopmas, no tool changes

- Do not repair a Copper list or clear a picture in the field in which you stop using it: it is still on the screen.
  Mend a list two fields later. The bug shows as a flash of one field at a join.
- OCS shows no sprites on lines without a bitplane. Keep one plane on, even an empty one.
- DDFSTRT $30 takes the DMA slots of sprite 7. Switch the sprites off that an early fetch or a wide picture disturbs.
- Blits into six-plane pictures slow the CPU a lot. Prepare the edges of polygon movies at load time and keep only the
  register writes in the frame.
- An allocation can fall back to chip memory without a message when slow memory is in pieces. Print where the large buffers are.

## 2026-12-22: check the release in WinUAE too

- Never strobe COPJMP1 from the VBL while a blit may still run. In WinUAE the blit then continues at the Copper's
  address and draws into the wrong memory (random colours in COLOURFAST). LatentCap does not show it. Write
  COP1LC at the end of the VBL and let the next field pick it up. For the first start, strobe once after waiting
  for the blitter. 05, 06 and 07 are fixed. ABYSS and PRISM still strobe in their VBL and should be checked.
- `runtime/loader.c`: a sector that was read correctly is no longer overwritten by a bad second copy. Only demos
  built from now on have this.
- SWEEP now has `"opt": "-O2"` in `disk.json`. A rebuild without the variable had produced 488 late fields.

## 2026-12-22: 07_shadowplay, no tool changes

- After boot, slow memory is in pieces. Allocate the largest block first; split files that need more than one piece.
- A window (DIWSTRT) cannot begin right of 255 on OCS: larger values wrap to the left edge.
- If the border must be black while colour 0 is used in the picture, set colour 0 at both ends of every line. Give the
  Copper four pixels of lead, and keep colour 0 out of the last columns.
- Look at the frames between two scenes, not only inside them. Two bugs of SHADOWPLAY lived there.

## 2026-12-22: 06_colourfast, compiler level in disk.json

- `build.mjs` reads `"opt"` from `disk.json` (the `OPT` variable still wins, the default stays `-Os`).
  COLOURFAST needs `-O2`. Its first release was built without the variable: the title picture came
  late and two fields were missed. Always run the timing check on the release ADF, not only on the dev build.
- Reads past the end of slow RAM can hit a mirror of the custom registers. A texture lookup did this
  and wrote to the blitter. Leave headroom in the lookup and allocate large tables first.

## 2026-12-22: 05_sweep, no tool changes

- The audio low-pass filter is still on after boot, and neither the runtime nor `sys_take` touches
  it. SWEEP sets bit 1 of $bfe001 itself. 01-04 were not changed; check them if they sound dull.
- Late starts: a kernel that races the beam at nearly one raster line per line never catches up. Log
  the raster line at interrupt entry, not only the time used.

## 2026-12-16 / Shared LZ decoder and loader metadata

- Stage 2, OFFSET and PRISM now include [one decoding loop](lzdec.i).
  Check packed length before the first token and after every match.
  Zero-filled boot padding had hidden the extra read. Adjacent streams
  and reused staging buffers can supply a nonzero token.
- The packer limits offsets to 65,535 bytes but permits longer runs.
  Count literals and matches in 32 bits and continue the unrolled DBRA
  loop past 65,536 groups of four. Stage 2 checks the output length
  against the file table before interpreting the hunk.
- File metadata now comes straight from boot_table. Query load_count,
  load_size and load_staging_size during allocation. Call load_init
  before the first actual read.
- Run `python -B tools/test_lz.py` from the trackmo directory. Nine
  streams passed on emulated OCS, including a 65,541-byte literal and
  a 262,149-byte overlapping match. The rebuilt OFFSET reached song end
  with no late frames or mixer underruns. Rebuilt PRISM first displayed
  the knot at power-on frame 4592, one field later than the published
  ADF. All 1,152 fields passed the projection check with zero missed swaps.
  Published disks were left unchanged.

## 2026-12-16 / PRISM full disk

- Check packed input at the top of the token loop as well as after the
  literal run. tools/lzmain.py can end with a match. The old decoder
  read another token from the staging buffer. It happened to be zero
  during early loads, then came from a live texture after the knot.
  PRISM's road stream reproduced this. See [lzdec.i](lzdec.i).
- Older builds required load_init before load_size. Keep the staging area
  off limits to the display until the last read completes. Use the same
  memory for textures during a section with no I/O. Time the handoff,
  including expansion, buffer clears and the first render.
- With Paula and display DMA active, the C ribbon loop cost up to 28k
  CIA ticks in one VBL. helix.asm emits WAIT and both modulos in one
  pass. Carry on adding $01000000 to the WAIT longword signals the
  line 255 crossing. Emit $ffdffffe there. The final peak across all
  VBL bodies was 8,549 ticks. Check the maximum with music playing.
- Remap the darkest entry to COLOR00 before packing an indexed painting.
  The border otherwise takes the first quantizer colour, which was white.
- The final 8200 dump put texture readiness at song field 3795,
  buffer clear at 4181 and the first display at 4224. The road assets
  finished at 5493 for a 5760 start. See the production readme for the
  headless capture commands and verify.py for the full camera comparison.

## 2026-12-16: PRISM camera pass

- Separate the expensive object and cheap camera clocks. The knot maps
  textures at 25 Hz. VBL pans the result at 50 Hz using pointers, BPLCON1
  and eight Copper lists for fine Y. Fetching one extra word for fine X
  changes the repeat and advance modulos to -42 and -2.
- Move the camera in depth before calculating UVs, so occlusions change.
  The smaller distant poses let 144 poses fit in 510,110 decoded bytes,
  down from 577,006 for 96 close poses. Check both PAL fields against the
  shifted model. The old identical-pair cadence check no longer applies.

## 2026-12-16: PRISM texture experiments

- See 04_prism/source/src/map.asm. Expand a palette index once into a long
  with one nibble per plane byte. OR two such entries, then MOVEP.L two pairs
  into alternate bytes of four words. The blitter gathers every fourth word
  with BLTAMOD=6. Copper modulos repeat rows. This works on a plain 68000.
- Four-texel groups leaving the projected silhouette are the only ones that
  need erasing. Replacing the whole work-buffer clear with that sparse list
  lowered the 80 x 64 cube peak from 13,314 to 11,646 CIA ticks at 50 Hz.
- A two-field budget bought 80 x 96 and a self-occluding textured trefoil.
  Peak 20,655 / 28,376 ticks in LatentCap with no music. Verify each pair of
  fields and the mapped colours across a full cycle, including material swaps.
  The offline projection fixes the path and costs 577,006 bytes of RAM.
  OFFSET's decoder cut disk use to 316,416 bytes including boot and code.

## 2026-12-15: LZ-packed main program (`"main_pack": "lz"`)

- Shrinkler decrunch of file 0 cost about 20 frames per packed KB in stage 2: OFFSET's 33 KB
  main took ~660 frames before the first note. New opt-in: `"main_pack": "lz"` in a demo's
  `disk.json` packs file 0 with `tools/lzmain.py` (LZ4-style byte format, the format of LZ4 by
  Yann Collet) and boots with `tools/boot/stage2_lz.asm` (stage2.asm with a ~14 cycles a byte
  decoder). The file is bigger (OFFSET: 55.7 KB) but costs ~3 frames per KB to read and expand.
  OFFSET: power-on to first note 959 → 410 frames (19.2 → 8.2 s), LatentCap OCS.
- Without the key, build.mjs takes the old path; 01_tribar rebuilt unchanged in size class.
- The same format is OFFSET's data packer (`03_offset/source/proto/lzpack.py`, `src/lzdec.asm`);
  both move into ds (see ds/design.md).

## 2026-12-15: ds, a demo system (design only)

- New folder `tools/ds/` with [ds/design.md](ds/design.md): a manifest per demo (`demo.json`)
  from which the build generates and checks memory regions by lifetime, the load schedule, the
  part timeline and the debug layout, plus a small runtime extracted from Tribar, ABYSS and
  OFFSET. Nothing is built yet and no existing tool changed. Later changes to `build.mjs` and
  `runtime/loader.c` will be guarded (`demo.json` present / `#ifdef DS`) so 01 and 02 build as
  before. First user: 03_offset.

## 2026-12-15: ABYSS second cut, OCS results

- **Copper chunky with the bitplanes off.** See 02_abyss/source/src/effects.h
  and points.asm. Each row loops over 38 colour moves four times. SKIP at
  horizontal $01 left a black seam at line 127 in the prototype. Moving the
  comparison to $31 kept all four repeats together. Check the actual pixels,
  especially across bit 7 of the vertical counter. verify.py tests 48 groups
  on each of five release frames. The 68000 patches 1,824 RGB4 values per field.
- **Interleaved vectors.** The first C projection and lighting pass missed 791
  deadlines. Project vertices and reduce faces to XOR edge commands offline,
  then use Tribar's blitter routines on the A500. Clear the previous bounds of
  the page being reused, not those of the previous field. Three pages let one
  object render while two are displayed. Release peak for glass was line 205.
  Custom LZ cut the 121,856-byte command file to 50,990 bytes.
- **Spend RAM by lifetime.** The same slow buffer holds the tunnel tables,
  glass commands and lens maps in turn. The reef becomes vector pages and then
  five pages of unlimited bobs. Check each asset against a dump taken while it
  is live. A final dump alone cannot verify overwritten data. The tightest load
  was the lens at field 5,803 for cue 5,936 in LatentCap.
- **Sprite reuse.** Six channels times 24 bands gives 144 fish slots. Keep the
  shapes resident and stream positions into a separate control table ahead of
  the scene. The first tunnel texture fits above that table. Wait until the
  last reef field before writing the other three textures.
- A second cut review decoded 8,225 frames. Repeated-frame clusters fell from
  39 one-second bins to seven, confined to the lead-in, credits and end.
- A rebuild can differ even with every generated input identical. Compare
  the uncompressed hunks and linker map first. Two ABYSS builds differed at
  offsets 10294 and 90019, in padding after .text and .data. Preserve the
  tested release separately when doing reproducibility checks.

## 2026-12-15: ABYSS review and lessons for the second cut

- Start with a hardware experiment. Write down what seems beyond the machine,
  which work the custom chips eliminate, and how to measure it. Check the effect
  with placeholder graphics before drawing a storyboard. A rendered animation
  or a beautiful painting alone does not demonstrate a hardware trick.
- Measure three things separately. A timely VBL can show a missing asset, and
  an available asset can still produce repeated images. Check cue readiness,
  render deadlines and the visible motion. First cut had 8064 on-time fields
  but the slow HAM pans repeated visually. Earlier, all-Shrinkler builds lost
  entire passages to late loads even though the render meter stayed green.
- Use LatentCap like Tribar. Set AGNUS.REVISION=OCS, capture the release ADF
  headlessly, run motion.py and audio_analyze.py, and copy check/name.mp4 to
  media/name.mp4. Only inspect adds the _release suffix. A zero-frame motion
  report means the input failed. Check the decoded frame count. No desktop
  recording or window automation is needed for review.

## 2026-12-15: sys_vbr

- `runtime/sys.asm` exports `sys_vbr` (declared in `runtime/hw.h`): the vector base that
  `sys_take` finds (0 on a 68000). Tribar uses it to install a level-1 handler (`VBR + $64`) for
  its music mixer. Nothing else changed in the runtime: the loader still polls DSKBLK, so a
  level-1 handler that acks only SOFT does not disturb it.

## 2026-12-15: 01_tribar released

- No change to the tools. The demo stores its movies unpacked (`"pack": false`): 186 KB load
  faster raw than through Shrinkler, and the disk has room.
- What the 68000 runtime needed went into the demo's own source, not the tools: assembly for the
  movie decoder, the copper shading and the line setup (gcc's C cost 500-1,000 cycles a loop step),
  fills and clears per row band, and a VBL that lets the next VBL in while it renders, so the
  music never waits. Worth reusing in later trackmos; move it to `runtime/` when a second demo
  needs it.
- `01_tribar/source/proto/gen_frames.py` (named in the M1 entry) was replaced by `scene.py` and
  `scenes.py`, and deleted.

## 2026-12-15: M1, tribar

- `build.mjs`: the environment variable `OPT` replaces the compiler's `-Os` (for example
  `OPT=-O2`). Tried for the tribar's run-time geometry: about 15% faster, not enough, so the
  geometry moved offline and the default stays `-Os`.
- Tribar data comes from a generator (`01_tribar/source/proto/gen_frames.py`) through
  `disk.json`; nothing new in the tools for it.

## 2026-12-15: M0, boot and loader

- `boot/boot.asm`, `boot/stage2.asm`, `runtime/` (`sys.asm`, `loader.c`, `shrinkler.asm`,
  `hw.h`, `arith.asm`), `shrinkler.i`, `build.mjs`. Test: `01_tribar/source/src/main.c` loads
  three files (packed to chip, 300 KB stored to slow, packed to chip) behind a progress screen;
  all byte sums match, no retries (LatentCap, OCS Agnus). Not yet checked in WinUAE.
- Bug found: the boot buffer was MEMF_ANY. Kickstart 1.3's trackdisk DMAs into it, so a slow RAM
  buffer receives nothing (the data lands in chip RAM at the wrapped address). Now MEMF_CHIP;
  stage 2 frees it before the jump.
- Bug found: `boot_table` in sys.asm's `.bss` landed on an odd address (vasm ELF sections are
  byte-aligned). Fixed with `cnop 0,4`.
