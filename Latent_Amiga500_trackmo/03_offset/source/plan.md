# OFFSET: plan

Latent Amiga trackmo 03. Stock A500 (68000, OCS, PAL, Kickstart 1.3, 512 KB chip + 512 KB slow),
one DD disk, 2:38 of music, ends by itself. Planned by a Fable agent, reviewed; numbers are
estimates until measured. Keep this file current with "as built" notes.

## 1. Concept

**OFFSET.** A print shop in which the Amiga's bitplanes are the printing plates. Every picture is a
stack of one-bit plates that the chipset slides, bends over cylinders and overprints through the
palette. The viewer sees full-colour artwork moving, turning and showing through itself, while
the machine only changes offsets.

- Plates are planes: each ink is one bitplane; the 16 colour registers hold the overprint mix of
  paper and four spot inks.
- Nothing is redrawn: after a part's data is in chip RAM, no showpiece pixel changes. All motion
  is BPLxPT, BPLxMOD, BPLCON1, COLORxx, DIW and COPxLC.
- Type is the only drawing: letters are blitted once, one glyph at a time.
- The slug line at the bottom of the screen shows the live offsets in hex.
- The CPU is the band: the chipset does the pictures, so the 68000 mixes a nine-voice score.
- Each ink is a music layer: yellow pad, teal bass, pink keys, black key plate drums and lead.

Look: cream paper, fluorescent pink, teal, yellow, violet-black key ink, halftone dots,
registration marks, large poster type. Neither earlier trackmo has a light background.

Not repeated: from 01, vector movies, XOR fill, sprite multiplexing, dark stone, D-minor synth;
from 02, copper chunky, history-page bobs, interleaved XOR solids, HAM stills, underwater.

## 2. Storyboard

16 rows a bar, rows alternate 7 and 6 frames (light swing): beat 26 frames, bar 104 frames
(2.08 s), 115.4 BPM. 76 bars = 7,904 frames = 2:38.

Screen: main area 320×224, then a 32-line hires 2-plane slug strip with anti-aliased text
(captions, colour bar, live register values). All parts 50 fps.

| Bars | Time | Part | On screen | Music |
|---|---|---|---|---|
| 0-8 | 0:00 | Makeready (logo) | Paper and registration marks; LATENT logo plates arrive one pass at a time | Press rhythm, then one layer per pass |
| 8-12 | 0:16.6 | Run: title | Cream front sheet; OFFSET punched out letter by letter; web runs on cylinders behind the holes | Groove, verse riff |
| 12-24 | 0:25.0 | Run: web press | Front sheet lifts; 16-colour web over 1, 2, then 4 shaded cylinders; flat hold at 16-20; acceleration | Verse, half-time break 16-20, build 20-24 |
| 24-36 | 0:49.9 | Proof | Four plates of the hero poster enter, register, ripple apart on the music, change inks, return | Chorus with the hook, three times |
| 36-48 | 1:14.9 | Mechanism | Press mechanism in a 26-frame ring; colour trails from time-shifted plates; one cycle per beat | Bridge, build to a stop |
| 48-60 | 1:39.8 | Rainbow | 640-wide poster, over a thousand colours, panned; sky ink flows | Final chorus |
| 60-72 | 2:04.8 | Colophon | Pan runs off the poster onto the colophon page: credits and greetings in hires type | Layers leave, riff reprise, cadence |
| 72-76 | 2:29.8 | Tail | Paper fades to white, then black | Press rhythm alone, slowing |

Makeready: bars 0-2 paper fades up (13 frames), slug "LATENT / JOB 03 / MAKEREADY"; bar 2 yellow
plate slides in from the left (pad); bar 3 teal from the right (bass); bar 4 pink from above
(keys); bar 5 key plate drops in, LATENT reads (drums); bars 6-7 slug sets "OFFSET: A TRACKMO
PRINTED IN FOUR PASSES", one letter per pickup note.

Transitions:

