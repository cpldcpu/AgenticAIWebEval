// Developer: the developing engine (see dev.h).
#include "dev.h"

// copper list: header, 8 sprite pointers, 5 plane pointers, 32 colours, then 256 lines of
// WAIT, BPLCON1, X (X = no-op move, or the PAL wrap wait on raster line 255): 12 bytes a line
static u16 *cop[2], *v_con0[2], *v_spr[2], *v_bpl[2], *v_col[2], *v_line[2];
static u8 buf;
static u8 *grain[2];                    // two planes of grain, values 1..3 only: grain 0 never shows, so
                                        // colour 0 stays black for the border
#define GRAIN_ROWS (CROWS + 208)   // random offsets up to 8 KB
static u16 *rip;                        // chip: 7 ripple tables (amplitude 1..7) of RIPN entries
#define RIPP 64                         // ripple wavelength in lines
#define RIPN (RIPP + CROWS)

Canvas canvas_new(void) {
    Canvas c;
    for (int k = 0; k < 3; k++) c.pl[k] = (u8 *)chip(CROWB * (CROWS + 8) + 8) + 4 + 4 * CROWB;   // 4 spare rows above and below
    return c;
}

void canvas_clear(const Canvas *c, u8 grey) {
    for (int k = 0; k < 3; k++) {
        u32 v = (grey >> k) & 1 ? 0xffffffffUL : 0;
        u32 *d = (u32 *)(c->pl[k] - 4 - 4 * CROWB);     // the spare rows too: offset pictures read them
        for (u16 i = 0; i < (CROWB * (CROWS + 8) + 8) / 4; i++) d[i] = v;
    }
}

void canvas_put(const Canvas *c, const u8 *src, u16 w, u16 h, u16 x, u16 y) {
    u16 wb = w >> 3;
    for (int k = 0; k < 3; k++) {
        const u8 *s = src + mulu16(mulu16(wb, h), k);
        u8 *d = c->pl[k] + mulu16(y, CROWB) + (x >> 3);
        for (u16 r = 0; r < h; r++, d += CROWB, s += wb)
            for (u16 i = 0; i < wb; i++) d[i] = s[i];
    }
}

// 2x2 box filter of an 8-grey planar image into the canvas at half size. Each source byte becomes
// 8 chunky pixels through a table (two longs of 0/1 bytes, shifted to the plane's bit); pairs of
// columns and rows are summed as bytes, then back to planes.
static u32 *expand;                     // 256 x 2 longs, built on first use
void canvas_put_half_s(const Canvas *c, const u8 *src, u16 wb, u16 ps, u16 w, u16 h, u16 x, u16 y) {
    static u32 c0[80], c1[80];          // up to 320 chunky pixels a row
    if (!expand) {
        expand = slow(256 * 8);
        for (u16 v = 0; v < 256; v++) {
            u32 a = 0, b = 0;
            for (int k = 0; k < 4; k++) { if (v & (0x80 >> k)) a |= 1UL << (24 - 8 * k); if (v & (0x08 >> k)) b |= 1UL << (24 - 8 * k); }
            expand[2 * v] = a; expand[2 * v + 1] = b;
        }
    }
    u16 wl = w >> 2;
    for (u16 r = 0; r + 1 < h; r += 2) {
        for (u16 i = 0; i < wl; i++) c0[i] = c1[i] = 0;
        const u8 *s0 = src + mulu16(r, wb);
        for (u8 k = 0; k < 3; k++, s0 += ps) {
            u32 *p0 = c0, *p1 = c1;
            for (u16 i = 0; i < wb; i++) {
                const u32 *e0 = expand + 2 * s0[i], *e1 = expand + 2 * s0[i + wb];
                *p0++ |= e0[0] << k; *p0++ |= e0[1] << k;
                *p1++ |= e1[0] << k; *p1++ |= e1[1] << k;
            }
        }
        u16 o = (u16)mulu16(y + (r >> 1), CROWB) + (x >> 3);
        u8 *d0 = c->pl[0] + o, *d1 = c->pl[1] + o, *d2 = c->pl[2] + o;
        const u8 *a = (const u8 *)c0, *b = (const u8 *)c1;
        for (u16 i = 0; i < (w >> 4); i++) {               // 8 destination pixels per byte
            u8 b0 = 0, b1 = 0, b2 = 0;
            for (u8 m = 0x80; m; m >>= 1, a += 2, b += 2) {
                u8 v = (u8)((a[0] + a[1] + b[0] + b[1] + 2) >> 2);
                if (v & 1) b0 |= m;
                if (v & 2) b1 |= m;
                if (v & 4) b2 |= m;
            }
            d0[i] = b0; d1[i] = b1; d2[i] = b2;
        }
    }
}

