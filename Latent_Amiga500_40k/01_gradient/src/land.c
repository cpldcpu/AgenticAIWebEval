// LOSS LANDSCAPE: a loss surface rendered once at boot (floating horizon, 3 planes), a copper
// sky, and a sprite ball running gradient descent with momentum on that same surface.
#include "parts.h"

#define GX 64
#define GZ 40
#define NPATH 240
static s16 hgt[GZ][GX];                 // height, 1/16 pixel units at unit depth
static s16 path_x[NPATH], path_y[NPATH], path_l[NPATH];
static u16 *ball;                        // sprite data (chip)
static u16 *land_pal;                    // colour moves in the copper list (value words)
static u8 *lp[3];

static s16 height_at(int i, int j) {
    s32 dx = i - 42, dz = j - 9;
    s32 bowl = (dx * dx * 3 + dz * dz * 7) / 12;
    s32 r1 = ((s32)fsin(i * 48) * fsin(j * 70 + 200)) >> 21;
    s32 r2 = fsin(i * 23 + j * 41) >> 9;
    return (s16)(bowl + r1 + r2 + 96);
}

// bilinear height at grid position (x, z) in 1/256 cells
static s32 hbil(s32 x, s32 z) {
    if (x < 0) x = 0; if (x > (GX - 1) * 256 - 1) x = (GX - 1) * 256 - 1;
    if (z < 0) z = 0; if (z > (GZ - 1) * 256 - 1) z = (GZ - 1) * 256 - 1;
    int i = x >> 8, j = z >> 8; s32 fx = x & 255, fz = z & 255;
    s32 a = hgt[j][i] * (256 - fx) + hgt[j][i + 1] * fx;
    s32 b = hgt[j + 1][i] * (256 - fx) + hgt[j + 1][i + 1] * fx;
    return (a * (256 - fz) + b * fz) >> 16;
}

static s16 depth8(s32 z) { return (s16)(512 + ((z * 31) >> 8)); }        // z in 1/256 cells
static s16 proj_x(s32 x, s16 d) { return (s16)(160 + ((x - 8064) * 1640 / 128) / d); }
static s16 proj_y(s32 h, s16 d) { return (s16)(96 + (60000 - h * 37) / d); }

static void fill(int x, int y0, int y1, int c) {
    if (y0 < 0) y0 = 0;
    if (y1 > 256) y1 = 256;
    u16 off = (u16)(y0 * ROWB + (x >> 3));
    u8 bit = (u8)(0x80 >> (x & 7));
    for (int p = 0; p < 3; p++) if (c & (1 << p)) {
        u8 *d = lp[p] + off;
        for (int y = y0; y < y1; y++, d += ROWB) *d |= bit;
    }
}

static void text3(int col, int y, const char *s) { for (int p = 0; p < 3; p++) text(lp[p], col, y, s); }

void land_prerender(void) {
    for (int p = 0; p < 3; p++) { lp[p] = plane[1 + p]; blit_clear(lp[p], PLANE_SIZE); }
    for (int j = 0; j < GZ; j++) for (int i = 0; i < GX; i++) hgt[j][i] = height_at(i, j);

    static s16 hz[320], sx[GX], sy[GX];
    for (int x = 0; x < 320; x++) hz[x] = 256;
    for (int j = 0; j < GZ; j++) {                       // front to back
        s16 d = depth8((s32)j << 8);
        for (int i = 0; i < GX; i++) { sx[i] = proj_x((s32)i << 8, d); sy[i] = proj_y(hgt[j][i], d); }
        for (int i = 0; i < GX - 1; i++) {
            int x0 = sx[i], x1 = sx[i + 1];
            if (x1 <= x0) continue;
            s32 y = (s32)sy[i] << 8, dy = (((s32)sy[i + 1] - sy[i]) << 8) / (x1 - x0);
            int hmid = (hgt[j][i] + hgt[j][i + 1]) >> 1;
            int band = 1 + (hmid - 60) / 70; if (band < 1) band = 1; if (band > 6) band = 6;
            for (int x = x0; x < x1; x++, y += dy) {
                if (x < 0 || x >= 320) continue;
                int yy = (int)(y >> 8);
                if (yy < hz[x]) {
                    fill(x, yy, j ? hz[x] : yy + 3, band);     // the front row is a thin edge
                    if (j % 3 == 0 || ((i & 3) == 0 && x == x0)) fill(x, yy, yy + 1, 7);
                    hz[x] = (s16)yy;
                }
            }
        }
    }
    text3(1, 8, "LOSS LANDSCAPE");
    text3(1, 20, "GRADIENT DESCENT, MOMENTUM 0.97");

    // gradient descent with momentum from a high point at the back left
    s32 px = 6 << 8, pz = 33 << 8, vx = 0, vz = 0;
    for (int n = 0; n < NPATH; n++) {
        s32 h = hbil(px, pz);
        s16 d = depth8(pz);
        path_x[n] = proj_x(px, d);
        path_y[n] = proj_y(h + 40, d);
        path_l[n] = (s16)h;
        s32 gx = hbil(px + 64, pz) - hbil(px - 64, pz);
        s32 gz = hbil(px, pz + 64) - hbil(px, pz - 64);
        vx = vx * 248 / 256 - gx * 5;
        vz = vz * 248 / 256 - gz * 5;
        px += vx >> 2; pz += vz >> 2;
    }

    // ball sprite: 16x16, colours 1 outline, 2 body, 3 highlight
    ball = chip_alloc((2 + 16 * 2 + 2) * 2);
    for (int r = 0; r < 16; r++) {
        u16 a = 0, b = 0;
        for (int c = 0; c < 16; c++) {
            int dx = 2 * c - 15, dy = 2 * r - 15, d2 = dx * dx + dy * dy;
            int col = 0;
            if (d2 < 200) col = d2 > 140 ? 1 : ((dx + 6) * (dx + 6) + (dy + 6) * (dy + 6) < 40 ? 3 : 2);
            if (col & 1) a |= 0x8000 >> c;
            if (col & 2) b |= 0x8000 >> c;
        }
        ball[2 + r * 2] = a; ball[3 + r * 2] = b;
    }
    ball[34] = ball[35] = 0;
}

