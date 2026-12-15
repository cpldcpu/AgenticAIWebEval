// Part 2, bars 8-20: negatives on the light table. The title from part 1 sits on the strip's black
// leader at the same place, so the cut is the light table switching on under it. The strip glides
// left past three negatives and stops on the crane; a grease-pencil circle draws itself around it,
// the negative turns positive and the light swells to white, which is where the tray starts.
// 4 planes: 0 light table (copper gradient through the sprocket holes), 1 film base, 3 leader and
// edge lettering, 4 grease red, 8-15 the pictures' 8 greys, shown as a negative.
#include "parts.h"
#include "art.h"

volatile u8 strip_ready;
#define SW 896                          // strip bitmap width
#define SRB (SW / 8)                    // 112 bytes a row
#define SH 148                          // strip height: 26 rebate, 96 picture, 26 rebate
#define SY 54                           // first screen line of the strip
#define LEADER 320
#define PITCH 160                       // frame pitch: 144 picture + 16 between frames
#define CRANE_X (LEADER + 2 * PITCH + 8)
#define STOP (CRANE_X + TW / 2 - 160)   // scroll that centres the crane frame
#define TX 8                            // the developing engine shows its canvas 8 pixels right

static u8 *pl[4];
static u16 *cop, *v_bpl, *v_con1, *v_col;
static u16 *circ, ncirc, cstep;         // circle pixels (x, y pairs) in drawing order
static u16 negc[8], posc[8];

static void put(u16 x, u16 y, u8 idx) {
    u16 o = (u16)mulu16(y, SRB) + (x >> 3);
    u8 m = (u8)(0x80 >> (x & 7));
    for (int k = 0; k < 4; k++) { if (idx & (1 << k)) pl[k][o] |= m; else pl[k][o] &= (u8)~m; }
}
static void fill(u16 x0, u16 y0, u16 w, u16 h, u8 idx) {
    u8 m[4];
    for (int k = 0; k < 4; k++) m[k] = (idx & (1 << k)) ? 0xff : 0;
    if (!(x0 & 7) && !(w & 7)) {
        for (u16 y = y0; y < y0 + h; y++)
            for (int k = 0; k < 4; k++) { u8 *d = pl[k] + mulu16(y, SRB) + (x0 >> 3); for (u16 i = 0; i < (w >> 3); i++) d[i] = m[k]; }
        return;
    }
    for (u16 y = y0; y < y0 + h; y++) for (u16 x = x0; x < x0 + w; x++) put(x, y, idx);
}
// 3-plane picture into planes 0-2 with plane 3 set (indices 8..15); invert: stored as 7 - grey
static void picture(const u8 *src, u16 w, u16 h, u16 x, u16 y, u8 invert) {
    u16 wb = w >> 3, ps = (u16)mulu16(wb, h);
    for (u16 r = 0; r < h; r++) {
        u16 o = (u16)mulu16(y + r, SRB) + (x >> 3), so = (u16)mulu16(r, wb);
        for (u16 i = 0; i < wb; i++) {
            for (int k = 0; k < 3; k++) { u8 v = src[so + i + (k ? (k == 1 ? ps : 2 * ps) : 0)]; pl[k][o + i] = invert ? (u8)~v : v; }
            pl[3][o + i] = 0xff;
        }
    }
}
// antialiased text as colour indices: idx[cov] for coverage 1..3
static const u8 *tidx;
static void idx_px(u16 x, u16 y, u8 cov) { put(x, y, tidx[cov]); }
static void text_idx(u16 x, u16 y, const char *s, const u8 *idx) { tidx = idx; text_render(x, y, s, 0, idx_px); }
static const u8 ON_BASE[4] = { 1, 5, 6, 3 };          // dark lettering on the orange film base
static const u8 ON_LEADER[4] = { 15, 13, 12, 10 };    // grey 5 on the black leader, as negatives

static u8 angle64(s16 dx, s16 dy) {    // 0..63 clockwise from the top
    u16 ax = (u16)(dx < 0 ? -dx : dx), ay = (u16)(dy < 0 ? -dy : dy);
    u16 a = ax > ay ? (u16)(16 - ((ay << 3) / (ax + 1))) : (u16)((ax << 3) / (ay + 1));   // 0..16 in the quadrant
    if (dx >= 0 && dy < 0) return (u8)(a & 63);
    if (dx >= 0) return (u8)(32 - a);
    if (dy >= 0) return (u8)(32 + a);
    return (u8)((64 - a) & 63);
}

