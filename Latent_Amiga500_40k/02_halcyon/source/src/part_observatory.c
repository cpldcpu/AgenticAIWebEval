// Part 5: Nocturne Observatory — 6-bitplane 64-color EHB (Extra Half-Brite) showcase.
// Unpacks generated 320x180 chunky EHB art into 6 planes (43.2 KB), reveals via smooth
// Copper vertical curtain + palette fade, with subtle star shimmer and 8 shooting-star sprites.
#include "parts.h"
#include "art_observatory.h"

#define OBS_BPL 40
#define OBS_PBYTES (OBS_BPL * ART_OBSERVATORY_H) // 7200 B

static u8 *obs_planes[6];

static void update_shooting_stars(u16 t, u16 fade16) {
    for (u8 i = 0; i < 8; i++) {
        u16 *sp = (u16 *)spr_buf[i];
        // Diagonal meteor streaks cycling across the upper night sky
        u16 cyc = (u16)((t * (2 + (i & 1)) + i * 73) & 255);
        if (cyc < 110) {
            u16 x0 = (u16)(140 + ((i * 53 + cyc * 2) % 290));
            u16 y0 = (u16)(88 + ((i * 19 + cyc) % 85));
            u16 y1 = (u16)(y0 + 4);
            sp[0] = (u16)((y0 << 8) | (x0 >> 1));
            sp[1] = (u16)((y1 << 8) | ((y0 & 0x100) >> 6) | ((y1 & 0x100) >> 7) | (x0 & 1));
            sp[2] = 0x8000; sp[3] = 0x0000;
            sp[4] = 0x4000; sp[5] = 0x4000;
            sp[6] = 0x2000; sp[7] = 0x2000;
            sp[8] = 0x1000; sp[9] = 0x3000;
            sp[10] = 0;     sp[11] = 0;
        } else {
            sp[0] = 0; sp[1] = 0;
        }
    }
    (void)fade16;
}

void observatory_enter(void) {
    for (u8 i = 0; i < 6; i++) obs_planes[i] = chip_alloc_part(OBS_PBYTES);
    unpack_rle_chunky_to_planar(obs_planes, 6, art_observatory_data, ART_OBSERVATORY_W, ART_OBSERVATORY_H);
    cop_tog = 0;
    observatory_frame();
}

void observatory_frame(void) {
    u16 t = part_frame;

    u16 fade16 = 16;
    if (t < 32) fade16 = (u16)(t >> 1);
    if (song_bar >= 55 && song_row >= 8) {
        u16 rem = (u16)(15 - song_row);
        fade16 = (u16)(rem * 2);
        if (fade16 > 16) fade16 = 16;
    }

    // Vertical curtain reveal from center line 172 over first 30 frames
    u16 open_h = (u16)(t < 30 ? t * 3 : 90);
    u16 y_top = (u16)(172 - open_h);
    u16 y_bot = (u16)(172 + open_h);
    if (y_top < 82) y_top = 82;
    if (y_bot > 262) y_bot = 262;

    update_shooting_stars(t, fade16);

    // Offset bitplane start pointers so y_top aligns with row (y_top - 82) of artwork
    u32 row_off = (u32)(y_top - 82) * OBS_BPL;
    u8 *p_start[6];
    for (u8 i = 0; i < 6; i++) p_start[i] = obs_planes[i] + row_off;

    u16 *cop = (cop_tog ^= 1) ? cop_a : cop_b;
    u16 *p = cop;
    p = cop_std_header(p, 0x0200, 6, p_start, 0, 0x2c81, 0x2cc1, 0x0038, 0x00d0);
    for (u8 i = 0; i < 8; i++) {
        u32 a = (u32)spr_buf[i];
        CMOVE(p, SPRPT(i), (u16)(a >> 16));
        CMOVE(p, SPRPT(i) + 2, (u16)(a & 0xffff));
    }
    CMOVE(p, COLOR(17), col_lerp(0x000, 0x89c, fade16));
    CMOVE(p, COLOR(18), col_lerp(0x000, 0xffd, fade16));
    CMOVE(p, COLOR(19), col_lerp(0x000, 0xfff, fade16));

    // Load 32 base colors (OCS EHB automatically derives colors 32..63 at half brightness!)
    cop_palette_fade(&p, art_observatory_pal, 32, fade16, 0x000, 0);
    // Gentle moon/starlight pulse on brightest index (31) synced to beat_pulse
    u16 moon_glow = (u16)(beat_pulse >> 2);
    if (moon_glow) {
        CMOVE(p, COLOR(31), col_lerp(0x000, col_lerp(art_observatory_pal[31], 0xffe, moon_glow), fade16));
    }

    u8 wrapped = 0;
    cwait_pal(&p, 44, 0x07, &wrapped);
    CMOVE(p, COLOR(0), col_lerp(0x000, 0x001, fade16));

    cwait_pal(&p, y_top, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x6200); // 6 bitplanes (OCS EHB = 64 colors!)

    cwait_pal(&p, y_bot, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x0200);
    CMOVE(p, COLOR(0), col_lerp(0x000, 0x001, fade16));

    CEND(p);
    cop_swap(cop);
}
