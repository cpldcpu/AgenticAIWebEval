// Copper list builder shared by the parts of this production (mech.c, colophon.c). Lines are absolute screen lines;
// the first WAIT behind line 255 is preceded by the "wait for line 255, end" that makes the vertical counter wrap.
#pragma once
#include "hw.h"

typedef struct { u16 *p; u8 wrapped; } Cop;

static inline void cop_move(Cop *c, u16 reg, u16 v) { *c->p++ = reg; *c->p++ = v; }
static inline void cop_wait(Cop *c, u16 line, u8 h) {
    if (line > 255 && !c->wrapped) { *c->p++ = 0xffdf; *c->p++ = 0xfffe; c->wrapped = 1; }
    *c->p++ = (u16)(((line & 0xff) << 8) | (h | 1)); *c->p++ = 0xfffe;
}
static inline void cop_ptr(Cop *c, u8 plane, u32 a) { cop_move(c, BPLPT(plane), (u16)(a >> 16)); cop_move(c, BPLPT(plane) + 2, (u16)a); }
static inline void cop_end(Cop *c) { *c->p++ = 0xffff; *c->p++ = 0xfffe; }

#define LINE_SLUG 268                           // first line of the slug strip (the main area is lines 44..267)
#define CENTER 172                              // the middle of the 256-line display (lines 44..299): where the shutter closes to
// the slug strip switches the display to hires 2 planes at the end of line 267
#define COP_SLUG(c, p0, p1, col)                                                         \
    do {                                                                                 \
        cop_wait(c, LINE_SLUG - 1, 0xe1);                                                \
        cop_move(c, DDFSTRT, 0x003c); cop_move(c, DDFSTOP, 0x00d4);                      \
        cop_move(c, BPLCON0, 0xa200);                                                    \
        cop_move(c, BPL1MOD, 0); cop_move(c, BPL2MOD, 0);                                \
        cop_ptr(c, 0, (u32)(p0)); cop_ptr(c, 1, (u32)(p1));                              \
        cop_move(c, COLOR(0), (col)[0]); cop_move(c, COLOR(1), (col)[1]);                \
        cop_move(c, COLOR(2), (col)[2]); cop_move(c, COLOR(3), (col)[3]);                \
    } while (0)
// DIWSTRT / DIWSTOP for a window of lines t..b (44 <= t < b <= 300)
#define DIW_STRT(t) ((u16)((((t) & 0xff) << 8) | 0x81))
#define DIW_STOP(b) ((u16)((((b) & 0xff) << 8) | 0xc1))
