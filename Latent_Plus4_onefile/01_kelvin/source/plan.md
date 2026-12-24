# Kelvin: plan

**Idea.** The Plus/4's strength is 121 colours with real luminances. What is made of luminance? Light and heat. So: a demo that is a thermometer.

**Main trick.** Bitmaps are too slow to redraw, colour cells are not. Group the dots by how they answer to light; then only move the light. First proven in Python, then on the machine.

**Order.** Memory decides it. Everything that is still packed has to fit next to what is on show, so the parts that need the least room come first and the gold, which needs the most, comes last.

| Part | Trick | Cycles per frame, about | Bars |
|---|---|---|---|
| Ice | light, cells in the order of growth | 14,000 | 0-9 |
| Bar | character position per line | whole picture + 7,500 in the border | 10-21 |
| Furnace | light, 2 fireballs, in time with the kick | 16,000 | 22-33 |
| Dragon | heat, up to 2 waves | 6,000 to 13,000 | 34-44 |
| Sun | light, looping flow | 17,000 | 45-56 |
| Mould, gold | light, then heat with new bitmaps for the metal | 17,000, then 8,000 | 57-68 |
| Logo | light | 14,000 | 69- |

A frame has 23,032 cycles. The rest unpacks the next part.

**Rejected.** A flight through a tunnel of moving bricks: two curves per cell cannot follow lines that move that fast. A tunnel in blocks of 4 x 4 dots: too coarse next to the rest.
