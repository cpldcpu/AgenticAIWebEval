# Happy Slopmas: plan

Azure asked on Christmas Eve for a happy slopmas demo. The idea in one sentence: a C64 plays an image generator that is wrong with great confidence, and in the end everybody likes the result.

| Talk | Picture | Sound |
|---|---|---|
| DRAW ME A SANTA. | out of noise, seven fingers | keys, noise, then Jingle Bells in 7/8 |
| HOW MANY FINGERS IS THAT? COUNT AGAIN. | the hand once more: nine | |
| ADD A REINDEER. | five legs | |
| AND A TREE. THE OTHER WAY UP? | upside down, then right | |
| WHY IS THE MUSIC LIMPING? | | the machine explains it |
| JUST WRITE "MERRY CHRISTMAS". | CHRIMSTAS, CRISPMESS, SLOPMAS | |
| YOU KNOW WHAT? I LOVE IT. | they dance | all voices, 4/4 |
| IS ANY OF THIS REAL? | | NO. BUT YOU ARE. |

## Memory

| from | what |
|---|---|
| $0801 | program, script, music, tables |
| $3800 | four pages of noise, one of zeros |
| $4000 | colours of the picture, lines of text; $4400 snow; $4800 letters, copied from the character ROM at the start |
| $6000 | bitmap |
| $8000 | the pictures: 12 bytes per cell that changes |

## Decided on the way

- The jokes must be countable, so the fingers have black gaps and the hand is larger than nature allows.
- 36 cells per frame were too many next to the snow, 24 leave no frame late.
- Snow in front of the text made it hard to read. It now falls behind the letters, in dark grey.
- The row between picture and text is black in both modes, so the change between them needs no exact cycle.
