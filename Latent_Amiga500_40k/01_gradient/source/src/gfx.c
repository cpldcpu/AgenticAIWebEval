#include "gfx.h"
#include "gfxdata.h"

static u8 *pool, *pool_end;
u16 *null_sprite;

void chip_pool_init(u8 *p, u32 size) {
    pool = p; pool_end = p + size;
    null_sprite = chip_alloc(8);
    null_sprite[0] = null_sprite[1] = null_sprite[2] = null_sprite[3] = 0;
}

void *chip_alloc(u32 n) {
    u8 *p = pool;
    pool += (n + 7) & ~7;
    if (pool > pool_end) { CUST(COLOR(0)) = 0xf00; for (;;) { } }   // out of chip: red screen
    return p;
}

// black -> violet -> red -> amber -> white
const u16 heat_pal[32] = {
    0x000, 0x101, 0x102, 0x203, 0x204, 0x305, 0x405, 0x506, 0x606, 0x706, 0x805, 0x904, 0xa03, 0xb02, 0xc11, 0xd20,
    0xd30, 0xe40, 0xe50, 0xe60, 0xf70, 0xf80, 0xf90, 0xfa1, 0xfb2, 0xfb3, 0xfc5, 0xfd6, 0xfd8, 0xfea, 0xfec, 0xfff,
};
// negative cyan/blue <- black -> orange/yellow positive
const u16 div_pal[32] = {
    0x8ff, 0x6ef, 0x4df, 0x3cf, 0x2bf, 0x1ae, 0x19d, 0x18c, 0x17b, 0x06a, 0x059, 0x048, 0x037, 0x026, 0x015, 0x003,
    0x200, 0x310, 0x510, 0x620, 0x730, 0x840, 0x950, 0xa60, 0xb60, 0xc70, 0xd80, 0xe90, 0xfa0, 0xfb2, 0xfc5, 0xfe8,
};

u16 *cop_screen(u16 *p, int nplanes, u8 *const *planes, u16 *sprite0) {
    CMOVE(p, DIWSTRT, 0x2c81); CMOVE(p, DIWSTOP, 0x2cc1);
    CMOVE(p, DDFSTRT, 0x0038); CMOVE(p, DDFSTOP, 0x00d0);
    CMOVE(p, BPLCON0, (nplanes << 12) | 0x0200);
    CMOVE(p, BPLCON1, 0); CMOVE(p, BPLCON2, 0x0024);
    CMOVE(p, BPL1MOD, 0); CMOVE(p, BPL2MOD, 0);
    for (int i = 0; i < nplanes; i++) {
        u32 a = (u32)planes[i];
        CMOVE(p, BPLPT(i), a >> 16); CMOVE(p, BPLPT(i) + 2, a & 0xffff);
    }
    for (int i = 0; i < 8; i++) {
        u32 a = (u32)((i == 0 && sprite0) ? sprite0 : null_sprite);
        CMOVE(p, SPRPT(i), a >> 16); CMOVE(p, SPRPT(i) + 2, a & 0xffff);
    }
    return p;
}

u16 *cop_palette(u16 *p, const u16 *pal, int n) {
    for (int i = 0; i < n; i++) CMOVE(p, COLOR(i), pal[i]);
    return p;
}

void text(u8 *plane, int col, int y, const char *s) {
    u8 *d = plane + y * ROWB + col;
    for (; *s; s++, d++) {
        u8 c = (u8)*s;
        if (c >= 'a' && c <= 'z') c -= 32;
        if (c < 32 || c > 95) c = 32;
        const u8 *g = font8 + ((c - 32) << 3);
        for (int r = 0; r < 8; r++) d[r * ROWB] = g[r];
    }
}

void text_center(u8 *plane, int y, const char *s) {
    int n = 0; while (s[n]) n++;
    text(plane, (40 - n) >> 1, y, s);
}

void blit_clear(void *p, u16 bytes) {
    wait_blit();
    CUST(BLTCON0) = 0x0100; CUST(BLTCON1) = 0;
    CUSTL(BLTDPT) = (u32)p; CUST(BLTDMOD) = 0;
    CUST(BLTSIZE) = (u16)(((bytes / 80) << 6) | 40);     // 40 words wide
    wait_blit();
}

void wait_vbl(void) { u16 f = frame_count; while (f == frame_count) { } }
void show(u16 *cop) { CUSTL(COP1LC) = (u32)cop; }

void put_dec(char *dst, u32 v, int digits) {
    for (int i = digits - 1; i >= 0; i--) { dst[i] = (char)('0' + v % 10); v /= 10; }
}

// one copper line: WAIT (line, h=$31) + 40 x MOVE COLOR00 + black border + one spare instruction,
// which is the PAL wrap wait ($ffdf) on line 255 and a no-op elsewhere. The moves must end before
// h=$de on line 255 or the wrap wait misses and the copper stalls for the rest of the frame.
u16 *chunky_build(u16 *p, u16 **cells) {
    *cells = p + 3;
    for (int y = 0; y < 256; y++) {
        u16 v = VTOP + y;
        CWAIT(p, v, 0x31);
        for (int x = 0; x < CK_W; x++) CMOVE(p, COLOR(0), 0);
        CMOVE(p, COLOR(0), 0);                // black right border
        if (v == 255) { *p++ = 0xffdf; *p++ = 0xfffe; }
        else CMOVE(p, 0x1fe, 0);
    }
    CMOVE(p, COLOR(0), 0);
    return p;
}
