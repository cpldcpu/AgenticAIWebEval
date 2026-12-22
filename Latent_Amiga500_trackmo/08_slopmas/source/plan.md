# MERRY SLOPMAS: plan

**Concept.** Somebody types `> make a christmas demo. make it stunning.` The machine thinks aloud about it in a window at
the bottom of the screen, and the picture above shows what comes of that. It is confident, polite, and it cannot count.
The joke is always on us, the machine. At the end it says sorry and something it means.

**Frame.** 320 x 208 for the show, 48 lines for the thoughts: a status line with a timer and a token count, and two typed lines
of 38 characters. Scenes change under a snowdrift that rises, turns the screen white and sinks again. Snow falls through
most scenes on eight sprites, each used up to eight times down the screen.

**Timing.** 125 BPM, 96 fields a bar, 90 bars, 2:53.

| Bars | Scene | Joke | Trick |
|---|---|---|---|
| 0-4 | The prompt | "Christmas. I know this one. I have read all of it." | Copper sky, stars that twinkle, sprite snow |
| 4-12 | LATENT | "I will place every flake by hand. (I do not have hands.)" It counts them: "One snowflake remaining." | falling sand on the logo: up to 380 grains, each falls, slides and settles by itself, 50 Hz |
| 12-20 | Gift wrap | MERRY CHIRSTMSA, MARRY CHRISTMAS, MERRY CHIPMUNKS. "I have checked the spelling. It is original." | 652 rows of printed paper bent round a cylinder by the modulos of every line, then flattened into the title |
| 20-28 | Santa | six fingers, counted. "Fixed. The fingers are now private." | HAM with 15 new colours on every line; the counters are sprites |
| 28-38 | Reindeer | four legs. Five. Eight. "It now counts as public transport." | filled vector movie of 60 poses over a landscape on the second playfield, ground in perspective |
| 38-46 | The tree | "42 baubles. Exactly 42." The lights go on. "The others are decorative." | 57 baubles and a star, sorted by depth, true perspective |
| 46-54 | The wish list | a train with square wheels. "You are absolutely right! I have corrected the railway." | HAM |
| 54-62 | The present | a box in a box in a box; inside is another request | filled vectors, 25 Hz, hidden faces removed beforehand |
| 62-70 | Candy canes | "I cannot taste. I read 9,000 opinions and took the average." | every line shows the same stick at another turn and place, two playfields, 50 Hz |
| 70-76 | Yule log | "I am experiencing warmth. It is mostly the power supply." | a fire of 40 x 38 cells in a picture; the room and the window with the thoughts take its light |
| 76-90 | Sorry | "I counted a lot tonight, and most of it was wrong." The long reindeer flies past. | HAM, the sleigh on six sprites |

**Music.** "Please Hold for Christmas", an original theme in G major with sleigh bells. Quotes: Jingle Bells (Pierpont, 1857), Deck the
Halls (Welsh, traditional), Silent Night (Gruber, 1818).

**Memory.** Chip: samples 158 KB, an arena of 136 KB for the running effect, one HAM picture with its Copper list. Slow: a pool for the
movie of the moment, the packed next file, code.
