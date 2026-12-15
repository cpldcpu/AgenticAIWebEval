// Part 2: two twisters braided around each other. One set of pre-rendered strips (a quarter turn of
// a flat-shaded square prism in 64 angles, 3 bitplanes, two texture bands); each twister is a
// dual-playfield playfield whose plane pointers the copper sets per line (angle), with BPLCON1
// shifting it sideways and BPLCON2 swapping which one is in front where they cross.
// The per-line copper values of a 2048-line braid are computed once; each frame the blitter copies
// a 256-line window of them into the copper list (column blits), so the CPU does nothing per line:
// six lowres planes leave the 68000 only half of the bus during the display.
#include "parts.h"

volatile u8 twister_ready;
#define ANG 64                           // a quarter turn: a flat-shaded square repeats every 90 degrees
#define SW 80                            // strip line bytes (640 px), twister centred at 320
#define BANDS 2
static u8 *strips;                       // [band][angle][plane][SW]
#define STRIP(b, a, p) (strips + ((((u32)(b) * ANG + (a)) * 3 + (p)) * SW))
static u16 *cop[2];
static u16 *slot[2];                     // first per-line data word
static u16 soff[BANDS][ANG];               // strip offsets from the base, per band and angle
#define LW 20                            // words per line: WAIT + 9 MOVEs

static void setpx(u8 *row, int x, u8 c) {
    for (int p = 0; p < 3; p++) {
        u8 *b = row + p * SW + (x >> 3);
        if (c & (1 << p)) *b |= 0x80 >> (x & 7); else *b &= ~(0x80 >> (x & 7));
    }
}

void twister_alloc2(void);
static void pattern(void);
void twister_alloc(void) {
    twister_alloc2();
    u32 n = (u32)BANDS * ANG * 3 * SW;
    strips = chip(n);
    if (((u32)strips ^ ((u32)strips + n - 1)) >> 16) strips = chip(n);   // keep it in one 64K page
    for (int i = 0; i < 2; i++) cop[i] = chip(256 * LW * 2 + 512);
}

void twister_precalc(void) {
    // square prism, side 60 px: four vertices at radius 42 around the axis
    for (int a = 0; a < ANG; a++) {
        s16 vx[5];
        for (int k = 0; k < 5; k++) vx[k] = (s16)(muls16(fcos((u16)(a * 4 + 128 + k * 256)), 42) >> 15);
        for (int band = 0; band < BANDS; band++) {
            u8 *row = STRIP(band, a, 0);
            for (int k = 0; k < 4; k++) {
                s16 x0 = vx[k], x1 = vx[k + 1];
                if (x1 <= x0) continue;                       // back face
                s16 w = x1 - x0;                              // face width ~ brightness
                u8 c = (u8)(1 + (w * 5) / 60) + band;
                if (c > 7) c = 7;
                for (s16 x = x0; x < x1; x++) setpx(row, 320 + x, (x == x0) ? 1 : c);
            }
        }
    }
    for (int i = 0; i < 2; i++) {
        u16 *p = cop[i];
        CMOVE(p, DIWSTRT, 0x2c81); CMOVE(p, DIWSTOP, 0x2cc1);
        CMOVE(p, DDFSTRT, 0x0030); CMOVE(p, DDFSTOP, 0x00d0);
        CMOVE(p, BPLCON0, 0x6600);
        CMOVE(p, BPL1MOD, 0); CMOVE(p, BPL2MOD, 0);
        static const u16 pal[16] = { 0x000, 0x210, 0x531, 0x852, 0xa73, 0xc94, 0xeb6, 0xfe9,
                                     0x000, 0x013, 0x035, 0x158, 0x27a, 0x49c, 0x6be, 0xbff };
        for (int c = 0; c < 16; c++) CMOVE(p, COLOR(c), pal[c]);
        p = cop_sprites(p, 0);
        for (int k = 0; k < 6; k++) CMOVE(p, BPLPT(k), (u32)strips >> 16);   // high words fixed
        for (int y = 0; y < 256; y++) {
            u16 v = 0x2c + y;
            if (y == 0) slot[i] = p;
            if (v == 0x100) CWAIT(p, 0xff, 0xde);
            CWAIT(p, v, 0x07);
            CMOVE(p, COLOR(0), 0);
            CMOVE(p, BPLCON1, 0);
            CMOVE(p, BPLCON2, 0);
            for (int k = 0; k < 6; k++) CMOVE(p, BPLPT(k) + 2, 0);
        }
        CEND(p);
    }
    for (int b = 0; b < BANDS; b++) for (int a = 0; a < ANG; a++) soff[b][a] = (u16)(STRIP(b, a, 0) - strips);
    pattern();
    twister_ready = 1;
}

