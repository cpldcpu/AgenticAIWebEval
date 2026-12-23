#include "gfx.h"
#pragma GCC optimize("O2")                  // every part draws with these

u16 *null_sprite;
volatile u8 in_vbl;
static u8 *cpool, *cend, *cpool2, *cend2, *page, *spool, *send;
// Some pictures must not cross a 64 KB border. They share one block, placed as far up in the pool as the
// borders allow; what is left above it is a second, small pool. So nothing depends on where the memory lies.
#define PAGE_SIZE 52480UL
void pools_init(u8 *c, u32 cn, u8 *s, u32 sn) {
    u32 e = (u32)c + cn, b = (e - 1) & 0xffff0000UL;
    page = (u8 *)((e - PAGE_SIZE < b ? b : e) - PAGE_SIZE);
    cpool = c; cend = page; cpool2 = page + PAGE_SIZE; cend2 = (u8 *)e; spool = s; send = s + sn;
}
u32 chip_left(void) { return (u32)(cend - cpool) + (u32)(cend2 - cpool2); }
u32 slow_left(void) { return (u32)(send - spool); }

void *chip(u32 n) {
    n = (n + 7) & ~7;
    u8 *p = cpool;
    if (p + n <= cend) { cpool += n; return p; }
    p = cpool2; cpool2 += n;
    if (cpool2 > cend2) { CUST(COLOR(0)) = 0xf00; for (;;) { } }
    return p;
}
void *chip64(u32 n) { u8 *p = page; page += (n + 7) & ~7; return p; }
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

// ---- blits -------------------------------------------------------------------------------------
void blit_clear(u8 *p, u16 rows, u16 words, u16 mod) {
    blit_lock();
    CUST(BLTCON0) = 0x0100; CUST(BLTCON1) = 0;
    CUSTL(BLTDPT) = (u32)p; CUST(BLTDMOD) = mod;
    CUST(BLTSIZE) = (rows << 6) | words;
    blit_unlock();
}
void blit_fill(u8 *p, u16 rows, u16 words, u16 mod) {
    u8 *e = p + mulu16(rows - 1, (words << 1) + mod) + (words << 1) - 2;
    blit_lock();
    CUST(BLTCON0) = 0x09f0; CUST(BLTCON1) = 0x0012;     // descending, exclusive fill
    CUSTL(BLTAFWM) = 0xffffffff;
    CUST(BLTAMOD) = mod; CUST(BLTDMOD) = mod;
    CUSTL(BLTAPT) = (u32)e; CUSTL(BLTDPT) = (u32)e;
    CUST(BLTSIZE) = (rows << 6) | words;
    blit_unlock();
}
static void blit_op(u8 *d, const u8 *s, u16 rows, u16 words, u16 mod, u16 con0) {
    blit_lock();
    CUST(BLTCON0) = con0; CUST(BLTCON1) = 0;
    CUSTL(BLTAFWM) = 0xffffffff;
    CUST(BLTAMOD) = mod; CUST(BLTCMOD) = mod; CUST(BLTDMOD) = mod;
    CUSTL(BLTAPT) = (u32)s; CUSTL(BLTCPT) = (u32)d; CUSTL(BLTDPT) = (u32)d;
    CUST(BLTSIZE) = (rows << 6) | words;
    blit_unlock();
}
void blit_or(u8 *d, const u8 *s, u16 rows, u16 words, u16 mod) { blit_op(d, s, rows, words, mod, 0x0bfa); }
void blit_andn(u8 *d, const u8 *s, u16 rows, u16 words, u16 mod) { blit_op(d, s, rows, words, mod, 0x0b0a); }

// ---- polygons ----------------------------------------------------------------------------------
void loop_draw(u8 *plane, const Pt *pts, u16 n) {
    blit_lock(); poly_stride = ROWB; poly_setup(); xpoly(plane, pts, n); blit_unlock();
}

static u8 *scratch[2];                                 // one work plane for the interrupt, one for the main program
void poly_init(void) { scratch[0] = chip(PLANE); scratch[1] = chip(PLANE); }

void poly_paint(u8 *const *pl, u8 np, const Pt *pts, u16 n, u8 colour) {
    s16 x0 = 999, x1 = -999, y0 = 999, y1 = -999;
    for (u16 i = 0; i < n; i++) {
        if (pts[i].x < x0) x0 = pts[i].x;
        if (pts[i].x > x1) x1 = pts[i].x;
        if (pts[i].y < y0) y0 = pts[i].y;
        if (pts[i].y > y1) y1 = pts[i].y;
    }
    if (y0 == y1) return;
    u16 w0 = x0 >> 4, words = (x1 >> 4) - w0 + 1, rows = y1 - y0 + 1, mod = ROWB - (words << 1);
    u16 off = mulu16(y0, ROWB) + (w0 << 1);
    u8 *t = scratch[in_vbl ? 0 : 1];
    blit_clear(t + off, rows, words, mod);
    loop_draw(t, pts, n);
    blit_fill(t + off, rows, words, mod);
    for (u8 i = 0; i < np; i++, colour >>= 1)
        if (colour & 1) blit_or(pl[i] + off, t + off, rows, words, mod);
        else blit_andn(pl[i] + off, t + off, rows, words, mod);
}

