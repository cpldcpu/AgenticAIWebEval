# Rictus: plan

**Idea.** A face is what people look at first, so a face is what gets bent. Three masks, three moods, one trick.

**Main trick.** `$FF1F` twice per line: every raster line picks its line of the picture. Colours are fetched where the picture needs them. Sideways shift per pair of lines.

**Second trick.** The column: one line for 40 angles in five bitmaps, two raster lines per round of the loop, a new `$FF16` on every line.

**Third trick.** Samples without a timer, written by the drawing routine and by the preparation.

| Part | What it shows | Bars |
|---|---|---|
| Laughing mask | bars of light, snap, jaw, waves, drum | 0-15 |
| Column | 4 lobes | 16-21 |
| Name | tall letters stretch well | 22-29 |
| Pillar | square, coloured panels | 30-35 |
| Weeping mask | slow waves, melting, sobbing | 36-47 |
| Pillar | wound tightly | 48-53 |
| Roaring mask | fast, shaking, roaring | 54-67 |
| Pillar | twice as fast | 68-73 |
| Logo, credits | only sideways, or lines of the small letters get lost | 74- |

**Choreography.** [art/show.py](art/show.py): a cue per bar, ten bytes. Two curves (size or mouth, height) and two waves. [art/rubber.py](art/rubber.py) simulates every line, with the cycles.

**Budget.** About 11,500 cycles for the preparation of a frame; more, and the next interrupt comes late.

**Rejected.** Filled vectors in front of the mask: no time left in the frame. Shifts of whole cells: the colours come loose. Curves stored frame by frame: 15 KB. A clap: 1 KB.