void canvas_put_half(const Canvas *c, const u8 *src, u16 w, u16 h, u16 x, u16 y) {
    canvas_put_half_s(c, src, w >> 3, (u16)mulu16(w >> 3, h), w, h, x, y);
}

void dev_init(void) {
    for (int k = 0; k < 2; k++) grain[k] = (u8 *)chip(CROWB * GRAIN_ROWS + 8) + 4;
    for (u16 i = 0; i < CROWB * GRAIN_ROWS; i += 2) {
        u16 a = rand16(), b = rand16(), z = (u16)~(a | b);     // where both are 0, set one of them
        u16 r = rand16();
        *(u16 *)(grain[0] + i) = a | (z & r);
        *(u16 *)(grain[1] + i) = b | (z & ~r);
    }
    rip = chip(7 * RIPN * 2);
    for (u16 a = 1; a <= 7; a++)
        for (u16 j = 0; j < RIPN; j++) {
            s16 v = (s16)(8 + ((muls16(fsin((u16)(j * (1024 / RIPP))), (s16)a) + 16384) >> 15));
            if (v < 0) v = 0; if (v > 15) v = 15;
            rip[(a - 1) * RIPN + j] = (u16)(v | (v << 4));
        }
    for (int i = 0; i < 2; i++) {
        u16 *p = cop[i] = chip(2048 + CROWS * DEV_LSTRIDE);
        CMOVE(p, DIWSTRT, 0x2c81); CMOVE(p, DIWSTOP, 0x2cc1);
        CMOVE(p, DDFSTRT, 0x0030); CMOVE(p, DDFSTOP, 0x00d0);
        v_con0[i] = p + 1; CMOVE(p, BPLCON0, 0x0200);
        CMOVE(p, BPLCON2, 0x0024);
        CMOVE(p, BPL1MOD, -2); CMOVE(p, BPL2MOD, -2);
        v_spr[i] = p + 1; p = cop_sprites(p, 0);
        v_bpl[i] = p + 1;
        for (int k = 0; k < 5; k++) CPTR(p, BPLPT(k), grain[0]);
        v_col[i] = p + 1;
        for (int c = 0; c < 32; c++) CMOVE(p, COLOR(c), 0);
        v_line[i] = p;
        for (u16 y = 0; y < CROWS; y++) {
            CWAIT(p, 0x2c + y, 0x07);
            CMOVE(p, BPLCON1, 0x88);
            if (y == 0xff - 0x2c) CWAIT(p, 0xff, 0xde); else CMOVE(p, 0x1fe, 0);
        }
        CEND(p);
    }
}

u16 *dev_line_con1(void) { return v_line[buf] + 3; }

static inline u16 lvl_clamp(s16 v) { return (u16)(v < 0 ? 0 : v > 255 ? 255 : v); }

// picture grey a (0..7) -> level, B image value b (0..3, top bits of a grey) -> mean level
static const u8 PA[8] = { 0, 36, 73, 109, 146, 182, 219, 255 };
// with a red index the picture uses greys 1..5 and 7 (6 is red): spread them over the range
static const u8 PR[8] = { 0, 0, 72, 128, 178, 220, 0, 255 };
static const u8 PB[4] = { 18, 91, 164, 237 };
static const s8 GOFF[4] = { 0, -2, 0, 2 };   // grain 1..3 (0 does not occur in grain mode)

// toning: level (0..255) >> 4 -> colour, rebuilt when the tone or the light changes
static u16 ttab[16], t_r = 0xffff, t_g, t_b, t_l;
static void tone_tables(const Dev *d) {
    if (d->tone_r == t_r && d->tone_g == t_g && d->tone_b == t_b && d->light == t_l) return;
    t_r = d->tone_r; t_g = d->tone_g; t_b = d->tone_b; t_l = d->light;
    for (u16 i = 0; i < 16; i++) {
        u16 L = (u16)(mulu16((u16)(i * 17), d->light) >> 8);
        u16 r = (u16)(mulu16(L, d->tone_r) >> 12), g = (u16)(mulu16(L, d->tone_g) >> 12), b = (u16)(mulu16(L, d->tone_b) >> 12);
        if (r > 15) r = 15; if (g > 15) g = 15; if (b > 15) b = 15;
        ttab[i] = (u16)((r << 8) | (g << 4) | b);
    }
}

