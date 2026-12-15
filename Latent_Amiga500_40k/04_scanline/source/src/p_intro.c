// Part 1: rainbow copper bars fade in with the first kicks, the chrome logo drops in at bar 2
// and bounces, a copper sheen runs over it, and the title appears in a copper gradient.
// The copper list has a fixed layout; each frame the blitter and a few CPU writes update its values.
#include "parts.h"
#include "gfxdata.h"

volatile u8 intro_ready;
static u16 *cop[2];
static u8 buf;
static u8 *logo[4], *title, *sub;
#define LINES 256
#define NB 7
#define TITLE_Y 150
#define SUB_Y 206

// fixed copper layout, 16 words per line: WAIT, COLOR0, BPLCON0, COLOR13, COLOR14, COLOR1, X, X
// (X = BPL1PT on the title lines, the PAL wrap WAIT on line 211, else a dummy COLOR31 move).
// Value columns are rewritten by column blits; the CPU writes only the bars, title and sheen.
#define STRIDE 32
#define V_C0 3
#define V_CON 5
#define V_C13 7
#define V_C14 9
#define V_C1 11
static u16 *rows[2], *hdr[2];          // first line of the layout, logo pointer words
static u16 *bg;                        // chip: 2 x 256 background colours (normal, kick flash)
static const u16 hue[NB][8] = {
    { 0x200, 0x400, 0x701, 0xa12, 0xd34, 0xf67, 0xf9a, 0xfde },     // red
    { 0x210, 0x420, 0x740, 0xa60, 0xd81, 0xfa3, 0xfc7, 0xfec },     // orange
    { 0x220, 0x440, 0x770, 0xaa1, 0xcc3, 0xee5, 0xff8, 0xffd },     // yellow
    { 0x020, 0x040, 0x071, 0x0a3, 0x2c5, 0x5e7, 0x8f9, 0xdfe },     // green
    { 0x022, 0x044, 0x077, 0x0aa, 0x2cd, 0x5ef, 0x9ff, 0xdff },     // cyan
    { 0x003, 0x015, 0x128, 0x24b, 0x36d, 0x68f, 0x9af, 0xdef },     // blue
    { 0x203, 0x305, 0x518, 0x72b, 0x94d, 0xb6f, 0xd9f, 0xfdf },     // violet
};
static const u16 title_grad[32] = {
    0xfff, 0xffe, 0xffd, 0xffb, 0xff9, 0xfe8, 0xfd7, 0xfc6, 0xfb5, 0xfa4, 0xf93, 0xf82, 0xf71, 0xf60, 0xe50, 0xd40,
    0xc30, 0xb20, 0xa10, 0x901, 0x812, 0x723, 0x634, 0x545, 0x456, 0x367, 0x278, 0x389, 0x49a, 0x5ab, 0x6bc, 0x7cd,
};

void intro_alloc(void) {
    for (int i = 0; i < 2; i++) cop[i] = chip(LINES * STRIDE + 1024);
    for (int p = 0; p < 4; p++) logo[p] = chip(LOGO_W / 8 * LOGO_H);
    title = chip(40 * 32);
    sub = chip(40 * 8);
    bg = chip(2 * LINES * 2);
}

void intro_precalc(void) {
    for (int p = 0; p < 4; p++) {
        const u8 *s = logo_bpl + (u32)p * (LOGO_W / 8 * LOGO_H);
        for (u16 i = 0; i < LOGO_W / 8 * LOGO_H; i++) logo[p][i] = s[i];
    }
    text32(title, 40, 2, 0, "SCANLINE");
    const char *st = "A 40K DEMO FOR THE AMIGA 500";
    text8(sub, 40, (40 - text_len(st)) / 2, 0, st);
    for (u16 y = 0; y < LINES; y++) {
        u16 c = y < 160 ? (y >> 6) : ((LINES - y) >> 5);
        bg[y] = c; bg[LINES + y] = c + 0x112;
    }
    for (int i = 0; i < 2; i++) {
        u16 *p = cop_header(cop[i], 0, 0);
        p = cop_sprites(p, 0);
        for (int c = 0; c < 16; c++) CMOVE(p, COLOR(c), logo_pal[c]);
        hdr[i] = p;
        for (int k = 0; k < 4; k++) CPTR(p, BPLPT(k), logo[k]);
        rows[i] = p;
        for (u16 y = 0; y < LINES; y++) {
            CWAIT(p, 0x2c + y, 0x07);
            CMOVE(p, COLOR(0), 0); CMOVE(p, BPLCON0, 0x0200);
            CMOVE(p, COLOR(13), logo_pal[13]); CMOVE(p, COLOR(14), logo_pal[14]);
            CMOVE(p, COLOR(1), y >= SUB_Y ? 0xcce : logo_pal[1]);
            if (y == TITLE_Y) CPTR(p, BPLPT(0), title);
            else if (y == SUB_Y) CPTR(p, BPLPT(0), sub);
            else {
                CMOVE(p, COLOR(31), 0);
                if (y == 0xff - 0x2c) CWAIT(p, 0xff, 0xde); else CMOVE(p, COLOR(31), 0);
            }
        }
        CEND(p);
    }
    intro_ready = 1;
}

