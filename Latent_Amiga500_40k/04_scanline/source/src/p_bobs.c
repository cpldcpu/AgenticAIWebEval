// Part 5: unlimited bobs. Three screens that are never cleared; each frame the blitter draws one
// shaded ball per snake into the next screen in turn and that screen is shown. Every screen
// collects the balls of every third frame, so the viewer sees an endless chain of balls with only
// four blits a frame. Four snakes in mirror symmetry make a kaleidoscope; the downbeat of every
// fourth bar wipes the screens and changes path and palette.
#include "parts.h"

volatile u8 bobs_ready;
#define NP 3                        // planes, interleaved: one display row = NP * 40 bytes
#define BROW (NP * 40)
#define BS 32                       // ball size
#define SW 6                        // ball source row: 2 words + 1 for the shift

static u8 *scr[3], *ball, *mask;
static u16 *cop[3], *palp[3];        // copper lists and their COLOR1..7 moves

void bobs_alloc_late(void) {
    for (int i = 0; i < 3; i++) { scr[i] = chip(BROW * 256); cop[i] = chip(256 * 8 + 512); }
    ball = chip(BS * NP * SW);
    mask = chip(BS * NP * SW);
}

static u16 isqrt(u16 v) {
    u16 r = 0;
    while ((u16)((r + 1) * (r + 1)) <= v) r++;
    return r;
}

static const u16 pals[3][7] = {
    { 0x210, 0x430, 0x750, 0xa82, 0xcb4, 0xed8, 0xffe },   // gold
    { 0x113, 0x235, 0x358, 0x58b, 0x8be, 0xbdf, 0xfff },   // chrome
    { 0x203, 0x416, 0x729, 0xa4c, 0xd7e, 0xfaf, 0xfef },   // orchid
};

void bobs_precalc(void) {
    bobs_alloc_late();
    // shaded ball, lit from the upper left, colours 1..7
    for (u16 y = 0; y < BS; y++)
        for (u16 x = 0; x < BS; x++) {
            s16 X = (s16)(2 * x) - 31, Y = (s16)(2 * y) - 31;
            u16 r2 = (u16)(X * X + Y * Y);
            if (r2 >= 1024) continue;
            s16 nz = (s16)isqrt(1024 - r2);
            s16 v = (s16)(-3 * X - 4 * Y + 8 * nz);             // about -300..300
            u16 c = (u16)(1 + (v + 300) * 6 / 600);
            if (v > 255) c = 7;
            if (c < 1) c = 1; if (c > 7) c = 7;
            u8 bit = (u8)(0x80 >> (x & 7));
            for (int p = 0; p < NP; p++) {
                u16 o = (u16)((y * NP + p) * SW + (x >> 3));
                mask[o] |= bit;
                if (c & (1 << p)) ball[o] |= bit;
            }
        }
    for (int i = 0; i < 3; i++) {
        blit_clear(scr[i], 256 * NP, 20);
        u16 *p = cop[i];
        CMOVE(p, DIWSTRT, 0x2c81); CMOVE(p, DIWSTOP, 0x2cc1);
        CMOVE(p, DDFSTRT, 0x0038); CMOVE(p, DDFSTOP, 0x00d0);
        CMOVE(p, BPLCON0, 0x3200); CMOVE(p, BPLCON1, 0); CMOVE(p, BPLCON2, 0);
        CMOVE(p, BPL1MOD, BROW - 40); CMOVE(p, BPL2MOD, BROW - 40);
        p = cop_sprites(p, 0);
        for (int k = 0; k < NP; k++) CPTR(p, BPLPT(k), scr[i] + k * 40);
        palp[i] = p;
        for (int c = 1; c < 8; c++) CMOVE(p, COLOR(c), pals[0][c - 1]);
        for (u16 y = 0; y < 256; y++) {               // deep blue copper sky behind the balls
            u16 v = 0x2c + y;
            if (v == 0x100) CWAIT(p, 0xff, 0xde);
            CWAIT(p, v, 0x07);
            u16 k = y < 128 ? y >> 4 : (255 - y) >> 4;
            CMOVE(p, COLOR(0), (u16)((k >> 2) << 4 | k));
        }
        CEND(p);
    }
    wait_blit();
    bobs_ready = 1;
}

static u16 cur_pal, wipe;
static void set_pal(u16 n) {
    for (int i = 0; i < 3; i++)
        for (int c = 0; c < 7; c++) palp[i][c * 2 + 1] = pals[n][c];
}

u8 *bobs_screen(int i) { return scr[i]; }   // the tunnel draws into them after bar 60

void bobs_enter(void) { cur_pal = 0; wipe = 0; set_pal(0); }

// cookie-cut blit of the ball at (x, y) into an interleaved screen
static void bob(u8 *s, s16 x, s16 y) {
    if (x < 0 || x > 320 - BS || y < 0 || y > 256 - BS) return;
    u16 sh = (u16)(x & 15) << 12;
    u8 *d = s + y * BROW + ((x >> 4) << 1);
    wait_blit();
    CUST(BLTCON0) = sh | 0x0fca; CUST(BLTCON1) = sh;
    CUSTL(BLTAFWM) = 0xffff0000;
    CUST(BLTAMOD) = 0; CUST(BLTBMOD) = 0; CUST(BLTCMOD) = 40 - SW; CUST(BLTDMOD) = 40 - SW;
    CUSTL(BLTAPT) = (u32)mask; CUSTL(BLTBPT) = (u32)ball;
    CUSTL(BLTCPT) = (u32)d; CUSTL(BLTDPT) = (u32)d;
    CUST(BLTSIZE) = (u16)(((BS * NP) << 6) | (SW / 2));
}

// path frequencies per four-bar segment
static const u8 fx[3] = { 3, 5, 4 }, fy[3] = { 4, 3, 7 };

void bobs_frame(u16 t) {
    u16 bar = song_bar, seg = bar < 52 ? 0 : bar < 56 ? 1 : 2;
    if (seg != cur_pal) { cur_pal = seg; set_pal(seg); wipe = 3; }
    u16 i = t % 3;
    if (wipe) { wipe--; blit_clear(scr[i], 256 * NP, 20); }
    s16 x = 144 + (s16)(muls16(fsin((u16)(t * fx[seg])), 140) >> 15);
    s16 y = 112 + (s16)(muls16(fsin((u16)(t * fy[seg] + 256)), 108) >> 15);
    bob(scr[i], x, y);
    bob(scr[i], 288 - x, y);
    bob(scr[i], x, 224 - y);
    bob(scr[i], 288 - x, 224 - y);
    show(cop[i]);
}
