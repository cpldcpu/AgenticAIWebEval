// Part 3: Archipelago — OCS Dual Playfield (3+3 planes) + Copper Split-Screen Greetings Scroller.
// PF1 (front, odd planes 1/3/5): generated 320x160 7-color + transparent colonnade.
// PF2 (back, even planes 2/4/6): procedural Aegean island horizon, sun rays & animated wave planes.
#include "parts.h"
#include "art_colonnade.h"

#define ARC_W 352
#define ARC_BPL 44
#define ARC_H 160
#define ARC_PBYTES (ARC_BPL * ARC_H) // 7040 B

#define SCR_W 352
#define SCR_BPL 44
#define SCR_H 16

static u8 *pf1[3]; // planes 0, 2, 4 (odd)
static u8 *pf2[3]; // planes 1, 3, 5 (even)
static u8 *scr_p;  // 1-bpp greetings scroller + shadow
static u8 *hdr_p;  // 1-bpp static caption

static const u16 pf2_pal[8] = {
    0x000, // 0: transparent/bg
    0x136, // 9: deep Aegean sea
    0x258, // 10: mid sea
    0x37a, // 11: sunlit wave crest
    0x537, // 12: distant island silhouette
    0xc64, // 13: warm horizon glow
    0xfb4, // 14: solar ray
    0xffa, // 15: sun disc core
};

static const char scroll_msg[] =
    "   WELCOME TO ARCHIPELAGO  -  OCS DUAL PLAYFIELD 3+3  -  "
    "GREETS TO DESIRE - GHOSTOWN - ABYSS - LEMON - LOONIES - ALCATRAZ - TEK - ANDROMEDA - "
    "AND ALL LATENT AGENTS ON THE WEB!     ";

static u16 msg_char_idx;
static u8  msg_col;

static void build_pf2_backdrop(void) {
    // Fast byte-packed procedural Aegean sea, sun disc + rays, and distant islands (< 0.12 s!)
    u8 island_y[ARC_W];
    for (u16 x = 0; x < ARC_W; x++) {
        s16 h = (s16)(96 - ((fsin((u16)(x * 7)) * 9) >> 14) - ((fsin((u16)(x * 19 + 120)) * 4) >> 14));
        island_y[x] = (u8)h;
    }
    for (u16 y = 0; y < ARC_H; y++) {
        u32 row_off = (u32)mulu16(y, ARC_BPL);
        s16 dy = (s16)(y - 92);
        s32 dy2 = muls16(dy, dy);
        u16 dy_sea = (u16)(y - 103);
        for (u16 bx = 0; bx < ARC_BPL; bx++) {
            u8 b0 = 0, b1 = 0, b2 = 0;
            u16 xbase = (u16)(bx << 3);
            if (y < 104) {
                for (u8 k = 0; k < 8; k++) {
                    u16 x = (u16)(xbase + k);
                    u8 c = 0;
                    if (y >= island_y[x]) {
                        c = 4;
                    } else if (x >= 140 && x <= 212 && y >= 58 && y <= 104) {
                        s16 dx = (s16)(x - 176);
                        s32 r2 = muls16(dx, dx) + dy2;
                        if (r2 < 484) c = 7;
                        else if (r2 < 1024) c = 6;
                    }
                    if (c == 0 && y > 18) {
                        s16 dx = (s16)(x - 176);
                        s16 ang = (s16)((dx * 3 + dy * 2) ^ (dy * 3 - dx * 2));
                        if ((ang & 31) < 9) c = 5;
                    }
                    if (c) {
                        u8 mask = (u8)(0x80 >> k);
                        if (c & 1) b0 |= mask;
                        if (c & 2) b1 |= mask;
                        if (c & 4) b2 |= mask;
                    }
                }
            } else {
                // Sea rows (smooth horizontal golden sun reflection ripples)
                s16 x_mid = (s16)((s16)xbase - 172);
                if (x_mid > -26 && x_mid < 26) {
                    static const u8 rip_pat[8] = { 0xff, 0x7e, 0x3c, 0xf8, 0x1f, 0xe7, 0x3f, 0xfe };
                    u8 pat = rip_pat[(dy_sea + bx * 3) & 7];
                    if (dy_sea < 12) { b0 = 0xff; b1 = 0xff; b2 = pat; }
                    else if ((dy_sea & 1) == 0) { b0 = 0xff; b1 = pat; b2 = pat; }
                    else { b0 = (u8)~pat; b1 = 0xff; b2 = 0; }
                } else {
                    if ((dy_sea & 3) < 2) b1 = 0xff;
                    else b0 = 0xff;
                    if (((bx * 5 + dy_sea * 3) & 7) == 0) { b0 = 0x7e; b1 = 0x7e; }
                }
            }
            pf2[0][row_off + bx] = b0;
            pf2[1][row_off + bx] = b1;
            pf2[2][row_off + bx] = b2;
        }
    }
}

