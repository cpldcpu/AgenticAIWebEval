# Riptide: plan

**Idea.** A picture over water. The water rises, and everything after that happens below the surface.

**Main trick.** FLI on every second line with a new sideways shift for each pair: 45 cycles, five writes.

**Second trick.** Blocks of 4 x 4 dots, 64 x 40, in all of the TED's colours. Maps are turned into code; one routine serves five effects.

| Part | What it shows | Bars |
|---|---|---|
| Dragon | many colours, a reflection that moves, then a storm | 0-5 |
| Water, title | the curtain, used between all parts | 6-9 |
| Tunnel | the map in its plainest form | 10-17 |
| Two skies | two planes, two sets of hues | 18-25 |
| Pearl | light on a ball, stars | 26-33 |
| Eyes | rotozoomer with a texture in full colour | 34-43 |
| Mirror ball | rays computed beforehand, the reflection moves | 44-51 |
| Maelstrom | a funnel seen at an angle | 52-61 |
| Tower | lines ready-made for 32 angles; the sea stays in the picture | 62-71 |
| Surface, logo | the first trick again, with the group's logo | 72- |

**Budget.** The generated code takes 13 cycles for two blocks, at most 16,640 for the whole map. Rows under water are not drawn; the water needs the time.

**Rejected.** A lamp over a relief, lit through the colour cells: too coarse. Dither in the blocks: with dots this large it reads as noise. A recorded song: 12 KB, against 3 KB for a player of its own.
