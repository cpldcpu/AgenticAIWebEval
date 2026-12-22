// The text plane (text.h); font in gfx.h (proto/gen_gfx.py): proportional, 10 rows.
#include "text.h"
#include "show.h"
#include "gfx.h"

typedef struct { const char *s; u8 *row; u16 x; } Line;
static Line queue[8];
static u8 qh, qt;                       // head, tail

static inline u16 glyph(u8 c) {
    if (c >= 'a' && c <= 'z') c -= 32;
    if (c < 32 || c > 95) c = '?';
    return c - 32;
}

void text_line(u16 y, const char *s) {
    u16 w = 0;
    for (const char *p = s; *p; p++) w += font_w[glyph((u8)*p)] + 2;
    Line *l = &queue[qt & 7];
    l->s = s; l->row = text_plane + mulu16(y, 80); l->x = (u16)((320 - (w - 2)) >> 1);
    qt++;
}

void text_clear(u16 y, u16 h) {
    u32 *p = (u32 *)(text_plane + mulu16(y, 80));
    for (; h; h--, p += 20) for (u16 i = 0; i < 10; i++) p[i] = 0;
    qh = qt;
}

void text_tick(void) {
    while (qh != qt) {
        Line *l = &queue[qh & 7];
        u8 c = (u8)*l->s;
        if (!c) { qh++; continue; }
        l->s++;
        u16 g = glyph(c), x = l->x;
        l->x += font_w[g] + 2;
        if (c == ' ') continue;          // spaces type instantly
        const u16 *b = font[g];
        u16 *d = (u16 *)(l->row + ((x >> 3) & ~1));
        u16 sh = x & 15;
        for (u16 r = 0; r < 10; r++, d += 40) {
            u32 v = (u32)b[r] << (16 - sh);
            d[0] |= (u16)(v >> 16);
            d[1] |= (u16)v;
        }
        return;
    }
}
