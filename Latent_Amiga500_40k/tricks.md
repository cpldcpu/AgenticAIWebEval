# Amiga tricks: what the viewer believes, what the machine does

An A500 intro rarely renders anything. It shows a picture, and the copper, blitter and sprites
change how that picture is read: pointers, modulos, colours and scroll registers rewritten per
line or per frame. The viewer believes in rotation, depth, zoom, thousands of objects or
translucency; the CPU mostly builds lists. Start a concept from these tricks, not from a scene
that then has to be drawn.

Marked **[seen]** where we found the trick in the intros studied on 2026-12-14
(notes in `amiga_work/notes/`, not in the repository); the rest are well-known scene techniques.

## Display tricks (copper)

| The viewer sees | What it is | Cost |
|---|---|---|
| Text or a logo stretched, zoomed or wobbling vertically | Bitplane modulo = −row bytes repeats one row; the copper reloads the plane pointer every N lines, N from a sine table **[seen: A Murder of Scrolls]** | a copper list; no CPU drawing |
| A mirror floor or a water reflection | Negative modulo below a line reads the picture backwards; add per-line `BPLCON1` jitter for ripples **[seen: Coda]** | a few copper moves |
| Thick, extruded or shadowed text | The same 1-bpp bitmap on two planes, pointers a few lines apart **[seen: Coda]** | zero |
| Waving flags, melting pictures, sine distortion | `BPLCON1` (0–15 px) and pointer offsets per line | 1–2 moves per line |
| Rasterbars, plasma, sky gradients, more colours than the mode has | `COLORxx` rewritten per line or several times per line **[seen: Colombia, Gradient]** | ~8 cycles per move; lines get long |
| A chunky low-resolution "screen" | A grid of copper colour moves, 40 or so per line | the copper list is the framebuffer |
| An animated tunnel, zoom or rotation | N pre-drawn 1-bpp frames in a ring; each frame shows four of them, time-shifted, on four planes, and the palette makes the overlaps look translucent **[seen: Coda]** | memory for the ring; animation is pointer changes |
| A wider screen revealed late | `DIWSTRT`/`DIWSTOP` changes **[seen: My Lucky Number]** | zero |
| Up to 13 independently moving layers | Dual playfield, 6 planes with per-line pointers, plus sprites **[seen: My Lucky Number]** | the copper rewrites the low pointer words per line |

## Drawing tricks (blitter, CPU)

| The viewer sees | What it is | Cost |
|---|---|---|
| Thousands of bobs on screen | "Unlimited bobs": draw one bob per frame into one of N buffers that are never cleared, shown in rotation | one blit per frame |
| Fire, smoke, cellular life | The blitter copies a plane onto itself shifted, with a minterm that does the arithmetic **[seen: Soil, Electric Lifeforms]** | a few blits per frame |
| Filled vectors, tunnels of flat polygons | Edges plotted with XOR or drawn in blitter line mode, then one area fill **[seen: Colombia]** | lines plus one fill |
| A logo spinning around its vertical axis | 32 copies squeezed horizontally at start, shown by pointer **[seen: A Murder of Scrolls]** | precalc and memory |
| Thousands of discs and squares | Pre-rendered masks stamped by blits that the copper itself issues **[seen: Everyway]** | the CPU only builds the list |
| Kefrens bars | Bars drawn into a single line buffer while the beam is drawing, so each line shows the sum of the bars so far | one line of memory |
| A moving still picture | Palette cycling: indices arranged so that rotating colours looks like motion (water, waterfalls, conveyor belts) | a palette per frame |
| Animation without redrawing | N one-bit frames stored in N planes; the palette lights one plane at a time | a palette per frame |
| More than 8 sprites | Sprite multiplexing: reposition a sprite lower down the screen, or several times on one line **[seen: Electric Lifeforms]** | copper moves |

## Built in Scanline (04)

