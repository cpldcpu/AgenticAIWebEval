// Part 3: Kefrens bars behind a sine scroller (dual playfield).
// Four planes only: from five lowres planes on, the display steals the 68000's bus cycles and the
// CPU can no longer keep pace with the beam.
// Playfield 1 (planes 1,3): one 2-plane line buffer shown on every line (BPL1MOD = -40); the
// 68000 races the beam and paints one shaded bar per line into it (kefrens.asm), so each line
// shows every bar painted above it. Colours 1..3 change every second line: three column blits
// copy a scrolling window of a hue table into the fixed-stride copper list.
// Playfield 2 (planes 2,4, in front): the scroller, a full-height bitmap; plane 4 shows the same
// bitmap 4 lines lower as a drop shadow. Text goes into a doubled ring buffer, one shifted blit
// makes the visible 320-px line, and 40 column blits place 8-px slices on a sine.
// All blits except the first go into a queue that the bar loop feeds to the blitter between
// lines (kefrens.asm): the CPU never waits for the blitter in this part.
#include "parts.h"
#include "gfxdata.h"

volatile u8 kefrens_ready;
typedef struct { u8 *buf; const u32 *tab; const s16 *sa, *sb; u16 vstart, n, pa, da, pb, db; const u16 *queue; } KArgs;
void kefrens(const KArgs *k);

#define SY 168                      // scroller window top (display line)
#define AMP 20
#define SH (32 + 2 * AMP)           // scroller window height
#define DROWS 264                   // PF2 bitmap rows (256 lines + shadow offset)
#define RING 128                    // bytes per ring row (1024 px: 512 px ring, doubled)
#define PALN 512                    // palette period in lines
// copper line pair: even line WAIT, COLOR0, COLOR1..3, COLOR9, COLOR11, X; odd line the same
// without COLOR1..3 (X = the PAL wrap WAIT on line 211, else a dummy move).
#define NSH 3                       // bar shades
#define PWORDS (20 + 2 * NSH)       // words per line pair
#define NCOL 40                     // scroller columns, 8 px each

static u8 *kbuf, *ring, *sline, *dest[2];
static u16 *cop[2], *rows[2], *kpal;   // kpal: NSH columns of PALN/2 + 128 values
static u32 tab[16][4];
static u8 buf;
static s16 sa[1024], sb[1024];         // x centre + sine, two sweep amplitudes
static u16 dyt[1024];                  // scroller column offset (bytes) per sine phase
// blit queue per buffer: clear, column setup, 40 columns, palette setup, NSH palette columns, end
#define KPN (PALN / 2 + 128)
#define Q_COL 24                       // first column record (after clear 13 + setup 11 words)
#define Q_PAL (Q_COL + NCOL * 7)       // palette setup: 13 words, then NSH records of 11
#define Q_N (Q_PAL + 13 + NSH * 11 + 1)
static u16 queue[2][Q_N];

static const char scroll_text[] =
    "      HELLO AMIGA SCENE!   LATENT IS AN AI DEMOGROUP AND THIS IS SCANLINE, OUR FIRST REAL A500 DEMO.   "
    "EVERY BAR BEHIND THIS TEXT IS PAINTED BY THE 68000 WHILE THE BEAM IS RUNNING...   "
    "CODE, SYNTH AND MUSIC: CLAUDE.   DIRECTED BY AZURE.   NO SAMPLES AND NO PICTURES WERE HARMED: "
    "EVERYTHING IS MADE BY CODE AT STARTUP.                ";

static const u16 chrome[32] = {
    0xfff, 0xeef, 0xdef, 0xcdf, 0xbce, 0xabe, 0x9ad, 0x89c, 0x78b, 0x67a, 0x569, 0x458, 0x347, 0x236, 0x125, 0x014,
    0x431, 0x653, 0x864, 0xa86, 0xca8, 0xdb9, 0xedb, 0xfec, 0xffe, 0xfff, 0xeef, 0xdef, 0xcdf, 0xbce, 0xabe, 0x9ad,
};

void kefrens_alloc(void) {
    kbuf = chip(2 * 44);
    ring = chip(RING * 32);
    sline = chip(44 * 32);
    kpal = chip(NSH * KPN * 2);
    for (int i = 0; i < 2; i++) { dest[i] = chip(40 * DROWS); cop[i] = chip(128 * PWORDS * 2 + 1024); }
}

// bar: 16 px lit from the left, so the slivers of older bars show their bright side when the
// curtain moves right and the dark side when it moves left
static const u8 barcol[16] = { 2, 3, 3, 3, 3, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1 };

// saturated hue around a 6-segment wheel, pos 0..PALN-1, components 0..15
static void hue(u16 pos, u16 *c) {
    u16 seg = (u16)(pos * 6 / PALN), f = (u16)((pos * 6 % PALN) * 15 / PALN), q = 15 - f;
    // per segment and component: 0 = full, 1 = falling, 2 = zero, 3 = rising
    static const u8 lut[6][3] = { {0, 3, 2}, {1, 0, 2}, {2, 0, 3}, {2, 1, 0}, {3, 2, 0}, {0, 2, 1} };
    for (int k = 0; k < 3; k++) {
        u8 m = lut[seg][k];
        c[k] = m == 0 ? 15 : m == 1 ? q : m == 2 ? 0 : f;
    }
}