| From | To | How |
|---|---|---|
| boot | Makeready | Paper, marks and press rhythm on the first frame after takeover |
| Makeready | Run | Logo sheet pulled up and off; mode change to dual playfield on plain paper; first letter punched on the downbeat |
| Run title | Run press | Front sheet lifts in 26 frames; bar 12 downbeat: 5 planes, key plate on the web |
| Run | Proof | Guillotine on bar 24: copper split, halves slide apart, Proof plates enter the gap |
| Proof | Mechanism | Sheet flips about its horizontal axis (row mapping squeezed to a line, palette darkened); back side is ring frame 0 |
| Mechanism | Rainbow | Press closes: display window shuts to a line for 13 frames while the poster is copied to chip; opens on the hires poster at bar 48 |
| Rainbow | Colophon | Pan continues past the poster; copper exit point moves up and the colophon follows in the same mode |
| Colophon | end | Lines of type lift off in reverse with the music layers; fade to white, then black |

## 3. Showpieces

Budgets in CIA ticks (14,188 a frame).

### 3.1 Makeready: plate engine (bars 0-8)
- Four one-bit plates on four lowres planes, 16 overprint colours. Vertical motion = plane
  pointer; horizontal = pointer (16 px) + BPLCON1. Planes 1/3 and 2/4 share fine scroll; order
  1 yellow, 2 teal, 3 pink, 4 key. Impression bounce: scroll groups jitter 1 px on kicks.
- Plates 352×128, non-interleaved, parked on a blank bitmap when absent. Four sprites carry the
  corner registration marks. Cost < 400 ticks. 22.5 KB chip. `sep.py` makes plates.
- Fallback: plates built from the display font and geometric shapes.

### 3.2 Run: web press (bars 8-24)
- Horizontal cylinder = row remap: copper sets BPL1MOD/BPL2MOD every line from an arcsine step
  table; negative modulos for reverse drums; rotation = start pointer per drum.
- Shading: plane 5, low pointer word rewritten per line to pick one of 16 dither rows; colours
  16-31 = inks at 60%. Pass bands (paper, +yellow, +pink, +teal, +key) are palette reloads on the
  dark crease between drums.
- Title phase (8-12): dual playfield; PF1 (planes 1,3,5) front sheet with letter holes; PF2
  (2,4,6) the web bent by BPL2MOD; letters punched by ~48×56 clear blits on melody notes.
- Press phase (12-24): 5 planes. Per-line list WAIT, BPL1MOD, BPL2MOD, BPL5PTL (16 B × 224,
  double-buffered). Asm loop rewrites 3 words × 224 lines: ~1,250 ticks.
- Chip: make-ready web 31.7 KB (drawn by code), art ring 98.6 KB, front sheet 26.9 KB ≈ 157 KB.
- `cyl.py`: tables for radii 28-112 step 2 (8 KB) and a simulator of the expected picture.
- Risks: edge shimmer (clip arc ±72°, shade edges), 5-plane bus load. Fallback: fixed drums, or
  4 planes with band-palette shading.

### 3.3 Proof (bars 24-36)
- Hero poster (parrot among leaves) assembles from four single-ink plates, then each ink ripples
  and stretches on its own on bass notes, stabs and kicks; snaps back on downbeats; inks change.
- Per-line copper: WAIT, four BPLxPTL, BPLCON1 (5.4 KB a list, double-buffered). Each plate
  inside one 64 KB page. 1,120 writes ≈ 3,360 ticks. Plates 352×288, 50.7 KB chip.
- Fallback: per-frame plate offsets only (~100 ticks).

### 3.4 Mechanism (bars 36-48)
- Ring of 26 one-bit frames 320×176; one ring = one beat. Four planes show frames
  `phase - k*lag`: lag 0 = black line art, lag 1-4 = coloured ghost trails. Speed/direction free
  (reverse on fills, stutter on beat repeats). Copper bands can show three phases at once.
- ~300 ticks. 183 KB chip. `mech.py` draws the machine procedurally at 4×, checks frame 26 =
  frame 0, writes delta RLE (~70 KB); asm decoder in the background (< 150 frames).
- Fallback: 320×128 frames (133 KB) or a 13-frame ring at steady 25 fps.

### 3.5 Rainbow (bars 48-60) — highest risk, prototype first (M1)
- Hires 4 planes; copper changes up to 12 of 16 colours in the horizontal blank of every line
  (10 baked, 2 animated). Moves run between ~$D9 and $3B of the next line (~16 instr room; 13 used).
- Position-independent list: each picture line one 52-byte block: WAIT with the vertical compare
  masked (horizontal $D9 on any line), then 12 MOVEs. Pan: header loads the top line's 16 colours,
  sets COP1LC to the tail, jumps via COP2LC to block[top]. Exit: first instruction of
  block[top+223] patched to strobe COPJMP1 into the tail (slug setup, restore COP1LC).
