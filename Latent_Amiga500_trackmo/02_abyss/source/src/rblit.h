// Blitter routines for the tribar renderer (rblit.asm, lines.asm). Buffers are two interleaved planes:
// row y of plane p at base + y*80 + p*40.
#pragma once
#include "hw.h"

void rb_clear(u8 *screen, u32 w0, u32 w1, u32 y0, u32 y1);
void rb_fill(u8 *screen, u32 w0, u32 w1, u32 y0, u32 y1);       // exclusive fill, both planes
void rb_segs(u8 *screen, const s16 *pt, const u8 *seg, u32 n, const u16 *rows);   // (a, b, planes) triples; rows[y] = y * 80 (lines.asm)
