#include "gfx.h"

u16 *null_sprite;
static u8 *cpool, *cend, *spool, *send;
static u8 *cbase;
void pools_init(u8 *c, u32 cn, u8 *s, u32 sn) { cbase = cpool = c; cend = c + cn; spool = s; send = s + sn; }
u32 chip_used(void) { return (u32)(cpool - cbase); }
u8 *chip_mark(void) { return cpool; }
void chip_reset(u8 *m) { cpool = m; }

void *chip(u32 n) {
    u8 *p = cpool; cpool += (n + 7) & ~7;
    if (cpool > cend) { CUST(COLOR(0)) = 0xf00; for (;;) { } }
    return p;
}
void *slow(u32 n) {
    u8 *p = spool; spool += (n + 7) & ~7;
    if (spool > send) { CUST(COLOR(0)) = 0xf0f; for (;;) { } }
    return p;
}

u16 *cop_header(u16 *p, int nplanes, u16 extra) {
    CMOVE(p, DIWSTRT, 0x2c81); CMOVE(p, DIWSTOP, 0x2cc1);
    CMOVE(p, DDFSTRT, 0x0038); CMOVE(p, DDFSTOP, 0x00d0);
    CMOVE(p, BPLCON0, (nplanes << 12) | 0x0200 | extra);
    CMOVE(p, BPLCON1, 0); CMOVE(p, BPLCON2, 0x0024);
    CMOVE(p, BPL1MOD, 0); CMOVE(p, BPL2MOD, 0);
    return p;
}

u16 *cop_sprites(u16 *p, u16 *const *spr) {
    for (int i = 0; i < 8; i++) CPTR(p, SPRPT(i), (spr && spr[i]) ? spr[i] : null_sprite);
    return p;
}

void show(u16 *cop) { CUSTL(COP1LC) = (u32)cop; }

void blit_clear(void *p, u16 rows, u16 words) {
    wait_blit();
    CUST(BLTCON0) = 0x0100; CUST(BLTCON1) = 0;
    CUSTL(BLTDPT) = (u32)p; CUST(BLTDMOD) = 0;
    CUST(BLTSIZE) = (rows << 6) | words;
}

static u16 rs = 0x7357;
u16 rand16(void) { u16 x = rs; x ^= x << 7; x ^= x >> 9; x ^= x << 8; return rs = x; }

#include "gfxdata.h"
static u8 up(u8 c) { if (c >= 'a' && c <= 'z') c -= 32; return (c < 32 || c > 95) ? 0 : c - 32; }
u16 text_len(const char *s) { u16 n = 0; while (*s++) n++; return n; }
void text8(u8 *pl, u16 rowb, u16 col, u16 y, const char *s) {
    for (u8 *d = pl + y * rowb + col; *s; s++, d++) {
        const u8 *g = font8 + (up((u8)*s) << 3);
        for (int r = 0; r < 8; r++) d[r * rowb] = g[r];
    }
}
void text32(u8 *pl, u16 rowb, u16 wcol, u16 y, const char *s) {
    for (u8 *d = pl + y * rowb + wcol * 2; *s; s++, d += 4) {
        const u8 *g = font32 + (up((u8)*s) << 7);
        for (int r = 0; r < 32; r++) { d[r * rowb] = g[r * 4]; d[r * rowb + 1] = g[r * 4 + 1]; d[r * rowb + 2] = g[r * 4 + 2]; d[r * rowb + 3] = g[r * 4 + 3]; }
    }
}

void col_fill(u16 *d, u16 val, u16 rows, u16 stride) {
    if (!rows) return;
    wait_blit();
    CUST(BLTCON0) = 0x01f0; CUST(BLTCON1) = 0;       // D = A, A channel off: BLTADAT is the value
    CUSTL(BLTAFWM) = 0xffffffff; CUST(BLTADAT) = val;
    CUST(BLTDMOD) = stride - 2; CUSTL(BLTDPT) = (u32)d;
    CUST(BLTSIZE) = (rows << 6) | 1;
}

void col_copy(u16 *d, const u16 *src, u16 rows, u16 stride) {
    if (!rows) return;
    wait_blit();
    CUST(BLTCON0) = 0x09f0; CUST(BLTCON1) = 0;
    CUSTL(BLTAFWM) = 0xffffffff; CUST(BLTAMOD) = 0; CUST(BLTDMOD) = stride - 2;
    CUSTL(BLTAPT) = (u32)src; CUSTL(BLTDPT) = (u32)d;
    CUST(BLTSIZE) = (rows << 6) | 1;
}