static const u16 bands[8] = { 0x000, 0x213, 0x325, 0x337, 0x268, 0x2a7, 0x9c4, 0xdff };
static const u16 sky[16] = { 0x002, 0x003, 0x013, 0x014, 0x024, 0x125, 0x225, 0x326,
                             0x426, 0x526, 0x635, 0x744, 0x853, 0x962, 0xa71, 0xb81 };

void land_enter(void) {
    u16 *p = cop_screen(cop_a, 3, lp, ball);
    land_pal = p + 1;
    p = cop_palette(p, bands, 8);
    CMOVE(p, COLOR(17), 0x113); CMOVE(p, COLOR(18), 0xddd); CMOVE(p, COLOR(19), 0xfff);
    for (int i = 0; i < 16; i++) {                       // sky: 16 steps of 7 lines
        CWAIT(p, VTOP + i * 7, 0x07);
        CMOVE(p, COLOR(0), sky[i]);
    }
    CWAIT(p, VTOP + 112, 0x07); CMOVE(p, COLOR(0), 0x000);
    CEND(p);
    show(cop_a);
}

static void set_sprite(u16 *spr, int x, int y, int h) {
    int vs = VTOP + y, ve = vs + h, hs = 0x80 + x;
    spr[0] = (u16)(((vs & 0xff) << 8) | ((hs >> 1) & 0xff));
    spr[1] = (u16)(((ve & 0xff) << 8) | ((vs >> 8) & 1) << 2 | ((ve >> 8) & 1) << 1 | (hs & 1));
}

void land_frame(void) {
    u16 pf = part_frame;
    u32 t = (u32)pf * (NPATH - 1) * 16 / 1100;            // path position, 1/16 steps
    if (t > (NPATH - 1) * 16) t = (NPATH - 1) * 16;
    u16 n = (u16)(t >> 4), f = (u16)(t & 15), n1 = n + 1 < NPATH ? n + 1 : n;
    int x = path_x[n] + (((path_x[n1] - path_x[n]) * f) >> 4);
    int y = path_y[n] + (((path_y[n1] - path_y[n]) * f) >> 4);
    set_sprite(ball, x - 8, y - 16, 16);
    // trail on the surface
    if (x >= 0 && x < 320 && y > 2) fill(x, y - 2, y - 1, 7);

    // palette: bands breathe with the kick, the band at the ball's height glows
    static u8 fl;
    if (chan_trig[0] == I_BREAK_A || chan_trig[0] == I_BREAK_B || chan_trig[0] == I_KICK) fl = 8; else if (fl) fl--;
    int band = 1 + (path_l[n] - 60) / 70; if (band < 1) band = 1; if (band > 6) band = 6;
    for (int i = 1; i < 7; i++) {
        u16 c = bands[i];
        if (i == band) c = (u16)(c + 0x222);         // the ball's band lights up
        land_pal[i * 2] = c;
    }
    land_pal[14] = fl > 4 ? 0xfff : bands[7];

    if ((pf & 7) == 0) {
        char s[41] = "STEP 000   LOSS 00.00";
        put_dec(s + 5, n, 3);
        u32 l = (u32)(path_l[n] > 0 ? path_l[n] : 0) * 100 / 16 / 10;
        put_dec(s + 16, l / 100, 2); put_dec(s + 19, l % 100, 2);
        text3(1, 36, s);
    }
}
