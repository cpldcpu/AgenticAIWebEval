// Part 4: two zone plates. One 640x512 2-plane bitmap of rings whose index is d^2 >> 11 (they get
// finer outwards); the odd planes show it at plate A's offset, the even planes at plate B's, each
// with its own fine scroll in BPLCON1. The 16 colours map each pair of ring indices (a, b):
// brightness from (a - b) gives the straight moire fringes of two zone plates, hue from (a + b)
// gives the rings around their midpoint. Palette cycling moves both. CPU per frame: a few words.
#include "parts.h"

volatile u8 moire_ready;
#define MB 80                       // bytes per bitmap row (640 px)
#define MH 512
#define ZS 13                       // ring index = D >> ZS with D = (2dx+1)^2 + (2dy+1)^2

static u8 *zp[2];
static u16 *cop[2], *slot[2];
static u8 buf;

void moire_alloc(void) {
    for (int i = 0; i < 2; i++) { zp[i] = chip(MB * MH + 4); cop[i] = chip(512); }
    zp[0] += 2; zp[1] += 2;           // the hidden left word may be fetched from just before
}

void moire_precalc(void) {
    u8 rev[256];
    for (u16 i = 0; i < 256; i++) {
        u8 r = 0;
        for (int k = 0; k < 8; k++) if (i & (1 << k)) r |= (u8)(0x80 >> k);
        rev[i] = r;
    }
    // top right quadrant, then mirrored left and down
    for (u16 y = 0; y < MH / 2; y++) {
        u32 Y = 2 * (MH / 2 - 1 - y) + 1, D = Y * Y + 1, X = 1;   // D = X^2 + Y^2 at X = 1
        u8 *r0 = zp[0] + y * MB + MB / 2, *r1 = zp[1] + y * MB + MB / 2;
        for (u16 bx = 0; bx < MB / 2; bx++) {
            u8 b0 = 0, b1 = 0;
            for (int k = 0; k < 8; k++) {
                u16 v = (u16)(D >> ZS);
                b0 = (u8)((b0 << 1) | (v & 1)); b1 = (u8)((b1 << 1) | ((v >> 1) & 1));
                D += 4 * X + 4; X += 2;
            }
            r0[bx] = b0; r1[bx] = b1;
        }
        for (u16 bx = 0; bx < MB / 2; bx++) { r0[-1 - bx] = rev[r0[bx]]; r1[-1 - bx] = rev[r1[bx]]; }
    }
    for (int p = 0; p < 2; p++)
        for (u16 y = 0; y < MH / 2; y++) {
            u32 *s = (u32 *)(zp[p] + y * MB), *d = (u32 *)(zp[p] + (MH - 1 - y) * MB);
            for (int k = 0; k < MB / 4; k++) d[k] = s[k];
        }
    for (int i = 0; i < 2; i++) {
        u16 *p = cop[i];
        CMOVE(p, DIWSTRT, 0x2c81); CMOVE(p, DIWSTOP, 0x2cc1);
        CMOVE(p, DDFSTRT, 0x0030); CMOVE(p, DDFSTOP, 0x00d0);
        CMOVE(p, BPLCON0, 0x4200); CMOVE(p, BPLCON2, 0);
        CMOVE(p, BPL1MOD, MB - 42); CMOVE(p, BPL2MOD, MB - 42);
        p = cop_sprites(p, 0);
        slot[i] = p;
        CMOVE(p, BPLCON1, 0);
        for (int k = 0; k < 4; k++) CPTR(p, BPLPT(k), zp[0]);
        for (int c = 0; c < 16; c++) CMOVE(p, COLOR(c), 0);
        CEND(p);
    }
    moire_ready = 1;
}

static u16 p1, p2, flash, t0;
void moire_enter(void) { p1 = p2 = 0; flash = 0; t0 = 0; }

// plate centre (screen x, y) -> plane offset and scroll delay
static u32 plate(s16 cx, s16 cy, u16 *delay) {
    s16 ox = 320 - cx, oy = MH / 2 - cy;
    if (ox < 0) ox = 0; if (ox > 320) ox = 320;
    if (oy < 0) oy = 0; if (oy > MH - 256) oy = MH - 256;
    u16 d = (u16)(16 - (ox & 15)) & 15;
    s16 w = (s16)(ox + d - 16) >> 4;
    *delay = d;
    return (u32)((s32)oy * MB + w * 2);
}

// hue sets per section: the colour of the ring sum (a + b) & 3
static const u16 hues[3][4] = {
    { 0x0af, 0x26f, 0x0fd, 0x48f },       // ice
    { 0xf60, 0xfc2, 0xf24, 0xfa0 },       // fire
    { 0xc4f, 0xf4b, 0x86f, 0xf8d },       // violet
};
static const u8 level[4] = { 2, 6, 15, 6 };      // brightness of the fringe (a - b) & 3

void moire_frame(u16 t) {
    u8 tr = chan_trig[0];
    if (tr == I_KICK || tr == I_KH || tr == I_CRASH) flash = 5;
    u16 bar = song_bar, sec = bar < 40 ? 0 : bar < 44 ? 1 : 2;
    // plates orbit on two Lissajous paths; the stabs (channel 1) kick them apart
    s16 ax = 160 + (s16)(muls16(fsin((u16)(t * 3)), 120) >> 15);
    s16 ay = 128 + (s16)(muls16(fcos((u16)(t * 2)), 90) >> 15);
    s16 bx = 160 + (s16)(muls16(fsin((u16)(t * 2 + 400)), 130) >> 15);
    s16 by = 128 + (s16)(muls16(fsin((u16)(t * 5 + 100)), 80) >> 15);
    u16 da, db;
    u32 oa = plate(ax, ay, &da), ob = plate(bx, by, &db);
    if ((t & 3) == 0) p1++;
    if ((t % 3) == 0) p2--;
    u16 *p = slot[buf];
    p[1] = (u16)(da | (db << 4));
    u32 pt[4] = { (u32)zp[0] + oa, (u32)zp[0] + ob, (u32)zp[1] + oa, (u32)zp[1] + ob };
    for (int k = 0; k < 4; k++) { p[3 + k * 4] = (u16)(pt[k] >> 16); p[5 + k * 4] = (u16)pt[k]; }
    u16 *c = p + 19;
    u16 boost = flash > 2 ? 4 : flash ? 2 : 0;
    u16 fade = t0 < 96 ? 4 + t0 / 8 : 16;            // in from a quarter over the first bar
    if (t0 < 96) t0++;
    for (u16 i = 0; i < 16; i++, c += 2) {
        u16 a = (i & 1) | ((i >> 1) & 2), b = ((i >> 1) & 1) | ((i >> 2) & 2);
        u16 L = level[(a - b + p1) & 3] + boost; if (L > 15) L = 15;
        L = (u16)((L * fade + 8) >> 4);
        u16 h = hues[sec][(a + b + p2) & 3];
        u16 r = (u16)(((h >> 8) * L + 7) / 15), g = (u16)((((h >> 4) & 15) * L + 7) / 15), bb = (u16)(((h & 15) * L + 7) / 15);
        *c = i ? (u16)((r << 8) | (g << 4) | bb) : 0;   // colour 0 is also the border: keep it black
    }
    if (flash) flash--;
    show(cop[buf]);
    buf ^= 1;
}
