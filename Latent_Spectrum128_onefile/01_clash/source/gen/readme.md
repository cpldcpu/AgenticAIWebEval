# CLASH: prototype of the embrace

Not a finished demo: no music, no story, no title. It tests one question: can two touching figures keep their own colours, and does the difference show?

- `python3 convert.py` renders the movement (`dance.py`, `figures.py`), chooses the colours (`solve.c`) and writes `../src/data.inc`. About 30 seconds.
- `node tools/build.mjs 01_clash` in the section's folder builds the tape.
- 0 to 8.6 s: everything on one screen. To 10.6 s: the second screen joins, cell row by cell row, beginning at the arms. Then a loop of four seconds.

Checked: 720 frames in a row are the calculated pictures, dot for dot. Our two emulators agree in 120 frames. No frame is lost. Not checked: a real Spectrum.
The pictures take 85,593 bytes before packing. A whole demo needs a shorter format or fewer pictures.
