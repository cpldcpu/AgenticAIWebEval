# ds: the Latent trackmo demo system (design)

Status: design only (2026-12-15). Written by a planning agent from Tribar, ABYSS and OFFSET as
they stood that day; nothing here is built yet. First user: 03_offset. 01 and 02 keep their own
code. All changes to shared tools are additive, guarded, and logged in `tools/devlog.md`.

## 0. Why

Each trackmo rebuilt the same things by hand:

| Need | 01 Tribar | 02 ABYSS | 03 OFFSET |
|---|---|---|---|
| Memory | `sys_alloc` per buffer | one slow buffer reused by hand | `arena.c` + `pool.h` (offsets by hand, lifetimes in a comment) |
| Loading | 4 `load()` calls | `load_file` + `while(frame_count<N)` | 26 files, scattered loads and waits |
| Sequencing | `part_bar[]`, `timeline()`, cues | `t/LEN` switch | `mine |= X_frame(sf)` chain, flags |
| Audio | runtime synth, level-1 mixer | 4-channel Paula score | offline bank + mixer + bit-exact `render.mjs` |
| Debug | `dbg[32]` | `DBG!` + meter | `dbg[128]`, `PLT!`, `M67!`, three readers |
| Verification | by hand | `verify.py` | four verify scripts |

Design: one hand-written manifest per demo, `source/demo.json`. The build generates the memory
map, load schedule, part table and debug layout from it and checks them. A small runtime in
`tools/ds/` is extracted from the code above.

Constraints:
- `build.mjs` compiles every file in `tools/runtime/` into every demo, and Tribar already defines
  `mix_init`, `lev1`, `song_frame` etc. New modules live in `tools/ds/rt/<module>/`, are compiled
  only when the manifest asks, and prefix every symbol `ds_`.
- `disk.json` may be written by generators (ABYSS's `stage.py`), so the manifest is a separate file.
- Shrinkler never wins on load time (raw 19 KB/s, decrunch ~10 KB/s). Stored is the default.

## 1. Layout

```
tools/ds/
  design.md  readme.md  manifest.md
  plan.mjs           manifest -> layout, schedule, checks, generated files (also standalone)
  dsdbg.py           the one debug-block reader (layout from build/dbg_layout.json)
  verify.py          assets | ring | pixels | motion | audio | loads
  cap.mjs            capture.mjs wrapper taking song positions (bar.row)
  release.mjs        release check
  song/              clock.mjs, bankfmt.mjs, pack.mjs, render.mjs (engine side of OFFSET's song/)
  rt/core/           ds.h ds_mem.c ds_load.c ds_seq.c ds_dbg.c
  rt/cop/            ds_cop.h
  rt/audio/          ds_audio.h ds_mixer.c ds_player.c ds_bank.c ds_stream.asm
  rt/text/           ds_text.h ds_text.c ds_glyph.asm
  rt/lz/             ds_lz.c (optional, ABYSS's byte LZ)
  template/source/   minimal demo: self-test and starting point
```

Per demo: effects, art, composition, instruments, fonts, pixel models, plan.md, demo.json.

## 2. Manifest `source/demo.json`

Positions are on the music clock: `"24"` bar 24, `"47.12"` bar 47 row 12, `"47.12+13"` plus 13
frames; keywords `boot`, `start`, `end`. The planner converts them with the song's clock (OFFSET:
rows 7/6 frames, bar 104).

```json
{
  "use": ["core", "cop", "audio", "text"],
  "clock": { "song": "song/out/song.json" },
  "pools": { "chip": { "budget": 440000 }, "slow": { "budget": 440000 } },
  "margin": 75,
  "regions": [
    { "name": "rings", "pool": "chip", "size": 32768, "life": ["boot", "end"] },
    { "name": "show", "pool": "chip", "size": 253440, "group": true },
    { "name": "plt_a", "in": "show", "at": 0, "size": 70400, "life": ["boot", "36"] },
    { "name": "run_b", "in": "show", "at": 70400, "size": 122880, "life": ["boot", "24"] },
    { "name": "mech_ring", "in": "show", "at": 70400, "size": 183040, "life": ["24+2", "47.12+13"] },
    { "name": "mech_pack", "pool": "slow", "size": "file:mech_ring", "life": ["boot", "26"] },
    { "import": "song/out/ds_audio.json" }
  ],
  "loads": [
    { "file": "mech_ring", "to": "mech_pack", "deadline": "24" },
    { "job": "mech_decode", "reads": ["mech_pack"], "writes": ["mech_ring"], "earliest": "24+2", "deadline": "26", "cost": 150 },
    { "file": "pads_plain_verse", "audio": true }
  ],
  "parts": [ { "name": "mechanism", "fn": "part_mech", "cpu": 0.75, "needs": ["mech_ring"] } ],
  "timeline": [ { "at": "36", "part": "mechanism" } ],
  "transitions": [ { "from": "mechanism", "to": "rainbow", "at": "47.12", "len": 26, "owner": "from", "fn": "tr_press" } ],
  "dbg": ["top", "phase"],
  "holds": [["47.12+13", "48"]],
  "audio_targets": { "peak_db": -9, "rms_db": -22 }
}
```

