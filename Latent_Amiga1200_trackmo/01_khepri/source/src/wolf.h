// A maze with textured walls at one picture per field. Planes 1 3 5 hold the column of the texture and plane 7 the side: one line for the whole
// screen. Planes 2 4 6 hold the row, Gray coded, 0 outside of the wall: the CPU sets a point where a row ends, and one blit adds them up downwards.
// Only the upper half is drawn. The Copper reads it backwards for the lower one, and BPLCON4 turns bit 7 over: other rows, a floor for the ceiling.
#include "wolf_data.h"
#define HALF 116
#define VROW 120                                             // three planes of 40 bytes
#define HMAX 1024
static u16 *l_wolf[4]; static u8 *vbuf[4], *ubuf[4]; static u16 (*ends)[8]; static u32 column_bits[256];      // of a byte: bit 7 the side, bits 1-3 the texture's column
void wall_rows(u8 *to, const u16 *ends, s32 h, s32 dh, u32 bit, u32 n); void wall_places(u8 *to, u8 *end, s32 d, s32 o, s32 de4, s32 oe4, s32 dist, u32 org, u32 side); void wall_planes(u8 *to, const u8 *columns, const u32 *bits);
static void make_wolf(void) {
    static const u8 plane[7] = { 0, 1, 0, 2, 0, 1, 0 };      // the bit that changes between Gray codes k and k + 1
    for (u16 h = 0; h < HMAX; h++) for (u16 k = 0; k < 7; k++) {          // half a wall is h / 2 lines high, 7 rows: row k begins at 7 - k sevenths
        s16 y = HALF - (h * (7 - k) + 7) / 14; if (y < 0) y = 0; ends[h][k] = y * VROW + plane[k] * 40; }      // rows that begin above the screen: all in line 0
    for (u16 i = 0; i < 256; i++) column_bits[i] = (u32)(i >> 1 & 1) << 24 | (u32)(i >> 2 & 1) << 16 | (i >> 3 & 1) << 8 | i >> 7;
    for (u16 k = 0; k < 4; k++) {
        q = l_wolf[k]; head(0, 3); q -= 2; PUT(BPLCON0, 0x7201); colours(pal_wolf); pointers(); { u16 *h = l_wolf[k] + HEAD; h[9] = 0x38; h[11] = 0xa0; h[15] = -40; h[17] = 80; }
        // Eight colours change in a line: those of side 0 and of side 1 in turn. It begins behind the right edge and ends before the left one: 17 moves
        // when the upper halves change too, so the line before has chosen the bank already.
        u16 was[2] = { 0xffff, 0xffff }, *choose = 0; PUT(BPLCON3, 0); choose = q - 1;
        for (u16 y = 0; y < LINES; y++) {
            u16 low = y >= HALF, at = low ? (y - HALF) * 2 : (HALF - 1 - y) * 2, hi = (low ? floor_c : ceil_c)[at], lo = (low ? floor_c : ceil_c)[at + 1], bank = (y & 1 ? 2 : 0) + (low ? 4 : 0); static const u8 reg[8] = { 0, 1, 4, 5, 16, 17, 20, 21 };
            u16 b3 = bank << 13 | 0xc20, both = hi != was[y & 1] || y == HALF || y == HALF + 1; *choose = both ? b3 : b3 | 0x200; was[y & 1] = hi;
            PUT(((TOP - 1 + y) & 255) << 8 | 0xe1, 0xfffe); if (y == HALF) PUT(BPLCON4, 0x8000);
            if (both) { for (u16 i = 0; i < 8; i++) PUT(COLOR(reg[i]), hi); PUT(BPLCON3, b3 | 0x200); }
            for (u16 i = 0; i < 8; i++) PUT(COLOR(reg[i]), lo);
            PUT(BPLCON3, 0); choose = q - 1;
            if (y == HALF - 1) PUT(BPL2MOD, -40); if (y == HALF) PUT(BPL2MOD, -160);
        }
        PUT(0xffff, 0xfffe);
    }
}
static const u16 *path;
static struct { u16 px, py; s16 dx0, dy0, ex, ey; } V __attribute__((aligned(4)));
#define px V.px
#define py V.py
#define dx0 V.dx0
#define dy0 V.dy0
#define ex V.ex
#define ey V.ey
//              // position 4.12; direction of column 0 and its step, 2.14
static u8 row_c[320 + 8] __attribute__((aligned(4)));
// columns a..b - 1 of one wall: 1 / depth is linear, and so is (place on the wall) / depth
static void rows(u8 *v, u16 a, u16 n, s32 h, s32 dh) { if (n) wall_rows(v + (a >> 3), (u16 *)ends, h, dh, 0x80 >> (a & 7), n); }
#define TOO_HIGH ((s32)(HMAX - 1) << 16)
static void wall(u16 a, u16 b, u16 id, u8 *v) {
    s16 dist = ((id & 255) << 12) - (id >> 8 ? py : px), d0 = id >> 8 ? dy0 : dx0, de = id >> 8 ? ey : ex, o0 = id >> 8 ? dx0 : dy0, oe = id >> 8 ? ex : ey; u16 org = id >> 8 ? px : py, side = id >> 8 ? 0x8000 : 0, n = b - a;
    if (dist < 0) { dist = -dist; d0 = -d0; de = -de; } if (dist < 64) dist = 64;
    // depth = dist / d; height = 280 * d / dist; place = org + o * dist / d
    s32 d = ((s32)d0 << 6) + muls16(de, a), o = ((s32)o0 << 6) + muls16(oe, a), hk = 280L * 4096 * 4 / dist, h = (d >> 6) * hk, dh = (de * hk) >> 6, last = h + dh * (n - 1);
    if (h < 0) h = 0; if (last < 0) dh = 0;
    if (h > TOO_HIGH) { u16 m = last > TOO_HIGH ? n : (h - TOO_HIGH) / -dh + 1; rows(v, a, m, TOO_HIGH << 4, 0); rows(v, a + m, n - m, (h + dh * m) << 4, dh << 4); }
    else if (last > TOO_HIGH) { u16 m = (TOO_HIGH - h) / dh + 1; rows(v, a, m, h << 4, dh << 4); rows(v, a + m, n - m, TOO_HIGH << 4, 0); }
    else rows(v, a, n, h << 4, dh << 4);
    wall_places(row_c + a, row_c + b, d, o, (s32)de * 4, (s32)oe * 4, dist, org, side + 0x4000);
}
static const u16 *seen_at(const u16 *all, u16 t) {           // the walls picture t sees: worked out before, as the way is known
    static const u16 *w, *was; static u16 at; if (all != was || t < at) { w = was = all; at = 0; } while (at < t) { while (!(*w++ & 0x8000)) { } at++; } return w;
}
static void look(u16 t, s16 *cs, s16 *sn) {
    const u16 *w = path + mulu16(t, 3); px = w[0]; py = w[1]; u16 an = w[2] >> 6; s16 c = COS(an), s = SIN(an); *cs = c; *sn = s;
    dx0 = c + mulq(s, 10900); dy0 = s - mulq(c, 10900); ex = -mulq(s, 4360); ey = mulq(c, 4360);      // the view: 2 * 0.665 wide; steps in 1/64
}
#define WBUFS 4
static s16 wcleared = -1; static u8 wclearing[WBUFS];         // the buffer of the next picture is emptied while this one is drawn
static void wclear(s16 n) { if (wcleared >= n && n) return; wcleared = n; u16 k = n % WBUFS; wclearing[k] = bqin; blit(0x0100, 0, 0, 0, vbuf[k], 0, 0, 0, HALF * 3, 20); }
static u16 *draw_maze1(u16 t, u16 k) {
    path = path1;
    u8 *v = vbuf[k]; P(4) wclear(t); if ((s16)(drawn + 2) <= (s16)clock50 + WBUFS - 1) wclear(t + 1); s16 c, s; look(t, &c, &s); P(9) while (!passed(wclearing[k])) { } P(8)
    for (const u16 *z = seen_at(seen1, t); ; z++) { u16 a = *z, last = a & 0x8000; wall(a >> 5 & 511, last ? 320 : z[1] >> 5 & 511, (a & 15) | (a & 16) << 4, v); if (last) break; }
    P(6) blit(0x0d3c, 0, v, v + VROW, v + VROW, 0, 0, 0, (HALF - 1) * 3, 20); wall_planes(ubuf[k], row_c, column_bits); P(7) dbg.pics++; u16 *l = l_wolf[k];
    for (u16 i = 0; i < 4; i++) aim(l, i * 2, ubuf[k] + i * 40); for (u16 i = 0; i < 3; i++) aim(l, i * 2 + 1, v + i * 40); return l;
}
