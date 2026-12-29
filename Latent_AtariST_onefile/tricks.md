# Atari ST tricks

Techniques for a plain ST. **[measured]**: we ran it in our tools and the numbers are ours. **[seen]**: found in a demo we took apart, see [reference_demos.md](reference_demos.md).
The rest is common knowledge of the scene that nobody here has tried yet. Add what you use, with its cost.

## Drawing

| Trick | What it is | Cost |
|---|---|---|
| Baked x, free y **[seen, measured]** | Code is generated with one instruction per dot or group. x and the bits are constants in it, the line address comes from an address register. Moving in y means another table, moving in x means other code | 16 cycles per dot with `OR.B Dn,d16(An)` |
| Many dots per line address **[seen]** | `MOVEM` loads 7 line addresses, and each is used by many dots, so the loading hardly counts | 0.24 cycles per dot with 24 dots per line |
| Dots in groups **[measured]** | With more than about 35 dots on a line address, write whole words: `ORI.L #bits,d16(An)` sets all dots of a 16-dot column in two planes. The cost depends on the number of columns and no longer on the number of dots | 32 cycles per column, 3 to 7 per dot in MY TURN |
| Two pictures on one screen **[seen, measured]** | Draw picture A into planes 0 and 1, B into 2 and 3. The palette shows one, then the other. One clear serves both | halves the clearing |
| Rotation from few frames **[measured]** | A ring of n equal dots looks the same after 1/n turn. So 4 frames of code are an endless rotation | about 100 KB of code for 252 rings |
| Alternating colours for free **[measured]** | Every second dot in the other plane. After 1/n turn the colours would be exchanged: exchange them back in the palette | one palette per frame |
| Squash and stretch **[measured]** | y goes through a table from line to address. Another table, and everything drawn is scaled, for a transition or a bounce | 184 lines: about 15,000 cycles per new table |

## The frame

| Trick | What it is |
|---|---|
| Two frames as one unit **[measured]** | Draw two pictures in two frames of time. One may take longer if the other is shorter |
| Work in the interrupt, calculate outside **[measured]** | The VBL interrupt starts the drawing, lowers the interrupt level and lets the next VBL interrupt it for the music. The main program calculates the next part with whatever time is left, without knowing about it |
| Lines instead of guesses **[measured]** | `capture.mjs marks <label>` prints the raster line on which the drawing ends. Our first estimate of the free time was right to 1 %, but only after measuring we knew |
| Free A7 **[seen]** | In user mode the interrupts use the other stack, so A7 can read tables |

## Traps we fell into

- **`movem.l` of the palette in the VBL works at once, the screen address does not.** It is read about 3 lines before the interrupt.
- **Pointers that the interrupt swaps** must not be read twice by the main program. A text routine read `scr0` and then `scr1`, and sometimes got the same screen twice.
- **Generated code that is longer than its buffer** ran into the empty screen and executed zeros for ten seconds. Compare the size with the buffer in the generator script.
- **GNU as:** a label in front of `.endif` on the same line hides the `.endif`.
- **`divu` leaves the remainder in the upper half.** Clear the register before the next round.

## Not tried yet

Opened borders (top, bottom, left and right), sync scrolling, more than 16 colours by changing the palette inside a line (Spectrum 512), digital sound through the volume registers, timer effects on the YM (SID voice, sync-buzzer).
