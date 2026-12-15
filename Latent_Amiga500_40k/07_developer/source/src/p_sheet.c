// Part 4, bars 36-48: the contact sheet. Twelve frames on white paper in three strips, with frame
// numbers and grease marks, develop out of the grain where the last print went back into it.
// The lights come on as it develops. A loupe glides over the sheet and magnifies what is under it
// (CPU pixel doubling from the clean copy, one round cookie-cut blit that also restores the old
// place, the ring in sprites; 4-plane mode leaves the blitter enough bus). A grease circle draws
// itself around frame 10, the stairs, and the loupe settles there; then the sheet goes dark for the enlarger.
// Canvas slots: 3 = clean sheet, 0 and 1 = the two display buffers.
#include "parts.h"
#include "art.h"

volatile u8 sheet_ready;
#define FW 72                           // frame size on the sheet (a quarter of the photo)
#define FH 48
#define FX(c) ((c) * 80)                // canvas x 312..319 shows at the left edge, as part of the rebate
#define FY(r) (24 + (r) * 76)
#define RED 7                           // grey 6 shows grease red (Dev.red = 7)
#define LD 64                           // loupe diameter on screen (2x of a 32 pixel area)
#define KW 9                            // padded mask rows: 2 words of zeros, 4 of mask, 3 of zeros
#define MW 10                           // padded magnified rows: 2 words of zeros, 5 of data, 3 of zeros
#define PR 16                           // zero rows above and below the mask and the magnified view
#define LW 6                            // loupe blit width in words (64 pixels + shift)

static u16 *circ, ncirc, drawn;         // grease circle pixels, in drawing order
static u16 *mask;                       // 64x64 round mask, padded (KW, PR)
static u16 *sprd[2][4], *sptr[2][8];    // the ring: 4 sprites of 64 rows, one set per display buffer
static u16 spal[16];                    // their colours (16..31, 4-plane mode)
static u16 *mag[3];                     // magnified view, 3 planes of MW words x (64 + 2 PR) rows
static u16 dbl[256];                    // byte -> each bit doubled

// grey remap: 1..5 for the pictures (1 is black), 6 for grease red, 7 the paper, which is also the
// white of a print. Grey 0 is not used: in 4-plane mode it would meet grain 0 as colour 0, the black
// border. 0 -> 1, 6 -> 7, the rest as they are: plane 0 |= ~(plane 1 ^ plane 2), a byte at a time.
static void remap_area(const Canvas *c, u16 x0, u16 y0, u16 w, u16 h) {
    u16 o = (u16)mulu16(y0, CROWB) + (x0 >> 3);
    for (u16 y = 0; y < h; y++, o += CROWB)
        for (u16 i = 0; i < (w >> 3); i++) c->pl[0][o + i] |= (u8)~(c->pl[1][o + i] ^ c->pl[2][o + i]);
}
static void rows(const Canvas *c, u16 y0, u16 h, u8 g) {     // full-width rows of one grey
    for (int k = 0; k < 3; k++) {
        u8 *d = c->pl[k] + mulu16(y0, CROWB), v = (g >> k) & 1 ? 0xff : 0;
        for (u16 n = 0; n < mulu16(h, CROWB); n++) d[n] = v;
    }
}
// 1-plane mark (w multiple of 16) into the canvas as grease red, optionally only every 2nd pixel (half size)
static void mark(const Canvas *c, const u8 *m, u16 w, u16 h, u16 x0, u16 y0, u8 half) {
    u16 st = half ? 2 : 1;
    for (u16 y = 0; y < h; y += st) for (u16 x = 0; x < w; x += st)
        if (m[mulu16(y, w >> 3) + (x >> 3)] & (0x80 >> (x & 7))) canvas_set(c, x0 + x / st, y0 + y / st, RED - 1);
}
static const Canvas *nc; static u8 ngrey;
static void num_px(u16 x, u16 y, u8 cov) {           // light numbers on the black rebate
    u8 g0 = canvas_get(nc, x, y); canvas_set(nc, x, y, (u8)(g0 + (((ngrey - g0) * cov) >> 2) + (cov == 3)));
}