| The viewer sees | What it is | Cost |
|---|---|---|
| Kefrens bars over a scroller, at 50 fps | A 2-plane line buffer painted by the CPU while the beam runs (4-plane dual playfield, never 5+); the scroller's 80 column blits are a queue the paint loop feeds between lines, so neither waits | the CPU races the beam the whole frame |
| Interference rings swimming across the screen | Zone-plate moiré: one 640×512 bitmap of rings, odd and even planes pointed at different centres with separate `BPLCON1` scroll; the palette maps the four overlaps | 5 pointer words and 16 colours per frame |
| A sunset logo reflected in rippling water | Both modulos set to −2 − 2×row on one copper line read the picture backwards; per-line `BPLCON1` from a sine makes the ripple | a copper list |
| A hyperspace tunnel with light trails | Four planes used as a ring: draw the new dots into one plane, clear the oldest; the palette colours each pixel by the age of its newest plane | 64 dots and one clear per frame |
| Hundreds of bouncing balls | Unlimited bobs: three screens shown in rotation, never cleared, 4 cookie-cut blits per frame | 4 blits per frame |
| Copper gradients changing every frame | Fixed-stride copper list; whole value columns rewritten by one-word-wide blits (copy or constant fill, D modulo = stride − 2) | a few blits instead of hundreds of CPU writes |

## Built in LOOM (05)

| The viewer sees | What it is | Cost |
|---|---|---|
| Two materials slide through each other | Planes 1 and 3 sample one two-bit texture, 2 and 4 another. BPLCON1 delays each pair independently. Plane 5 selects the front material where both are opaque. | Four low pointer writes, one scroll write and one priority pointer write per line |
| A silver ribbon turns edge-on and passes behind red threads | Sort rails by depth when generating the bitmap. Store the winning rail's rear-facing bit and taper its width at the turn. | Two 512 by 64 priority maps share 8 KiB of Chip RAM |
| Foil layers show through each other | Precompute mixed colours for overlapping texels. Duplicate the 16 colours in both palette halves so plane 5 has no influence. | Palette work at startup |
| A tunnel opens immediately after the foil | Unpack mirrored row pairs into four idle trail buffers while the foil runs. | Two row pairs per tick for 224 ticks |

For the 128-byte row stride, the two 64-byte priority rows sit side by side.
Choose the map at base or base + 64, then add `oddOffset & $1f9e` to
select the same low six row bits and coarse X word. Plane 5 inherits the
odd fine scroll. Keep the whole fetch inside a single 64 KiB page when
updating low words only. The mask constant depends on this layout.
[LOOM's regression test](05_loom/source/verify.py) reconstructs the
priority bits independently and checks them in emulated RAM.

## Built in Developer (07)

| The viewer sees | What it is | Cost |
|---|---|---|
| Photographs developing out of moving film grain, toned red, warm or neutral | Picture in 3 planes, 4 noise levels in 2 more; the copper shows the noise at a random offset each frame; the 32 colours mix grey and noise by a development value | 32 colours and a few pointers per frame |
| A projection hunting for focus | The same canvas in both plane sets, offset a few pixels and mixed by weight, plus a per-line `BPLCON1` jitter that flips every frame | palette and one copper column |
| A loupe gliding over a contact sheet, magnifying | Pixel doubling into a buffer from a clean copy, one cookie-cut blit per plane through a round mask over the union of old and new position (draw and restore in one pass), blitter priority on, the ring in 4 sprites | 3 blits and a byte-table copy per frame |
| A print swinging on a line | Per-line `BPLCON1`: each row shifts in proportion to its distance from the pegs | one copper column |
| A grease-pencil circle drawn as one stroke | The mark's pixels sorted by angle around its centre at startup, plotted a few per frame | a few pixels per frame |

## Show tricks

- **The concept carries it.** Each part is one idea in the concept's world (radio objects, artificial
  life, every kind of scroller). One engine can be reused with new text, speed and colour **[seen]**.
- **Text and jokes are cheap and memorable**: news flashes, fake endings, rating cards, the decrunch
  text in the CLI **[seen]**.
- **Strict palettes** (4 colours per part, one hue family per part) make simple shapes look designed **[seen: Everyway, Electric Lifeforms]**.
- **Cuts on the pattern grid**, 8 or 16 bars per idea, with short colour ramps between parts **[seen]**.
- **Precalc behind the show**: the next part's tables are built while the current one runs **[seen: Desire FM, Colombia]**.
