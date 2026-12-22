#include "text.h"

static u8 *btmp;
static u16 dbl[256];                                    // each bit of a byte doubled: 0b101 -> 0b110011

void text_init(u8 *bold_tmp) {
    btmp = bold_tmp;
    for (u16 b = 0; b < 256; b++) {
        u16 v = 0;
        for (u8 i = 0; i < 8; i++) if (b & (0x80 >> i)) v |= 3 << (14 - 2 * i);
        dbl[b] = v;
    }
}

static inline const u8 *gent(const u8 *font, u8 c) {
    if (c < font[4] || c >= font[4] + font[5]) c = '?';
    return font + 16 + ((u16)(c - font[4]) << 3);
}

u16 text_adv(const u8 *font, u8 c) { return gent(font, c)[2]; }

s16 text_kern(const u8 *font, u8 a, u8 b) {
    u16 n = (u16)((font[12] << 8) | font[13]);
    const u8 *k = font + ((font[14] << 8) | font[15]);
    u16 key = (u16)((a << 8) | b), lo = 0, hi = n;
    while (lo < hi) {
        u16 m = (lo + hi) >> 1;
        const u8 *e = k + (m << 2);
        u16 ek = (u16)((e[0] << 8) | e[1]);
        if (ek == key) return (s8)e[2];
        if (ek < key) lo = m + 1; else hi = m;
    }
    return 0;
}

u16 text_width(const u8 *font, const char *s) {
    s16 x = 0;
    for (u8 prev = 0; *s; s++) {
        if (prev) x += text_kern(font, prev, (u8)*s);
        x += text_adv(font, (u8)*s);
        prev = (u8)*s;
    }
    return (u16)x;
}

u16 text_glyph(const u8 *font, const Canvas *cv, s16 x, s16 base, u8 c, u8 mode) {
    const u8 *g = gent(font, c);
    u16 off = (u16)((g[0] << 8) | g[1]);
    if (!off) return g[2];
    GlyphJob j;
    s16 px = x + (s8)g[3];
    s16 py = base - (s8)g[4];
    j.rows = g[6]; j.wpr = g[7];
    j.src = font + off;
    j.dst = cv->pl[0] + mulu16((u16)py, cv->stride) + (((u16)px >> 4) << 1);
    j.shift = (u16)px & 15; j.mode = mode;
    j.planes = font[6];
    j.sstep = mulu16(j.rows, j.wpr << 1);
    j.dstep = (u32)(cv->pl[1] - cv->pl[0]);
    j.stride = cv->stride;
    glyph_blit(&j);
    return g[2];
}

void text_draw(const u8 *font, const Canvas *cv, s16 x, s16 base, const char *s, u8 mode) {
    for (u8 prev = 0; *s; s++) {
        if (prev) x += text_kern(font, prev, (u8)*s);
        x += text_glyph(font, cv, x, base, (u8)*s, mode);
        prev = (u8)*s;
    }
}

// The doubled bold glyphs of the title letters, made once in the main thread (the loop below costs 3,400 ticks a glyph: chip RAM
// is contended by the display DMA), then text_bold only blits. Returns the bytes used of dst.
static const u8 *bprep[128];
u16 text_bold_prep(const u8 *font, u8 *dst, u16 room, const u8 *chars, u8 n) {
    u16 used = 0;
    for (u8 i = 0; i < n; i++) {
        u8 c = chars[i] & 0x7f;
        if (bprep[c]) continue;
        const u8 *g = gent(font, c);
        u16 off = (u16)((g[0] << 8) | g[1]);
        if (!off) continue;
        u16 len = (u16)(g[6] * g[7] * 4);
        if (used + len > room) continue;
        const u8 *s = font + off;
        u16 *d = (u16 *)(dst + used);
        for (u16 k = 0, m = (u16)(len >> 1); k < m; k++) *d++ = dbl[*s++];
        bprep[c] = dst + used;
        used += len;
    }
    return used;
}

u16 text_bold(const u8 *font, const Canvas *cv, s16 x, s16 base, u8 c, u8 mode) {
    const u8 *g = gent(font, c);
    u16 off = (u16)((g[0] << 8) | g[1]);
    u16 adv = g[2] << 1;
    if (!off) return adv;
    u16 rows = g[6], wpr = g[7];
    // double the bits of every source byte: wpr words become 2 * wpr words (done in advance for the title letters)
    const u8 *dsrc = bprep[c & 0x7f];
    if (!dsrc) {
        const u8 *s = font + off;
        u16 *d = (u16 *)btmp;
        for (u16 i = 0, n = (u16)(rows * wpr * 2); i < n; i++) *d++ = dbl[*s++];
        dsrc = btmp;
    }
    GlyphJob j;
    s16 px = x + ((s8)g[3] << 1);
    s16 py = base - (s8)g[4];
    j.rows = rows; j.wpr = wpr << 1;
    j.src = dsrc;
    j.dst = cv->pl[0] + mulu16((u16)py, cv->stride) + (((u16)px >> 4) << 1);
    j.shift = (u16)px & 15; j.mode = mode;
    j.planes = 2; j.sstep = 0;
    j.dstep = (u32)(cv->pl[1] - cv->pl[0]);
    j.stride = cv->stride;
    glyph_blit(&j);
    return adv;
}