- Per frame ~720 ticks. Planes 640×400 128 KB chip, blocks 20.8 KB chip, palettes 12.8 KB slow.
- `dynhires.py`: 14 free colours per line, ≤ 10 changes from the line above, Oklab dither,
  expected-pixel preview.
- Fallbacks: (1) static list, no pan, 640×224, flowing sky kept; (2) 576-pixel display;
  (3) lowres 5 planes with per-line palette.

### 3.6 Colophon (bars 60-72)
- Hires 2 planes, four grey levels, anti-aliased type; static copper paper gradient. Two pages of
  41 KB. Letters on melody notes, ≤ 2 glyph blits a frame (< 1,500 ticks).
- Content: title, "Latent is an AI demogroup"; the model (code, tools, music, type); harness
  Claude Code; pictures generated by an image model through Codex, separated by our tools;
  Shrinkler by Blueberry, amiga-debug toolchain, vAmiga core under LatentCap; "old tricks, not
  ours"; greetings. No human credited.

## 4. Music: prerendered sample bank, CPU-mixed stream

Runtime synth (Tribar) sounded thin and needed 10 s of precalc; full streaming does not fit the
disk. Chosen: an offline-rendered sample bank (our own `song/synth.mjs`, float DSP), mixed on the
Amiga. ~238 KB disk.

