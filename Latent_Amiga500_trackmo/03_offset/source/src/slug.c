#include "slug.h"

static u8 *pl, *digs;
static const u8 *fnt;
static Canvas cv;

void slug_place(u8 *mem) { pl = mem; }          // the planes' address, known before slug_init: copper lists built at allocation time point at it

void slug_init(u8 *mem, const u8 *font) {
    pl = mem; fnt = font;
    digs = mem + 2 * SLUG_PLANE;
    u32 *p = (u32 *)mem;
    for (u16 i = 0; i < (2 * SLUG_PLANE + SLUG_DIGITS) / 4; i++) p[i] = 0;
    cv.pl[0] = pl; cv.pl[1] = pl + SLUG_PLANE; cv.stride = 80;
    text_init(mem + 2 * SLUG_PLANE + SLUG_DIGITS);
}

void slug_font_ready(void) {
    // the digit cells: pen at x 4 of the 32-pixel cell, baseline row 15
    for (u8 v = 0; v < 16; v++) {
        Canvas c;
        c.pl[0] = digs + v * 176; c.pl[1] = c.pl[0] + 88; c.stride = 4;
        text_glyph(fnt, &c, 4, 15, v < 10 ? '0' + v : 'A' + v - 10, TX_OR);
    }
    // the tight cells: the 32-pixel cells shifted left so that the leftmost ink of any digit is at column 1, the first word of each row kept
    u16 *d16 = (u16 *)(digs + 16 * 176);
    u32 acc = 0;
    for (u16 i = 0; i < 16 * 44; i++) acc |= ((const u32 *)digs)[i];
    u8 sh = 0;
    while (!(acc & 0x80000000UL) && sh < 31) { acc <<= 1; sh++; }
    sh = sh ? sh - 1 : 0;
    for (u8 v = 0; v < 16; v++)
        for (u16 i = 0; i < 44; i++) d16[v * 44 + i] = (u16)((((const u32 *)(digs + v * 176))[i] << sh) >> 16);
}

u8 *slug_plane(u8 i) { return pl + i * SLUG_PLANE; }

void slug_clear(void) {
    u32 *p = (u32 *)pl;
    for (u16 i = 0; i < SLUG_PLANE / 2; i++) p[i] = 0;
}

void slug_text(u16 x, u16 y, const char *s) { text_draw(fnt, &cv, (s16)x, (s16)(y + 15), s, TX_OR); }

void slug_digit(u16 cell, u16 y, u8 v) {
    const u32 *s = (const u32 *)(digs + (v & 15) * 176);
    for (u16 p = 0; p < 2; p++) {
        u32 *d = (u32 *)(pl + p * SLUG_PLANE + mulu16(y, 80) + cell * 4);
        for (u16 r = 0; r < 22; r++, d += 20) *d = *s++;
    }
}

void slug_digit16(u16 cell, u16 y, u8 v) {
    const u16 *s = (const u16 *)(digs + 16 * 176) + (v & 15) * 44;
    for (u16 p = 0; p < 2; p++) {
        u16 *d = (u16 *)(pl + p * SLUG_PLANE + mulu16(y, 80) + cell * 2);
        for (u16 r = 0; r < 22; r++, d += 40) *d = *s++;
    }
}

void slug_field_init16(SlugField *f, u16 cell, u16 y, u8 n) { slug_field_init(f, cell, y, n); f->half = 1; }

void slug_field_init(SlugField *f, u16 cell, u16 y, u8 n) {
    f->half = 0;
    f->cell = cell; f->y = y; f->n = n;
    for (u8 i = 0; i < 8; i++) f->last[i] = 0xff;
}

void slug_field(SlugField *f, u32 v) {
    for (u8 i = 0; i < f->n; i++) {
        u8 d = (u8)((v >> (4 * (f->n - 1 - i))) & 15);
        if (f->last[i] != d) { f->last[i] = d; if (f->half) slug_digit16(f->cell + i, f->y, d); else slug_digit(f->cell + i, f->y, d); }
    }
}
