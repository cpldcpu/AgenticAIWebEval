// Part 1 (Bars 0..13): The Cataract
// - 3-bpl palette-cycling bioluminescent cavern + 4th title overlay plane
// - 24 multiplexed hardware sprite sparks (3 vertical bands x 8 DMA channels)
// - Vertical Copper modulo sine-stretch banner below scanline 214
#include "parts.h"
#include "art_cataract.h"

#define CAT_LINES 160
#define BAN_H 16

static u8  *planes[4];
static u8  *banner;
static u16 *spr_list[8]; // 8 sprite channels x 56 words (112 B) = 24 multiplexed sparks
static u16 *cop[2];
static u16 pal16[16];
static u8  cur_buf;

static void build_spr_chan(u8 ch, u16 t) {
    u16 *sp = spr_list[ch];
    static const u16 band_y[3] = { 56, 108, 162 };
    for (u8 b = 0; b < 3; b++) {
        u16 ph = (u16)(t * (u16)(3 + (ch & 3)) + (u16)(ch * 128 + b * 340));
        s16 sx = (s16)(112 + ch * 32 + (fsin(ph) >> 10)); // HSTART in 104..376
        u16 dy = (u16)(26 - ((t + ch * 11 + b * 19) % 27));
        u16 y0 = (u16)(band_y[b] + dy);
        u16 y1 = (u16)(y0 + 7);
        u16 hs = (u16)(sx + 128); // OCS HSTART = x + 128
        sp[0] = (u16)(((y0 & 0xff) << 8) | ((hs >> 1) & 0xff));
        sp[1] = (u16)(((y1 & 0xff) << 8) | ((y0 > 255) ? 4 : 0) | ((y1 > 255) ? 2 : 0) | (hs & 1));
        sp += 2;
        static const u16 spark_p0[7] = { 0x0180, 0x03c0, 0x07e0, 0x0ff0, 0x07e0, 0x03c0, 0x0180 };
        static const u16 spark_p1[7] = { 0x0000, 0x0180, 0x03c0, 0x07e0, 0x03c0, 0x0180, 0x0000 };
        for (u8 r = 0; r < 7; r++) {
            *sp++ = spark_p0[r];
            *sp++ = spark_p1[r];
        }
    }
    *sp++ = 0x0000;
    *sp++ = 0x0000;
}