Stream on Paula 0 (L) / 1 (R): 11,332 Hz, period 313, 227 samples a frame, two 16 KB rings filled
40 frames ahead from the level-1 soft interrupt (Tribar's scheme).

| Voice | Kind | Share of 128 | Notes |
|---|---|---|---|
| Pad | fused, stereo | 22 | One-beat chord loops (5,902 samples); right side half a loop later; plain and kick-ducked |
| Keys | fused, stereo | 20 | FM e-piano stabs 0.36 s, alternating sides |
| Kick / toms | fused, centre | 28 | Two kicks, two toms, press thud |
| Snare / clap / clank | fused, centre | 18 | Two snares with room, clap, rim, clank |
| Aux | fused, centre | 10 | Crash, reverse crash, paper hiss, impact |
| Bass | resampled, centre | 22 | Free pitch, 16 volumes, slides; two multisamples, half-rate |
| Lead echo | resampled, right | 8 | Paula lead again three rows later |

- Fused kernel: unsigned bytes with offsets summing to 128; packed long adds, one `eor`.
  Silent slot = constant buffer. Mixer tick = one frame (226 or 228 bytes).
- Paula 3 (L) lead: mallet (verse), synth brass (hook), clav (bridge), whistle (break).
- Paula 2 (R) top: hats, shaker, tambourine, ride, press bell, glockenspiel answers, riser.
- First two bars use three sounds embedded in main (thud, clank, hiss; 4 KB).
- Retrigger without busy-wait: DMA off at the start of the VBL, pointer work, DMA on.

Cost per frame: fused 1,186 + bass 885 + echo 795 + song 100 + replayer 120 = 2,300 / 3,100 ticks.

| Part | Mode | Capacity | Music | Effect | Free |
|---|---|---|---|---|---|
| Makeready | 4 planes | 14,188 | 3,100 | 400 | 10,700 |
| Run title | DPF 6 planes | 10,600 | 3,100 | 600 | 6,900 |
| Run press | 5 planes | 12,400 | 3,100 | 1,500 | 7,800 |
| Proof | 4 planes | 14,188 | 3,100 | 3,500 | 7,600 |
| Mechanism | 4 planes | 14,188 | 3,100 | 300 | 10,800 |
| Rainbow | hires 4 | 7,030 | 3,100 | 800 | 3,100 |
| Colophon | hires 2 | 14,188 | 3,100 | 1,500 | 9,600 |

15.6 kHz only if M0 shows ≥ 80 KB spare slow RAM.

### Song "Four Passes": A major, swung funk, 115 BPM

| Bars | Section | Chords | What happens |
|---|---|---|---|
| 0-8 | Intro | Dmaj7, C#m7, Bm7, E9sus from bar 2 | Press loop; pad 2, bass 3, keys 4, drums 5; mallet pickup, snare fill 6-7 |
| 8-16 | Verse | same ×2 | Full groove, funk bass with octave pops/slides, ducked pads, offbeat keys, mallet riff, glockenspiel answers |
| 16-20 | Break | same | Half-time, no kick, whistle previews the hook |
| 20-24 | Build | same | 16th hats, toms, bass climbing B C# D E, riser, snare roll |
| 24-36 | Chorus | F#m7, Dmaj7, A add9, E ×3 | Brass hook; 2nd time glockenspiel octave up; 3rd time variation to high A |
| 36-48 | Bridge | Fmaj7 ×2, G6 ×2, ×3; E last bar | Kick every beat, clank 2 and 4, staccato bass, clav riff; full stop beat 4 of bar 47 |
| 48-60 | Chorus | as before | Hook with echo, counter-line E D C# B, open hats, crashes |
| 60-72 | Outro | verse chords; D, E, A add9 | Drums thin 60, bass leaves 64, keys 68, mallet reprise |
| 72-76 | Tail | none | Press loop, slowing |

Hook (A major degrees): 3 5 6- 5 | 3 1 2- | 3 5 8- 7 | 6 5 2-, notes on rows 0, 3, 6, pickup row 14.
Stream volume per section: 40→56, 56, 44, 48→64, 64, 52→64, 64, 56→36.

Offline: `song.mjs` (composition, cue table, sample plan), `synth.mjs` (instruments),
`bank.mjs` (quantise, offsets, files), `render.mjs` (bit-exact Amiga mix model → preview.wav;
fails on lane overflow or tuning error > 8 cents).

Targets on the chorus (`audio_analyze.py`): peak > -9 dBFS, RMS > -22 dBFS, < 150 Hz 25-40%,
> 2 kHz ≥ 10%, L/R imbalance < 2 dB, median tuning < 5 cents. (Tribar: -14.3, -29.2, 67%, 2%.)

## 5. Disk and memory

All files unpacked except main (raw load ~17-19 KB/s).

| # | File | KB | Load (s) | First needed | To |
|---|---|---|---|---|---|
| 0 | main (packed) | 20 | boot | | |
| 1 | logo yellow+teal | 11.3 | 0.7 | bar 2 | chip |
| 2 | pads plain verse | 24.5 | 2.1 | bar 2 | slow |
| 3 | bass, kick, clank | 15 | 3.0 | bar 3 | slow |
| 4 | logo pink+key | 11.3 | 3.7 | bar 4 | chip |
| 5 | keys verse | 16.4 | 4.6 | bar 4 | slow |
| 6 | snares, clap, toms | 19 | 5.7 | bar 5 | slow |
| 7 | Paula instruments | 41 | 8.1 | bar 5 | chip |
| 8 | fonts | 18.4 | 9.2 | bar 6 | slow |
| 9 | pads ducked verse | 24.5 | 10.7 | bar 8 | slow |
| 10 | cylinder tables, aux | 36 | 12.8 | bar 8 | slow |
| 11 | web art strip | 61.4 | 16.4 | bar 12 | chip |
| 12 | chorus/bridge pads, keys | 69.5 | 20.5 | bar 24 | slow |
| 13 | Proof plates | 50.7 | 23.5 | bar 24 | slow→chip |
| 14 | mechanism ring (delta) | 70 | 27.6 | bar 36 | slow, decoded to chip from bar 24 |
| 15 | Rainbow poster | 161.6 | 52-61.5 | bar 48 | slow→chip at bar 48 |
| 16 | colophon mark | 3 | 61.7 | bar 60 | chip |

~654 KB of 880. Every file in memory ≥ 75 frames before first use. First note ≤ 11.5 s after
power-on. Chip peak ~360 KB (fixed set 126 KB); slow peak ~434 KB. If M0 shows < 440 KB slow
free: load the poster blocks straight to chip or cut the poster to 640×352.

## 6. Art and type

All pictures from an image model through Codex, logs in `source/art/codex/`, no artist or
product named, labelled as generated.

| Picture | Target | Prompt idea |
|---|---|---|
| Logo | 352×128, four 1-bit plates | LATENT in heavy geometric capitals from three overlapping flat shapes in yellow, fluorescent pink, teal, slightly out of register, thin violet-black outline layer; risograph on cream; halftone only in overlaps |
| Web poster | 320×192, four plates | Flat spot-colour still life: beige wedge home computer, 3.5" disk, cup; pink, teal, yellow, black on cream; no logos/text |
| Hero poster | 352×288 plates | Parrot in profile among large leaves, screen-print; overprint mixes for greens/reds/violet; black line work; cream |
| Dusk poster | 640×400, 16 colours a line | Wide dusk landscape: small print shop with lit window and chimney on a hill, layered ridges, huge low sun, violet→pink→orange→pale yellow sky; flat shapes, fine grain |
| Alphabet sheet | 2048×1024 | Specimen of a heavy condensed grotesque wood-type alphabet: capitals, digits, punctuation |

Made by our tools: second half of the web strip (big "03", stripes, ramps), the mechanism,
registration and colophon marks.

Type: display face cut from the alphabet sheet by `font.py` (1-bit at 44 px caps, 2-bit at 24 px);
text face our own stroke-built sans rendered at 8× to 2-bit coverage for hires, proportional with
kerning. No blocky fonts. Fallback display face: the stroke font at bold weight.

## 7. Milestones

| # | Milestone | Checks |
|---|---|---|
| M0 | Skeleton: disk.json, takeover, paper, slug strip, text font, debug block, memory arena | Build passes; counter advances; free chip ≥ 430 KB and slow ≥ 440 KB reported; first picture ≤ frame 575 |
| M1 | **Rainbow copper chain** with a synthetic picture, pan, exit patch, slug split | Capture equals expected pixels at 5 pan positions, all 224 lines; no repeats in a 10 s pan; no late frames; effect ≤ 1,000 ticks; hires capacity measured. Gate: choose fallback if it fails |
| M2 | Audio engine: synth/bank/render tools; mixer (fused, bass, echo); swung replayer; 8-bar test | Ring bytes equal render.mjs; mixer ≤ 3,100 ticks; no late blocks; audio_analyze passes |
| M3 | Whole song offline | preview.wav 76 bars; no overflow; tuning OK; section 4 targets on the chorus; review by ear |
| M4 | Cylinders, placeholder strip, DPF title | Capture equals cyl.py on 3 frames; rewrite ≤ 1,500 ticks; 5/6-plane capacity measured |
| M5 | Plate engine, logo, Proof with placeholder plates | In-register frame pixel-exact; ripple ≤ 3,500 ticks; plates move independently |
| M6 | Mechanism | Ring closes; decode < 150 frames; 26 distinct frames; chip peak as planned |
| M7 | Type, glyph blitter, slug, colophon | Specimen reviewed; text frame ≤ 1,500 ticks |
| M8 | Art via Codex and converters | Previews reviewed; Rainbow ≤ 10 changes a line, > 1,000 colours |
| M9 | Integration on the song clock | Files ≥ 75 frames early; no late frames/blocks; repeats only in listed holds; audio targets on capture; first note ≤ 11.5 s |
| M10 | Release | WinUAE check, media, readme, nfo, release ADF, credits |

## As built

### M0, M1 (2026-12-15, LatentCap OCS; not yet seen in WinUAE)
- Free before takeover: chip largest 501,272 B, slow largest 465,800 B. Arena = largest block of
  each minus 8 KB, parts use mark/release. Paper visible at frame ~303.
- Rainbow at full spec (640 hires, 4 planes, 224 lines): 0 of 143,360 pixels differ on 5 pan
  positions plus turn-arounds; no repeats over 11 s; 0 late frames over 2,197.
- Effect 984 ticks max. The copper WAIT always compares V7, so blocks shown on lines 128-255
  need VP7 set: a pan step rewrites ~2 words. WAIT H is irrelevant in hires 4-plane (DMA starves
  the copper until fetch end); margin is 2 spare instructions per block. The header waits for
  line 40 (after the CPU job); block k colours line k, the chain starts at line 43.
- Hires 4-plane CPU capacity measured at 42-45% of paper speed (≈ 6,000 ticks equivalent), 32%
  with the effect and pan: ≈ 1,800 ticks spare after 3,100 music, not 3,100. Keep the Rainbow
  part free of other CPU work; the poster copy to chip happens in the closed-press hold.

### M2 (2026-12-15, LatentCap OCS; not yet heard in WinUAE)
- Music engine on the Amiga: `song/pack.mjs` -> `data/song.bin` (tables, events, and the bass/echo control per frame run offline with
  `runVoice`), `src/song_layout.h`; `disk.json` lists the sound files in load order; `src/{bank,mixer,player}.c`, `stream.asm`.
- Ring check (`proto/ringcheck.py`): 134 dumps, one every 60 frames over the whole song and the Rainbow: 0 of 4,122,912 compared
  bytes differ from `render.mjs --raw`. Full song plays 7,904 frames and stops by itself (`song_end`, DMA off).
- Deviations from `render.mjs` (output identical): slot/keys samples get 240 bytes of their layer offset behind them at load;
  resampled sources get padded copies (bass 214, echo 584 bytes); bass and echo write the ring first and the fused kernel
  (96 variants) adds the rest and does the eor last; the lead/top loops are set by the audio interrupt (level 4).
- Not met: longest mixer run is 3,693 ticks (target 3,100): 242 of 7,840 runs in the first part exceed 3,100. In the Rainbow the mixer
  stretches to about 9,800-11,400 ticks of wall time and the idle loop reaches 0 on the worst frames: the look-ahead (14 frames)
  absorbs it, 0 late blocks and 0 late frames, but there is no spare there.
- Known: one Rainbow header frame (first pan frame) ends its work at line 55, after the header read at line 40.
- The stream DMA (Paula 0/1) must be started: a build without it passes every RAM check and sounds wrong. Check DMACON and the audio.

### M3 (offline song)
- `song/` writes `out/*.bin` (213.5 KB total), `out/bank.json`, `out/song.json`, `out/cue.json`;
  `render.mjs` → `check/song/preview.wav`. Chorus: peak −3.7, RMS −20.6, <150 Hz 28.6%,
  >2 kHz 13.2%; audio_analyze --check passes. Left lane has no echo layer: add a constant 8.
  Replayer semantics differ from Tribar (empty row keeps the voice; note 0 = effect only; 0xff cuts).

### Offline tools and art
- `proto/mech.py` → `data/mech_ring.bin` 68,340 B (delta runs, `proto/mech_format.md`), 44 part
  layers, frame 26 = frame 0 asserted. `proto/font.py` → `data/font_text.bin` (2-bit hires,
  cap 15, x 11) and `data/font_bold.bin` (1-bit, cap 44); format in `proto/font_format.md`.
- Codex pictures in `art/codex/` (logs scrubbed). `proto/sep.py` → `data/art_{logo,web,hero}_
  plates.bin` + `_pal.bin` (index bit i = ink i: Y1 T2 P4 K8). `proto/dynhires.py` →
  `data/art_rb_planes.bin`, `art_rb_pal.bin` from `dusk_tall.png` (portrait: 640 hires × 400
  lines shows as 320×400 on screen, so the pan runs from sky down to the shop).
- Rainbow shows ~156 distinct colours (a smooth sky uses few 12-bit values), not "over a
  thousand": don't claim that number anywhere. Max 8 changes a line. Colours 14/15 are free for
  the CPU-animated sky/sun.

### Memory map (lead decision, 2026-12-15)
Allocating every part's chip data at start does not fit (Run's 116 KB found only ~75 KB left).
One chip show pool (`src/pool.h`, 253,440 B, allocated once in main() after the fixed set) is
shared by lifetime: A = logo, then hero plates; B = Run; MECH ring overlays B from bar 24;
Rainbow planes overlay A+MECH after the press closes; colophon pages follow the planes.
The Rainbow poster is split into two files: part 1 (first 70,400 bytes) loads straight into
pool A during the Mechanism (A is free, the drive idle); part 2 (57,600 bytes) loads into slow
RAM after the mech packed data is freed and is copied by the CPU in the 13-frame closed-press
hold (the blitter cannot read slow RAM). The slow side holds the music bank, tables and the
staged files by lifetime as well.

