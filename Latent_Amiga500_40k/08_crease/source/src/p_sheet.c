// The Miura fold: a whole sheet of parallelograms that folds and unfolds in one movement.
// Two bitplanes: plane 1 is the parity of the column, plane 2 the parity of the row, so the four colours
// are the four ways a face can lean. Only one tile of the pattern (two rows high) is drawn per frame, as
// a few filled zigzags. The Copper picks a row of the tile for every raster line: that repeats the
// pattern down the screen and also bends the paper, since a line may skip or repeat rows.
#include "parts.h"

#define STR 60                               // 480 pixels: 128 to the left of the 320-pixel screen, 32 to the right
#define ORG 128                              // the display is 368 wide and starts at -32
#define TROWS 66
#define TILE (STR * TROWS)
u16 *sheet_setup;
static u8 *tile[3][2];                       // drawn, shown, being cleared
static u16 *list[2], *setup[2], *rowptr[3];
static s8 *wave[2];                          // WLEN + 256 lines each, a whole number of waves in WLEN
#define WLEN 512
static u16 *steps, *cols;
static u16 *ramp;                            // 2 x 128: warm and cool side of the paper, 32 levels with both ends extended
typedef struct { u16 *cop; const u16 *rowptr; const s8 *w1, *w2; const u16 *step, *cols; u16 acc, pairs; } SheetArgs;
void sheet_lines(const SheetArgs *a);
void sheet_cols(u16 *d, const u16 *const *ramps, u16 n);
extern volatile u8 r_sheet;

#define REC 28                               // bytes per raster line in the list

void sheet_precalc(void) {
    steps = slow(512); cols = slow(36 * 8); ramp = slow(512);
    for (int w = 0; w < 2; w++) {
        wave[w] = slow(WLEN + 256);
        for (u16 i = 0; i < WLEN + 256; i++) wave[w][i] = (s8)mulf(w ? 34 : 50, fsin(i * (w ? 10 : 4)));
    }
    for (int b = 0; b < 3; b++) {
        u8 *t = chip64(2 * TILE + 2 * STR);
        tile[b][0] = t + STR; tile[b][1] = t + STR + TILE;
        rowptr[b] = slow(512);
        for (u16 r = 0; r < 256; r++) rowptr[b][r] = (u16)((u32)tile[b][0] + mulu16(r >> 2, STR) + (ORG - 32) / 8);
    }
    for (int b = 0; b < 2; b++) {
        setup[b] = chip(160); list[b] = chip(256UL * REC + 16);
        u16 *p = list[b];
        for (u16 i = 0; i < 256; i++) {
            CWAIT(p, 0x2c + i - 1, 0xe0);              // after the last fetch of the wide display
            CMOVE(p, BPLPT(0) + 2, 0); CMOVE(p, BPLPT(1) + 2, 0);
            for (int c = 0; c < 4; c++) CMOVE(p, COLOR(c), 0);
        }
        CEND(p);
    }
    // paper from deep shade to full light: 32 levels, the two sides of a fold tinted warm and cool
    static const u16 key[2][5] = { { 0x523, 0xa54, 0xe96, 0xfdb, 0xffe }, { 0x225, 0x558, 0x99b, 0xdde, 0xfff } };
    for (int s = 0; s < 2; s++) for (u16 i = 0; i < 128; i++) {
        u16 l = i < 48 ? 0 : i > 79 ? 31 : i - 48;
        ramp[s * 128 + i] = mix(key[s][l >> 3], key[s][(l >> 3) + 1], (l & 7) << 5);
    }
    sheet_setup = setup[0];
    r_sheet = 1;
}

static u16 base_now = 0xffff;

// One tile is drawn over two frames and shown for two: columns in the first, rows and the fill in the
// second. In between, the sideways glide goes on with the scroll register, one pixel a frame.
static s16 xs[32]; static u16 xn; static s16 tV, thx, tk;
static void tile_columns(u8 *pl, s16 xo, s16 S, s16 V, s16 hx, s16 hz) {
    // S: column pitch (8.8). V: how far odd columns sit lower. hx, hz: how far odd rows are displaced
    static Pt p[8];
    poly_stride = STR; poly_setup();
    s32 X = (s32)(xo + ORG) << 8; u16 n = 0;
    while (n < 30) { s16 x = (s16)(X >> 8); if (x > 336 + ORG) x = 336 + ORG; xs[n++] = x; if (X >= ((336L + ORG) << 8) && !(n & 1)) break; X += S; }
    xn = n; tV = V; thx = hx;
    s16 k = tk = 32 + hz, clip = V ? (s16)(muls16(hx, V) / (32 - hz)) : 0;      // where the wrapped edge enters the tile
    // the strip between column line i and line i + 1, for even i
    for (u16 i = 0; i + 1 < n; i += 2) {
        s16 a = xs[i], b = xs[i + 1];
        p[0].x = a; p[0].y = -1; p[1].x = a + hx; p[1].y = k - 1; p[2].x = a; p[2].y = 63;
        p[3].x = b + clip; p[3].y = 63; p[4].x = b + hx; p[4].y = k + V - 1;
        p[5].x = b; p[5].y = V - 1; p[6].x = b + clip; p[6].y = -1;
        xpoly(pl, p, 7);
    }
}
static void tile_rows(u8 *pl) {                                      // between the zigzags of row line 0 and row line 1
    static Pt p[64]; Pt *q = p;
    if (!xn) return;                                                 // the very first frame has no columns yet
    poly_stride = STR; poly_setup();
    for (u16 i = 0; i < xn; i++) { q->x = xs[i]; q++->y = (i & 1 ? tV : 0) - 1; }
    for (s16 i = xn - 1; i >= 0; i--) { q->x = xs[i] + thx; q++->y = (i & 1 ? tV : 0) + tk - 1; }
    xpoly(pl, p, q - p);
}