static void step_scroller(void) {
    // Shift rows 1..8 left by 2 pixels across 44 bytes (row 0 stays zero for 1-line drop shadow!)
    for (u16 y = 1; y < 9; y++) {
        u16 *row = (u16 *)(scr_p + y * SCR_BPL);
        for (u16 w = 0; w < 21; w++) {
            row[w] = (u16)((row[w] << 2) | (row[w + 1] >> 14));
        }
        row[21] <<= 2;
    }
    // Inject next 2 pixels of current glyph at rightmost column (x = 344..351, y = 1)
    if (msg_col == 0) {
        char c = scroll_msg[msg_char_idx++];
        if (!c) { msg_char_idx = 0; c = scroll_msg[0]; }
        for (u16 y = 1; y < 9; y++) scr_p[y * SCR_BPL + 43] = 0;
        font_char(scr_p, SCR_BPL, 344, 1, c);
    }
    msg_col = (u8)((msg_col + 2) & 7);
}

void archipelago_enter(void) {
    for (u8 i = 0; i < 3; i++) {
        pf1[i] = chip_alloc_part(ARC_PBYTES);
        pf2[i] = chip_alloc_part(ARC_PBYTES);
        blit_clear(pf1[i], 22, ARC_H);
        blit_clear(pf2[i], 22, ARC_H);
    }
    scr_p = chip_alloc_part(SCR_BPL * SCR_H);
    hdr_p = chip_alloc_part(40 * 16);
    blit_clear(scr_p, 22, SCR_H);
    blit_clear(hdr_p, 20, 16);
    wait_blit();

    // Unpack 320x160 nibble colonnade into a temporary 320x160 stride, then copy centered into 44-byte pf1
    // Use scratch at pf2[0..2] temporarily? Or unpack directly row by row into pf1+2 with 2-byte edge clamp!
    u8 *tmp_planes[3];
    for (u8 i = 0; i < 3; i++) tmp_planes[i] = pf2[i]; // temporarily reuse pf2 memory!
    unpack_rle_nibble_to_planar(tmp_planes, 3, art_colonnade_data, ART_COLONNADE_W, ART_COLONNADE_H);
    for (u8 p = 0; p < 3; p++) {
        for (u16 y = 0; y < ARC_H; y++) {
            const u8 *src = tmp_planes[p] + (u32)y * 40;
            u8 *dst = pf1[p] + (u32)y * ARC_BPL;
            dst[0] = src[0]; dst[1] = src[0];
            for (u16 x = 0; x < 40; x++) dst[2 + x] = src[x];
            dst[42] = src[39]; dst[43] = src[39];
        }
    }
    for (u8 i = 0; i < 3; i++) blit_clear(pf2[i], 22, ARC_H);
    wait_blit();

    build_pf2_backdrop();
    font_center(hdr_p, 40, 4, "ARCHIPELAGO // DUAL PLAYFIELD 3+3");

    msg_char_idx = 0;
    msg_col = 0;
    cop_tog = 0;
    archipelago_frame();
}