static void set_ptr(u16 *v, u32 a) { v[0] = (u16)(a >> 16); v[2] = (u16)a; }

void dev_frame(const Dev *d) {
    u8 b = buf ^ 1;
    u8 four = d->four;
    // plane pointers: A at (ax, ay) (ax a multiple of 16), B grain at random offsets or a picture
    s32 aoff = muls16(d->ay, CROWB) + ((d->ax >> 4) << 1) - 2;
    u32 b0, b1; u16 bdelay = 8;
    if (d->bmode == B_GRAIN) {
        u16 go = (rand16() & 0x1ffe) - 2;
        b0 = (u32)grain[0] + go; b1 = (u32)grain[1] + go;
    } else {
        s16 bx = d->bx, k = 0;
        while (bx > 7) { bx -= 16; k++; }
        while (bx < -8) { bx += 16; k--; }
        bdelay = (u16)(8 + bx);
        s32 o = muls16(d->by, CROWB) - 2 - (k << 1);
        b0 = (u32)d->b->pl[1] + o; b1 = (u32)d->b->pl[2] + o;
    }
    u16 *v = v_bpl[b];
    set_ptr(v, (u32)d->a->pl[0] + aoff);
    set_ptr(v + 4, b0);
    set_ptr(v + 8, (u32)d->a->pl[1] + aoff);
    if (four) set_ptr(v + 12, (u32)d->a->pl[2] + aoff);
    else { set_ptr(v + 12, b1); set_ptr(v + 16, (u32)d->a->pl[2] + aoff); }
    *v_con0[b] = four ? 0x4200 : 0x5200;
    // sprites
    u16 *sv = v_spr[b];
    for (int i = 0; i < 8; i++) set_ptr(sv + i * 4, (u32)((d->spr && d->spr[i]) ? d->spr[i] : null_sprite));
    // palette
    u16 *cv = v_col[b];
    u16 ncol = four ? 16 : 32;
    tone_tables(d);
    const u8 *pa = d->lv ? d->lv : d->red ? PR : PA;
    for (u16 i = 0; i < ncol; i++) {
        u16 a, bb;
        if (four) { a = (u16)((i & 1) | ((i >> 1) & 6)); bb = (u16)(((i >> 1) & 1) ? 3 : 1); }
        else { a = (u16)((i & 1) | ((i >> 1) & 2) | ((i >> 2) & 4)); bb = (u16)(((i >> 1) & 1) | ((i >> 2) & 2)); }
        s16 x, L;
        if (d->bmode == B_GRAIN) {
            x = (s16)(d->base + (muls16(GOFF[bb], d->grain) >> 2));
            s16 la = (s16)(d->neg ? 255 - pa[a] : pa[a]);
            L = (s16)(x + (muls16((s16)(la - x), (s16)d->t) >> 8));
            L += (s16)(muls16(GOFF[bb], d->film) >> 2);
        } else {
            s16 im = (s16)(pa[a] + (muls16((s16)(PB[bb] - pa[a]), (s16)d->wb) >> 8));
            if (d->neg) im = (s16)(255 - im);
            x = d->base;
            L = (s16)(x + (muls16((s16)(im - x), (s16)d->t) >> 8));
        }
        u16 c = ttab[lvl_clamp(L) >> 4];
        if (d->red && a == d->red - 1u) {          // grease red, out of the paper and grain like the rest
            u16 c0 = ttab[lvl_clamp(x) >> 4], t = (u16)(mulu16(d->t, d->light) >> 8), u = (u16)(256 - d->t);
            c = (u16)((((mulu16((u16)(c0 >> 8), u) + mulu16(13, t)) >> 8) << 8) |
                      (((mulu16((u16)((c0 >> 4) & 15), u) + mulu16(3, t)) >> 8) << 4) |
                      ((mulu16((u16)(c0 & 15), u) + mulu16(2, t)) >> 8));
        }
        cv[i * 2] = i ? c : 0;                         // colour 0 is the border: always black
    }
    if (four) for (u16 i = 0; i < 16; i++) cv[(16 + i) * 2] = d->sprpal ? d->sprpal[i] : 0;
    // per-line BPLCON1: ripple table or constant
    u16 *lc = v_line[b] + 3;
    if (d->ripple) col_copy(lc, rip + (d->ripple - 1) * RIPN + ((d->rphase >> 4) & (RIPP - 1)), CROWS, DEV_LSTRIDE);
    else col_fill(lc, (u16)(8 | (bdelay << 4)), CROWS, DEV_LSTRIDE);
    show(cop[b]);
    buf = b;
}
