// Part 7: the finale. The chrome logo and a scroller float above a copper sunset; at the horizon
// the copper flips both bitplane modulos to minus two rows, so the display walks back up the same
// bitmap: a mirror. Per-line BPLCON1 values ripple the water, a darker palette set in the empty
// rows above the horizon tints it. The final chord fades everything to black.
#include "parts.h"
#include "gfxdata.h"

volatile u8 finale_ready;
#define MARG 16                     // blank rows above and below the scene (the logo bobs)
#define SR 136                      // scene rows: logo 0..71, scroller 84..115
#define TROW 84
#define RW 40
#define SROWS (MARG + SR + MARG)
#define TOP 20                      // display line of scene row 0
#define HZ (TOP + SR)               // horizon line
#define RING 128
#define FWATER (256 - HZ)           // water lines
#define LW 10                       // words per copper line: WAIT, BPLCON1, COLOR0, X, X

static u8 *pl[4], *ring, *sline;
static u16 *cop[2], *lines[2], *hdr[2], *col1[2];
static u16 c0[256];                 // sky and water colours
static u16 *c0f;                    // chip: the same at 17 fade levels, blitted into the list
static u16 rph[FWATER];             // ripple phase offset per water line (n * 37 + n^2 / 4)
static u8 ramp[FWATER];             // ripple amplitude per water line

static const char fin_text[] =
    "            THANKS FOR WATCHING SCANLINE BY LATENT, AN AI DEMOGROUP...   "
    "MADE WITH AMIGA-DEBUG, VASM, SHRINKLER AND EXE2ADF.   SEE YOU NEXT TIME!                  ";

static const u16 water_pal[16] = {
    0x000, 0x123, 0x012, 0x234, 0x356, 0x478, 0x6ab, 0x233, 0x344, 0x456, 0x578, 0x467, 0x579, 0x68a, 0x79b, 0x8bc,
};

static u8 lut[16];                  // component * fade / 16, rebuilt each frame (no multiplies)
static u16 dim(u16 c) { return (u16)((lut[c >> 8] << 8) | (lut[(c >> 4) & 15] << 4) | lut[c & 15]); }

void finale_precalc(void) {
    for (int p = 0; p < 4; p++) pl[p] = chip(RW * SROWS + 2) + 2;
    ring = chip(RING * 32);
    sline = chip(44 * 32);
    c0f = chip(17 * 256 * 2);
    for (int i = 0; i < 2; i++) cop[i] = chip(256 * LW * 2 + 1024);
    for (int p = 0; p < 4; p++) {                     // reused memory: clear, then the logo 8 px left
        u8 *d = pl[p] - 2;
        for (u16 i = 0; i < RW * SROWS + 2; i++) d[i] = 0;
        const u8 *s = logo_bpl + (u32)p * (LOGO_W / 8 * LOGO_H);
        u8 *row = pl[p] + MARG * RW;
        for (u16 y = 0; y < LOGO_H; y++, row += RW, s += RW)
            for (u16 x = 0; x < RW - 1; x++) row[x] = s[x + 1];
    }
    for (u16 i = 0; i < RING * 32; i++) ring[i] = 0;
    for (u16 n = 0; n < FWATER; n++) { rph[n] = (u16)(n * 37 + (u16)(n * n) / 4); ramp[n] = (u8)(1 + n / 16); }
    for (u16 y = 0; y < 256; y++) {
        // 8.8 components, rounded up on odd lines: a two-line dither hides the 12-bit banding
        u16 r, g, b, d = (y & 1) ? 160 : 32;
        if (y < HZ) {                                  // sky: night blue to a warm horizon
            u16 f = (u16)((u32)y * 256 / HZ);
            r = (u16)(12 * f); g = (u16)(5 * f); b = (u16)(3 * 256 + 3 * f);
        } else {                                       // water: dark teal fading down
            u16 f = (u16)((u32)(y - HZ) * 256 / FWATER);
            r = 0; g = (u16)(3 * 256 - 3 * f); b = (u16)(5 * 256 - 4 * f);
        }
        c0[y] = (u16)((((r + d) >> 8) << 8) | (((g + d) >> 8) << 4) | ((b + d) >> 8));
    }
    for (u16 f = 0; f <= 16; f++) {
        for (u16 k = 0, v = 0; k < 16; k++, v += f) lut[k] = (u8)(v >> 4);
        for (u16 y = 0; y < 256; y++) c0f[f * 256 + y] = dim(c0[y]);
    }
    for (int i = 0; i < 2; i++) {
        u16 *p = cop[i];
        CMOVE(p, DIWSTRT, 0x2c81); CMOVE(p, DIWSTOP, 0x2cc1);
        CMOVE(p, DDFSTRT, 0x0030); CMOVE(p, DDFSTOP, 0x00d0);
        CMOVE(p, BPLCON0, 0x0200); CMOVE(p, BPLCON2, 0);
        CMOVE(p, BPL1MOD, -2); CMOVE(p, BPL2MOD, -2);
        p = cop_sprites(p, 0);
        hdr[i] = p;
        for (int k = 0; k < 4; k++) CPTR(p, BPLPT(k), pl[k]);
        for (int c = 1; c < 16; c++) CMOVE(p, COLOR(c), logo_pal[c]);
        lines[i] = p;
        for (u16 y = 0; y < 256; y++) {
            CWAIT(p, 0x2c + y, 0x07);
            CMOVE(p, BPLCON1, 0x88);
            CMOVE(p, COLOR(0), c0[y]);
            if (y == 0xff - 0x2c) { CMOVE(p, COLOR(31), 0); CWAIT(p, 0xff, 0xde); }
            else if (y == TOP) { CMOVE(p, BPLCON0, 0x4200); CMOVE(p, COLOR(31), 0); }
            else if (y >= TOP + TROW && y < TOP + TROW + 32) {
                if (y == TOP + TROW) col1[i] = p + 1;
                CMOVE(p, COLOR(1), 0xfff); CMOVE(p, COLOR(31), 0);
            }
            else if (y >= HZ - 9 && y < HZ - 1) {      // water palette, two colours a line over empty rows
                u16 c = (u16)((y - (HZ - 9)) * 2 + 1);
                CMOVE(p, COLOR(c), water_pal[c]);
                if (c < 15) CMOVE(p, COLOR(c + 1), water_pal[c + 1]); else CMOVE(p, COLOR(31), 0);
            }
            else if (y == HZ - 1) { CMOVE(p, BPL1MOD, -2 - 2 * RW); CMOVE(p, BPL2MOD, -2 - 2 * RW); }
            else { CMOVE(p, COLOR(31), 0); CMOVE(p, COLOR(31), 0); }
        }
        CEND(p);
    }
    finale_ready = 1;
}