void sheet_precalc(void) {
    const Canvas *c = &cv[3];
    canvas_clear(c, 7);
    // three strips of four frames: crops of the photos (frames 1-9), then stairs, street, crane
    const u8 *const ph[3] = { photo_crane, photo_street, photo_stairs };
    static const u8 src[9][3] = {   // photo, crop x (bytes), crop y (rows) of a 144x96 area
        { 0, 4, 40 }, { 0, 14, 20 }, { 0, 18, 60 }, { 1, 2, 50 }, { 1, 17, 10 }, { 1, 12, 76 },
        { 2, 6, 30 }, { 2, 16, 88 }, { 2, 10, 0 },
    };
    for (u16 r = 0; r < 3; r++) rows(c, FY(r) - 8, FH + 24, 1);     // the film rebates, black on a contact print
    // canvas x 312..319 shows at the left edge of the next line: give it that line's grey, or each
    // band's first and last line sticks out at the left as a tab
    for (int k = 0; k < 3; k++)
        for (u16 o = CROWB - 1; o < mulu16(CROWS - 1, CROWB); o += CROWB) c->pl[k][o] = c->pl[k][o + 1];
    for (u16 f = 0; f < 12; f++) {
        u16 x = FX(f & 3), y = FY(f >> 2);
        if (f < 9) {
            const u8 *p = ph[src[f][0]];
            canvas_put_half_s(c, p + mulu16(src[f][2], 36) + src[f][1], 36, 36 * 192, 144, 96, x, y);
        } else {
            canvas_put_half(c, thumb[f - 9 == 0 ? 2 : f - 9 == 1 ? 1 : 0], TW, TH, x, y);
        }
        remap_area(c, x, y, FW, FH);
        char n[3] = { (char)('0' + (f + 1) / 10), (char)('0' + (f + 1) % 10), 0 };
        nc = c; ngrey = 5;
        text_render(x + 1, y + FH + 1, (f + 1) < 10 ? n + 1 : n, 0, num_px);
    }
    // marks: X on two frames, OK on the printed ones
    mark(c, mark_x, MARK_X_W, MARK_X_H, FX(2) + 22, FY(0) + 10, 0);
    mark(c, mark_x, MARK_X_W, MARK_X_H, FX(2) + 22, FY(1) + 10, 0);
    mark(c, mark_ok, MARK_OK_W, MARK_OK_H, FX(2) + 44, FY(2) + 31, 1);
    mark(c, mark_ok, MARK_OK_W, MARK_OK_H, FX(3) + 44, FY(2) + 31, 1);
    // the circle around frame 10 is drawn live, as one stroke
    ncirc = circle_sorted((u16)(FX(1) + FW / 2 - MARK_CIRCLE_W / 4), (u16)(FY(2) + FH / 2 - MARK_CIRCLE_H / 4), 1, &circ);
    // loupe: round mask, the ring as sprites (1 rim, 2 highlight, 3 edge lines), pixel doubling table
    mask = chip(KW * 2 * (LD + 2 * PR));
    for (int b = 0; b < 2; b++) for (int j = 0; j < 4; j++) sptr[b][j] = sprd[b][j] = chip(2 * (4 + 2 * LD));
    for (int k = 0; k < 3; k++) mag[k] = chip(MW * 2 * (LD + 2 * PR));
    for (u16 y = 0; y < LD; y++)
        for (u16 x = 0; x < LD; x++) {
            s16 dx = (s16)(2 * x - LD + 1), dy = (s16)(2 * y - LD + 1);
            u32 r2 = (u32)(muls16(dx, dx) + muls16(dy, dy));
            u16 *m = mask + (y + PR) * KW + 2 + (x >> 4);
            u16 bit = (u16)(0x8000 >> (x & 15));
            if (r2 < (u32)(LD - 1) * (LD - 1)) *m |= bit;
            // the ring, in half pixels from the centre: edge 59..63, rim 49..59 with a highlight
            // towards the top left, edge 47..49
            u8 c = 0;
            if (r2 < 63UL * 63 && r2 >= 47UL * 47) {
                c = 3;
                if (r2 < 59UL * 59 && r2 >= 49UL * 49) {
                    s16 dg = (s16)(dx + dy);
                    c = (dg < 0 && (u32)muls16(dg, dg) > r2 + (r2 >> 2) && r2 < 57UL * 57 && r2 >= 51UL * 51) ? 2 : 1;
                }
            }
            for (int b = 0; b < 2; b++) {
                u16 *sp = sprd[b][x >> 4] + 2 + 2 * y;
                if (c & 1) sp[0] |= bit;
                if (c & 2) sp[1] |= bit;
            }
        }
    for (u16 v = 0; v < 256; v++) {
        u16 d = 0;
        for (int b = 0; b < 8; b++) if (v & (1 << b)) d |= (u16)(3 << (2 * b));
        dbl[v] = d;
    }
    sheet_copy(0);
    sheet_ready = 1;
}


