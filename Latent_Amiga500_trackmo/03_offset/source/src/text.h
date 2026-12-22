// The type engine: glyphs of data/font_text.bin (2-bit, hires) and data/font_bold.bin (1-bit) drawn by the blitter
// (glyph.asm). Format: proto/font_format.md. Font images are loaded as they are; the text face must be in chip RAM
// (the blitter reads the bitmaps), the bold face may be anywhere (its glyphs are doubled to hires through a small
// chip buffer first).
#pragma once
#include "hw.h"

typedef struct { u8 *pl[2]; u16 stride; } Canvas;       // two hires planes, 4 grey levels (plane 1 = high bit)
enum { TX_OR = 0, TX_ERASE = 1, TX_COPY = 2 };

typedef struct {
    const u8 *src; u8 *dst; u16 rows, wpr, shift, mode; u32 sstep, dstep; u16 planes, stride;
} GlyphJob;                                              // as documented in glyph.asm
void glyph_blit(const GlyphJob *j);

void text_init(u8 *bold_tmp);                           // bold_tmp: 768 bytes of chip RAM
u16 text_adv(const u8 *font, u8 c);                     // advance in pixels
s16 text_kern(const u8 *font, u8 a, u8 b);              // pixels added to the pen between the two characters
u16 text_width(const u8 *font, const char *s);          // with kerning
// one glyph with the pen at x, baseline row base; returns the advance. mode: TX_OR draws, TX_ERASE removes it again
u16 text_glyph(const u8 *font, const Canvas *cv, s16 x, s16 base, u8 c, u8 mode);
void text_draw(const u8 *font, const Canvas *cv, s16 x, s16 base, const char *s, u8 mode);
// the bold face (1 bit, designed for lowres pixels) drawn twice as wide in full ink; x and the advance are in hires pixels
u16 text_bold(const u8 *font, const Canvas *cv, s16 x, s16 base, u8 c, u8 mode);

u16 text_bold_prep(const u8 *font, u8 *dst, u16 room, const u8 *chars, u8 n);   // doubled glyphs of the title letters into chip RAM (main thread)
