// CREASE display helpers.
#pragma once
#include "hw.h"

#define ROWB 40
#define PLANE (ROWB * 256)

#define CMOVE(p, reg, val) do { *(p)++ = (u16)(reg); *(p)++ = (u16)(val); } while (0)
#define CWAIT(p, v, h) do { *(p)++ = (u16)((((v) & 0xff) << 8) | ((h) & 0xfe) | 1); *(p)++ = 0xfffe; } while (0)
#define CEND(p) do { *(p)++ = 0xffff; *(p)++ = 0xfffe; } while (0)
#define CPTR(p, reg, a) do { u32 a_ = (u32)(a); CMOVE(p, reg, a_ >> 16); CMOVE(p, (reg) + 2, a_ & 0xffff); } while (0)

typedef struct { s16 x, y; } Pt;

void *chip(u32 n);                      // chip RAM from the pool (cleared, 8-byte aligned)
void *chip64(u32 n);                    // the same, never across a 64 KB border (low pointer words are enough)
void *slow(u32 n);                      // any RAM from the pool
extern u16 *null_sprite;
extern s16 sine[1024];                  // Q15 (synth.c)
static inline s16 fsin(u16 a) { return sine[a & 1023]; }
static inline s16 fcos(u16 a) { return sine[(a + 256) & 1023]; }
static inline s16 mulf(s16 a, s16 q15) { return (s16)((muls16(a, q15) << 1) >> 16); }

u16 *cop_header(u16 *p, int nplanes, u16 bplcon0_extra);
u16 *cop_sprites(u16 *p, u16 *const *spr);      // 8 sprite pointers, 0 entries = null sprite
void show(u16 *cop);                            // takes effect at the next frame

// The blitter is used by the interrupt (the running part) and by the main program (tables for later
// parts). The main program sets up each blit with interrupts off; the interrupt waits for the
// running blit before it touches a register, so neither can break the other's blit.
extern volatile u8 in_vbl;
static inline void blit_lock(void) { if (!in_vbl) CUST(INTENA) = 0x4000; wait_blit(); }
static inline void blit_unlock(void) { if (!in_vbl) CUST(INTENA) = 0xc000; }

void blit_clear(u8 *p, u16 rows, u16 words, u16 mod);
void blit_fill(u8 *p, u16 rows, u16 words, u16 mod);              // exclusive area fill in place; p = top left
void blit_or(u8 *d, const u8 *s, u16 rows, u16 words, u16 mod);   // d |= s
void blit_andn(u8 *d, const u8 *s, u16 rows, u16 words, u16 mod); // d &= ~s

extern u16 poly_stride;
void poly_setup(void);
void xpoly(u8 *plane, const Pt *pts, u16 n);
void loop_draw(u8 *plane, const Pt *pts, u16 n);                  // xpoly with its setup, safe in both contexts
// paint a polygon over a picture: planes[i] gets bit i of colour (planes: 40 bytes a row)
void poly_paint(u8 *const *planes, u8 nplanes, const Pt *pts, u16 n, u8 colour);
void poly_init(void);

// vector movies: frames of up to three planes of closed loops with signed byte coordinates
typedef struct { const u8 *data; u16 frames; const u8 **at; } Movie;
void movie_index(Movie *m);
typedef struct { s16 x0, y0, x1, y1; } Box;
// three planes of `rows` lines of 40 bytes, one behind the other, size bytes each; x0, x1: what is drawn on
typedef struct { u8 *p; u16 rows, size; s16 x0, x1; } Canvas;
void movie_clear(Canvas *c);            // take away the last frame (runs in the background)
// draw a frame at (cx, cy), scaled (8.8) and turned (1024 = full circle), nrot copies around the centre
void movie_draw(const Movie *m, u16 frame, Canvas *c, s16 cx, s16 cy, u16 scale, u16 angle, u8 nrot);
void planes_clear(u8 *const *planes, u8 n, const Box *b);
void planes_fill(u8 *const *planes, u8 n, const Box *b);

u16 mix(u16 a, u16 b, u16 t);           // t = 0..256
u16 mix_d(u16 a, u16 b, u16 t, u8 odd); // the same with ordered rounding, for gradients down the screen
u16 ease(u16 t, u16 f0, u16 len);       // smoothstep 0..256 over len frames from frame f0
u16 rand16(void);
