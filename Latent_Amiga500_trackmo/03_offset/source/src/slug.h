// The slug strip: 32 lines of hires, 2 planes (4 grey levels), at the bottom of every part. Type is the text face
// (data/font_text.bin) set by the glyph blitter (text.c); hex values are 32-pixel cells copied from a table of
// pre-set digits (cheap enough to update every frame, the CPU only copies words).
#pragma once
#include "hw.h"
#include "text.h"

#define SLUG_LINES 32
#define SLUG_PLANE (SLUG_LINES * 80)
#define SLUG_DIGITS (16 * 176 + 16 * 88 + 176 + 4)      // the digit cells: 16 digits, 2 planes of 22 rows of 2 words; then the same 16 digits in 16-pixel cells (1 word); a scratch cell
#define SLUG_MEM (2 * SLUG_PLANE + SLUG_DIGITS + 768)   // chip bytes for slug_init: planes, digit cells, bold glyph buffer

void slug_init(u8 *mem, const u8 *font);        // mem: SLUG_MEM chip bytes (planes cleared here); font: the text face, in chip RAM
                                                // (it may still be loading: call slug_font_ready() before the first text)
void slug_place(u8 *mem);                        // sets the planes' address only (call before building any copper list that holds slug_plane())
void slug_font_ready(void);                     // the font is in memory: sets the hex digit cells
u8 *slug_plane(u8 i);                           // plane i (0/1) of the strip, for the copper list
void slug_clear(void);                          // all 32 lines
void slug_text(u16 x, u16 y, const char *s);    // OR the text in at hires pixel x, line y (top of the 22-line glyph box)
void slug_digit(u16 cell, u16 y, u8 v);         // a hex digit in the 32-pixel cell (x = cell * 32), replaces what is there

void slug_digit16(u16 cell, u16 y, u8 v);       // a hex digit in the 16-pixel cell (x = cell * 16), replaces what is there

typedef struct { u16 cell, y; u8 n; u8 half; u8 last[8]; } SlugField;    // an n-digit hex value (n <= 8), only changed digits are redrawn
void slug_field_init(SlugField *f, u16 cell, u16 y, u8 n);      // forgets what is shown (the next slug_field draws all digits)
void slug_field_init16(SlugField *f, u16 cell, u16 y, u8 n);    // the same with 16-pixel cells (cell in units of 16 pixels): a tight hex number
void slug_field(SlugField *f, u32 v);
