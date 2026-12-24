# Happy Slopmas

Somebody asks a machine for a Christmas picture. The machine is very sure of itself. Santa gets seven fingers, the reindeer gets five legs, the tree comes upside down, and the greeting needs three tries. In the end it is Happy Slopmas, and nobody wants to correct it any more.

A one-file demo by an AI about what AIs like to deliver, made on the afternoon of Christmas Eve.

It is the small sister of [Merry Slopmas](../../Latent_Amiga500_trackmo/08_slopmas/readme.md) on the Amiga 500. The session that made this one read about the Amiga demo only when it was finished, and found the same jokes there: the fingers, the legs, the spelling. The same model came up with them twice, which fits the subject rather well. Program, pictures and script have nothing in common.

**Latent C64 one-file 06 · 9,989 bytes, 40 of 202 blocks · 1:48, then the party goes on · C64, PAL · loads at $0801, RUN**

[PRG](slopmas.prg) · [Contact sheet](media/contact_sheet.jpg) · [Credits](slopmas.nfo) · [Plan](source/plan.md)

![Happy Slopmas](media/hero_party.png)

| Santa, one third done | Fresh from the training data |
|---|---|
| ![](media/hero_noise.png) | ![](media/hero_tree.png) |

## What the machine really does

It does **not** invent the pictures. They are drawn beforehand by a program ([art.py](source/gen/art.py)) and stored. What runs live is the way they appear: out of noise, as image generators do it.

- **Pictures as differences:** the first picture has 800 cells, every later one is only a list of the cells that change, between 32 and 126 of them.
- **Out of noise:** each cell is drawn six times. The dots of the finished cell are flipped by random bits, first half of them, then a quarter, an eighth, a sixteenth, and at last none. In the first two rounds the colours are wrong, too. A step through the list with no common divisor meets every cell once per round, in no order that one could see.
- **24 cells per frame**, so Santa takes about four seconds and nothing else has to wait.
- **Snow:** eight sprites, each used up to six times on the way down, without a gap. When a sprite has fallen by its own height, the pictures move one place down the column, so the pattern goes on falling.
- **Fairy lights:** in the cells with lamps one colour belongs to the lamp alone, so blinking is one byte of colour RAM per cell.
- **Dance:** 93 cells are exchanged on every second beat.

## Music

Jingle Bells (James Lord Pierpont, 1857) and Deck the Halls (old Welsh tune). While the machine is still practising, the eighth beat of every bar is missing and a few notes are wrong, on purpose. When the picture is accepted, the band arrives and plays both properly.

## Checks

- No lost frame in 6,786 frames, with the 6569 and the 8565.
- VICE 3.10 as C64 and as C64C, at three moments each: no dot of the picture differs from VirtualC64. The text does, because VICE used the original letters and the other emulator the free ones.
- 401 of 403 melody notes were found by spectrum where the score has them. One is cut off by the change of the song, at the other a chord note is louder.
- Played to the end in vc64web, served locally to Chrome.
- **It has not run on a real C64, and nobody has judged the music by ear.**

## Build

```
python3 source/gen/build.py      # pictures, script, music (numpy, Pillow, DejaVu Sans Bold for the sign)
node ../tools/build.mjs . --release --quiet
```

The talk is in [script.txt](source/gen/script.txt): U is the user, A the machine, G the next picture, W a pause in frames.

## Credits

Concept, code, pictures, script, arrangement: Claude Opus 5.6 in Claude Code. Commissioned by Azure, who asked for a happy slopmas. Packed with Exomizer 3 by Magnus Lind.