- Order of `loads` = execution order and disk order (one cylinder step between files).
- `"audio": true` takes region, job (`bank_set`) and deadline from the song pipeline export.
- `cpu` = fraction of a frame left for the main thread in a part; estimated, then measured.

## 3. Memory

- Two pools (chip, slow), each one block taken before `sys_take` (largest free minus 8 KB).
  A region is a named byte range with a lifetime `[from, to)` in song frames. Regions are data;
  no part allocates.
- Unpinned regions are placed first-fit by decreasing size in address × time; `in`/`at` pins.
- The loader shares the pools: the track buffer is a region whose life ends at the last load; a
  packed file's staging is a named region with a lifetime. Stored files load straight into their
  final region.
- Offline checks (build fails): address+lifetime overlap; pool over budget (warn against the last
  measured free block); a load/job window outside the life of a region it reads/writes; a part
  needs a region not live for its whole span (transitions included); a needed region without a
  producer before the part enters.
- Runtime guards (cheap, kept in release, `-DDS_GUARD=0` removes): claim/release events from a
  generated list; `ds_reg(r)` counts use outside the lifetime; poison 16 bytes at both ends on
  release, verified on the next overlapping claim; 8 guard bytes after each region checked from
  the idle loop. Errors go to the debug block.
- Handover forms: overlay in time; content handover (`ds_handover(r, part)`); retype in place
  (two regions at one address, a job at the boundary).

```c
void  ds_mem_init(void);          // before sys_take; colour code if a pool is too small
void *ds_reg(u8 region);
u32   ds_reg_size(u8 region);
void  ds_handover(u8 region, u8 part);
void  ds_mem_check(void);
void  ds_fail(u16 code, u16 arg);
```

## 4. Loading

```c
typedef struct { u8 file, region, job, flags; u16 earliest, deadline; u32 offset; } DsLoad;
extern const DsLoad ds_schedule[DS_NLOADS];
typedef void (*DsJob)(const DsLoad *l);   // unpack, expand, bank_set, decode, clear
void ds_load_run(void);                   // main(): runs the schedule, then idles
u8   ds_ready(u8 file);
void ds_use(u8 file);                     // stamps first use
```

- Executor: wait until `earliest`, stamp start, `load_file_raw`, decrunch if packed, run the job,
  stamp loaded_at, count late loads. Motor off when the next entry is > 150 frames away. Pure
  jobs (decode, copies, clears) are entries too.