// fold: 0 flat .. 256 folded tight; rows: tile rows per raster line (6.10)
static void sheet_build(u16 t, s16 first, u16 fold, u16 rows, s16 light) {
    static u8 b, phase, tb, shown; static u16 glide; static s16 dx, dy;
    b ^= 1; phase ^= 1;
    if (!phase) {
        shown = tb; if (++tb == 3) tb = 0;                           // the tile drawn in the last two frames
        // light on the four kinds of face; the slope of the paper adds up to +-10 levels line by line
        const u16 *w = ramp + 48 + light - 11, *c = w + 128;
        const u16 *const r[4] = { w + dx + dy, c - dx + dy, w + dx - dy, c - dx - dy };
        sheet_cols(cols, r, 24);
        s16 co = fcos(fold), si = fsin(fold);
        // a flat face is 41 pixels wide; folding pulls the columns together and lets the zigzag grow
        s16 S = (s16)(20 * 256) + mulf(21 * 256, co), pair = S >> 7;
        glide -= 1700;                                               // part of a pair of columns; about two pixels
        s16 x = 160 + (s16)(mulu16(glide, pair) >> 16);
        while (x > -32) x -= pair;
        tile_columns(tile[tb][0], x, S, 3 + mulf(17, si) + mulf(4, co), mulf(14, si), mulf(5, si));
        dx = mulf(8, si); dy = mulf(5, si);
    } else {
        tile_rows(tile[tb][1]);
        blit_fill(tile[tb][0] - STR, 2 * TROWS, STR / 2, 0);
    }
    if (rows != base_now) {                                         // paper that leans away shows more rows per line
        base_now = rows;
        for (s16 s = -128; s < 128; s++) steps[s + 128] = (u16)(mulu16(rows, 256 + (u16)(muls16(s, s) >> 6) + s) >> 8);
    }
    u16 *p = setup[b];
    // first the pointers' high words, before the line's fetch begins: a write during it can get lost
    CMOVE(p, BPLPT(0), (u32)tile[shown][0] >> 16); CMOVE(p, BPLPT(1), (u32)tile[shown][1] >> 16);
    CMOVE(p, BPLCON0, 0x0200);
    p = cop_sprites(p, 0);                                          // whatever uses sprites above a cut has finished there
    CMOVE(p, DIWSTRT, 0x2c61); CMOVE(p, DIWSTOP, 0x2cd1);
    CMOVE(p, DDFSTRT, 0x0028); CMOVE(p, DDFSTOP, 0x00d8);
    CMOVE(p, BPLCON1, phase ? 0x00 : 0x11);
    u32 at = (u32)list[b] + mulu16(first, REC);
    CMOVE(p, 0x084, at >> 16); CMOVE(p, 0x086, at & 0xffff);
    CWAIT(p, 0x2c + first - 1, 0xdc);                               // the planes come back after this line's fetch
    CMOVE(p, BPLCON0, 0x2200); CMOVE(p, 0x08a, 0);
    SheetArgs g = { (u16 *)at + 3, rowptr[shown], wave[0] + first + ((t * 2) & (WLEN - 1)), wave[1] + first + ((0 - t * 3) & (WLEN - 1)),
                    steps + 128, cols + 11 * 4, (u16)(t * 90 + mulu16(rows, first)), (u16)(256 - first) >> 1 };
    if (g.pairs) sheet_lines(&g);
    if (phase) blit_clear(tile[tb == 2 ? 0 : tb + 1][0] - STR, 2 * TROWS, STR / 2, 0);     // for the next frame
    sheet_setup = setup[b];
}

void sheet_draw(u16 t, s16 first) {
    // t counts from the moment the sheet starts to slide over the title, two bars before its own part
    u16 u = t > 2 * BAR_FRAMES ? t - 2 * BAR_FRAMES : 0;
    u16 fold = ease(u, 0, BAR_FRAMES) * 3 >> 2;                    // the first crease on the first beat
    if (u > BAR_FRAMES) {
        s16 br = fcos((u16)((u - BAR_FRAMES) * 1024UL / (2 * BAR_FRAMES)));   // then it breathes, two bars a breath
        fold = 118 + (s16)(mulf(74, br));
    }
    sheet_build(t, first, fold, 0x0400, 19);
}

void sheet_enter(void) { }
void sheet_frame(u16 t) {
    sheet_draw(t + 2 * BAR_FRAMES, 0);
    CUSTL(COP1LC) = (u32)sheet_setup;
    if (t >= 20 && t < 28) blit_clear(shared[0] + (t - 20) * 6080UL, 304, ROWB / 4, 0);      // the title's memory, for the crane
}