// magnify 40 pixels from the byte at sx of 32 rows from sy of the clean sheet, plane k, into mag[k]
// (80x64): byte aligned, so each source byte is one table look-up; the blitter's B shift does the rest
static void magnify(int k, u16 sx, u16 sy) {
    const u8 *s = cv[3].pl[k] + mulu16(sy, CROWB) + (sx >> 3);
    u16 *m = mag[k] + PR * MW + 2;
    for (u16 r = 0; r < 32; r++, s += CROWB, m += 2 * MW) {
        u16 a = dbl[s[0]], b = dbl[s[1]], c = dbl[s[2]], e = dbl[s[3]], f = dbl[s[4]];
        m[0] = a; m[1] = b; m[2] = c; m[3] = e; m[4] = f;
        m[MW] = a; m[MW + 1] = b; m[MW + 2] = c; m[MW + 3] = e; m[MW + 4] = f;
    }
}

static void restore(const Canvas *d, u16 ox, u16 oy) {    // the clean sheet back under an old loupe
    u16 oo = (u16)mulu16(oy, CROWB) + ((ox >> 4) << 1);
    for (int k = 0; k < 3; k++) {
        wait_blit();
        CUST(BLTCON0) = 0x09f0; CUST(BLTCON1) = 0;
        CUSTL(BLTAFWM) = 0xffffffff; CUST(BLTAMOD) = CROWB - 2 * LW; CUST(BLTDMOD) = CROWB - 2 * LW;
        CUSTL(BLTAPT) = (u32)(cv[3].pl[k] + oo); CUSTL(BLTDPT) = (u32)(d->pl[k] + oo);
        CUST(BLTSIZE) = (LD << 6) | LW;
    }
}

// one loupe frame in buffer d, where the loupe was drawn at (ox, oy) two frames ago (0xffff: none):
// the 2x view of the 32x32 area at (sx, sy) at (x, y) (0xffff: none). One blit per plane over the
// box around both places, D = A ? B : C with A the round mask, B the view and C the clean sheet,
// so the old place is restored in the same pass. The ring is sprites.
static void loupe(const Canvas *d, u16 ox, u16 oy, u16 x, u16 y, u16 sx, u16 sy) {
    if (x == 0xffff) { if (ox != 0xffff) restore(d, ox, oy); return; }
    u16 bx = x, by = y, ex = x + LD, ey = y + LD;
    if (ox != 0xffff) {
        u16 lx0 = ox < x ? ox : x, ly0 = oy < y ? oy : y;
        if ((x - (lx0 & ~15)) < 48 && y - ly0 <= PR && (ox > x ? ox - x : x - ox) < 32 && (oy > y ? oy - y : y - oy) <= PR) {
            bx = lx0; by = ly0;
            if (ox + LD > ex) ex = ox + LD;
            if (oy + LD > ey) ey = oy + LD;
        } else restore(d, ox, oy);
    }
    bx &= ~15;
    u16 w = (u16)(((ex + 15) >> 4) - (bx >> 4)), h = ey - by, dx = x - bx;
    for (int k = 0; k < 3; k++) magnify(k, sx, sy);
    CUST(DMACON) = 0x8400;                         // blitter first: the CPU only waits from here
    s16 e = (s16)(dx - 2 * (sx & 7));              // box pixel p shows view pixel p - e
    u16 bs = (u16)(e & 15);
    const u16 *ap = mask + (PR - (y - by)) * KW + 2 - (dx >> 4);
    u16 o = (u16)mulu16(by, CROWB) + (bx >> 3), mod = CROWB - 2 * w;
    for (int k = 0; k < 3; k++) {
        const u16 *bp = mag[k] + (PR - (y - by)) * MW + 2 - (e >> 4);
        wait_blit();
        CUST(BLTCON0) = (u16)(((dx & 15) << 12) | 0x0fca); CUST(BLTCON1) = (u16)(bs << 12);
        CUSTL(BLTAFWM) = 0xffffffff;
        CUST(BLTAMOD) = (u16)(2 * (KW - w)); CUST(BLTBMOD) = (u16)(2 * (MW - w)); CUST(BLTCMOD) = mod; CUST(BLTDMOD) = mod;
        CUSTL(BLTAPT) = (u32)ap; CUSTL(BLTBPT) = (u32)bp;
        CUSTL(BLTCPT) = (u32)(cv[3].pl[k] + o); CUSTL(BLTDPT) = (u32)(d->pl[k] + o);
        CUST(BLTSIZE) = (u16)((h << 6) | w);
    }
    wait_blit();
    CUST(DMACON) = 0x0400;
}