static s16 ly, lv;          // logo top line and speed, 8.4 fixed point
static u16 flash;
void intro_enter(void) { ly = -90 << 4; lv = 0; flash = 0; }

static u8 kicked(void) { u8 t = chan_trig[0]; return t == I_KH || t == I_KICK || t == I_CRASH; }

void intro_frame(u16 t) {
    u16 bar = audio_on ? song_bar : 0;
    u16 bf = audio_on ? (u16)(bar * BAR_FRAMES + bar_frame()) : 0;   // frames since the music started
    if (kicked()) flash = 6;
    // logo drop from bar 2 with bounces, floor at line 26
    if (bar >= 2) {
        lv += 7; ly += lv;
        if (ly > (26 << 4)) { ly = 26 << 4; lv = -(lv * 9 >> 4); if (lv > -12) lv = 0; }
    }
    s16 top = ly >> 4, lend = top + LOGO_H;
    u16 l0 = top < 0 ? 0 : (u16)top, l1 = lend < 0 ? 0 : (u16)lend;
    u16 skip = top < 0 ? (u16)-top : 0;
    u16 *hp = hdr[buf], *r = rows[buf];
    for (int i = 0; i < 4; i++) { u32 a = (u32)(logo[i] + skip * 40); hp[i * 4 + 1] = (u16)(a >> 16); hp[i * 4 + 3] = (u16)a; }

    // blitter: background colours, BPLCON0 regions, chrome colours under the sheen
    col_copy(r + V_C0, bg + (flash > 3 ? LINES : 0), LINES, STRIDE);
    col_fill(r + V_CON, 0x0200, LINES, STRIDE);
    col_fill(r + V_CON + l0 * 16, 0x4200, l1 - l0, STRIDE);
    u16 title_on = bar >= 5 ? (bar == 5 ? bar_frame() / 3 : 32) : 0;     // wipe in over a bar
    col_fill(r + V_CON + TITLE_Y * 16, 0x1200, title_on, STRIDE);   // plane on only for wiped rows
    if (bar >= 6) col_fill(r + V_CON + SUB_Y * 16, 0x1200, 8, STRIDE);
    col_fill(r + V_C13, logo_pal[13], LOGO_H + 30, STRIDE);
    col_fill(r + V_C14, logo_pal[14], LOGO_H + 30, STRIDE);
    if (flash) flash--;

    // CPU meanwhile: title gradient (a column the blitter does not touch)
    {
        u16 *q = r + V_C1 + TITLE_Y * 16, o = t >> 1;
        for (u16 i = 0; i < 32; i++, q += 16) *q = i < title_on ? title_grad[(i + o) & 31] : 0;
    }
    wait_blit();
    // sheen: four white lines over the chrome
    {
        u16 sl = (t * 3) % 160 - 40 + l0;
        for (u16 i = 0; i < 4; i++, sl++)
            if (sl < l1) { r[V_C13 + sl * 16] = 0xfff; r[V_C14 + sl * 16] = 0xfff; }
    }
    // rainbow bars into the COLOR0 column
    s16 lvl = (s16)(bf < 192 ? bf >> 4 : 12) - 12;          // fade in over the first two bars
    for (u16 b = 0; b < NB; b++) {
        s16 yc = 120 + (fsin((u16)(t * 5 + b * 146)) >> 9) + (fsin((u16)(t * 3 + b * 230)) >> 10);
        const u16 *h = hue[b];
        u16 *q = r + V_C0 + yc * 16;
        for (s16 i = 0; i < 15; i++, q += 16) {
            s16 k = (i < 8 ? i : 14 - i) + lvl;
            if (k >= 0 && (u16)(yc + i) < LINES) *q = h[k > 7 ? 7 : k];
        }
    }
    show(cop[buf]);
    buf ^= 1;
}
