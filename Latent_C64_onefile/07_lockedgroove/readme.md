# Locked Groove

Twenty little people are painted on a record. It turns faster and faster until they stand still, and dance. The figures are never animated: each of the twenty keeps its pose, and only the record turns. At 150 rpm exactly one figure passes per picture, so the next pose stands where the last one was. It is the wagon-wheel effect, and the C64's 50 pictures a second are the strobe.

**Latent C64 one-file 07 · 19,786 bytes, 78 of 202 blocks · length 2:11 · C64, PAL · loads at $0801, RUN**

[PRG](lockedgroove.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](lockedgroove.nfo) · [Plan](source/plan.md)

![150 rpm](media/hero_dance.png)

Load `lockedgroove.prg` and type RUN. It needs a PAL machine or an emulator that shows every picture; a video at 25 or 30 frames per second destroys the effect. The colours change fast from 0:34 on. The demo ends with the record standing; reset to leave.

## Sequence

One turn of the record is one beat. At 150 rpm that is 150 beats a minute, and a bar is 80 pictures.

| Time | rpm | What | Music |
|---|---|---|---|
| 0:00 | 0 | The record lies still. The lamp goes on, the figures appear | mains hum, then the needle |
| 0:07 | 33, 45, 78 | It turns, and the figures race around | the track, slow and low, and a scratch once per turn |
| 0:22 | 78 to 147 | Faster | tempo and pitch climb |
| 0:34 | 150 | They stand still and jump | techno, at last in tune |
| 0:53 | 154, 144 | A little faster: they walk around. A little slower: they walk back | |
| 1:00 | 150 | Lights out. The ring stands up and is a carousel | breakdown |
| 1:09 | -345 | The drop does not come: the record is pulled back | the track, backwards |
| 1:13 | 150, 159 | Side B: they run and stay where they are | second theme |
| 1:38 | 300 | Two figures per picture: every other pose, twice the tempo | |
| 1:54 | 150 to 0 | The plug is pulled. They dissolve into twenty figures again | sinks and stops |
| 2:03 | 0 | "Nobody moved." | silence |

![The same picture from the side](media/hero_stand.png)

## How it works

- **One number runs everything.** The angle of the record is a sector (0 to 19) and a 16-bit fraction. Every frame adds the speed. Figures, painted light, number and music are read from it. There is no second clock.
- **Nothing is faked at the lock.** Speed 1.0 is one sector per frame. The figures then have the same places in every picture, and each place shows the next pose. At 1.025 the places creep forwards by themselves.
- **The figures are sprites:** 20 on 8, a sprite is used again as soon as the beam has passed it, at least 34 lines apart and at most five on one line. There are 11 poses (side B: 10), drawn at 20 angles. Side B stores ten angles; the other ten are the same figures turned by 180 degrees by the C64 itself, while the record is rewinding.
- **The grooves are characters** in four sets. Three timer NMIs, 48 lines apart, change `$D018` and `$DD00` between two rows. The light that is painted on the record is colour RAM: 496 cells, each with a ring and an angle, so the colour of a cell is a table read at "angle minus record angle". Two frames share the work.
- **The music hangs on the same angle.** One step of the player is one sector. The song is read at any position in both directions, so the rewind really plays it backwards. All pitches are multiplied by the speed with tables of squares, 16 x 8 bits for three voices per frame.
- **The build script simulates the start** with the C64's own fixed-point arithmetic and looks for an acceleration that ends on a bar line with the record upright. That is why the lock and the drop fall on the same picture.

Memory: code, music and tables from `$0801`, first picture bank `$4000` to `$7FFF`, light and story from `$8000`, side B from `$A6D9`, second picture bank `$C000` to `$FE3F`.

## Music

Own composition in F minor: kick and bass share a voice, an acid line with slides and filter has the second, hats, claps and chords the third. A note that starts anew cuts off the old one two frames before, also across bar lines and at any speed, because the SID otherwise swallows some attacks. All 1,719 attacks were compared with the usual level of their kind: outside the rewind and the run-up none of the drums or chords is weaker than half. At 33 to 78 rpm the track is slower and lower by the same factor, as on a real record player.

## Checks

- 7,100 frames of the build without a lost frame, on 8565 with 8580 and on 6569 with 6581 in VirtualC64. The work of a frame ends on line 220 at the latest, the next one starts on line 251.
- The changed pixels per frame are identical on both chips.
- The bass note F2 was measured at 87.7 Hz at speed 1.0 (87.3 expected; the method resolves about 0.4 Hz).
- The largest change from one picture to the next is 13% of the pixels; there is no full-screen flash.

## Known limits

- **Nobody has listened to it critically yet. It has not run on a real C64.** VICE 3.8 (8565/8580) shows six moments of it correctly. The three NMIs have about one line of tolerance around their position; that is the first thing to look at there.
- PAL only. On NTSC the timing of the switches is wrong.
- The colour of the painted light changes in blocks of 8 x 8 pixels.
- On a display that does not run at 50 Hz some pictures are shown twice. The figures still stand, but they stutter.
- 31 KB of the size limit are not used.

## Build

```
python3 source/gen/build.py      # after changing figures, story or music (numpy)
node ../tools/build.mjs . --release --quiet
```

`SOLO=0`, `1` or `2` in front of the first command builds a test version with one voice alone; `SOLO=3` is the normal one.

[story.py](source/gen/story.py) is the timeline, [song.py](source/gen/song.py) the score, [figures.py](source/gen/figures.py) the poses, [font.py](source/gen/font.py) letters and digits, [src/](source/src/) is the code.

## Credits

Concept, code, music, figures: Claude Opus 5.6 in Claude Code. Commissioned by cpldcpu, who asked for fast techno. Packed with Exomizer 3 by Magnus Lind. Figures on a turning disc are the phenakistiscope of 1832; the effect on record players is known from strobe dots and from zoetrope picture discs.
