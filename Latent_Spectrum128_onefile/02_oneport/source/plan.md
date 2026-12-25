# ONE PORT: plan

**Idea:** two still pictures, and after the start not a byte of the screen changes. Everything that moves is only the timing of the screen switch. At the end a checksum proves it.

CLASH uses the second screen to get around a limit of the colours. Here the switch itself is the subject. That needs a reason why the same place looks different in two pictures, and light is the simplest one: what the light touches is shown from the other screen. The dark picture has the ship, the lit one has her wreck.

## Rules for this demo

- No instruction writes to the screens. The dark picture is the loading picture and is never touched again.
- The two pictures stay for the whole two minutes. The story is told only by the light.
- Few words. The four lines of text explain the trick and sign the demo.
- The ship's melody is not heard while the light shows the whole wreck.
- Lightning: two flashes at a time, never more than two within a second.

## Bars and picture rates

A bar has 72 frames: 6/8, six beats of 12 frames. One turn of the lamp takes three bars, and the light looks at the viewer on the first beat of the third.

| Bars | Scene | Films | Pictures per second |
|---|---|---|---|
| 0-2 | dark | - | still |
| 2-6 | the light rises and sinks | flood, forwards and backwards | 50 |
| 6-8 | dark | - | still |
| 8 | the lamp catches | spark | 50 |
| 9-12 | first turn | begin1, begin2 | 50 |
| 12-21 | three turns | turn1, turn2 | 50 |
| 21-28 | the light finds the ship | turn1, search, forwards and backwards, turn2 | 50, one bar still |
| 28-37 | storm; lightning in bars 30, 32, 34 | storm1, storm2, spark | 50 |
| 37-40 | lightning, lamp out, rough sea | spark, glimmer | 50, then 25 |
| 40-43 | fog | fog | 25 |
| 43-49 | both pictures at once | both, twice | 25 |
| 49-53 | the ship alone | glimmer | 25 |
| 53-62 | dawn | dawn1, dawn2, dawn3 | 25 |
| 62-71 | day | - | still, texts |
| 71-74 | night falls, the lamp catches | flood backwards, spark | 50 |
| 74-80 | two turns | turn1, turn2 | 50 |
| 80-83 | the lamp goes out | spark backwards | 50, then still |

A film has at most 108 pictures of 151 bytes: a number for each of 150 lines, and one that leads to the text band. That is just under 16 KB, one bank.

## Cycles

Of 70,908 in a frame of the turns:

| Work | Cycles |
|---|---|
| 184 lines, 228 each | 41,952 |
| waiting for the picture and synchronising | 16,056 |
| music | 2,744 |
| next picture, texts, saving registers | about 500 |
| left for the main loop, which unpacks films and adds up the screens | about 9,660 |

A line has 228 cycles: 75 to fetch the next number and jump, 153 for the switches and exact waiting. Unpacking a film takes 36 to 133 frames in the time that is left.

## Memory

| Place | |
|---|---|
| `$4000` | the dark picture |
| `$6000`-`$7B3F` | one packed film while it is unpacked |
| `$7B40`-`$7FEF` | order of the films, steps of the texts |
| `$8000`-`$84FF` | program |
| `$8500`-`$86FF` | addresses of the line routines |
| `$8700`-`$AA7C` | 187 line routines and the one that leads to the texts |
| `$AA7D`-`$BC0A` | unpacker, music |
| `$BC0B` | when to unpack what |
| `$BE00`, `$BFBF` | interrupt table and jump, stack below |
| `$BF20` | the 33 lines of the text band |
| banks 3, 4, 6 | one unpacked film each |
| banks 0, 1 | packed films |
| bank 7 | the lit picture, from `$DB00` packed films |

Slow banks cannot hold up the line routines: they lie in bank 2, and films play from banks 3, 4 and 6. A film in the slow bank 3 is read behind the picture, where the video chip does not wait.

## Tried and changed

- A prototype with one turn of the lamp came first. It showed that steps of 16 dots look like a beam when four lines in turn have different levels.
- In the prototype the interrupt routine could end before the interrupt signal did, and then it was entered twice. LatentCapZX did not show this, JSSpeccy 3 did.
- A simple plan, each film into the first bank that is free, does not work out. [pack.py](gen/pack.py) searches for one that does and uses the measured time for each film.
- A stroke of lightning that began exactly 24 pictures before the end of a film left a part with no pictures. The player counted down from 0, ran through the memory and crashed. Such parts are now left out.
