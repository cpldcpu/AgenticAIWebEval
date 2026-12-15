// Part 4: Solar Corona — 100% procedural 50 fps time-shifted 4-plane ring tunnel.
// Pre-renders 16 frames of 320x160 1-bpp warped solar geometry into the Chip part arena
// (~102.4 KB), then animates at locked 50 fps purely by Copper BPL1..4PT pointer cycling!
#include "parts.h"

#define COR_W 320
#define COR_H 128
#define COR_BPL 40
#define COR_PBYTES (COR_BPL * COR_H) // 5120 B (8 frames = 40960 B)
#define COR_FRAMES 8

static u8 *ring[COR_FRAMES];

// Three luminous 16-color palettes (overlapping 4 planes create translucent light blends)
static const u16 cor_pals[3][16] = {
    { // Molten Solar Gold & Crimson
      0x000, 0x301, 0x611, 0x922, 0xb41, 0xd62, 0xe83, 0xfb5,
      0x513, 0x824, 0xb33, 0xd53, 0xe84, 0xfb6, 0xfd9, 0xfff
    },
    { // Aegean Turquoise & Amber
      0x001, 0x024, 0x046, 0x168, 0x289, 0x4ab, 0x7cd, 0xaff,
      0x432, 0x742, 0xa63, 0xc84, 0xeb5, 0xfd7, 0xffe, 0xfff
    },
    { // Electric Indigo & Coral
      0x001, 0x204, 0x416, 0x628, 0x83a, 0xa5b, 0xc8c, 0xfbf,
      0x412, 0x823, 0xb44, 0xe65, 0xf86, 0xfb8, 0xfdc, 0xfff
    }
};

static void prerender_rings(void) {
    // Compute 1 quadrant (160 x 64) tunnel depth+spoke pattern in temporary 10.2 KB scratch,
    // then mirror 4-way into the 8 1-bpp Chip buffers (< 0.15s)!
    u8 *q_depth = (u8 *)sys_alloc(160 * 64, 0);
    if (!q_depth) return;
    for (u16 y = 0; y < 64; y++) {
        for (u16 x = 0; x < 160; x++) {
            u16 ax = x, ay = (u16)(y * 2); // aspect-corrected
            u16 mx = ax > ay ? ax : ay;
            u16 mn = ax > ay ? ay : ax;
            u16 dist = (u16)(mx + (mn >> 1) - (mn >> 3));
            if (dist < 6) dist = 6;
            u16 depth = (u16)(640 / dist);
            s16 petal = fsin((u16)((ax * 5 - ay * 3) * 4)) >> 13;
            q_depth[y * 160 + x] = (u8)((depth + petal) & 15);
        }
    }

    for (u8 f = 0; f < COR_FRAMES; f++) {
        u8 *dst = ring[f];
        for (u16 qy = 0; qy < 64; qy++) {
            u16 yt = (u16)(63 - qy);
            u16 yb = (u16)(64 + qy);
            u8 *row_t = dst + (u32)yt * COR_BPL;
            u8 *row_b = dst + (u32)yb * COR_BPL;
            const u8 *qd = q_depth + qy * 160;
            for (u16 bx = 0; bx < 20; bx++) {
                u8 b_r = 0, b_l = 0;
                u16 xbase = (u16)(bx << 3);
                for (u8 k = 0; k < 8; k++) {
                    u8 d = qd[xbase + k];
                    u8 on = (u8)(((u8)(d - f) & 7) < 2);
                    if (on) {
                        b_r |= (u8)(0x80 >> k);
                        b_l |= (u8)(1 << k);
                    }
                }
                row_t[20 + bx] = b_r;
                row_b[20 + bx] = b_r;
                row_t[19 - bx] = b_l;
                row_b[19 - bx] = b_l;
            }
        }
    }
    sys_free(q_depth, 160 * 64);
}