- `loader.c` additions behind `#ifdef DS`: `load_file_raw(file, dest)`; a one-track cache (each
  file starts on the sector after the previous one, so nearly every boundary re-reads a track,
  ~14.5 frames; estimated 7 s over OFFSET's 26 files, not measured).
- Build-time simulation after packing: `read = seek + tracks*(11.5 + 3.0/cpu)` frames,
  `decr = raw*70/(cpu*14188)` frames (Shrinkler), require end ≤ deadline. Constants are starting
  values, calibrated from `dsdbg.py --export` measurements. Default deadline = first use −
  margin (audio: first heard − mixer look-ahead − margin). `build/plan.txt` lists per file disk
  position, begin, predicted end, deadline, margins, and draws the pools as address × time.
- `"pack"`: false (default) | true (Shrinkler) | "lz" | "auto" (Shrinkler only if the disk
  doesn't fit, on files with the most slack).
- Debug rows per file: start, loaded_at, first_use, deadline.

## 5. Show sequencing

- Clock `song_frame` advanced in the VBL by the audio module; timeline positions are frames at
  build time.
- Levels: 3 VBL (clock, replayer, sequencer, part frame, profiling); 4 audio (Paula 2/3 loop
  pointers); 1 soft (mixer); main (loader, jobs, idle). Nobody acknowledges INTREQ bit 1.
- VBL order: entry line + profiling; clock-slip check (ticks since last entry > 1.5 frames);
  music_a; request mixer; claims/releases; segment lookup → leave/enter → frame() of live parts
  → install copper; music_b; per-part totals; overrun if VERTB pending at the end.

```c
typedef struct { u16 sf, show, t, len, left; u8 first, role; u16 tr_t, tr_len; } DsTime;
typedef struct {
    void (*prepare)(void);                     // main thread job
    void (*enter)(const DsTime *t);
    void (*frame)(const DsTime *t, DsCop *c);  // c == 0 when it doesn't own the display
    void (*leave)(void);
    u8 flags;                                  // DS_RATE_25, DS_OWN_COPPER
} DsPart;
```

- 25 fps parts render on even frames with SR lowered to $2200 (Tribar's policy).
- Transitions `{from, to, at, len, owner, fn}`: both parts live, both get frame(), one owns the
  display. Owner transitions first; split transitions (two bands in one list) later.
- Music sync: heard events `DsCue {n, frame, id, a}` per channel; known-in-advance cue arrays
  generated from `cue.json`; scripts with `ds_script_due(&s, sf)`.

## 6. Audio module (extracted from OFFSET after its integration)

- Format 1: Paula 0/1 stereo stream (two 16 KB rings, period 313, 227 samples a frame; layers
  pad, keys L/R, kick/snare/aux slots, resampled bass, echo R); Paula 3 lead, Paula 2 top; mixer
  on level 1 with per-demo LOOK/PREFILL.
- Literals become data from the song pipeline (`song_layout.h` + `song_layout.i`): lane offsets,
  volume-table factors, pad loop and displacement, row frame pattern, `SONG_FORMAT`.
- Data: `song.bin`, sample files in load order, embedded frame-0 sounds, `song_info.json`,
  `cue.json`, and `ds_audio.json` (regions, lives and loads for the bank files).
- Pipeline `tools/ds/song/`: clock.mjs, bankfmt.mjs, pack.mjs, render.mjs (bit-exact; fails on
  lane overflow or tuning > 8 cents). A demo provides `song.mjs` and `synth.mjs`.
- Gate: ring compare 0 differing bytes over the whole song, plus a 6-frame-row test song with
  another lane split.

## 7. Timing, debug, verification

- CIA-B timer A profiling (14,188 ticks a frame); per-level accumulators; idle-loop capacity
  calibrated with DMA off (ticks alone miss DMA contention).
- Debug block marker `DSD1`, layout generated (`build/dbg_layout.json`): header with layout hash
  and the block's own address (the reader picks the live copy), frame/song/part state, late
  entries, overruns, clock slips, fail code, last frame ticks, free RAM, guard errors, loader
  stats, audio stats, idle calibration, then per part (frames, work max, effect max, first-frame
  ticks, end line, late, free min, idle min), per file (start, loaded_at, first_use, deadline),
  cue counters, demo words. A `DSFM` four-word meter keeps `dbg.py --meter` working.
- One reader `dsdbg.py <demo> [positions] [--check] [--export]`.
- `verify.py`: loads, assets (each file compared in a dump taken while its region is live),
  ring, pixels (shared harness, per-demo model), motion (per-second pass/fail against the
  timeline and holds), audio (analyzer + targets + DMACON bits 0/1 set mid-song).
- `release.mjs`: full build equals the release ADF; boot/file table check; OCS captures;
  `dsdbg --check` all zero and margins ≥ margin; verify suite; readme/nfo/media present. WinUAE
  by eye stays manual and is listed open.

## 8. Copper, pages, text

- `ds_cop.h`: `DsCop`, `cop_move/wait/ptr/colors/end` (wait inserts $ffdf past line 255),
  double-buffered `DsCopBuf` with begin/install, `ds_cop_overlay` for a band every list ends with.
- `DsPages` for 2-5 rotating pages; rule: clear the previous bounds of the page being reused.
- Text: OFFSET's `text.c` + `glyph.asm` (proportional, kerned, 1/2-bit glyphs, ~40 µs a glyph)
  move to `rt/text/` with the font format and a `DsTypist` helper. Faces stay per demo.

## 9. build.mjs (all inside `if (existsSync(demo.json))`)

1. Run `plan.generate()` before compiling → `build/gen/ds_gen.h/.c`, `dbg_layout.json`,
   `capture_plan.json`.
2. Compile dirs `[runtime, ds/rt/<use>, build/gen, src]`, object prefixes per dir, `-DDS=1`.
3. Merge manifest files with disk.json; order the disk by `loads`.
4. After packing, `plan.check()` with real sizes → `build/plan.txt`; `--no-plan` skips.
5. File table flag bit 1 = LZ (old loader ignores it).
Without `demo.json`: exactly today's path.

## 10. Migration

01 and 02: still build; map and disassembly unchanged after each tools change; ABYSS's
`verify.py` passes. 03 OFFSET adopts in steps: (a) demo.json describing what exists, planner
standalone; (b) pool.h as a shim over ds_gen.h; (c) main() tail → ds_load_run, loads/decode/
copies/clears as jobs; (d) DSD1 block, one reader; (e) parts as DsPart (optional for 03,
standard for 04); (f) after its release, extract audio, text, cop.

## 11. Milestones

| # | Deliver | Check |
|---|---|---|
| D0 | `plan.mjs` standalone, manifest reference, OFFSET demo.json, read-only manifests for 01/02 | OFFSET passes or shows real conflicts; seeded faults fail; ABYSS's buffer reuse expressible |
| D1 | build hook, ds_gen, ds_mem with claims, poison, guards | 01/02 map+disassembly unchanged; template boots; a write past a region shows |
| D2 | ds_load, jobs, load_file_raw, track cache, file rows, calibration | predicted vs measured arrival within 15%; cache saving measured |
| D3 | DSD1, profiling, idle capacity, meter, cap.mjs, dsdbg --check, verify loads/assets | meter check passes; assets fails on a corrupted file |
| D4 | ds_seq: parts, segments, owner transitions, 25 fps, slips, scripts, ds_cop, DsPages | template with a transition and a 25 fps part: zero late, zero slips |
| D5 | audio module + song pipeline from OFFSET | ring compare 0 bytes on OFFSET's song and a test song |
| D6 | text module, verify pixels/motion/audio, release.mjs | OFFSET's Rainbow model passes through the shared harness; seeded faults fail |
| D7 | LZ measured, split transitions, in-place decrunch | LZ rate measured; auto packing picks correctly |

## 11b. Lessons from building OFFSET (lead, 2026-12-15): do these first next time

1. **Jump-to-bar test builds** (`--at 36`): boot straight into a part with the files it needs
   preloaded and the song clock set, so a test takes seconds instead of a full run from
   power-on. Highest priority.
2. **Emulator snapshots** in LatentCap: save state at a song position, restore for each capture.
3. **Measure budgets in M0**: disk rate while the music runs (~330 B a frame in OFFSET, not
   19 KB/s), free slow RAM after the music bank, CPU per display mode (hires 4 planes left 32%).
4. **One integrator owns main.c**; part agents write only their part files against DsPart.
5. **One part per agent**, sized to finish inside its context (two handoffs were lost to context
   exhaustion).
6. **Shared pixel verifier** with a small per-part model function.
7. **Token-lean output** (agents spent most tokens reading output, not reasoning):
   every check prints one PASS line, or only the failing values, with the full data in a file;
   quiet build (errors + one summary line, disk map to a file); decide by numbers (pixel diff,
   motion) and look at images only to judge looks, as one cropped contact sheet; part agents
   read the part header and their own files, never main.c; agent reports follow a fixed
   template of at most ~30 lines; mechanical capture → check loops can run on a smaller model.

### Packer: take OFFSET's LZ (replaces the ABYSS LZ candidate in D7)
OFFSET's memory agent wrote an LZ4-style byte packer (format of LZ4 by Yann Collet; credit it as
such): `03_offset/source/proto/lzpack.py` (encoder, hash chains on 4-byte keys) and
`src/lzdec.asm` (68000 decoder, ~14 cycles a byte, byte copies only). Measured on plate art:
logo 22,528 → 2,966, strip 61,440 → 8,930, hero 50,688 → 26,386, font 14,480 → 12,053.
Move it to `rt/lz/` and `tools/ds/lzpack.py` early (with D2), make `"pack": "lz"` a manifest
option that the build packs and the schedule unpacks as a job, and let `"auto"` choose LZ for
flat art and tables, stored for audio, Shrinkler only when the disk is short.

## 12. Risks

- Load model constants from one idle measurement: keep the 75-frame margin until calibrated.
- Pool base is dynamic: optional `"align": 65536` for copper low-word pointer tricks.
- Free memory moves with code size: the block reports it, ds_mem_init fails visibly.
- Audio format 1 fixes the layer kinds; other engines use the music hooks and skip the module.
- Not verified: Shrinkler safety margin in data mode, LZ decode rate, track-cache saving.
