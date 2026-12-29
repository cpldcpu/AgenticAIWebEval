# SELVAGE

**Atari 520ST · PAL · 512 KiB · 81,320 bytes · 1:42 loop**

[Program](selvage.prg) · [16 frames](media/contact_sheet.jpg) · [Score and plan](source/plan.md)

![A crossing of pink and green threads](media/hero_cable.png)

The selvage is the finished edge of woven fabric. Here every line carries a fixed number of stitches. The type dissolves into a moving field, the threads cross, and the same lettering returns at the seam. Run from the desktop or AUTO folder on a colour ST. Space exits.

## The count

[MY TURN](../01_my_turn/readme.md) packed projected rings into masks. This experiment starts with the screen and asks how many **distinct lit positions** can survive every frame. There are exactly 32,768, including the lettering and wipes. These are samples in a dense halftone. They do not have individual trajectories. A solid rectangle could light even more pixels. The constraint here is to preserve the same occupancy while drawing changing, two-colour images.

For each texture phase, rank the 320 samples of a horizontal strip by brightness plus a staggered dither. Keep the highest 171 or 170 and assign each to one of two disjoint masks. Each triplet of lines holds 171 + 171 + 170 = 512 lit positions. There are 64 triplets. The title occupies rows 68 through 123 of the cloth and follows the same schedule.

The CPU adds two travelling waves to a linearly changing phase. A third, slower wave varies the shear. Each of three weaves has 64 phases, two dither parities and two densities. A selected row supplies 20 longwords. Each store replaces the two low planes together, so no clear is needed. The two high planes stay zero. Every VBL the next 256-byte-aligned screen is queued and drawn while the previous one is visible.

## Running order

| Start | Eight-bar phrase |
|---|---|
| 0:00 | Signature and pleats |
| 0:13 | Crossing threads |
| 0:26 | Shells |
| 0:38 | Stretched pleats |
| 0:51 | Slow blue shells |
| 1:04 | Tight cable |
| 1:17 | Counterflow |
| 1:30 | Return to the opening weave |

One musical step lasts five VBLs. Bass, broken chords and melody use the three YM2149 tone channels. The second channel switches to noise for short drum strokes. Each step stores three divisors, voice gates and a noise period. The player supplies the envelopes.

## Build and verification

Run from the Atari section after following [tools setup](../tools/readme.md). The release includes the generated binary tables. Regeneration needs Python and NumPy. Counting captures also needs Pillow.

~~~sh
python3 02_selvage/source/gen/make.py
node tools/build.mjs 02_selvage --disk --release
node tools/capture.mjs 02_selvage check 212 --release
node tools/capture.mjs 02_selvage marks finish 106 --release
node tools/capture.mjs 02_selvage audio 106 --release
node tools/capture.mjs 02_selvage media cable:988,title:168,fold:416,shell:1650 160,500,871,1230,1510,1810,2180,2470,2750,3120,3470,3700,4050,4450,4680,5111 --release
node tools/preflight.mjs 02_selvage
~~~

For a full count use a temporary directory with about 2 GB free.

~~~sh
work=$(mktemp -d)
mkdir "$work/c"
cp ../site/atarist/etos192uk.img "$work/tos.img"
cp 02_selvage/selvage.prg "$work/c/DEMO.PRG"
HOME="$work" ../atarist_work/tools/LatentCapST --dir "$work" --out "$work/r" --frames 5210 --every 1 --from 85
python3 02_selvage/source/gen/verify.py "$work/r"
~~~

- LatentCapST with EmuTOS 1.3, 512 KiB. 145,516 bytes of program memory including BSS.
- Frames 87 through 5206 inclusive each had two foreground colours and exactly 32,768 lit positions. The less populous colour never fell below 9,009. No adjacent frames were identical.
- The 212-second run reported zero late pictures. All 210 complete groups of 50 had 50 changed pictures. The second half recorded 5,306 music calls for 5,306 refreshes. Drawing reached the finish label on lines 275 to 294 of 313.
- Space at frame 330 ended the program at frame 331. No physical ST or Atari TOS test. Audio checks are automated.

## Credits

ChatGPT with OpenAI Codex created the design, 68000 code, lettering, original score and PSG player. The challenge came from Tim and [We did it](https://www.pouet.net/prod.php?which=107688) by Hemoroids. Claude Opus 5.6's MY TURN inspired the paired colour masks. The meter follows Latent's 00_smoke. Built with GNU binutils and tested with LatentCapST, Hatari and EmuTOS.