// the grease circle's pixels sorted by angle (counting sort), so it draws as one stroke; half: every
// second pixel of every second row (a half-size circle). Returns the count; *out holds x, y pairs.
u16 circle_sorted(u16 cx0, u16 cy0, u8 half, u16 **out) {
    u16 cnt[65], n = 0, st = half ? 2 : 1;
    u16 *circ = 0;
    u8 *bang = slow((MARK_CIRCLE_W / 4) * (MARK_CIRCLE_H / 4 + 1));
    for (u16 i = 0; i < (MARK_CIRCLE_W / 4) * (MARK_CIRCLE_H / 4 + 1); i++) bang[i] = 0xff;
    for (int i = 0; i < 65; i++) cnt[i] = 0;
    for (int pass = 0; pass < 2; pass++) {
        if (pass) {
            for (int i = 0; i < 64; i++) { u16 c = cnt[i]; cnt[i] = n; n += c; }
            circ = slow(4UL * n + 8);
        }
        for (u16 y = 0; y < MARK_CIRCLE_H; y += st)
            for (u16 x = 0; x < MARK_CIRCLE_W; x += st) {
                if (!(mark_circle[mulu16(y, MARK_CIRCLE_W / 8) + (x >> 3)] & (0x80 >> (x & 7)))) continue;
                // the angle of the 4x4 block's centre (one division per block, not per pixel)
                u16 bi = (u16)(mulu16(y >> 2, MARK_CIRCLE_W / 4) + (x >> 2));
                if (bang[bi] == 0xff) bang[bi] = (u8)((angle64((s16)((x | 2) - MARK_CIRCLE_W / 2), (s16)((y | 2) - MARK_CIRCLE_H / 2)) + 4) & 63);
                u8 a = bang[bi];
                if (!pass) cnt[a]++;
                else { u16 i = cnt[a]++; circ[2 * i] = (u16)(cx0 + x / st); circ[2 * i + 1] = (u16)(cy0 + y / st); }
            }
    }
    *out = circ;
    return n;
}

void strip_precalc(void) {
    for (int k = 0; k < 4; k++) pl[k] = (u8 *)chip((u32)SRB * SH + 8) + 4;
    fill(0, 0, SW, SH, 1);                                   // film base
    fill(0, 26, LEADER, 96, 3);                              // black leader
    for (u16 x = 8; x + 8 < SW; x += 16) { fill(x, 3, 8, 10, 0); fill(x, SH - 13, 8, 10, 0); }
    // the title exactly where part 1 left it; stored inverted, so the negative palette shows it positive
    picture(logo_developer, LOGO_DEVELOPER_W, LOGO_DEVELOPER_H, (320 - LOGO_DEVELOPER_W) / 2 + TX, 110 - SY, 1);
    const char *sub = "A 40K INTRO FOR THE AMIGA 500";
    text_idx((u16)((320 - text_width(sub, 0)) / 2 + TX), 156 - SY, sub, ON_LEADER);   // grey 5 as a negative
    // three negatives: stairs, street, crane, with frame numbers and edge lettering
    static const char *const num[3] = { "10", "11", "12" };
    for (int f = 0; f < 3; f++) {
        u16 x = LEADER + (u16)mulu16((u16)f, PITCH) + 8;
        picture(thumb[2 - f], TW, TH, x, 26, 0);
        text_idx(x + 2, SH - 25, num[f], ON_BASE);
        text_idx(x + 64, SH - 25, "LATENT 400", ON_BASE);
    }
    for (u16 x = 40; x < SW - 140; x += 180) text_idx(x, 14, "LATENT SAFETY FILM", ON_BASE);
    // grease circle around the crane frame, drawn as one stroke
    ncirc = circle_sorted((u16)(CRANE_X + TW / 2 - MARK_CIRCLE_W / 2), (u16)(SH / 2 - MARK_CIRCLE_H / 2), 0, &circ);
    cstep = (u16)(ncirc / 200 + 1);                          // drawn in 200 frames
    // negative: dense where bright, through the orange mask; positive: neutral grey
    for (u16 g = 0; g < 8; g++) {
        u16 ln = (u16)(15 - (u16)mulu16(g, 15) / 7);
        negc[g] = (u16)((((u16)mulu16(ln, 13) / 15) << 8) | (((u16)mulu16(ln, 8) / 15) << 4) | ((u16)mulu16(ln, 4) / 15));
        u16 lp = (u16)mulu16(g, 15) / 7;
        posc[g] = (u16)((lp << 8) | (lp << 4) | lp);
    }
    // copper: header, 4 plane pointers, BPLCON1, 16 colours, then per line WAIT + COLOR0 (+ BPLCON0
    // at the strip's first and last line)
    u16 *p = cop = chip(1024 + 256 * 12);
    CMOVE(p, DIWSTRT, 0x2c81); CMOVE(p, DIWSTOP, 0x2cc1);
    CMOVE(p, DDFSTRT, 0x0030); CMOVE(p, DDFSTOP, 0x00d0);
    CMOVE(p, BPLCON0, 0x0200); CMOVE(p, BPLCON2, 0x0024);
    CMOVE(p, BPL1MOD, SRB - 42); CMOVE(p, BPL2MOD, SRB - 42);
    p = cop_sprites(p, 0);
    v_bpl = p + 1;
    for (int k = 0; k < 4; k++) CPTR(p, BPLPT(k), pl[k]);
    v_con1 = p + 1; CMOVE(p, BPLCON1, 0);
    v_col = p + 1;
    for (int c = 0; c < 16; c++) CMOVE(p, COLOR(c), 0);
    for (u16 y = 0; y < 256; y++) {
        CWAIT(p, 0x2c + y, 0x07);
        s16 dy = (s16)(y - 128); if (dy < 0) dy = -dy;     // the light table, brightest in the middle
        u16 l = (u16)(15 - (dy >> 4)), lb = (u16)(l < 15 ? l + 1 : 15);
        CMOVE(p, COLOR(0), (u16)(((l - 1) << 8) | (l << 4) | lb));
        if (y == SY) CMOVE(p, BPLCON0, 0x4200);
        if (y == SY + SH) CMOVE(p, BPLCON0, 0x0200);
        if (y == 0xff - 0x2c) CWAIT(p, 0xff, 0xde);
    }
    CEND(p);
    strip_ready = 1;
}