static void update_corona_sprites(u16 t) {
    for (u8 i = 0; i < 8; i++) {
        u16 *sp = (u16 *)spr_buf[i];
        u16 a = (u16)(t * 14 + i * 128);
        u16 rad = (u16)(42 + ((i & 1) ? 28 : 0) + (beat_pulse << 1));
        u16 x0 = (u16)(288 + ((fcos(a) * rad) >> 14));
        u16 y0 = (u16)(172 + ((fsin(a) * (rad >> 1)) >> 14));
        u16 y1 = (u16)(y0 + 3);
        sp[0] = (u16)((y0 << 8) | (x0 >> 1));
        sp[1] = (u16)((y1 << 8) | ((y0 & 0x100) >> 6) | ((y1 & 0x100) >> 7) | (x0 & 1));
        sp[2] = 0x6000; sp[3] = 0x0000;
        sp[4] = 0xf000; sp[5] = 0x6000;
        sp[6] = 0x6000; sp[7] = 0x0000;
        sp[8] = 0;      sp[9] = 0;
    }
}

void corona_enter(void) {
    for (u8 f = 0; f < COR_FRAMES; f++) {
        ring[f] = chip_alloc_part(COR_PBYTES);
    }
    prerender_rings();
    cop_tog = 0;
    corona_frame();
}

void corona_frame(void) {
    u16 t = part_frame;
    u16 fade16 = 16;
    if (t < 16) fade16 = t;
    if (song_bar >= 45 && song_row >= 8) {
        u16 rem = (u16)(15 - song_row);
        fade16 = (u16)(rem * 2);
        if (fade16 > 16) fade16 = 16;
    }

    // Locked 50 fps ring cycling across 4 bitplanes (t, t+2, t+4, t+6)
    u16 step = (u16)((t >> 1) & 7);
    u8 *planes[4] = {
        ring[(step) & 7],
        ring[(step + 2) & 7],
        ring[(step + 4) & 7],
        ring[(step + 6) & 7],
    };

    // Palette theme switches per 4-bar phrase
    u8 p0 = (u8)(((song_bar - 34) >> 2) % 3);
    u8 p1 = (u8)((p0 + 1) % 3);
    u16 morph = (u16)((((song_bar - 34) & 3) * 16 + song_row) * 16 / 64);
    u16 flash = (u16)(beat_pulse > 12 ? (beat_pulse - 12) : 0);

    update_corona_sprites(t);

    u16 *cop = (cop_tog ^= 1) ? cop_a : cop_b;
    u16 *p = cop;
    p = cop_std_header(p, 0x0200, 4, planes, 0, 0x2c81, 0x2cc1, 0x0038, 0x00d0);
    CMOVE(p, BPLCON1, 0x0000);

    for (u8 i = 0; i < 8; i++) {
        u32 a = (u32)spr_buf[i];
        CMOVE(p, SPRPT(i), (u16)(a >> 16));
        CMOVE(p, SPRPT(i) + 2, (u16)(a & 0xffff));
    }
    CMOVE(p, COLOR(17), col_lerp(0x000, 0xf83, fade16));
    CMOVE(p, COLOR(18), col_lerp(0x000, 0xffd, fade16));
    CMOVE(p, COLOR(19), col_lerp(0x000, 0xfff, fade16));

    for (u16 i = 0; i < 16; i++) {
        u16 mc = col_lerp(cor_pals[p0][i], cor_pals[p1][i], morph);
        if (flash) mc = col_lerp(mc, 0xffd, flash);
        CMOVE(p, COLOR(i), col_lerp(0x000, mc, fade16));
    }

    u8 wrapped = 0;
    // Top horizon border (y = 44..107)
    for (u16 y = 44; y < 108; y += 4) {
        cwait_pal(&p, y, 0x07, &wrapped);
        CMOVE(p, COLOR(0), col_lerp(0x000, col_lerp(0x001, cor_pals[p0][2], (u16)((y - 44) >> 2)), fade16));
    }
    cwait_pal(&p, 108, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x4200);
    CMOVE(p, COLOR(0), col_lerp(0x000, cor_pals[p0][0], fade16));

    // Bottom horizon border (y = 236..299)
    cwait_pal(&p, 236, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x0200);
    for (u16 y = 236; y < 300; y += 4) {
        cwait_pal(&p, y, 0x07, &wrapped);
        CMOVE(p, COLOR(0), col_lerp(0x000, col_lerp(cor_pals[p0][2], 0x001, (u16)((y - 236) >> 2)), fade16));
    }

    CEND(p);
    cop_swap(cop);
}
