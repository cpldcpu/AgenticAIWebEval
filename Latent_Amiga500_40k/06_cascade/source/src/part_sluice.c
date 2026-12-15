// Part 5 (Bars 56..71): The Sluice + Dawn Credits
// - 4-bpl palette-cycling hydroelectric hall (slots 10..15 cycle every 4 frames)
// - Negative-modulo shimmering water reflection below line 204 + 1-bpp Copper-tinted credits
#include "parts.h"
#include "art_sluice.h"

#define SLU_LINES 160
#define CRED_H    44

static u8  *planes[4];
static u8  *credits_buf;
static u16 *cop[2];
static u8  cur_buf;

static void build_copper(u16 *p, u16 t, u16 fade16) {
    u16 work[16];
    for (u16 i = 0; i < 10; i++) work[i] = art_sluice_pal[i];
    u16 shift = (u16)((t >> 2) % 6);
    for (u16 i = 0; i < 6; i++) {
        work[10 + i] = art_sluice_pal[10 + ((i + 6 - shift) % 6)];
    }

    p = cop_std_header(p, 0x4200, 4, planes, 0, 0x2c81, 0x2cc1, 0x0038, 0x00d0);
    cop_set_sprites_null(&p, null_spr);
    cop_palette_fade(&p, work, 16, fade16, 0x001, 0);

    // Lower spillway shimmer (lines 203..232): negative modulo set on line 203 before wrap
    CWAIT(p, 203, 0x07);
    CMOVE(p, BPL1MOD, (u16)(-80));
    CMOVE(p, BPL2MOD, (u16)(-80));
    cop_palette_fade(&p, work, 16, (u16)((fade16 * 12) >> 4), 0x001, 0);
    for (u16 r = 0; r < 29; r += 2) {
        u16 sy = (u16)(204 + r);
        u16 w = (u16)((fsin((u16)(t * 14 + r * 65)) + 16384) >> 12);
        CWAIT(p, sy, 0x07);
        CMOVE(p, BPLCON1, (u16)((w & 15) | ((w & 15) << 4)));
        if (r == 14) {
            CMOVE(p, BPL1MOD, (u16)(-120));
            CMOVE(p, BPL2MOD, (u16)(-120));
        }
    }

    // Credits strip (lines 236..277, 42 lines < CRED_H=44): warm brass-to-cyan gradient
    CWAIT(p, 234, 0x07);
    CMOVE(p, BPLCON0, 0x0200);
    CMOVE(p, BPLCON1, 0x0000);
    CMOVE(p, COLOR(0), 0x001);

    CWAIT(p, 236, 0x07);
    CMOVE(p, BPLCON0, 0x1200);
    CMOVE(p, BPL1MOD, 0);
    CMOVE(p, BPLPT(0), (u16)((u32)credits_buf >> 16));
    CMOVE(p, BPLPT(0) + 2, (u16)((u32)credits_buf & 0xffff));
    CMOVE(p, COLOR(0), 0x001);
    CMOVE(p, COLOR(1), col_lerp(0x001, 0xffd, fade16));

    u8 wrapped = 0;
    cwait_pal(&p, 246, 0x07, &wrapped);
    CMOVE(p, COLOR(1), col_lerp(0x001, 0x6ef, fade16));
    cwait_pal(&p, 256, 0x07, &wrapped);
    CMOVE(p, COLOR(1), col_lerp(0x001, 0xea4, fade16));
    cwait_pal(&p, 266, 0x07, &wrapped);
    CMOVE(p, COLOR(1), col_lerp(0x001, 0x9cf, fade16));

    cwait_pal(&p, 278, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x0200);
    CMOVE(p, COLOR(0), 0x001);
    CEND(p);
}

u8 sluice_enter(void) {
    CUST(COPCON) = 0;
    chip_reset_part();
    for (u8 i = 0; i < 4; i++) {
        planes[i] = chip_alloc_part(SCREEN_BPL * SLU_LINES);
        if (!planes[i]) return 0;
    }
    credits_buf = chip_alloc_part(SCREEN_BPL * CRED_H);
    if (!credits_buf) return 0;
    for (u8 i = 0; i < 2; i++) {
        cop[i] = chip_alloc_part(1536);
        if (!cop[i]) return 0;
    }

    unpack_rle_nibble_to_planar(planes, 4, art_sluice_data, ART_SLUICE_W, ART_SLUICE_H);

    font_center(credits_buf, SCREEN_BPL,  2, "C A S C A D E   //   L A T E N T   0 6");
    font_center(credits_buf, SCREEN_BPL, 12, "CODE + SYNTH + MUSIC: GEMINI 4 NEON");
    font_center(credits_buf, SCREEN_BPL, 22, "ART: NANO BANANA  +  DIRECTION: AZURE");
    font_center(credits_buf, SCREEN_BPL, 32, "GREETS: DESIRE ABYSS GHOSTOWN TEK LEMON");

    cur_buf = 0;
    build_copper(cop[0], 0, 0);
    cop_show(cop[0]);
    return 1;
}

void sluice_frame(u16 t) {
    u16 fade16 = (t < 24) ? (u16)((t * 16) / 24) : 16;
    if (song_bar >= 69) {
        u16 ticks_left = (u16)((72 - song_bar) * 16 - song_row);
        u16 f = (ticks_left < 48) ? (u16)(ticks_left / 3) : 16;
        if (f < fade16) fade16 = f;
        master_fade = (ticks_left < 48) ? (u8)((ticks_left * 64) / 48) : 64;
    }
    cur_buf ^= 1;
    build_copper(cop[cur_buf], t, fade16);
    cop_swap(cop[cur_buf]);
}