static u16 drawn;
void strip_enter(void) { drawn = 0; }

static u16 mix(u16 c0, u16 c1, u16 t) {            // 12-bit colours, t 0..256
    u16 r = 0;
    for (int s = 8; s >= 0; s -= 4) {
        s16 a = (s16)((c0 >> s) & 15), b = (s16)((c1 >> s) & 15);
        r |= (u16)((a + (muls16((s16)(b - a), (s16)t) >> 8)) << s);
    }
    return r;
}

void strip_frame(u16 t_) {
    (void)t_;
    s16 st = (s16)(song_pos() - 8 * BAR_FRAMES);      // frames since bar 8 (song time, not part time)
    u16 t = st < 0 ? 0 : (u16)st;
    // scroll: still for half a bar, then a smoothstep glide to STOP over 7 bars (784 frames)
    u16 e = t < 56 ? 0 : (u16)(t - 56);
    u16 u = e >= 784 ? 256 : (u16)(mulu16(e, 334) >> 10);
    u16 s = (u16)(mulu16((u16)(mulu16(u, u) >> 8), (u16)(768 - 2 * u)) >> 8);
    u16 sx = (u16)(mulu16(s, STOP) >> 8);
    u16 d = (u16)(16 - (sx & 15)) & 15;
    s16 w = (s16)((s16)(sx + d - 16) >> 4);
    for (int k = 0; k < 4; k++) {
        u32 a = (u32)pl[k] + (u32)(s32)(w * 2);
        v_bpl[k * 4] = (u16)(a >> 16); v_bpl[k * 4 + 2] = (u16)a;
    }
    *v_con1 = (u16)(d | (d << 4));
    // the grease circle draws itself as the scroll settles (bar 15.5)
    if (t >= 840)
        for (u16 n = 0; n < cstep && drawn < ncirc; n++, drawn++) put(circ[2 * drawn], circ[2 * drawn + 1], 4);
    // palette: the light table switches on; negative -> positive from bar 18; to paper white at 19
    u16 in = ease(t, 0, 3);
    u16 pos = ease(t, 10 * BAR_FRAMES, 6);
    u16 wht = ease(t, 11 * BAR_FRAMES, 6);
    static const u16 base[7] = { 0, 0xc73, 0, 0x110, 0xd21, 0x852, 0x431 };    // 5, 6: lettering edges
    for (int c = 1; c < 7; c++) v_col[c * 2] = mix(c == 3 ? base[3] : mix(0, base[c], in), 0xfed, wht);
    for (int g = 0; g < 8; g++) v_col[(8 + g) * 2] = mix(mix(negc[g], posc[g], pos), 0xfed, wht);
    show(cop);
}
