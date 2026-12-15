// Graphics, Chip arena allocator, Copper builders, Blitter helpers, and 8x8 font for Halcyon.
#pragma once
#include "hw.h"

#define SCREEN_W 320
#define SCREEN_BPL 40

// Fragmentation-proof Chip RAM allocator (individual sys_alloc blocks <= 7.2 KB)
void *chip_alloc_perm(u32 size);
void chip_reset_part(void);
void *chip_alloc_part(u32 size);
void chip_free_all(void);

// Copper macros (16-bit instruction words)
#define CMOVE(p, reg, val) do { *(p)++ = (u16)(reg); *(p)++ = (u16)(val); } while (0)
#define CWAIT(p, y, x)     do { *(p)++ = (u16)(((y) << 8) | ((x) | 1)); *(p)++ = 0xfffe; } while (0)
#define CWAIT_WRAP(p)      do { *(p)++ = 0xffdf; *(p)++ = 0xfffe; } while (0)
#define CEND(p)            do { *(p)++ = 0xffff; *(p)++ = 0xfffe; } while (0)

// Safe PAL wait across line 255 boundary (tracks wrapped flag)
static inline void cwait_pal(u16 **pp, u16 y, u16 x, u8 *wrapped) {
    if (y >= 256 && !*wrapped) {
        *(*pp)++ = 0xffdf;
        *(*pp)++ = 0xfffe;
        *wrapped = 1;
    }
    u16 y8 = (u16)(y & 0xff);
    *(*pp)++ = (u16)((y8 << 8) | (x | 1));
    *(*pp)++ = 0xfffe;
}

// Color utilities (12-bit 0xRGB)
u16 col_lerp(u16 c0, u16 c1, u16 t16);
void cop_palette(u16 **pp, const u16 *pal, u16 count, u16 start_reg);
void cop_palette_fade(u16 **pp, const u16 *pal, u16 count, u16 fade16, u16 fade_col, u16 start_reg);

// Display & Copper helpers
u16 *cop_std_header(u16 *p, u16 bplcon0, u8 nplanes, u8 **planes, u16 bplmod, u16 diwstrt, u16 diwstop, u16 ddfstrt, u16 ddfstop);
void cop_set_sprites_null(u16 **pp, u32 *null_spr);
void cop_show(u16 *cop);
void cop_swap(u16 *cop);

// Bitmap unpacking (Slow RAM -> Chip RAM bitplanes)
void unpack_planar(u8 **planes, u8 nplanes, const u8 *src, u32 plane_bytes);
void unpack_nibble_to_planar(u8 **planes, u8 nplanes, const u8 *src, u16 w, u16 h);
void unpack_chunky_to_planar(u8 **planes, u8 nplanes, const u8 *src, u16 w, u16 h);
void unpack_rle_nibble_to_planar(u8 **planes, u8 nplanes, const u8 *src, u16 w, u16 h);
void unpack_rle_chunky_to_planar(u8 **planes, u8 nplanes, const u8 *src, u16 w, u16 h);

// Blitter primitives
void blit_clear(void *dst, u16 words_w, u16 lines);
void blit_copy(void *dst, u16 dst_mod, const void *src, u16 src_mod, u16 words_w, u16 lines);
void blit_line_init(void *plane, u16 stride_bytes);
void blit_line_edge(s16 x0, s16 y0, s16 x1, s16 y1, void *plane, u16 stride_bytes);
void blit_area_fill(void *plane, u16 words_w, u16 lines);

// 8x8 proportional/monospaced bitmap font (uppercase + digits + punctuation)
void font_draw(u8 *plane, u16 stride, u16 x, u16 y, const char *s);
void font_center(u8 *plane, u16 stride, u16 y, const char *s);
void font_char(u8 *plane, u16 stride, u16 x, u16 y, char c);

// Fast fixed-point sine (0..1023 = 0..2pi, returns Q14: -16384..+16384)
extern s16 sine[1024];
static inline s16 fsin(u16 a) { return sine[a & 1023] >> 1; }
static inline s16 fcos(u16 a) { return sine[(a + 256) & 1023] >> 1; }