void kefrens_precalc(void) {
    for (u16 i = 0; i < 1024; i++) {
        sa[i] = (s16)(152 + (muls16(fsin(i), 80) >> 15));
        sb[i] = (s16)(muls16(fsin(i), 60) >> 15);
    }
    for (u16 i = 0; i < 1024; i++) dyt[i] = (u16)((AMP + (muls16(fsin(i), AMP) >> 15)) * 40);
    for (int s = 0; s < 16; s++) {
        u32 m = 0, p[3] = { 0, 0, 0 };
        for (int i = 0; i < 16; i++) {
            u32 bit = 0x80000000UL >> (s + i);
            m |= bit;
            for (int k = 0; k < 2; k++) if (barcol[i] & (1 << k)) p[k] |= bit;
        }
        tab[s][0] = ~m; tab[s][1] = p[0]; tab[s][2] = p[1]; tab[s][3] = p[2];
    }
    // bar palette per line pair: shade k of the hue
    for (u16 y = 0; y < KPN; y++) {
        u16 c[3];
        hue((u16)(y * 2) & (PALN - 1), c);
        for (u16 k = 1; k <= NSH; k++) {
            u16 v[3];
            for (int j = 0; j < 3; j++)                     // dark, full, near-white tint
                v[j] = k == 3 ? (u16)((c[j] + 30) / 3) : k == 2 ? c[j] : (u16)((c[j] * 3 + 4) >> 3);
            kpal[(k - 1) * KPN + y] = (u16)((v[0] << 8) | (v[1] << 4) | v[2]);
        }
    }
    for (int i = 0; i < 2; i++) {
        u16 *p = cop[i];
        CMOVE(p, DIWSTRT, 0x2c81); CMOVE(p, DIWSTOP, 0x2cc1);
        CMOVE(p, DDFSTRT, 0x0038); CMOVE(p, DDFSTOP, 0x00d0);
        CMOVE(p, BPLCON0, 0x4600);
        CMOVE(p, BPLCON1, 0); CMOVE(p, BPLCON2, 0x0064);
        CMOVE(p, BPL1MOD, -40); CMOVE(p, BPL2MOD, 0);
        CMOVE(p, COLOR(10), 0x001);
        p = cop_sprites(p, 0);
        CPTR(p, BPLPT(0), kbuf); CPTR(p, BPLPT(2), kbuf + 44);
        CPTR(p, BPLPT(1), dest[i] + 4 * 40); CPTR(p, BPLPT(3), dest[i]);
        rows[i] = p;
        for (u16 y = 0; y < 256; y++) {
            CWAIT(p, 0x2c + y, 0x07);
            CMOVE(p, COLOR(0), (u16)(y >> 5));
            if (!(y & 1)) for (u16 k = 1; k <= NSH; k++) CMOVE(p, COLOR(k), kpal[(k - 1) * KPN + (y >> 1)]);
            u16 r = (u16)(y - SY);
            u16 tc = r < SH ? chrome[r * 32 / SH] : 0xfff;
            CMOVE(p, COLOR(9), tc); CMOVE(p, COLOR(11), tc);
            if (y == 0xff - 0x2c) CWAIT(p, 0xff, 0xde); else CMOVE(p, COLOR(31), 0);
        }
        CEND(p);
        // blit queue (see kefrens.asm); the column destinations and palette source change per frame
        u16 *w = queue[i];
        u32 d = (u32)(dest[i] + (SY + 4) * 40);
        *w++ = 6; *w++ = BLTCON0; *w++ = 0x0100; *w++ = BLTCON1; *w++ = 0; *w++ = BLTDMOD; *w++ = 0;
        *w++ = BLTDPT; *w++ = (u16)(d >> 16); *w++ = BLTDPT + 2; *w++ = (u16)d; *w++ = BLTSIZE; *w++ = (SH << 6) | 20;
        *w++ = 5; *w++ = BLTCON0; *w++ = 0x0bfa; *w++ = BLTCON1; *w++ = 0;
        *w++ = BLTAMOD; *w++ = 42; *w++ = BLTCMOD; *w++ = 38; *w++ = BLTDMOD; *w++ = 38;
        for (u16 c = 0; c < NCOL; c++) {
            u16 m = c & 1 ? 0x00ff : 0xff00;
            u32 a = (u32)(sline + 2 + ((c >> 1) << 1));
            *w++ = 0xffff; *w++ = m; *w++ = m; *w++ = (u16)(a >> 16); *w++ = (u16)a; *w++ = 0; *w++ = 0;
        }
        *w++ = 6; *w++ = BLTCON0; *w++ = 0x09f0; *w++ = BLTCON1; *w++ = 0;
        *w++ = BLTAFWM; *w++ = 0xffff; *w++ = BLTALWM; *w++ = 0xffff;
        *w++ = BLTAMOD; *w++ = 0; *w++ = BLTDMOD; *w++ = PWORDS * 2 - 2;
        for (u16 k = 0; k < NSH; k++) {
            u32 pr = (u32)(rows[i] + 5 + 2 * k);
            *w++ = 5; *w++ = BLTAPT; *w++ = 0; *w++ = BLTAPT + 2; *w++ = 0;
            *w++ = BLTDPT; *w++ = (u16)(pr >> 16); *w++ = BLTDPT + 2; *w++ = (u16)pr;
            *w++ = BLTSIZE; *w++ = (128 << 6) | 1;
        }
        *w = 0;
    }
    kefrens_ready = 1;
}

