// The display (show.h). The movie picture is drawn by the blitter: one XOR dot per row of every
// boundary segment (lines.asm), then one exclusive fill of the box around them (rblit.asm).
// A screen is redrawn only when the picture changed since that screen was drawn (pic.ver), so a
// held picture costs only the copper list.
#include "show.h"
#include "movie.h"
#include "rblit.h"
#include "tables.h"

extern volatile u16 dbg[32];
u16 prof[5];

#define SCREEN (PH * 80)                // two interleaved planes
#define TEXT (256 * 80)
#define COPW 1500
#ifndef BLIT_NASTY
#define BLIT_NASTY 0
#endif                       // words per copper list

u8 fade = 16, text_fade = 16;
u16 mirror;
u8 *text_plane;
static u8 *screens[2];
static u16 *cops[2], *dyn[2], *sprites[2];
static u16 bband[2][MAXBAND][4], bn[2], bver[2] = { 0xffff, 0xffff };   // what each screen shows
static u8 back;
static u16 rows[PH];                    // y * 80

// ---- copper head: planes, sprites, display window; then the per-frame part (dyn)
static u16 *copper_head(u16 *q, u8 *scr, u16 *spr) {
    u32 pl[3] = { (u32)(scr + MARG * 80), (u32)(scr + MARG * 80 + 40), (u32)text_plane };
    for (u16 p = 0; p < 3; p++) {
        *q++ = BPLPT(p); *q++ = (u16)(pl[p] >> 16); *q++ = BPLPT(p) + 2; *q++ = (u16)pl[p];
    }
    for (u16 s = 0; s < 8; s++) {
        u32 a = (u32)(spr + s * SPRW);
        *q++ = SPRPT(s); *q++ = (u16)(a >> 16); *q++ = SPRPT(s) + 2; *q++ = (u16)a;
    }
    static const u16 regs[] = { DIWSTRT, 0x2c81, DIWSTOP, 0x2cc1, DDFSTRT, 0x0038, DDFSTOP, 0x00d0,
        BPLCON0, 0x3200, BPLCON1, 0, BPLCON2, 0x0024, BPL1MOD, 40, BPL2MOD, 40 };
    for (u16 i = 0; i < sizeof regs / 2; i++) *q++ = regs[i];
    *q++ = 0xffff; *q++ = 0xfffe;
    return q - 2;
}

// ---- fades: every colour goes through FC(), scaled by the current level (lvl: identity at 0)
static u8 lvl[16];
static void set_level(u8 f) { for (u16 n = 0; n < 16; n++) lvl[n] = (u8)((n * (16 - f)) >> 4); }
#define FC(c) ((u16)((lvl[(c) >> 8] << 8) | (lvl[((c) >> 4) & 15] << 4) | lvl[(c) & 15]))

// ---- the copper part of a frame
#define SLOPE 12                        // ramp index (8.8) lost per line
static u16 ramp[128];                   // stone[] padded: index 32 is stone[0]
static u16 *fr_all;                     // [17][256]: the ramp at each fade level, fr[128 + (i >> 8)]
static u16 fbg_all[17][8];              // the background, the same
static u16 *framp, *fbg;
static u8 nlines[256];                  // f / SLOPE + 1: lines until an index with fraction f drops
static u8 ripple[4][64];                // BPLCON1 delay: amplitude 1..4, phase
u16 *shade_streams(u16 *q, const u16 *fr, const u8 *n, const u16 *bg, s32 i0, s32 i1, s32 i2, s32 lim);

#define FR(i) framp[128 + ((s16)(i) >> 8)]

// The face colours: the ramp index at the top of each axis colour (from the movie), falling by
// SLOPE a line, with a half-step temporal dither (odd frames sit half a ramp step higher)
static void build_dyn(u16 t) {
    u16 *q = dyn[back];
    static u8 tl = 0xff, fl = 0xff;
    static u16 tc, sc[3];
    if (tl != text_fade) { tl = text_fade; set_level(tl); tc = FC(0xedc); }
    if (fl != fade) {
        fl = fade; set_level(fl);
        static const u16 spal[3] = { 0x102, 0x36a, 0xfdb };     // climbers: outline, coat, face
        for (u16 c = 0; c < 3; c++) sc[c] = FC(spal[c]);
    }
    for (u16 c = 4; c < 8; c++) { *q++ = COLOR(c); *q++ = tc; }
    framp = fr_all + (fade << 8); fbg = fbg_all[fade];
    for (u16 c = 0; c < 3; c++) for (u16 s = 0; s < 16; s += 4) { *q++ = COLOR(17 + s + c); *q++ = sc[c]; }
    s16 dither = (s16)((t & 1) << 7);
    s16 i0 = (s16)(pic.ramp[0] + dither), i1 = (s16)(pic.ramp[1] + dither), i2 = (s16)(pic.ramp[2] + dither);
    s16 m = mirror ? (s16)mirror : 256;
    q = shade_streams(q, framp, nlines, fbg, i0, i1, i2, m);
    if (mirror) {
        // below the mirror line the planes run backward (modulo -120: the row above, each line),
        // the colours are those of the reflected row, darker with depth, and the rows ripple
        s16 dm = (s16)(muls16(m, SLOPE) + (5 << 8));
        i0 -= dm; i1 -= dm; i2 -= dm;
        if (m >= 0x100 - 0x2c) { *q++ = 0xffdf; *q++ = 0xfffe; }
        u16 wl = (u16)((((0x2c + m) & 0xff) << 8) | 0x07);
        *q++ = wl; *q++ = 0xfffe;
        *q++ = BPL1MOD; *q++ = (u16)-120; *q++ = BPL2MOD; *q++ = (u16)-120;
        u16 ph = (u16)(t * 9);
        for (s16 d = 0; m + d < 256; d += 2) {
            if (d) {
                if (m + d == 0x100 - 0x2c) { *q++ = 0xffdf; *q++ = 0xfffe; }
                *q++ = wl; *q++ = 0xfffe;
            }
            *q++ = BPLCON1; *q++ = ripple[d >> 4][(ph >> 4) & 63];
            if (!(d & 3)) {                 // the colours every 4 lines
                *q++ = COLOR(1); *q++ = FR(i0);
                *q++ = COLOR(2); *q++ = FR(i1);
                *q++ = COLOR(3); *q++ = FR(i2);
                if (!(d & 15)) { s16 k = ((m - d) >> 5) - 1; *q++ = COLOR(0); *q++ = fbg[k < 0 ? 0 : k]; }   // the sky, mirrored, a step darker
                i0 += 4 * SLOPE - 24; i1 += 4 * SLOPE - 24; i2 += 4 * SLOPE - 24;   // climbs back up, darkens
            }
            wl += 0x200; ph += 74;
        }
    }
    *q++ = 0xffff; *q++ = 0xfffe;
}