static void build_copper(u16 *p, u16 t, u16 fade16) {
    u16 work[16];
    // Copy static + cycling waterfall ramp (slots 5..7)
    for (u16 i = 0; i < 5; i++) work[i] = pal16[i];
    u16 shift = (u16)((t >> 2) % 3);
    for (u16 i = 0; i < 3; i++) {
        work[5 + i] = pal16[5 + ((i + 3 - shift) % 3)];
    }
    for (u16 i = 8; i < 16; i++) work[i] = pal16[i];

    p = cop_std_header(p, 0x4200, 4, planes, 0, 0x2c81, 0x2cc1, 0x0038, 0x00d0);
    for (u16 i = 0; i < 8; i++) {
        u32 addr = (u32)spr_list[i];
        CMOVE(p, SPRPT(i), (u16)(addr >> 16));
        CMOVE(p, SPRPT(i) + 2, (u16)(addr & 0xffff));
    }
    cop_palette_fade(&p, work, 16, fade16, 0x001, 0);

    // Hardware sprite palette: all 8 sprite pairs (0/1, 2/3, 4/5, 6/7) cyan-white & amber-gold
    CMOVE(p, COLOR(17), col_lerp(0x001, 0x2bc, fade16));
    CMOVE(p, COLOR(18), col_lerp(0x001, 0x9ff, fade16));
    CMOVE(p, COLOR(19), col_lerp(0x001, 0xfff, fade16));
    CMOVE(p, COLOR(21), col_lerp(0x001, 0xfb4, fade16));
    CMOVE(p, COLOR(22), col_lerp(0x001, 0xfe9, fade16));
    CMOVE(p, COLOR(23), col_lerp(0x001, 0xfff, fade16));
    CMOVE(p, COLOR(25), col_lerp(0x001, 0x1ac, fade16));
    CMOVE(p, COLOR(26), col_lerp(0x001, 0x7ff, fade16));
    CMOVE(p, COLOR(27), col_lerp(0x001, 0xfff, fade16));
    CMOVE(p, COLOR(29), col_lerp(0x001, 0xd93, fade16));
    CMOVE(p, COLOR(30), col_lerp(0x001, 0xfd7, fade16));
    CMOVE(p, COLOR(31), col_lerp(0x001, 0xfff, fade16));

    // Submerged negative-modulo cavern pool reflection (lines 204..227, 3 planes only)
    CWAIT(p, 203, 0x07);
    CMOVE(p, BPLCON0, 0x3200);
    CMOVE(p, BPL1MOD, (u16)(-80));
    CMOVE(p, BPL2MOD, (u16)(-80));
    cop_palette_fade(&p, work, 8, (u16)((fade16 * 10) >> 4), 0x001, 0);
    for (u16 r = 0; r < 24; r += 2) {
        u16 sy = (u16)(204 + r);
        u16 w = (u16)((fsin((u16)(t * 14 + r * 70)) + 16384) >> 12);
        CWAIT(p, sy, 0x07);
        CMOVE(p, BPLCON1, (u16)((w & 15) | ((w & 15) << 4)));
        if (r == 12) {
            CMOVE(p, BPL1MOD, (u16)(-120));
            CMOVE(p, BPL2MOD, (u16)(-120));
        }
    }

    // Blank cleanly before vertical modulo banner (lines 234..277)
    CWAIT(p, 228, 0x07);
    CMOVE(p, BPLCON0, 0x0200);
    CMOVE(p, BPLCON1, 0x0000);
    CMOVE(p, COLOR(0), 0x001);
    CMOVE(p, BPL1MOD, (u16)(-40));

    u8 wrapped = 0;
    s16 wave = (s16)(fsin((u16)(t * 14)) >> 11); // -8..+8
    for (u16 row = 0; row < 44; row++) {
        u16 sy = (u16)(234 + row);
        s32 src_r = ((s32)row * (16 + wave)) / 44;
        if (src_r < 0) src_r = 0;
        if (src_r >= BAN_H) src_r = BAN_H - 1;
        u32 row_ptr = (u32)(banner + (u32)src_r * 40);
        cwait_pal(&p, sy, 0x07, &wrapped);
        CMOVE(p, BPLPT(0), (u16)(row_ptr >> 16));
        CMOVE(p, BPLPT(0) + 2, (u16)(row_ptr & 0xffff));
        if (row == 0) CMOVE(p, BPLCON0, 0x1200);
        u16 col = (src_r < 8) ? col_lerp(0x28c, 0xfff, (u16)((src_r * 2) & 15)) : 0x5ef;
        CMOVE(p, COLOR(1), col_lerp(0x001, col, fade16));
    }
    cwait_pal(&p, 279, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x0200);
    CMOVE(p, COLOR(0), 0x001);
    CEND(p);
}

u8 cataract_enter(void) {
    chip_reset_part();
    for (u8 i = 0; i < 4; i++) {
        planes[i] = chip_alloc_part(SCREEN_BPL * CAT_LINES);
        if (!planes[i]) return 0;
    }
    banner = chip_alloc_part(SCREEN_BPL * BAN_H);
    if (!banner) return 0;
    for (u8 i = 0; i < 8; i++) {
        spr_list[i] = chip_alloc_part(116);
        if (!spr_list[i]) return 0;
    }
    for (u8 i = 0; i < 2; i++) {
        cop[i] = chip_alloc_part(2048);
        if (!cop[i]) return 0;
    }

    unpack_rle_nibble_to_planar(planes, 3, art_cataract_data, ART_CATARACT_W, ART_CATARACT_H);

    // 4th overlay plane: clean title text at upper dark vault arch
    font_center(planes[3], SCREEN_BPL, 12, "C A S C A D E");
    font_center(planes[3], SCREEN_BPL, 24, "LATENT AMIGA 06");
    font_center(planes[3], SCREEN_BPL, 146, "512K CHIP + 512K SLOW");

    // 1-bpp banner strip for Copper vertical modulo stretch
    font_center(banner, SCREEN_BPL, 2, "SUBTERRANEAN HYDRO-DEMO // 50FPS OCS");

    for (u16 i = 0; i < 8; i++) pal16[i] = art_cataract_pal[i];
    for (u16 i = 8; i < 16; i++) pal16[i] = 0xfd8; // warm lantern gold for plane 3 text overlay

    cur_buf = 0;
    for (u8 i = 0; i < 8; i++) build_spr_chan(i, 0);
    build_copper(cop[0], 0, 0);
    cop_show(cop[0]);
    return 1;
}

void cataract_frame(u16 t) {
    u16 fade16 = (t < 24) ? (u16)((t * 16) / 24) : 16;
    if (song_bar >= 13 && song_row >= 12) {
        u16 f = (u16)((15 - song_row) * 4);
        if (f < fade16) fade16 = f;
    }
    cur_buf ^= 1;
    for (u8 i = 0; i < 8; i++) build_spr_chan(i, t);
    build_copper(cop[cur_buf], t, fade16);
    cop_swap(cop[cur_buf]);
}
