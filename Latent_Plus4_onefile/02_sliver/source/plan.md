# Sliver: plan

**Idea.** Filled vectors in every frame, on a machine whose processor runs at 1.77 MHz only in the border.

**Main trick.** Never clear, never fill. Exclusive-or the dots between the old and the new edge. The cost depends on the movement, not on the size of the faces.

**Second trick.** Turn 31 lines of the unused picture into border: about 1,700 cycles more per frame.

| Part | What it shows | Bars |
|---|---|---|
| Tiger | many colours in a still picture: new colours every second line | 4 before the show |
| Sheet | one face, both sides, over a hidden title | 2-9 |
| Cube | faces next to each other | 10-17 |
| Eight corners | a new shape on every bar | 18-25 |
| Strips | faces that combine | 26-33 |
| Gem | the most edges: 18 | 34-41 |
| Glass | all faces visible, a picture behind them | 42-49 |
| Ribbon | bending, not only turning | 50-57 |
| Two solids | they pass through each other | 58-65 |
| Letters | one face with many corners, one with a hole | 66-77 |
| Logo | the gem breaks up a bitmap | 78- |

**Budget.** 20,280 cycles for a picture. `art/shapes.py` counts what every picture needs, with the same steps as `src/b_vec.s`, and plans the turning speed.

**Rejected.** Two buffers: twice the work for the same change. Four strips: too many edges. A second picture: no memory left for it.