u32 show_chip_size(void) { return 2 * SCREEN + TEXT + 2 * 2 * COPW + 2 * 2 * 8 * SPRW; }

void show_init(u8 *chip, u16 *slow) {
    for (u16 b = 0; b < 2; b++) { screens[b] = chip; chip += SCREEN; }
    text_plane = chip; chip += TEXT;
    for (u16 b = 0; b < 2; b++) { sprites[b] = (u16 *)chip; chip += 2 * 8 * SPRW; }
    for (u16 i = 0; i < 128; i++) ramp[i] = stone[i < 32 ? 0 : i > 95 ? 63 : i - 32];
    for (u16 y = 0; y < PH; y++) rows[y] = (u16)(y * 80);
    fr_all = slow;
    for (u8 l = 0; l <= 16; l++) {
        set_level(l);
        for (u16 k = 0; k < 256; k++) {
            s16 j = (s16)k - 128 + 32;
            u16 c = ramp[j < 0 ? 0 : j > 127 ? 127 : j];
            fr_all[(l << 8) + k] = FC(c);
        }
        for (u16 v = 0; v < 8; v++) {   // dark violet, a step every 32 lines
            u16 c = (u16)(((v >> 1) << 8) | ((v >> 2) << 4) | ((v >> 1) + 1));
            fbg_all[l][v] = FC(c);
        }
    }
    for (u16 f = 0; f < 256; f++) nlines[f] = (u8)(f / SLOPE + 1);
    for (u16 a = 0; a < 4; a++) for (u16 p = 0; p < 64; p++) {
        s16 v = (s16)((muls16(sintab[p << 4], (s16)(a + 1)) >> 14) + a + 1);
        ripple[a][p] = (u8)(v | (v << 4));
    }
    for (u16 b = 0; b < 2; b++) {
        cops[b] = (u16 *)chip; chip += 2 * COPW;
        dyn[b] = copper_head(cops[b], screens[b], sprites[b]);
        back = (u8)b; build_dyn(0);
    }
    back = 1;
}

u16 *show_copper(void) { return cops[back ^ 1]; }
u16 *show_sprites(u16 c) { return sprites[back] + c * SPRW; }

// clear what the back screen shows (band by band)
static void clear_back(void) {
    u8 *scr = screens[back];
    const u16 *b = bband[back][0];
    for (u16 k = bn[back]; k; k--, b += 4) rb_clear(scr, b[0], b[1], b[2], b[3]);
    bn[back] = 0;
}

// before the movie decodes this frame: a screen that will be redrawn is cleared now, so the
// blitter clears while the CPU decodes
void show_begin(void) {
    if (bver[back] != pic.ver) clear_back();
}

// the copper part: before the drawing (the fill leaves the CPU almost no bus cycles)
void show_copper_build(u16 t) { build_dyn(t); }

// draw the picture if this screen does not show it yet; the blitter runs on (show_end waits)
void show_draw(void) {
    u8 *scr = screens[back];
    prof[0] = prof_now();
    prof[1] = prof[0];
    if (bver[back] != pic.ver) {
        clear_back();
        if (pic.nseg && pic.nband) {
            if (BLIT_NASTY) CUST(DMACON) = 0x8400;
            rb_segs(scr, pic.pt, pic.seg, pic.nseg, rows);
            prof[1] = prof_now();
            const u16 *b = pic.band[0];
            u16 *o = bband[back][0];
            for (u16 k = pic.nband; k; k--, b += 4, o += 4) {
                rb_fill(scr, b[0], b[1], b[2], b[3]);
                o[0] = b[0]; o[1] = b[1]; o[2] = b[2]; o[3] = b[3];
            }
            bn[back] = pic.nband;
        }
        bver[back] = pic.ver;
    }
    prof[2] = prof_now();
}

void show_end(void) {
    prof[3] = prof_now();
    wait_blit();
    if (BLIT_NASTY) CUST(DMACON) = 0x0400;
    prof[4] = prof_now();
    back ^= 1;
}
