# SELVAGE

A loom weaves a line of type into shot silk, folds it into shells, then unpicks it one row at a time.

## Score and direction

64 bars of 80 VBLs. Every picture, including the wipes and title, targets one PAL refresh. The two ink colours change with the eight-bar phrases. Each new weave travels down the cloth during the first bar. Moving horizontal sections use the sum of two travelling waves and a linear shear. The title uses colour to write into that same dot budget.

| Bars (zero based) | Textile | Sound |
|---|---|---|
| 0–7 | Signature and first pleats | Plucked thread |
| 8–15 | Interlocking cable | Bass enters |
| 16–23 | Shells | Broken chords |
| 24–31 | Pleats under tension | High answer |
| 32–39 | Slow shells | Half-time break |
| 40–47 | Tight cable | Percussion returns |
| 48–55 | Shells in counterflow | Full voices |
| 56–63 | Pleats and signature | Unwind |

## Budget

One pair of planes per frame. Replace 3840 longwords across 192 rows. At 24 cycles per transfer this costs 92160 cycles. Allow 47000 for row selection and 10000 for control, palette and sound, leaving 11096 cycles. All sections share this renderer. No screen clear in the loop. Two rows of 171 and one of 170 occupied columns give 512 pixels per triplet. The limit is spatial density, not independently translated particles.

Reserve 61440 bytes for the three weaves, 4480 for lettering, 8192 for the score, 10 KB for curves and code. RAM adds two aligned 32 KB pages and a small stack. Original three-channel YM2149 score and player, driven directly by the frame counter.