void archipelago_frame(void) {
    u16 t = part_frame;
    step_scroller();

    u16 fade16 = 16;
    if (t < 24) fade16 = (u16)((t * 16) / 24);
    if (song_bar >= 33 && song_row >= 8) {
        u16 rem = (u16)(15 - song_row);
        fade16 = (u16)(rem * 2);
        if (fade16 > 16) fade16 = 16;
    }

    // Independent horizontal scroll offsets
    s16 pan1 = (s16)(8 + (fsin((u16)(t * 6)) >> 11)); // 1..15 px gentle foreground sway
    if (pan1 < 0) pan1 = 0; if (pan1 > 15) pan1 = 15;
    u16 pan2_tot = (u16)((t >> 1) + 16);
    u16 pan2_byte = (u16)((pan2_tot >> 3) & 3);
    u16 pan2_fine = (u16)(15 - (pan2_tot & 7));

    u8 *dplanes[6] = {
        pf1[0], pf2[0] + pan2_byte,
        pf1[1], pf2[1] + pan2_byte,
        pf1[2], pf2[2] + pan2_byte
    };

    u16 *cop = (cop_tog ^= 1) ? cop_a : cop_b;
    u16 *p = cop;
    // DDFSTRT=0x0030, DDFSTOP=0x00d0 fetches 21 words (42 bytes) -> BPLxMOD = 44 - 42 = 2!
    p = cop_std_header(p, 0x6600, 6, dplanes, 2, 0x2c81, 0x2cc1, 0x0030, 0x00d0);
    CMOVE(p, BPLCON1, (u16)((pan2_fine << 4) | (pan1 & 15)));
    CMOVE(p, BPLCON2, 0x0024); // PF1 priority over PF2
    cop_set_sprites_null(&p, null_spr);

    // PF1 palette (COLOR 0..7) & PF2 palette (COLOR 8..15)
    cop_palette_fade(&p, art_colonnade_pal, 8, fade16, 0x000, 0);
    cop_palette_fade(&p, pf2_pal, 8, fade16, 0x000, 8);

    u8 wrapped = 0;
    // Sky gradient behind arches (y = 44..147) and sea modulation (y = 148..203)
    for (u16 y = 44; y < 204; y += 2) {
        cwait_pal(&p, y, 0x07, &wrapped);
        if (y < 148) {
            u16 c = col_lerp(0x259, 0xeb6, (u16)((y - 44) * 16 / 104));
            CMOVE(p, COLOR(0), col_lerp(0x000, c, fade16));
        } else {
            CMOVE(p, COLOR(0), col_lerp(0x000, 0x124, fade16));
            s16 rip = fsin((u16)(y * 40 + t * 12));
            u16 f2 = (u16)((pan2_fine + (rip >> 13)) & 15);
            CMOVE(p, BPLCON1, (u16)((f2 << 4) | (pan1 & 15)));
        }
    }

    // Split screen bottom bar (y = 204..299): greetings scroller + static caption
    cwait_pal(&p, 204, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x0200);
    CMOVE(p, COLOR(0), col_lerp(0x000, 0xfb5, fade16)); // warm divider line
    cwait_pal(&p, 206, 0x07, &wrapped);
    CMOVE(p, COLOR(0), col_lerp(0x000, 0x013, fade16));

    // Scroller band (y = 224..233, with 1-row-down pure-black drop shadow)
    cwait_pal(&p, 224, 0x07, &wrapped);
    CMOVE(p, DDFSTRT, 0x0038);
    CMOVE(p, DDFSTOP, 0x00d0);
    CMOVE(p, BPL1MOD, 4); // 44-byte scroller stride - 40 fetched
    CMOVE(p, BPL2MOD, 4);
    CMOVE(p, BPLCON0, 0x2200); // 2 planes: text + drop shadow
    CMOVE(p, BPLCON1, 0x0000);
    u32 s1 = (u32)scr_p + 2 + SCR_BPL; // foreground text (rows 1..8)
    u32 s2 = (u32)scr_p + 2;           // shadow reads 1 row higher -> appears 1 row lower!
    CMOVE(p, BPLPT(0), (u16)(s1 >> 16));
    CMOVE(p, BPLPT(0) + 2, (u16)(s1 & 0xffff));
    CMOVE(p, BPLPT(1), (u16)(s2 >> 16));
    CMOVE(p, BPLPT(1) + 2, (u16)(s2 & 0xffff));
    CMOVE(p, COLOR(1), col_lerp(0x000, 0xffd, fade16));
    CMOVE(p, COLOR(2), 0x000);
    CMOVE(p, COLOR(3), col_lerp(0x000, 0xffd, fade16));

    // Wave the scroller slightly via line-by-line BPLCON1 or simple clean band
    cwait_pal(&p, 240, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x0200);

    // Static label band at y = 264..279
    cwait_pal(&p, 264, 0x07, &wrapped);
    CMOVE(p, BPL1MOD, 0);
    CMOVE(p, BPL2MOD, 0);
    CMOVE(p, BPLCON0, 0x1200);
    u32 h1 = (u32)hdr_p;
    CMOVE(p, BPLPT(0), (u16)(h1 >> 16));
    CMOVE(p, BPLPT(0) + 2, (u16)(h1 & 0xffff));
    CMOVE(p, COLOR(1), col_lerp(0x000, 0x8bd, fade16));
    cwait_pal(&p, 280, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x0200);

    CEND(p);
    cop_swap(cop);
}
