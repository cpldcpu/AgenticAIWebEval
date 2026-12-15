// Part 2: Astrolabe — 100% procedural real-time 3D Blitter line+fill Glenz polyhedra
// with double-buffered 3 bitplanes, Copper twilight gradient, and sprite starfield.
#include "parts.h"

#define AST_W 320
#define AST_H 160
#define AST_BPL 40
#define AST_PBYTES (AST_BPL * AST_H) // 6400 B (6 planes = 38.4 KB)

static u8 *buf[2][3];
static u8 front_idx;

// Outer Octahedron (6 verts, 8 faces) + Inner Diamond (6 verts, 8 faces)
static const s8 oct_v[6][3] = {
    {  0,  76,   0 },
    {  0, -76,   0 },
    { 70,   0,   0 },
    {-70,   0,   0 },
    {  0,   0,  70 },
    {  0,   0, -70 },
};

static const u8 oct_f[8][4] = {
    // {v0, v1, v2, plane_mask (1..3 for outer crystal)}
    { 0, 4, 2, 1 }, { 0, 2, 5, 2 }, { 0, 5, 3, 1 }, { 0, 3, 4, 2 },
    { 1, 2, 4, 2 }, { 1, 5, 2, 1 }, { 1, 3, 5, 2 }, { 1, 4, 3, 1 },
};

static const s8 inner_v[6][3] = {
    {  0,  42,   0 },
    {  0, -42,   0 },
    { 36,   0,   0 },
    {-36,   0,   0 },
    {  0,   0,  36 },
    {  0,   0, -36 },
};

static const u16 ast_pal[8] = {
    0x001, // 0: sky/bg (overwritten by Copper)
    0x37b, // 1: crystal cyan-blue
    0x6be, // 2: bright ice cyan
    0x9ef, // 3: overlap highlight
    0xc73, // 4: inner warm amber
    0xfb5, // 5: amber + cyan blend
    0xfd8, // 6: pale gold
    0xfff, // 7: white core
};

typedef struct { s16 x, y, z; } V3;

static void rot_project(const s8 (*src)[3], V3 *dst, u16 n, u16 ax, u16 ay, u16 az, s16 scale) {
    s16 sx = fsin(ax), cx = fcos(ax);
    s16 sy = fsin(ay), cy = fcos(ay);
    s16 sz = fsin(az), cz = fcos(az);
    for (u16 i = 0; i < n; i++) {
        s16 x = (s16)(src[i][0] * 128);
        s16 y = (s16)(src[i][1] * 128);
        s16 z = (s16)(src[i][2] * 128);

        // Rotate X
        s16 y1 = (s16)((muls16(y, cx) - muls16(z, sx)) >> 14);
        s16 z1 = (s16)((muls16(y, sx) + muls16(z, cx)) >> 14);
        // Rotate Y
        s16 x2 = (s16)((muls16(x, cy) + muls16(z1, sy)) >> 14);
        s16 z2 = (s16)((muls16(z1, cy) - muls16(x, sy)) >> 14);
        // Rotate Z
        s16 x3 = (s16)((muls16(x2, cz) - muls16(y1, sz)) >> 14);
        s16 y3 = (s16)((muls16(x2, sz) + muls16(y1, cz)) >> 14);

        s16 denom = (s16)(340 + (z2 >> 7));
        if (denom < 120) denom = 120;
        s16 px = (s16)(160 + (s16)((muls16(x3, scale) / denom) >> 7));
        s16 py = (s16)(80 + (s16)((muls16(y3, scale) / denom) >> 7));
        if (px < 8) px = 8; if (px > 311) px = 311;
        if (py < 8) py = 8; if (py > 151) py = 151;
        dst[i].x = px;
        dst[i].y = py;
        dst[i].z = z2;
    }
}

static void draw_poly_tri(u8 **planes, V3 *v, u8 i0, u8 i1, u8 i2, u8 mask) {
    s16 x0 = v[i0].x, y0 = v[i0].y;
    s16 x1 = v[i1].x, y1 = v[i1].y;
    s16 x2 = v[i2].x, y2 = v[i2].y;
    for (u8 p = 0; p < 3; p++) {
        if (mask & (1 << p)) {
            blit_line_edge(x0, y0, x1, y1, planes[p], AST_BPL);
            blit_line_edge(x1, y1, x2, y2, planes[p], AST_BPL);
            blit_line_edge(x2, y2, x0, y0, planes[p], AST_BPL);
        }
    }
}

static void update_star_sprites(u16 t, u16 fade16) {
    for (u8 i = 0; i < 8; i++) {
        u16 *sp = (u16 *)spr_buf[i];
        u16 y0 = (u16)(54 + ((i * 29 + 11) % 210));
        u16 spd = (u16)(1 + (i & 3));
        u16 x0 = (u16)(128 + ((320 - ((t * spd + i * 43) % 320)) & 511));
        u16 y1 = (u16)(y0 + 3);
        sp[0] = (u16)((y0 << 8) | (x0 >> 1));
        sp[1] = (u16)((y1 << 8) | ((y0 & 0x100) >> 6) | ((y1 & 0x100) >> 7) | (x0 & 1));
        sp[2] = 0x4000; sp[3] = 0x0000;
        sp[4] = 0xe000; sp[5] = 0x4000;
        sp[6] = 0x4000; sp[7] = 0x0000;
        sp[8] = 0;      sp[9] = 0;
    }
    (void)fade16;
}