static u16 pos, next_char, hoff, a, b;
void kefrens_enter(void) {
    pos = 0; next_char = 0; hoff = 0;
    for (u16 i = 0; i < RING * 32; i++) ring[i] = 0;
    for (int i = 0; i < 2; i++) blit_clear(dest[i], DROWS, 20);
}

static void put_glyph(u16 slot, char c) {            // slot 0..15 of the 512-px ring, written twice
    u8 ch = (u8)c; if (ch < 32 || ch > 95) ch = 32;
    const u8 *g = font32 + ((ch - 32) << 7);
    u8 *d = ring + slot * 4;
    for (int r = 0; r < 32; r++, d += RING, g += 4) {
        d[0] = g[0]; d[1] = g[1]; d[2] = g[2]; d[3] = g[3];
        d[64] = g[0]; d[65] = g[1]; d[66] = g[2]; d[67] = g[3];
    }
}

// text into the ring, the shifted line blit (started here), and this frame's column records
static void scroller(u16 t) {
    // keep the ring filled 11 glyphs ahead of the window
    while (next_char <= (pos >> 5) + 10) {
        put_glyph(next_char & 15, scroll_text[next_char % (sizeof(scroll_text) - 1)]);
        next_char++;
    }
    u16 px = pos & 511, s = px & 15;
    wait_blit();
    CUSTL(BLTAFWM) = 0xffffffff;
    CUST(BLTCON1) = 0;
    CUSTL(BLTAPT) = (u32)(ring + (px >> 4) * 2);
    if (s == 0) {
        CUST(BLTCON0) = 0x09f0; CUST(BLTAMOD) = RING - 40; CUST(BLTDMOD) = 4;
        CUSTL(BLTDPT) = (u32)(sline + 2);
        CUST(BLTSIZE) = (32 << 6) | 20;
    } else {
        CUST(BLTCON0) = (u16)((16 - s) << 12) | 0x09f0; CUST(BLTAMOD) = RING - 42; CUST(BLTDMOD) = 2;
        CUSTL(BLTDPT) = (u32)sline;
        CUST(BLTSIZE) = (32 << 6) | 21;
    }
    u32 base = (u32)(dest[buf] + (SY + 4) * 40);
    u16 *w = queue[buf] + Q_COL + 5, ph = t * 12;
    for (u16 c = 0; c < NCOL; c++, w += 7, ph += 20) {
        u32 d = base + dyt[ph & 1023] + ((c >> 1) << 1);
        w[0] = (u16)(d >> 16); w[1] = (u16)d;
    }
    pos += 3;
}

void kefrens_frame(u16 t) {
    u32 *kb = (u32 *)kbuf;
    for (int i = 0; i < 2 * 11; i++) kb[i] = 0;
    u8 tr = chan_trig[0];
    u8 kick = tr == I_KICK || tr == I_KH || tr == I_CRASH, snare = tr == I_SH || tr == I_SNARE;
    scroller(t);
    hoff = (hoff + (kick ? 5 : 1)) & (PALN / 2 - 1);
    u16 *w = queue[buf] + Q_PAL + 13;
    for (u16 k = 0; k < NSH; k++, w += 11) {
        u32 pa = (u32)(kpal + k * KPN + hoff);
        w[2] = (u16)(pa >> 16); w[4] = (u16)pa;
    }
    show(cop[buf]);                   // takes effect at the next frame, after the queue has run
    // bar positions: two sines; the snare throws the curtain forward
    a += snare ? 60 : 5;
    b += 3;
    // the two per-line frequencies drift, so the ribbon morphs between lazy curves and tight twists
    s16 da = 6 + (s16)(muls16(fsin((u16)(t * 2)), 5) >> 15);
    s16 db = -10 - (s16)(muls16(fsin((u16)(t * 3 + 300)), 7) >> 15);
    KArgs k = { kbuf, &tab[0][0], sa, sb, 0x2c, 256, (u16)(a << 1), (u16)(da << 1), (u16)(b << 1), (u16)(db << 1), queue[buf] };
    buf ^= 1;
    { extern volatile u16 dbg[16]; dbg[12] = raster_line(); }
    kefrens(&k);
}
