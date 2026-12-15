// Developer display helpers.
#pragma once
#include "hw.h"

#define ROWB 40
#define PLANE (ROWB * 256)

#define CMOVE(p, reg, val) do { *(p)++ = (u16)(reg); *(p)++ = (u16)(val); } while (0)
#define CWAIT(p, v, h) do { *(p)++ = (u16)((((v) & 0xff) << 8) | ((h) & 0xfe) | 1); *(p)++ = 0xfffe; } while (0)
#define CEND(p) do { *(p)++ = 0xffff; *(p)++ = 0xfffe; } while (0)
#define CPTR(p, reg, a) do { u32 a_ = (u32)(a); CMOVE(p, reg, a_ >> 16); CMOVE(p, (reg) + 2, a_ & 0xffff); } while (0)

void *chip(u32 n);                      // chip RAM from the pool (cleared, 8-byte aligned)
void *slow(u32 n);                      // any RAM from the pool
extern u16 *null_sprite;

// standard 320x256 lowres window; returns the list cursor
u16 *cop_header(u16 *p, int nplanes, u16 bplcon0_extra);
u16 *cop_sprites(u16 *p, u16 *const *spr);      // 8 sprite pointers, 0 entries = null sprite
void show(u16 *cop);                            // takes effect at the next frame
u8 *chip_mark(void);
void chip_reset(u8 *m);
void blit_clear(void *p, u16 rows, u16 words);  // D = 0
// copper column blits: one word per row, rows `stride` bytes apart (a value column of a fixed-layout list)
void col_fill(u16 *d, u16 val, u16 rows, u16 stride);
void col_copy(u16 *d, const u16 *src, u16 rows, u16 stride);
static inline s16 fsin(u16 a) { extern s16 sine[1024]; return sine[a & 1023]; }   // Q15
static inline s16 fcos(u16 a) { extern s16 sine[1024]; return sine[(a + 256) & 1023]; }
u16 rand16(void);
// proportional antialiased text in the Codex film-edge font (text.c): big = 16-pixel caps, else
// 11-pixel; every covered pixel is passed to px with its coverage 1..3
typedef void (*text_px_fn)(u16 x, u16 y, u8 cov);
u16 text_width(const char *s, u8 big);
u16 text_char(u16 x, u16 y, char c, u8 big, text_px_fn px);
u16 text_char_or(u16 x, u16 y, char c, u8 big, u8 *const *pl, u16 stride);
u16 text_render(u16 x, u16 y, const char *s, u8 big, text_px_fn px);
