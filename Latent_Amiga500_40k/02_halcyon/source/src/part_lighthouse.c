// Part 1 (Dusk Approach) & Part 6 (First Light / Credits).
// Uses generated 320x160 4-bpl lighthouse artwork + 1-bpl text overlay plane,
// backed by a 12-bit Copper sunset/dawn gradient and a negative-modulo rippling water reflection.
#include "parts.h"
#include "art_lighthouse.h"

static u8 *lh_planes[5];
static u16 sky_lut[160];
static u16 water_lut[96];

// Sunset sky key stops (Part 1) and Dawn sky key stops (Part 6)
static const u16 dusk_stops[5] = { 0x114, 0x315, 0x725, 0xb54, 0xe95 };
static const u16 dawn_stops[5] = { 0x225, 0x537, 0x957, 0xd86, 0xfc8 };

static void build_sky_luts(u8 dawn) {
    const u16 *stops = dawn ? dawn_stops : dusk_stops;
    for (u16 y = 0; y < 160; y++) {
        u16 seg = (u16)((y * 4) / 160);
        u16 rem = (u16)(((y * 4) % 160) * 16 / 160);
        sky_lut[y] = col_lerp(stops[seg], stops[seg + 1], rem);
    }
    for (u16 y = 0; y < 96; y++) {
        // Reflected darker Aegean sea gradient
        u16 sky_src = sky_lut[159 - (y * 159) / 95];
        u16 sea_tint = dawn ? 0x135 : 0x013;
        water_lut[y] = col_lerp(sky_src, sea_tint, (u16)(6 + (y >> 4)));
    }
}

static void draw_caption(const char *l1, const char *l2, const char *l3) {
    blit_clear(lh_planes[4], 20, 160);
    wait_blit();
    if (l1) font_draw(lh_planes[4], 40, 20, 44, l1);
    if (l2) font_draw(lh_planes[4], 40, 20, 60, l2);
    if (l3) font_draw(lh_planes[4], 40, 20, 76, l3);
}

static void setup_sprites(u16 t, u8 fade16) {
    // Sprites 0..2: distant drifting seabirds over upper-right sky (clear of left captions); 3..7: null
    for (u8 i = 0; i < 3; i++) {
        u16 *sp = (u16 *)spr_buf[i];
        u16 y0 = (u16)(54 + i * 11 + (fsin((u16)(t * 5 + i * 240)) >> 11));
        u16 x0 = (u16)(236 + ((t + i * 55) % 180));
        u16 y1 = (u16)(y0 + 5);
        sp[0] = (u16)((y0 << 8) | (x0 >> 1));
        sp[1] = (u16)((y1 << 8) | ((y0 & 0x100) >> 6) | ((y1 & 0x100) >> 7) | (x0 & 1));
        u16 wing = (u16)(((t >> 3) + i) & 1);
        if (wing) {
            sp[2] = 0x700e; sp[3] = 0x0000;
            sp[4] = 0x1818; sp[5] = 0x0000;
            sp[6] = 0x07e0; sp[7] = 0x0000;
            sp[8] = 0x0180; sp[9] = 0x0000;
            sp[10] = 0x0000; sp[11] = 0x0000;
        } else {
            sp[2] = 0x0180; sp[3] = 0x0000;
            sp[4] = 0x07e0; sp[5] = 0x0000;
            sp[6] = 0x3c3c; sp[7] = 0x0000;
            sp[8] = 0x6006; sp[9] = 0x0000;
            sp[10] = 0x0000; sp[11] = 0x0000;
        }
        sp[12] = 0; sp[13] = 0;
    }
    (void)fade16;
}

static u8 last_caption_step = 255;

static void common_enter(u8 dawn) {
    is_dawn_part = dawn;
    last_caption_step = 255;
    u32 pb = (u32)(ART_LIGHTHOUSE_W >> 3) * ART_LIGHTHOUSE_H; // 6400 B
    for (u8 i = 0; i < 5; i++) lh_planes[i] = chip_alloc_part(pb);
    unpack_rle_nibble_to_planar(lh_planes, 4, art_lighthouse_data, ART_LIGHTHOUSE_W, ART_LIGHTHOUSE_H);
    blit_clear(lh_planes[4], 20, 160);
    wait_blit();
    build_sky_luts(dawn);
    cop_tog = 0;
    lighthouse_frame();
}

void lighthouse_enter(void) { common_enter(0); }
void dawn_enter(void)       { common_enter(1); }

