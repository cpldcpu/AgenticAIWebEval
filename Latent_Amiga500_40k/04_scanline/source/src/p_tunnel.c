// Part 6: the breakdown. A hyperspace dot tunnel: 16 rings of 32 or 64 dots fly at the viewer
// down a winding tube. Four bitplanes hold the last four frames: each frame the CPU plots the new
// frame into the plane the blitter cleared during the last one (dots.asm) while the blitter clears
// the next, and the palette rotates so
// the newest plane is bright and older ones fade: every dot drags a trail of speed lines.
// Ring points come from a table per depth level; a dot is an add, a lookup and a bset.
#include "parts.h"

volatile u8 tunnel_ready;
u8 *bobs_screen(int i);
#define NR 16                       // rings, 6 depth levels apart
#define ND 64                       // dots per ring (dots.asm wraps at 64)
#define ZL 96                       // depth levels
#define PL (40 * 256)
typedef struct { const s16 *pts; const u16 *ytab; u8 *pa, *pb; s16 cx, cy; u16 rot, n, wide; } DArgs;
void dots(const DArgs *d);

static s16 circ[ZL][ND][2];
static u16 ytab[256];
static u16 *cop, *palp;
static u8 *plane[4];
static u16 pal[4][16];                 // per rotation: colour by the age of the newest plane set

void tunnel_precalc(void) {
    for (u16 d = 0; d < ZL; d++) {
        u16 z = 20 + d * 4, r = (u16)(2800 / z);
        for (u16 k = 0; k < ND; k++) {
            u16 a = (u16)(k * (1024 / ND));
            circ[d][k][0] = (s16)(muls16(fcos(a), r) >> 15);
            circ[d][k][1] = (s16)(muls16(fsin(a), r) >> 15);
        }
    }
    for (u16 y = 0; y < 256; y++) ytab[y] = y * 40;
    u8 *b0 = bobs_screen(0), *b1 = bobs_screen(1);
    plane[0] = b0; plane[1] = b0 + PL; plane[2] = b0 + 2 * PL; plane[3] = b1;
    static const u16 age[4] = { 0xeff, 0x6bf, 0x36a, 0x124 };
    for (u16 r = 0; r < 4; r++)                       // rotation r: plane r is the newest
        for (u16 i = 1; i < 16; i++) {
            u16 a = 0;
            while (!(i & (1 << ((r - a) & 3)))) a++;
            pal[r][i] = age[a];
        }
    cop = chip(512);
    u16 *p = cop;
    CMOVE(p, DIWSTRT, 0x2c81); CMOVE(p, DIWSTOP, 0x2cc1);
    CMOVE(p, DDFSTRT, 0x0038); CMOVE(p, DDFSTOP, 0x00d0);
    CMOVE(p, BPLCON0, 0x4200); CMOVE(p, BPLCON1, 0); CMOVE(p, BPLCON2, 0);
    CMOVE(p, BPL1MOD, 0); CMOVE(p, BPL2MOD, 0);
    p = cop_sprites(p, 0);
    for (int k = 0; k < 4; k++) CPTR(p, BPLPT(k), plane[k]);
    CMOVE(p, COLOR(0), 0x001);
    palp = p;
    for (int c = 1; c < 16; c++) CMOVE(p, COLOR(c), 0);
    CEND(p);
    tunnel_ready = 1;
}

static u16 ph;
void tunnel_enter(void) {
    ph = 0;
    for (int k = 0; k < 4; k++) blit_clear(plane[k], 256, 20);
}

void tunnel_frame(u16 t) {
    u16 k = t & 3;
    u8 *pk = plane[k];
    wait_blit();                                      // plane k was cleared during the last frame
    blit_clear(plane[(k + 1) & 3], 256, 20);         // the oldest plane, for the next frame
    for (int c = 1; c < 16; c++) palp[(c - 1) * 2 + 1] = pal[k][c];
    show(cop);
    u8 tr = chan_trig[0];
    u16 speed = (tr == I_SNARE || tr == I_SH) ? 200 : 96;
    ph = (u16)(ph + 6 * 256 - speed) % (6 * 256);    // ring spacing: 6 depth levels (8.8)
    DArgs a = { 0, ytab, pk, pk, 0, 0, 0, ND, 0 };
    for (u16 r = 0; r < NR; r++) {
        u16 d = (u16)((u32)(r * 1536 + ph) >> 8);     // 0..95, 0 = nearest
        // the tube bends away from the viewer: far rings are displaced more
        s16 cx = 160 + (s16)(muls16(fsin((u16)(t * 4 + d * 8)), (s16)(d + d / 4)) >> 15);
        s16 cy = 128 + (s16)(muls16(fcos((u16)(t * 3 + d * 6)), (s16)(d - d / 4)) >> 15);
        a.pts = &circ[d][0][0]; a.cx = cx; a.cy = cy;
        a.rot = (u16)(((t * 3) >> 2) + r * 3);
        a.wide = d < 6;
        a.n = a.wide ? ND : ND / 2;                   // the narrow path plots every second point
        dots(&a);
    }
}
