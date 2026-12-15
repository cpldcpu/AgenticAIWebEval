// Display helpers: chip pool, copper lists, text, blitter, copper chunky screen.
#pragma once
#include "hw.h"

#define ROWB 40
#define PLANE_SIZE (ROWB * 256)
#define VTOP 0x2c                                   // first display line (PAL, 256 lines)

void *chip_alloc(u32 n);                            // bump allocator in the chip pool (word aligned)
void chip_pool_init(u8 *p, u32 size);

#define CMOVE(p, reg, val) do { *(p)++ = (u16)(reg); *(p)++ = (u16)(val); } while (0)
#define CWAIT(p, v, h) do { *(p)++ = (u16)((((v) & 0xff) << 8) | ((h) & 0xfe) | 1); *(p)++ = 0xfffe; } while (0)
#define CEND(p) do { *(p)++ = 0xffff; *(p)++ = 0xfffe; } while (0)

// lowres 320x256 display with n planes and all sprites pointing at a null sprite, except
// sprite 0 = sprite0 if given
u16 *cop_screen(u16 *p, int nplanes, u8 *const *planes, u16 *sprite0);
u16 *cop_palette(u16 *p, const u16 *pal, int n);

void text(u8 *plane, int col, int y, const char *s);      // 8x8 font, col in characters
void text_center(u8 *plane, int y, const char *s);
void blit_clear(void *p, u16 bytes);                       // bytes: multiple of 80, at most 81920
void wait_vbl(void);
void show(u16 *cop);
void put_dec(char *dst, u32 v, int digits);                // zero-padded decimal

// copper chunky: 40x32 cells of 8x8 pixels over 256 lines, one copper line per raster line
#define CK_W 40
#define CK_H 32
#define CK_STRIDE 86                                // words per copper line
u16 *chunky_build(u16 *p, u16 **cells);             // *cells = first colour word of line 0
void chunky_put(u16 *cells, const u16 *src, u16 row0, u16 nrows);   // asm, src = 40 words per row

extern u16 *null_sprite;
extern const u16 heat_pal[32], div_pal[32];