static inline void grease(const Canvas *c, u16 o, u8 m) {     // grey 6 = RED - 1: planes 1 and 2
    c->pl[0][o] &= (u8)~m; c->pl[1][o] |= m; c->pl[2][o] |= m;
}

static Dev d;
static u8 cur;
static u16 lx[2], ly[2];                // where each display buffer has a loupe drawn
// the display buffers start as copies of the clean sheet, made in the background (CPU): slot 0 is
// free after the title, slot 1 once the first print has gone (bar 28)
void sheet_copy(int i) {
    for (int k = 0; k < 3; k++) {
        const u32 *src = (const u32 *)(cv[3].pl[k] - 4);
        u32 *dst = (u32 *)(cv[i].pl[k] - 4);
        for (u16 n = 0; n < (CROWB * CROWS + 8) / 4; n++) dst[n] = src[n];
    }
}

void sheet_enter(void) {
    lx[0] = lx[1] = 0xffff; cur = 0; drawn = 0;
    d.ax = 0; d.ay = 0; d.bmode = B_GRAIN; d.four = 1; d.sprpal = spal;   // 4 planes: more bus for the blitter
    d.base = 255; d.grain = 44; d.film = 6; d.light = 256; d.red = RED;
    d.tone_r = 256; d.tone_g = 112; d.tone_b = 84;
}

// loupe waypoints (the blit is 96 pixels wide and must not reach the wrapped column, so x <= 240); (centre of the magnified area, in sheet coordinates) and arrival times in frames
// since bar 37
static const s16 wp[][3] = {
    { 236, 40, 0 }, { FX(0) + 40, FY(0) + 24, 160 }, { FX(1) + 36, FY(0) + 24, 300 },
    { 236, FY(1) + 24, 480 }, { FX(2) + 36, FY(1) + 24, 620 }, { 236, FY(2) + 24, 800 },
    { FX(1) + 36, FY(2) + 24, 960 }, { FX(1) + 36, FY(2) + 24, 2000 },
};

