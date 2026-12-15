// Developer: proportional, antialiased text in the film-edge font that Codex drew (converted by
// song/art.py to 4 coverage levels). Each covered pixel goes to a callback that blends it with
// whatever is underneath.
#include "gfx.h"
#include "art.h"

static const char chars[] = FONT_CHARS;
static int glyph(char c) {
    if (c >= 'a' && c <= 'z') c = (char)(c - 32);
    for (int i = 0; chars[i]; i++) if (chars[i] == c) return i;
    return -1;
}
static u16 gap(u8 big) { return big ? 2 : 1; }
static u16 space(u8 big) { return big ? 7 : 5; }

u16 text_width(const char *s, u8 big) {
    u16 w = 0;
    for (; *s; s++) { int g = glyph(*s); w += g < 0 ? space(big) : (u16)((big ? font16_w : font11_w)[g] + gap(big)); }
    return w;
}

u16 text_char(u16 x, u16 y, char ch, u8 big, text_px_fn px) {
    int g = glyph(ch);
    if (g < 0) return (u16)(x + space(big));
    u16 h = big ? FONT16_H : FONT11_H;
    const u8 *src = (big ? font16 : font11) + (u16)mulu16((u16)g, (u16)(h * 4));
    for (u16 r = 0; r < h; r++, src += 4) {
        u16 b0 = (u16)((src[0] << 8) | src[1]), b1 = (u16)((src[2] << 8) | src[3]);
        for (u16 i = 0, m = 0x8000; m && (b0 | b1); i++, m >>= 1) {
            u8 cov = (u8)(((b0 & m) ? 1 : 0) | ((b1 & m) ? 2 : 0));
            if (cov) px((u16)(x + i), (u16)(y + r), cov);
        }
    }
    return (u16)(x + (big ? font16_w : font11_w)[g] + gap(big));
}

// fast path for text on grey 0: the two coverage bits go straight into the planes (OR), giving
// grey 0 / 2 / 5 / 7 for coverage 0..3. pl: the 3 planes at row 0, stride bytes a row.
u16 text_char_or(u16 x, u16 y, char ch, u8 big, u8 *const *pl, u16 stride) {
    int g = glyph(ch);
    if (g < 0) return (u16)(x + space(big));
    u16 h = big ? FONT16_H : FONT11_H, sh = x & 7;
    const u8 *src = (big ? font16 : font11) + (u16)mulu16((u16)g, (u16)(h * 4));
    u16 o = (u16)(mulu16(y, stride) + (x >> 3));
    for (u16 r = 0; r < h; r++, src += 4, o += stride) {
        u32 b0 = ((u32)((src[0] << 8) | src[1]) << 8) >> sh, b1 = ((u32)((src[2] << 8) | src[3]) << 8) >> sh;
        for (u16 i = 0; i < 3; i++) {
            u8 v0 = (u8)(b0 >> (16 - 8 * i)), v1 = (u8)(b1 >> (16 - 8 * i));
            pl[1][o + i] |= v0; pl[0][o + i] |= v1; pl[2][o + i] |= v1;
        }
    }
    return (u16)(x + (big ? font16_w : font11_w)[g] + gap(big));
}

u16 text_render(u16 x, u16 y, const char *s, u8 big, text_px_fn px) {
    for (; *s; s++) x = text_char(x, y, *s, big, px);
    return x;
}