Loading shares the same memory (user's rule): every data file is stored unpacked, so the loader
reads straight into the file's final slot and the staging buffer is empty. A load may only
target a pool region whose previous owner has finished; the load schedule (one table in main.c:
file, destination region, earliest start, deadline) is checked against the pool lifetimes, and
dbg records loaded-at vs first-use per file. Slow RAM gets the same treatment: a slow pool with
lifetime regions (music bank sections that are never needed again, tables of finished parts,
the mech packed data after decoding, the poster part 2 after the hold copy).

### Loads and slow RAM (as built, 2026-12-15; supersedes the file table of section 5)
- One load-schedule table: `src/sched.h` (`SCH` rows: step, earliest, after, first use, last use, disk files, regions). `src/sched.c` runs it in
  main(): the first row that is released (song frame >= earliest, `after` done) and not done, in table order = order of first use. `dbg`-style block
  `LDG!` (`ldbg`, read with `proto/ldgread.py`): per step start, loaded-at, first use, margin; addresses of the pools. Checker `proto/schedule.py [prefix frame]`
  simulates the table (flat 330 B/frame, and per track at 14.8 frames/track from the real disk layout), compares with a dump, checks margins >= 75,
  overlaps of regions in time, `use`/`last` against `song/out/lifetimes.json`, that the `pk_*` files decode to the current raw data, and slow RAM capacity.
- The disk delivers whole tracks: 14.8 frames a track (5,632 B) while the music runs, plus decode time. A file costs the tracks it touches, so a small file
  is dear: files are cut by first use (below) but not smaller than needed.
- Music files are split by first use (`song/bank.mjs` GROUPS, `song/lifetimes.mjs` writes first/last use per sample): pads_a (bar 2), bass_a, pads_b, keys_a,
  drums_a, paula_a (chip), perc_a, pads_duck, keys_b, paula_b (chip), snares_b, chorus, paula_c (chip), bridge, pads_outro: 15 files, same bytes, same sounds
  (ring check 0 of 246,144 bytes differ).
- Packer `proto/lzpack.py` (LZ4-style, 68000 decoder `src/lzdec.asm`, about 14 cycles a byte; containers of 1-4 streams): pk_logo 22,528 -> 2,966, pk_strip
  61,440 -> 8,930, pk_hero 50,688 -> 26,386, pk_cyl_tab, pk_font_text 14,480 -> 12,053. Files stay `"pack": false`; `lz_open` loads into the staging region,
  `lz_part(i, dest)` expands. Run `python proto/lzpack.py` after changing any source of a pack (schedule.py fails on a stale pack).
- Slow RAM = two fast blocks (the OS leaves the largest as A, a second fragment as B; `arena.c`): pool A (179,748 B: the music files, then the lz staging
  region, which the bridge samples and later the outro pads reuse), pool B (68,340 B: the mech stream until it is decoded, then the poster's part 2) and the
  fixed items. Free after allocation: A 0, B 40,960 B (40 KB), chip arena 92,416 B.
- Order of loads (song frame loaded): logo 50, pads_a 93, font 140 (captions start at about 2.8 s, a deliberate cost: the first pad needs the disk first),
  bass_a 158, pads_b 202, keys_a 232, drums_a 263, paula_a 296, perc_a 377, pads_duck 454, cyl_tab 554, keys_b 587, paula_b 619, snares_b 669, strip 714,
  chorus 845, paula_c 924, hero 1391, mech stream 1138, bridge 1486, mech decode 2498-2570, poster part 2 2742, part 1 3964, rb_pal 4008, outro 5146.
  Least margin 100 frames (font); every music file arrives before the mixer asks (mix_unloaded 0, rep_unloaded 0).

## 8. Folder and reuse

`node tools/build.mjs 03_offset`. From Tribar, copy and adapt: the Paula 0/1 stream with the
level-1 soft interrupt and 40-frame look-ahead, `st_echo2`/`st_fill`, the replayer voice code,
the main loop shape (music in VBL, loads in main), CIA profiling, the debug block. Not reused:
the runtime synth and the vector movie code. Tools in `source/proto/`, song tools in
`source/song/`.

## Release candidate (2026-12-16)
- `offset.adf`, 546,816 of 901,120 bytes used (534 KB), last track 97. Main is LZ-packed
  (`"main_pack": "lz"`): first note 8.2 s after power-on.
- Release checks in LatentCap OCS: late 0 over the whole show, heaviest frame 12,307 ticks;
  mix_under / mix_unloaded / rep_unloaded / hdr_late 0; ring compare 0 differing; schedule.py
  passes; least file margin 98 frames; audio_analyze --check passes (peak −12.5, RMS −31.8,
  chorus ≈ −28.5, <150 Hz 38%, 2–6 kHz 7.8%).
- Review fixes: Rainbow header colours from the art palette (the teal band was the test
  picture's colours 0-3), Rainbow set-up moved into the closed-press hold, Proof slug pointer
  (slug placed before the plate lists are built), colophon top band, slug live field (16-pixel
  digits; Run shows the first drum's web row), logo refit to 288×96.
- Open: WinUAE and real hardware; dusk poster dark 16-pixel left strip and dark top band on its
  first frames; Proof ripple in 4-line bands; the hero's sep.py options were not recorded.