// ---- vector movies -------------------------------------------------------------------------------
void movie_index(Movie *m) {
    const u8 *p = m->data;
    m->at = slow((u32)m->frames * 4);
    for (u16 f = 0; f < m->frames; f++) {
        m->at[f] = p;
        for (int b = 0; b < 3; b++) for (u8 l = *p++; l; l--) { u8 n = *p++; p += n + n; }
    }
}

const u8 *movie_points(Pt *d, const u8 *s, u16 n, const s16 *m, s16 *xrange);

// The three planes lie behind each other, so one blit clears or fills them all; meanwhile the CPU goes on.
void movie_clear(Canvas *c) {
    if (c->x1 < c->x0) return;
    u16 w = (c->x1 >> 4) - (c->x0 >> 4) + 1;
    blit_clear(c->p + ((c->x0 >> 4) << 1), c->rows * 3, w, ROWB - (w << 1));
    c->x0 = 999; c->x1 = -999;
}
void movie_draw(const Movie *m, u16 frame, Canvas *c, s16 cx, s16 cy, u16 scale, u16 angle, u8 nrot) {
    static Pt buf[260];
    // first all the points (the clearing blit is still running), then the lines
    Pt *o = buf;
    for (u8 r = 0; r < nrot; r++, angle += 341) {
        const s16 k[4] = { mulf(scale << 6, fcos(angle)), mulf(scale << 6, fsin(angle)), cx, cy };
        const u8 *p = m->at[frame];
        for (int pn = 0; pn < 3; pn++) for (u8 l = *p++; l; l--) { u8 n = *p++; p = movie_points(o, p, n, k, &c->x0); o += n; }
    }
    o = buf;
    poly_stride = ROWB; poly_setup();
    for (u8 r = 0; r < nrot; r++) {
        const u8 *p = m->at[frame]; u8 *pl = c->p;
        for (int pn = 0; pn < 3; pn++, pl += c->size) for (u8 l = *p++; l; l--) { u8 n = *p++; p += n + n; xpoly(pl, o, n); o += n; }
    }
    if (c->x1 < c->x0) return;
    u16 w = (c->x1 >> 4) - (c->x0 >> 4) + 1;
    blit_fill(c->p + ((c->x0 >> 4) << 1), c->rows * 3, w, ROWB - (w << 1));
}

static u16 box_words(const Box *b, u16 *off, u16 *rows) {
    u16 w0 = b->x0 >> 4;
    *off = mulu16(b->y0, ROWB) + (w0 << 1); *rows = b->y1 - b->y0 + 1;
    return (b->x1 >> 4) - w0 + 1;
}
void planes_clear(u8 *const *pl, u8 n, const Box *b) {
    if (b->y1 < b->y0) return;
    u16 off, rows, w = box_words(b, &off, &rows);
    for (u8 i = 0; i < n; i++) blit_clear(pl[i] + off, rows, w, ROWB - (w << 1));
}
void planes_fill(u8 *const *pl, u8 n, const Box *b) {
    if (b->y1 < b->y0) return;
    u16 off, rows, w = box_words(b, &off, &rows);
    for (u8 i = 0; i < n; i++) blit_fill(pl[i] + off, rows, w, ROWB - (w << 1));
}

// ---- colour and time -----------------------------------------------------------------------------
u16 mixr(u16 a, u16 b, u16 t, u16 round_rb, u16 round_g);
u16 mix(u16 a, u16 b, u16 t) { return mixr(a, b, t, 128, 128); }
u16 mix_d(u16 a, u16 b, u16 t, u8 odd) { return odd ? mixr(a, b, t, 64, 192) : mixr(a, b, t, 192, 64); }

u16 ease(u16 t, u16 f0, u16 len) {
    if (t <= f0) return 0;
    t -= f0;
    if (t >= len) return 256;
    u16 x = (u16)(((u32)t << 8) / len);                 // 0..255
    return (u16)(mulu16((u16)(mulu16(x, x) >> 8), 768 - (x << 1)) >> 8);
}
static u16 rs = 0x7357;
u16 rand16(void) { u16 x = rs; x ^= x << 7; x ^= x >> 9; x ^= x << 8; return rs = x; }
