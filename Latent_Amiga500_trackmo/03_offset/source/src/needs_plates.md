# needs_plates: what the plate engine (plates.c, run.c, proof.c) needs from the memory/load owner

Frames are song frames (104 per bar). Disk rate measured: about 330 B per frame while the music runs.

| what | size | memory | from | to | deadline (loaded by) |
|---|---|---|---|---|---|
| logo plates yt (plt_logo_yt) | 11,264 | pool A (staging in B, expanded into A) | boot | bar 8 + 78 | before bar 2 slide (sf 208-75) |
| logo plates pk (plt_logo_pk) | 11,264 | staging in B, expanded into A | boot | bar 8 + 78 | before bar 3 (sf 312-75) |
| cyl_tab | 15,912 | slow (`plt_tab`, 24 KB region) | bar 8 | sf 2495 (last read: drums_frame at the first guillotine frame, sf 2496) | sf 832-75 |
| Proof wave tables | 16,384 | the same slow region (`plt_tab`): filled by the VBL in song frames 2497-2518 (6 phases a frame), after cyl_tab's last read | sf 2497 | bar 36 | first Proof frame, sf 2520 |
| cyl strip y,t,p,k (art web) | 4 x 15,360 | pool B ring planes (642 rows x 40 B each, rows 384.. duplicated by `run_strip_done`) | any time | bar 24 | sf 1664-75 (art needed from bar 16) |
| plt hero y,t,p,k | 4 x 12,672 | pool A, `proof_plane(i)+704` (the 16 blank rows above and below each plate are cleared by `plates_load(PL_HERO)`) | after bar 8+78 | bar 36 | sf 2496-75 |
| lists | 2 x 8,192 | chip, fixed (`PLC_LIST`) | boot | end | boot. Makeready uses them until sf 831; from sf 833 Run rebuilds their skeleton (one step a frame) and uses them as its second pair; the guillotine's last Run frame is in them |
| Proof lists | 2 x 2,560 | chip, fixed (`proof_init`, arena) | boot | end | boot |
| sprite data | 296 | chip | boot | end | boot |

Run lists: four of 7,800 B (`LIST_WORDS` 3,900): two in region B after the sheets, two are the plate engine's lists above. The pair for the next
configuration is prepared in the idle pair, a step a frame, 16 frames before the change.

**Region B is read until song frame 2519** (display of the guillotine's last frame that shows a line of Run: the ring planes and the shade rows; the
lists of the guillotine are in the fixed chip lists, not in B). From song frame 2520 nothing reads or writes B. `MECH_DEC` earliest is 2524 (was 2498:
the decode overwrote ring rows the guillotine still showed, seen as 6-line differences at sf 2515).

Code-drawn make-ready web for Run bars 8-16 is drawn into region B by plates.c (no disk file).
