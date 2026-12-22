// The display of every part and the Rainbow chain (plan 3.5): a hires 4-plane main area of 224
// lines with 12 colour changes in the horizontal blank of every line, then the 32-line slug strip.
//
// The copper list of a frame: header (display setup, bitplane pointers, COP1LC := tail,
// COP2LC := block[top]) -> block[top] ... block[top + 223] -> block[top + 224]
// patched into a COPJMP1 strobe -> tail (slug strip setup, COP1LC := header).
// Block k = WAIT + 12 MOVEs (52 bytes) sets the colours of picture line k; it runs at the end of the line before.
// The chain starts at screen line 43 with block[top], so the header does not load the top line's colours.
#pragma once
#include "hw.h"

#define RB_W 640
#define RB_H 400
#define RB_WIN 224
#define RB_LINE 80                      // bytes a line in a plane
#ifndef RB_PAD
#define RB_PAD 0                        // NOOP moves after the 12 colour moves (timing margin experiments)
#endif
#define RB_BLK (52 + 4 * RB_PAD)

void rb_init(void);                     // allocates its lists from the arena: before sys_take
void rb_set_picture(u8 *planes, const u16 *pal);   // 4 planes of RB_H lines (chip); pal[RB_H][16] RGB4 (any RAM)
void rb_set_slug(u8 *planes);           // 2 planes of 32 lines (chip), shown under the main area
void rb_start(void);                    // point the copper at the header (after sys_take)
// per frame, in the vertical blank: mode 0 paper only, 1 picture at top t, phase ph
void rb_frame(u8 mode, u16 t, u16 ph);
#define RB_RUNOFF_PH 880                // pan phase at which the pan stops going back and forth and runs on past the bottom of the poster
u16 rb_pan(u16 ph);                     // top line at phase ph: a triangle 0..176..0, from RB_RUNOFF_PH on 176..399 (run-off)
