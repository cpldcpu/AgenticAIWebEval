// Part 6, bars 56-64: the drying line. It starts on the enlarger's last frame, the finished print on
// white paper; the paper around it darkens to the wall (grey 0's level, a palette change), and the
// print hangs from a wire by two pegs. It sways (per-line BPLCON1: rows further below the pegs move
// further, a pendulum's shear) while the credits type themselves underneath. Lights off: grain, black.
// Canvas slot 0 (free since the sheet): a copy of the stairs print (slot 2) with the wall around it.
#include "parts.h"
#include "art.h"

volatile u8 line_ready;
static Dev d;
static u8 lvl[8] = { 255, 0, 62, 104, 146, 186, 224, 255 };   // grey 0: the wall, paper white at first

#define WIRE 18
// the print's rim: x 16..304 (over the photo's outer 8 pixels each side), y 24..232
#define PY0 24
#define PY1 232
#define TY 236                          // credits baseline row

static void fill_rows(const Canvas *c, u16 y0, u16 h, u8 g) {
    for (int k = 0; k < 3; k++) {
        u32 v = (g >> k) & 1 ? 0xffffffffUL : 0, *p = (u32 *)(c->pl[k] + mulu16(y0, CROWB));
        for (u16 n = 0, e = (u16)mulu16(h, CROWB / 4); n < e; n++) p[n] = v;
    }
}
static void fill_cols(const Canvas *c, u16 xb, u16 y0, u16 y1, u8 g) {   // one byte column
    for (int k = 0; k < 3; k++) {
        u8 v = (g >> k) & 1 ? 0xff : 0, *p = c->pl[k] + mulu16(y0, CROWB) + xb;
        for (u16 y = y0; y < y1; y++, p += CROWB) *p = v;
    }
}
static void box(const Canvas *c, u16 x0, u16 y0, u16 w, u16 h, u8 g) {
    for (u16 y = y0; y < y0 + h; y++) for (u16 x = x0; x < x0 + w; x++) canvas_set(c, x, y, g);
}

static void credits_layout(void);
void line_precalc(void) {
    const Canvas *c = &cv[0], *s = &cv[2];
    for (int k = 0; k < 3; k++) {                  // the stairs print as the enlarger leaves it
        const u32 *a = (const u32 *)(s->pl[k] - 4 - 4 * CROWB);
        u32 *b = (u32 *)(c->pl[k] - 4 - 4 * CROWB);
        for (u16 n = 0; n < (CROWB * (CROWS + 8) + 8) / 4; n++) b[n] = a[n];
    }
    fill_rows(c, 0, PY0, 0); fill_rows(c, PY1, CROWS - PY1, 0);
    // the rim's sides at bytes 2 and 37 (x 16..24, 296..304): a sway to the left shows up to 8 pixels
    // of the row before at the left edge (x 304..311), which must be wall
    for (u16 b = 0; b < 2; b++) { fill_cols(c, b, PY0, PY1, 0); fill_cols(c, 38 + b, PY0, PY1, 0); }
    fill_cols(c, 2, PY0, PY1, 7); fill_cols(c, 37, PY0, PY1, 7);
    box(c, 0, WIRE, 312, 1, 3); box(c, 0, WIRE + 1, 312, 1, 2);          // the wire and its shadow (not into the wrapped column)
    static const u16 peg[2] = { 70, 240 };
    for (int i = 0; i < 2; i++) {                  // wooden pegs: lit edge, body, shade, the spring
        u16 x = peg[i];
        box(c, x, WIRE - 8, 10, 30, 5); box(c, x, WIRE - 8, 2, 30, 6); box(c, x + 8, WIRE - 8, 2, 30, 3);
        box(c, x + 4, WIRE - 8, 2, 30, 4); box(c, x - 1, WIRE + 2, 12, 3, 2);
    }
    credits_layout();
    line_ready = 1;
}

void line_enter(void) {
    d.a = &cv[0]; d.ax = d.ay = 0; d.bmode = B_GRAIN; d.four = 0; d.spr = 0; d.red = 0; d.neg = 0;
    d.ripple = 0; d.lv = lvl; d.t = 256; d.base = 255; d.grain = 44; d.film = 4; d.light = 256;
    d.tone_r = 256; d.tone_g = 252; d.tone_b = 234;     // as the enlarger part ends: the room lights
    lvl[0] = 255;
}

// the credits, typed one letter every 2 frames, held, then cleared; 128 frames each from frame 96
static const char *const credits[] = {
    "DEVELOPER BY LATENT",
    "CODE AND MUSIC: CLAUDE",
    "PHOTOS AND LETTERS: CODEX",
    "DIRECTED BY AZURE",
    "AN AI PRODUCTION",
};
#define NCRED 5
static u16 tx, tn;                      // where the next letter goes; the credit's length
static u16 cx0[NCRED], clen[NCRED]; static u8 cbig[NCRED];   // laid out in line_precalc, not in a frame
static void credits_layout(void) {
    for (u16 k = 0; k < NCRED; k++) {
        const char *s = credits[k];
        cbig[k] = text_width(s, 1) <= 300;
        cx0[k] = (u16)((320 - text_width(s, cbig[k])) >> 1);
        u16 n = 0; while (s[n]) n++;
        clen[k] = n;
    }
}
static const Canvas *tc;
void line_frame(u16 t_) {
    (void)t_;
    s16 st = (s16)(song_pos() - 56 * BAR_FRAMES);
    u16 t = st < 0 ? 0 : (u16)st;
    // the wall: paper white to near black over a bar's first half
    lvl[0] = (u8)(255 - (mulu16(ease(t, 8, 6), 235) >> 8));
    // credits
    if (t >= 96 && t < 96 + NCRED * 128) {
        u16 k = (u16)((t - 96) >> 7), f = (u16)((t - 96) & 127);
        const char *s = credits[k];
        u8 big = cbig[k];
        tc = &cv[0];
        if (f == 0) { tx = cx0[k]; tn = clen[k]; }
        if (!(f & 1) && (f >> 1) < tn) tx = text_char_or(tx, TY, s[f >> 1], big, tc->pl, CROWB);   // returns the next x
        if (f == 125 && k < NCRED - 1) fill_rows(&cv[0], TY - 2, CROWS - (TY - 2), 0);   // the last one stays     // apart from the next credit's start
    }
    // lights off over the last bar and a half: back into the grain, then black
    u16 off = ease(t, 6 * BAR_FRAMES + 72, 7);
    d.t = (u16)(256 - off);
    d.base = (u8)(255 - (mulu16(off, 255) >> 8));
    d.light = (u16)(256 - ease(t, 7 * BAR_FRAMES + 64, 5));
    dev_frame(&d);
    // the sway: a slow swing, growing in and dying away; rows below the pegs shift in proportion
    u16 env = (u16)(ease(t, 24, 8) - ease(t, 6 * BAR_FRAMES, 8));
    s16 sw = (s16)(muls16(fsin((u16)mulu16(t, 7)), (s16)env) >> 8);          // Q15
    s16 amp = (s16)(muls16(sw, 7) >> 15);                                    // -7..7 at the bottom rim
    if (amp) {
        u16 *lc = dev_line_con1();
        wait_blit();
        // shift amp * (y - PY0) / 208, stepped: 315 = 65536 / 208 (no multiply per row)
        s32 acc = 0, step = muls16(amp, 315);
        lc += mulu16(PY0, DEV_LSTRIDE / 2);
        for (u16 y = PY0; y < PY1; y++, lc += DEV_LSTRIDE / 2, acc += step)
            *lc = (u16)((8 + (s16)(acc >> 16)) | (8 << 4));
    }
}