void sheet_frame(u16 t_) {
    (void)t_;
    s16 st = (s16)(song_pos() - 36 * BAR_FRAMES);
    u16 t = st < 0 ? 0 : (u16)st;
    // out of the grain over the first bar; dark for the enlarger over the last half bar
    d.t = ease(t, 0, 7);
    // the lights come on while it develops: from safelight red to the warm white of the paper
    u16 lo = ease(t, 24, 6);
    d.tone_g = (u16)(112 + (mulu16(lo, 128) >> 8)); d.tone_b = (u16)(84 + (mulu16(lo, 140) >> 8));
    d.base = (u8)(255 - (mulu16(ease(t, 11 * BAR_FRAMES + 40, 6), 255) >> 8));
    if (t >= 11 * BAR_FRAMES + 40) d.t = (u16)(256 - ease(t, 11 * BAR_FRAMES + 40, 6));
    // the grease circle around frame 10, bars 44-45
    if (t >= 8 * BAR_FRAMES)
        for (u16 n = 0; n < 8 && drawn < ncirc; n++, drawn++) {
            u16 x = circ[2 * drawn], y = circ[2 * drawn + 1];
            u16 o = (u16)mulu16(y, CROWB) + (x >> 3); u8 m = (u8)(0x80 >> (x & 7));
            grease(&cv[3], o, m);
            // not under a loupe: the back buffer's is redrawn from the clean sheet below, the
            // front buffer's gets the pixel when it is next redrawn
            for (u16 i = 0; i < 2; i++)
                if (lx[i] == 0xffff || x < lx[i] || x >= lx[i] + LD || y < ly[i] || y >= ly[i] + LD) grease(&cv[i], o, m);
        }
    // loupe position: eased between waypoints, from bar 37
    s16 lt = (s16)(t - BAR_FRAMES);
    u16 cx, cy;
    if (lt < 0) { cx = (u16)wp[0][0]; cy = (u16)wp[0][1]; }
    else {
        int i = 0;
        while (wp[i + 1][2] <= lt) i++;
        u16 span = (u16)(wp[i + 1][2] - wp[i][2]), k = (u16)(lt - wp[i][2]);
        u16 u = (u16)(((u32)k << 8) / span);
        u = (u16)(mulu16((u16)(mulu16(u, u) >> 8), (u16)(768 - 2 * u)) >> 8);
        cx = (u16)(wp[i][0] + (muls16((s16)(wp[i + 1][0] - wp[i][0]), (s16)u) >> 8));
        cy = (u16)(wp[i][1] + (muls16((s16)(wp[i + 1][1] - wp[i][1]), (s16)u) >> 8));
    }
    // draw into the back buffer: restore where it was drawn two frames ago, then the loupe
    const Canvas *b = &cv[cur];
    u16 x = (u16)(cx - LD / 2), y = (u16)(cy - LD / 2);
    if (t >= 16 && cx >= LD / 2 && cx <= 240 &&   // from the start, so it develops with the sheet
         cy >= LD / 2 && cy < 256 - LD / 2) {
        loupe(b, lx[cur], ly[cur], x, y, cx - 16, cy - 16);
        lx[cur] = x; ly[cur] = y;
    } else if (lx[cur] != 0xffff) { loupe(b, lx[cur], ly[cur], 0xffff, 0, 0, 0); lx[cur] = 0xffff; }
    // the ring sprites follow the loupe in the list shown next frame; their colours develop like the sheet
    if (lx[cur] != 0xffff) {
        u16 vs = 0x2c + y, ve = vs + LD;
        for (u16 j = 0; j < 4; j++) {
            u16 hs = 0x80 + 8 + x + 16 * j;
            sprd[cur][j][0] = (u16)(((vs & 0xff) << 8) | ((hs >> 1) & 0xff));
            sprd[cur][j][1] = (u16)(((ve & 0xff) << 8) | ((vs >> 8) << 2) | ((ve >> 8) << 1) | (hs & 1));
        }
        d.spr = sptr[cur];
    } else d.spr = 0;
    static const u16 ring_c[3] = { 0x433, 0xcbb, 0x100 };
    u16 pl = (u16)(mulu16(d.base, d.light) >> 8), vt = d.t;
    for (u16 i = 1; i < 4; i++) {
        u16 c = ring_c[i - 1], r = 0;
        for (u16 sh = 0; sh < 12; sh += 4) {
            u16 p = (u16)(mulu16(pl, sh == 8 ? d.tone_r : sh == 4 ? d.tone_g : d.tone_b) >> 12);
            if (p > 15) p = 15;
            u16 g = (u16)((c >> sh) & 15);
            r |= (u16)(((mulu16(g, vt) + mulu16(p, (u16)(256 - vt))) >> 8) << sh);
        }
        spal[i] = spal[i + 4] = r;
    }
    d.a = b;
    dev_frame(&d);
    cur ^= 1;
}
