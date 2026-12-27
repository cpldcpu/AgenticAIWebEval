# ONE TAKE: plan

One light, never off the screen, goes through five rooms without a cut. Each room fakes something the machine cannot do.

| Bar | Field | Room | Illusion | How |
|---|---|---|---|---|
| 0 | 0 | the wall | a relief lit by a moving lamp, with cast shadows, 50 Hz | a still 64-colour half-brite picture; the Copper reloads 28 surface patches every 8 lines; their light comes from the disk |
| 16.5 | 1584 | the breath | the lamp goes out | the light data |
| 18 | 1728 | the smoke | 3D smoke, full screen | 25 pictures a second from the disk as changed 8 x 8 tiles of 2048, 15 colours a line |
| 25 | 2418 | the ball | smoke gathers and turns to glass | the same stream |
| 28 | 2688 | the painted room | a glass ball in front of a HAM picture | generated code, one blit, three repair pixels behind the edge |
| 41 | 3936 | the credits | carved letters | the wall again, 512 lines |
| 55 | 5280 | the desk | a day passes; the monitor shows the first room | the wall again, 49 colour ramps |
| 69 | 6624 | end | | |

`show.py` holds the timetable and the path of the light; everything else reads it from there.

## Making the data

In `source/`: `lit.py wall`, then `lit.py cred` and `lit.py desk` (they need the wall's small picture), `smoke_sim.py` (a GPU) and `smoke_tiles.py`,
`room.py`, `song/song.py`, at the end `pack.py`. Then `node tools/build.mjs 09_onetake` from the section's folder.

## Memory

| Where | Used by, one after the other |
|---|---|
| chip, 142 KB | the wall; two HAM buffers; the desk |
| chip, 123 KB | two smoke screens and their colours; the credits |
| chip, 61 KB | the clean HAM painting |
| chip, 103 KB | samples |
| slow, 94 KB | the wall's light; true colours of the painting; steps of the desk's light |
| slow, 70 KB | smoke tiles; the credits' light |
| slow, 49 KB | the smoke's ring buffer; the desk's light |
| slow, 65 KB | 64 steps of light, unpacked ahead |
| slow, 2 x 33 KB | the painting in 16 colours for the ball: even lines and odd ones, because the free memory is in two pieces |