static u16 pos, next_char, fade;
void finale_enter(void) { pos = 0; next_char = 0; fade = 16; }

static void put_glyph(u16 slot, char c) {
    u8 ch = (u8)c; if (ch < 32 || ch > 95) ch = 32;
    const u8 *g = font32 + ((ch - 32) << 7);
    u8 *d = ring + slot * 4;
    for (int r = 0; r < 32; r++, d += RING, g += 4) {
        d[0] = g[0]; d[1] = g[1]; d[2] = g[2]; d[3] = g[3];
        d[64] = g[0]; d[65] = g[1]; d[66] = g[2]; d[67] = g[3];
    }
}


static const u16 text_grad[32] = {
    0xfff, 0xffe, 0xffd, 0xffc, 0xffb, 0xffa, 0xff9, 0xfe8, 0xfd7, 0xfc6, 0xfb5, 0xfa4, 0xf94, 0xf83, 0xf73, 0xf62,
    0xf52, 0xf42, 0xe32, 0xd32, 0xc22, 0xb22, 0xa12, 0x912, 0x812, 0x713, 0x613, 0x514, 0x515, 0x516, 0x517, 0x518,
};

void finale_frame(u16 t) {
    static u8 buf;
    u16 bar = song_bar;
    if (bar >= 78 && fade && (t & 3) == 0) fade--;     // the final chord fades to black
    // scroller: ring -> shifted line -> plane 0 rows TROW..TROW+31
    while (next_char <= (pos >> 5) + 10) {
        put_glyph(next_char & 15, fin_text[next_char % (sizeof(fin_text) - 1)]);
        next_char++;
    }
    u16 px = pos & 511, s = px & 15;
    wait_blit();
    CUSTL(BLTAFWM) = 0xffffffff; CUST(BLTCON1) = 0;
    CUSTL(BLTAPT) = (u32)(ring + (px >> 4) * 2);
    if (s == 0) {
        CUST(BLTCON0) = 0x09f0; CUST(BLTAMOD) = RING - 40; CUST(BLTDMOD) = 4;
        CUSTL(BLTDPT) = (u32)(sline + 2); CUST(BLTSIZE) = (32 << 6) | 20;
    } else {
        CUST(BLTCON0) = (u16)((16 - s) << 12) | 0x09f0; CUST(BLTAMOD) = RING - 42; CUST(BLTDMOD) = 2;
        CUSTL(BLTDPT) = (u32)sline; CUST(BLTSIZE) = (32 << 6) | 21;
    }
    wait_blit();
    CUST(BLTCON0) = 0x09f0; CUST(BLTAMOD) = 4; CUST(BLTDMOD) = 0;
    CUSTL(BLTAPT) = (u32)(sline + 2); CUSTL(BLTDPT) = (u32)(pl[0] + (MARG + TROW) * RW);
    CUST(BLTSIZE) = (32 << 6) | 20;
    pos += 3;

    // the logo floats: scene start row moves on a slow sine
    s16 bob = (s16)(muls16(fsin((u16)(t * 4)), 10) >> 15);
    u16 *h = hdr[buf];
    for (int k = 0; k < 4; k++) {
        u32 a = (u32)(pl[k] + (MARG + bob) * RW - 2);
        h[k * 4 + 1] = (u16)(a >> 16); h[k * 4 + 3] = (u16)a;
    }
    for (u16 k = 0, v = 0; k < 16; k++, v += fade) lut[k] = (u8)(v >> 4);
    for (int c = 1; c < 16; c++) h[16 + (c - 1) * 2 + 1] = dim(logo_pal[c]);
    // water ripple: per-line delay around 8, growing towards the viewer
    u16 *l = lines[buf];
    u16 *w = l + (HZ - 9) * LW;                       // the water palette fades too
    for (u16 c = 1; c < 16; c += 2, w += LW) {
        w[7] = dim(water_pal[c]);
        if (c < 15) w[9] = dim(water_pal[c + 1]);
    }
    col_copy(l + 5, c0f + fade * 256, 256, LW * 2);   // sky and water colours at this fade level
    l += HZ * LW;
    u16 tp = t * 9;
    for (u16 n = 0; n < FWATER; n++, l += LW) {
        u16 d = (u16)(8 + (muls16(fsin((u16)(tp + rph[n])), ramp[n]) >> 15));
        l[3] = (u16)(d | (d << 4));
    }
    u16 *g = col1[buf];
    for (u16 r = 0; r < 32; r++, g += LW) *g = dim(text_grad[r]);
    show(cop[buf]);
    buf ^= 1;
}