void astrolabe_enter(void) {
    for (u8 b = 0; b < 2; b++) {
        for (u8 p = 0; p < 3; p++) {
            buf[b][p] = chip_alloc_part(AST_PBYTES);
            blit_clear(buf[b][p], 20, AST_H);
        }
    }
    wait_blit();
    front_idx = 0;
    cop_tog = 0;
    astrolabe_frame();
}

void astrolabe_frame(void) {
    u16 t = part_frame;
    u8 back_idx = (u8)(front_idx ^ 1);
    u8 **back = buf[back_idx];

    for (u8 p = 0; p < 3; p++) blit_clear(back[p], 20, AST_H);

    // Subtle zoom pulse on beat
    s16 pulse_sc = (s16)(220 + (beat_pulse << 1));
    V3 ov[6], iv[6];
    rot_project(oct_v, ov, 6, (u16)(t * 7), (u16)(t * 11), (u16)(t * 5), pulse_sc);
    rot_project(inner_v, iv, 6, (u16)(1024 - t * 13), (u16)(t * 9), (u16)(t * 17), (s16)(pulse_sc + 20));

    blit_line_init(back[0], AST_BPL);

    // Outer crystal faces (front + back XORed into plane 0 & 1 for Glenz translucency!)
    for (u8 f = 0; f < 8; f++) {
        u8 i0 = oct_f[f][0], i1 = oct_f[f][1], i2 = oct_f[f][2];
        s32 cross = (s32)(ov[i1].x - ov[i0].x) * (ov[i2].y - ov[i0].y) -
                    (s32)(ov[i1].y - ov[i0].y) * (ov[i2].x - ov[i0].x);
        if (cross > 0) {
            draw_poly_tri(back, ov, i0, i1, i2, oct_f[f][3]);
        }
    }
    // Inner golden core (backface culled into bitplane 2 -> color 4..7)
    for (u8 f = 0; f < 8; f++) {
        u8 i0 = oct_f[f][0], i1 = oct_f[f][1], i2 = oct_f[f][2];
        s32 cross = (s32)(iv[i1].x - iv[i0].x) * (iv[i2].y - iv[i0].y) -
                    (s32)(iv[i1].y - iv[i0].y) * (iv[i2].x - iv[i0].x);
        if (cross > 0) {
            draw_poly_tri(back, iv, i0, i1, i2, 4);
        }
    }

    for (u8 p = 0; p < 3; p++) blit_area_fill(back[p], 20, AST_H);
    wait_blit();

    // Plot orbiting astrolabe meridian dots AFTER blit_area_fill so they don't trigger fill streaks!
    for (u8 k = 0; k < 16; k++) {
        u16 a = (u16)(k * 64 + t * 8);
        s16 cx = (s16)(160 + ((fsin(a) * 116) >> 14));
        s16 cy = (s16)(80 + ((fcos(a) * 38) >> 14) + ((fsin((u16)(a + t * 4)) * 20) >> 14));
        if (cx > 8 && cx < 311 && cy > 8 && cy < 151) {
            u8 *p = back[2] + (u32)mulu16((u16)cy, AST_BPL) + (cx >> 3);
            u8 bit = (u8)(0x80 >> (cx & 7));
            p[0] |= bit;
            p[AST_BPL] |= bit;
        }
    }

    // Present newly rendered buffer
    front_idx = back_idx;
    u16 fade16 = 16;
    if (t < 24) fade16 = (u16)((t * 16) / 24);
    if (song_bar >= 21 && song_row >= 8) {
        u16 rem = (u16)(15 - song_row);
        fade16 = (u16)(rem * 2);
        if (fade16 > 16) fade16 = 16;
    }

    update_star_sprites(t, fade16);

    u16 *cop = (cop_tog ^= 1) ? cop_a : cop_b;
    u16 *p = cop;
    // Start bitplanes at line 92 (160 lines -> 92..251), zero borders at 44..91 and 252..299
    p = cop_std_header(p, 0x0200, 3, buf[front_idx], 0, 0x2c81, 0x2cc1, 0x0038, 0x00d0);
    for (u8 i = 0; i < 8; i++) {
        u32 a = (u32)spr_buf[i];
        CMOVE(p, SPRPT(i), (u16)(a >> 16));
        CMOVE(p, SPRPT(i) + 2, (u16)(a & 0xffff));
    }
    cop_palette_fade(&p, ast_pal, 8, fade16, 0x000, 0);
    CMOVE(p, COLOR(17), col_lerp(0x000, 0x68c, fade16));
    CMOVE(p, COLOR(18), col_lerp(0x000, 0xfff, fade16));
    CMOVE(p, COLOR(19), col_lerp(0x000, 0xfd8, fade16));

    u8 wrapped = 0;
    u16 beat_glow = (u16)(beat_pulse >> 1);
    for (u16 y = 44; y < 300; y += 2) {
        cwait_pal(&p, y, 0x07, &wrapped);
        if (y == 92) CMOVE(p, BPLCON0, 0x3200);
        if (y == 252) CMOVE(p, BPLCON0, 0x0200);
        // Deep twilight Copper sky -> horizon glow -> dark sea
        u16 c;
        if (y < 180) {
            c = col_lerp(0x002, 0x215, (u16)((y - 44) * 16 / 136));
        } else if (y < 220) {
            c = col_lerp(0x215, col_lerp(0x524, 0xa53, beat_glow), (u16)((y - 180) * 16 / 40));
        } else {
            c = col_lerp(0x313, 0x001, (u16)((y - 220) * 16 / 80));
        }
        CMOVE(p, COLOR(0), col_lerp(0x000, c, fade16));
    }

    CEND(p);
    cop_swap(cop);
}