void lighthouse_frame(void) {
    u16 t = part_frame;
    if (t == 0) last_caption_step = 255;

    // Fade 0..16 in/out
    u16 fade16 = 16;
    if (!is_dawn_part) {
        if (t < 48) fade16 = (u16)(t / 3);
        if (song_bar >= 9 && song_row >= 8) {
            u16 rem = (u16)(15 - song_row);
            fade16 = (u16)(rem * 2);
            if (fade16 > 16) fade16 = 16;
        }
    } else {
        if (t < 32) fade16 = (u16)(t >> 1);
        if (song_bar >= 63) {
            u16 f = (u16)((95 - song_row * 6) / 6);
            fade16 = f > 16 ? 16 : f;
        }
    }

    // Sequence text overlays on plane 4 without redrawing every frame
    u8 cstep = 0;
    if (!is_dawn_part) {
        if (song_bar >= 2 && song_bar < 5) cstep = 1;
        else if (song_bar >= 5 && song_bar < 9) cstep = 2;
        if (cstep != last_caption_step) {
            last_caption_step = cstep;
            if (cstep == 1) draw_caption("LATENT AMIGA 500", "PRESENTS", 0);
            else if (cstep == 2) draw_caption("HALCYON", "AN AEGEAN 40K INTRO", "512K CHIP + 512K SLOW");
            else draw_caption(0, 0, 0);
        }
    } else {
        if (song_bar < 58) cstep = 1;
        else if (song_bar < 60) cstep = 2;
        else if (song_bar < 62) cstep = 3;
        else cstep = 4;
        if (cstep != last_caption_step) {
            last_caption_step = cstep;
            if (cstep == 1) draw_caption("HALCYON // LATENT 02", "CODE + SYNTH + MUSIC:", "GEMINI 4 NEON");
            else if (cstep == 2) draw_caption("HARNESS: ANTIGRAVITY", "ART: NANO BANANA", "VIA IMG2AMIGA.PY");
            else if (cstep == 3) draw_caption("PACKED WITH SHRINKLER", "BOOTED VIA EXE2ADF", "CHECKED ON KS1.3 + AROS");
            else draw_caption("FIRST LIGHT", "SEE YOU ON THE COAST", 0);
        }
    }

    setup_sprites(t, (u8)fade16);

    u16 *cop = (cop_tog ^= 1) ? cop_a : cop_b;
    u16 *p = cop;
    p = cop_std_header(p, 0x5200, 5, lh_planes, 0, 0x2c81, 0x2cc1, 0x0038, 0x00d0);

    // Sprites 0..2 active birds, 3..7 null
    for (u8 i = 0; i < 8; i++) {
        u32 a = (i < 3) ? (u32)spr_buf[i] : (u32)null_spr;
        CMOVE(p, SPRPT(i), (u16)(a >> 16));
        CMOVE(p, SPRPT(i) + 2, (u16)(a & 0xffff));
    }
    CMOVE(p, COLOR(17), col_lerp(0x000, is_dawn_part ? 0x324 : 0x112, fade16));
    CMOVE(p, COLOR(18), col_lerp(0x000, 0xfa6, fade16));
    CMOVE(p, COLOR(19), col_lerp(0x000, 0xffd, fade16));

    // Palette 0..15 (artwork) + 16..31 (text overlay plane 4)
    cop_palette_fade(&p, art_lighthouse_pal, 16, fade16, 0x000, 0);
    // Subtle lighthouse lantern pulse on brightest color (index 15)
    u16 pulse = (u16)(12 + (beat_pulse >> 2));
    if (pulse > 16) pulse = 16;
    u16 text_col = col_lerp(0x000, is_dawn_part ? 0xffd : 0xfe9, fade16);
    for (u16 i = 16; i < 32; i++) {
        CMOVE(p, COLOR(i), text_col);
    }
    CMOVE(p, COLOR(15), col_lerp(0x000, col_lerp(art_lighthouse_pal[15], 0xffd, pulse - 10), fade16));

    u8 wrapped = 0;
    // Top 160 scanlines: Copper sunset/dawn gradient in COLOR00
    for (u16 row = 0; row < 160; row += 2) {
        u16 y = (u16)(44 + row);
        cwait_pal(&p, y, 0x07, &wrapped);
        u16 sc = sky_lut[row];
        CMOVE(p, COLOR(0), (fade16 == 16) ? sc : col_lerp(0x000, sc, fade16));
    }

    // Water reflection (96 scanlines: y = 204..299)
    // Switch cleanly to 4 bitplanes so plane 4 text is omitted and darken/tint artwork colors
    cwait_pal(&p, 204, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x4200);
    for (u16 i = 1; i < 16; i++) {
        u16 wc = col_lerp(art_lighthouse_pal[i], is_dawn_part ? 0x246 : 0x124, 9);
        CMOVE(p, COLOR(i), (fade16 == 16) ? wc : col_lerp(0x000, wc, fade16));
    }

    for (u16 r = 0; r < 96; r++) {
        u16 y = (u16)(204 + r);
        cwait_pal(&p, y, 0x07, &wrapped);
        u16 wbg = water_lut[r];
        CMOVE(p, COLOR(0), (fade16 == 16) ? wbg : col_lerp(0x000, wbg, fade16));
        // Negative modulo steps back through the lighthouse image; wavy sine ripple
        s16 wave = fsin((u16)(r * 38 + t * 14));
        u16 shift = (u16)((wave >> 12) + 4);
        if (shift > 7) shift = 7;
        CMOVE(p, BPLCON1, (u16)(shift | (shift << 4)));
        // Step back 1 line (-80) on most rows, 2 lines (-120) every 3rd row to compress 144 lines into 96
        u16 mod = (r % 3 == 0) ? (u16)(-120) : (u16)(-80);
        // Add subtle vertical wave bobbing after waterline row 3
        if (r >= 4 && ((r + (t >> 2)) & 7) == 0) mod = (u16)(-40);
        CMOVE(p, BPL1MOD, mod);
        CMOVE(p, BPL2MOD, mod);
    }

    CEND(p);
    cop_swap(cop);
}
