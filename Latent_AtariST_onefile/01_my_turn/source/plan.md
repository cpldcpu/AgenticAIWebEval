# MY TURN: plan

**Idea:** the record was one instruction per dot. Put many dots on a line, and one instruction carries several.

## Rules for this demo

- One effect, eight bodies, no part that hides a weaker one.
- The number on the screen is the number of dots that are plotted, counted as in the demo it answers.
- Two colours that can be told apart, as in the original.
- 50 pictures per second in every frame, also while the next body is calculated.

## Budget

Two frames are one unit: 320,512 cycles.

| Work | Cycles |
|---|---|
| clear 184 lines of four planes, once | 63,200 |
| y of 252 rings, twice | 22,400 |
| line addresses, `MOVEM.L`, twice | 5,500 |
| 3,100 `ORI.L`, twice | 198,400 |
| table for the change of height, only during transitions | 15,000 |
| music and interrupts, twice | 3,800 |
| left for generating the next body | 12,000 to 95,000 |

`gen/data.py` prints this sum for each body. The largest radius of a body is chosen so that it fits.

## Bars and memory

A bar is 80 frames. Bars 0-3 the cards, then 8 bars per body, 68 bars in all.

| Bytes | |
|---|---|
| 43,138 | code, profiles of the bodies, music, font |
| 212,000 | generated code: the body on the screen and the next one |
| 64,000 | two screens |
| 40,092 | r times cosine for every radius to 155 |

## Tried and changed

- The first idea was to write the dots of two frames with one `OR.L`, in neighbouring planes. Then y could only change in every second frame. Two planes of the same picture need no such compromise.
- First version: the front of a body bright, the back dark. It looked like one colour. Now the threads alternate.
- Without a twist, front and back fall on the same dots, and half of them disappear. All bodies are twisted.
- The first finale ran over the end of its buffer, see [tricks.md](../../tricks.md).