static u8 buf;
static u16 bgcol[256];
#define PL 2048                           // pattern lines (periodic)
#define NCOL 8                            // BPLCON1, BPLCON2, 6 pointer low words
static u16 *pat;                          // [NCOL][PL + 256] in chip RAM (blitter source)
static u16 scroll, speed;

void twister_alloc2(void) { pat = chip((u32)NCOL * (PL + 256) * 2); }

static void pattern(void) {
    u16 base = (u16)(u32)strips;
    u16 aa = 0, ab = 0x2000;
    for (u16 y = 0; y < PL; y++) {
        // slow variations along the pattern; all periodic over PL lines
        s16 twist = 192 + (fsin((u16)(y * 3)) >> 8);              // 6 cycles over the pattern
        s16 sep = 60 + (fsin((u16)(y >> 1)) >> 10);                // 1 cycle: braid opens and closes
        u16 ph = (u16)(y * 3), sw = y;
        s16 dx = (s16)(muls16(fsin(ph), sep) >> 15);
        s16 sway = (s16)(muls16(fsin(sw), 34) >> 15);
        s16 xa = sway + dx, xb = sway - dx;
        u16 front_b = ((ph + 256) & 1023) >= 512;
        u16 band = (y >> 3) & 1;
        u16 ia = (aa >> 8) & (ANG - 1), ib = (ab >> 8) & (ANG - 1);
        u16 sa = (u16)(160 - xa), sb = (u16)(160 - xb);
        u16 wa = (sa + 15) >> 4, wb = (sb + 15) >> 4;
        u16 da = (wa << 4) - sa, db = (wb << 4) - sb;
        u16 pa = base + soff[band][ia] + (wa << 1) - 2;
        u16 pb = base + soff[band ^ 1][ib] + (wb << 1) - 2;
        u16 v[NCOL] = { da | (db << 4), front_b ? 0x0064 : 0x0024, pa, pb, pa + SW, pb + SW, pa + 2 * SW, pb + 2 * SW };
        for (int c = 0; c < NCOL; c++) {
            pat[(u32)c * (PL + 256) + y] = v[c];
            if (y < 256) pat[(u32)c * (PL + 256) + PL + y] = v[c];
        }
        aa += twist; ab += twist + 32;
    }
}

void twister_enter(void) {
    scroll = 0; speed = 48;
    for (int y = 0; y < 256; y++) {                       // deep blue to violet, horizon glow
        int d = y < 128 ? y : 255 - y;
        u16 b = (u16)(2 + (d >> 4)); if (b > 15) b = 15;
        bgcol[y] = (u16)(((d >> 5) << 8) | ((d >> 6) << 4) | b);
    }
    for (int i = 0; i < 2; i++) {
        u16 *w = slot[i];
        for (int y = 0; y < 256; y++) { if (y == 0x100 - 0x2c) w += 2; w[3] = bgcol[y]; w += 20; }
    }
}

void twister_frame(u16 t) {
    (void)t;
    u8 tr = chan_trig[0];
    if (tr == I_SH || tr == I_SNARE) speed = 160;
    if (speed > 48) speed -= (speed - 48) >> 3;
    scroll += speed;
    u16 off = (scroll >> 4) & (PL - 1);
    // copy the window: per column, lines 0..211 and 212..255 (the PAL wrap wait shifts the latter)
    u16 *w = slot[buf];
    static const u8 word_of[NCOL] = { 5, 7, 9, 11, 13, 15, 17, 19 };
    for (int c = 0; c < NCOL; c++) {
        const u16 *src = pat + (u32)c * (PL + 256) + off;
        for (int part = 0; part < 2; part++) {
            u16 y0 = part ? 212 : 0, n = part ? 44 : 212;
            u16 *d = w + y0 * 20 + (part ? 2 : 0) + word_of[c];
            wait_blit();
            CUST(BLTCON0) = 0x09f0; CUST(BLTCON1) = 0;
            CUSTL(BLTAFWM) = 0xffffffff;
            CUST(BLTAMOD) = 0; CUST(BLTDMOD) = 38;
            CUSTL(BLTAPT) = (u32)(src + y0); CUSTL(BLTDPT) = (u32)d;
            CUST(BLTSIZE) = (n << 6) | 1;
        }
    }
    wait_blit();
    show(cop[buf]);
    buf ^= 1;
}
