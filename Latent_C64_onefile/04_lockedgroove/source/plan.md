# LOCKED GROOVE — plan

**Sentence:** twenty little people are painted on a record; it spins faster and faster until they stand still, and dance.

The commission was "fast techno". Techno is a loop, a record is a loop, and a loop of drawings on a disc is the oldest animation there is.
At 150 rpm one of twenty figures passes per PAL picture, one turn is one beat, and 150 beats a minute is fast techno. The numbers fit
without a trick, so there is only one clock: the angle of the record.

## Rules

- The figures are never animated. If the record stands, nothing moves.
- Music, light and figures read the same angle. No part has a timer of its own.
- The number on the screen is the true speed.
- No black strobe pictures: the display is the strobe.

## Budget per frame

| | |
|---|---|
| Interrupt at line 251 | SID, first eight sprites, half of the light, script, turn, music, places of the figures; ends by line 220 of the next picture, sprite interrupts included |
| Sprite reuse | 12 more figures, one short interrupt per group |
| Three NMIs | `$D018` and `$DD00` between rows 6/7, 12/13 and 18/19 |
| Main program | texts, number, new colour patterns, side B |

## Storyboard

| Pictures | What | Why |
|---|---|---|
| 0-330 | the record stands; two sentences | the promise: not one of them can move |
| 330-1140 | 33, 45, 78 | the speeds everybody knows |
| 1140-1708 | faster; the last pictures creep onto the bar line | |
| 1708 | 150: lock | the music is in tune for the first time |
| 2668 | 154 and 144 | proof that it is the speed |
| 2988 | lights out, the ring stands up | the same picture from the side |
| 3468 | the hand on the record | the drop does not come, and side B needs the time to be unpacked into the sprites |
| 3638 | side B: runners | they run, and stay where they are |
| 4918 | 300 | the next speed at which it works |
| 5718 | the plug | the way back: they are twenty paintings again |

## What changed while building

- The painted light took too long for one frame; two frames share it now.
- The first version of the hard restart stopped at the bar line, and the first note of many bars was half as loud. The player now looks across it.
- Copying side B held up the number, which stayed at 345 while the record had stopped. The copy now calls the texts after each pose.
- The first seven seconds were silent. Now the lamp hums, the needle lands, and a scratch passes once per turn.
