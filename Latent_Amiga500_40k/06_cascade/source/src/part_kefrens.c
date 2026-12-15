// Part 4 (Bars 42..55): Kefrens Turbine
// True Copper-driven Blitter Kefrens Bars (COPCON = $0002):
// - 1 single scanline buffer (3 planes x 40 B = 120 B) repeated via BPL1MOD = -40
// - Copper stamps 1 metallic 16-px cylinder bar per scanline during display!
#include "parts.h"

#define KEF_START_Y 48
#define KEF_LINES   212

static u8  *line_buf; // 120 B (3 planes x 40 B) not straddling 64 KB
static u16 *bar_data; // 3 planes x 2 words (12 B)
static u16 *cop[2];
static u8  cur_buf;
// The list is built once per buffer; each frame rewrites only the values that change (the
// CPU rebuilding all 212 lines took more than a frame, so the part ran at 25 fps).
static u16 *pal_v[2];                 // first palette value word
static u16 *line_v[2][KEF_LINES];     // BLTCON0 value word of each line's stamp
static u16 *bg_v[2][(KEF_LINES + 7) / 8];   // COLOR0 value word every 8 lines
static s16 tx1[1024], tx2[1024];      // helix terms: 78 * sin, 54 * cos in pixels
static const u16 pal[8] = {           // metallic cylinder: abyssal, teal -> cyan -> white
    0x001, 0x024, 0x047, 0x17a, 0x2bd, 0x5ef, 0xaff, 0xfff
};

static void build_copper(u16 *p, u8 b, u16 t, u16 fade16) {
    u8 *planes[3] = { line_buf, line_buf + 40, line_buf + 80 };
    p = cop_std_header(p, 0x0200, 3, planes, (u16)(-40), 0x2c81, 0x2cc1, 0x0038, 0x00d0);
    cop_set_sprites_null(&p, null_spr);

    pal_v[b] = p + 1;
    cop_palette_fade(&p, pal, 8, fade16, 0x001, 0);

    // Wait line 40 & clear the 120-byte scanline buffer cleanly (COPCON=2 set by CPU)
    CWAIT(p, 40, 0x07);
    CMOVE(p, BLTCON0, 0x0100);
    CMOVE(p, BLTCON1, 0x0000);
    CMOVE(p, BLTDMOD, 0);
    CMOVE(p, BLTDPT, (u16)((u32)line_buf >> 16));
    CMOVE(p, BLTDPT + 2, (u16)((u32)line_buf & 0xffff));
    CMOVE(p, BLTSIZE, (u16)((3 << 6) | 20));

    // Wait Blitter idle & setup constant parameters, enable 3 planes cleanly at line 46
    CWAIT(p, 44, 0x07);
    CMOVE(p, BLTADAT, 0xffff);
    CMOVE(p, BLTAFWM, 0xffff);
    CMOVE(p, BLTALWM, 0x0000);
    CMOVE(p, BLTBMOD, 0);
    CMOVE(p, BLTCMOD, 36);
    CMOVE(p, BLTDMOD, 36);
    CMOVE(p, BLTBPT, (u16)((u32)bar_data >> 16));
    CMOVE(p, BLTCPT, (u16)((u32)line_buf >> 16));
    CMOVE(p, BLTDPT, (u16)((u32)line_buf >> 16));
    CWAIT(p, 46, 0x07);
    CMOVE(p, BPLCON0, 0x3200);

    u16 b_lo = (u16)((u32)bar_data & 0xffff);
    u16 glow = (u16)(beat_pulse >> 2);

    for (u16 i = 0; i < KEF_LINES; i++) {
        u16 y = (u16)(KEF_START_Y + i);
        // Twisting harmonic helix trajectory across y and t
        u16 a1 = (u16)(t * 15 + i * 6);
        u16 a2 = (u16)(t * 23 - i * 9);
        s16 x = (s16)(152 + ((muls16(fsin(a1), 78) + muls16(fcos(a2), 54)) >> 14));
        if (x < 8) x = 8;
        if (x > 296) x = 296;

        u16 shift = (u16)(x & 15);
        u16 boff = (u16)((x >> 4) << 1);
        u16 d_lo = (u16)(((u32)line_buf & 0xffff) + boff);

        // Wait near right edge of scanline y-1 -> executes blit + shifts inside hblank!
        if (y == 256) CWAIT_WRAP(p);
        else CWAIT(p, (u16)((y - 1) & 0xff), 0xd9);
        line_v[b][i] = p + 1;
        CMOVE(p, BLTCON0, (u16)(0x07ca | (shift << 12))); // D = A & B | ~A & C (BLTADAT, B, C, D)
        CMOVE(p, BLTCON1, (u16)(shift << 12));
        CMOVE(p, BLTBPT + 2, b_lo);
        CMOVE(p, BLTCPT + 2, d_lo);
        CMOVE(p, BLTDPT + 2, d_lo);
        CMOVE(p, BLTSIZE, (u16)((3 << 6) | 2));

        // Subtle scanline Copper backdrop pulse every 8 lines
        if ((i & 7) == 0) {
            u16 bg = (u16)((((i >> 5) + glow) & 3));
            bg_v[b][i >> 3] = p + 1;
            CMOVE(p, COLOR(0), col_lerp(0x001, (u16)(0x013 + bg), fade16));
        }
    }

    CWAIT(p, (u16)((KEF_START_Y + KEF_LINES) & 0xff), 0x07);
    CMOVE(p, BPLCON0, 0x0200);
    CMOVE(p, COLOR(0), 0x001);
    CEND(p);
}

u8 kefrens_enter(void) {
    chip_reset_part();
    CUST(COPCON) = 0x0002; // Only the 68000 CPU can enable Copper->Blitter (CDANG)
    line_buf = chip_alloc_part(160);
    // Guarantee line_buf doesn't straddle a 64 KB boundary so high word stays constant
    if (!line_buf) return 0;
    if ((((u32)line_buf) & 0xffffUL) >= 0xff40UL) {
        line_buf = chip_alloc_part(160);
        if (!line_buf) return 0;
    }

    bar_data = chip_alloc_part(16);
    if (!bar_data) return 0;
    // Solid symmetric 14-px metallic cylinder [0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0]:
    bar_data[0] = 0x55aa; bar_data[1] = 0x0000;
    bar_data[2] = 0x33cc; bar_data[3] = 0x0000;
    bar_data[4] = 0x0ff0; bar_data[5] = 0x0000;

    for (u8 i = 0; i < 2; i++) {
        cop[i] = chip_alloc_part(6400);
        if (!cop[i]) return 0;
    }

    for (u16 a = 0; a < 1024; a++) {
        tx1[a] = (s16)(muls16(fsin(a), 78) >> 14);
        tx2[a] = (s16)(muls16(fcos(a), 54) >> 14);
    }
    build_copper(cop[1], 1, 0, 0);
    cur_buf = 0;
    build_copper(cop[0], 0, 0, 0);
    cop_show(cop[0]);
    return 1;
}

void kefrens_frame(u16 t) {
    u16 fade16 = (t < 16) ? t : 16;
    if (song_bar >= 55 && song_row >= 12) {
        u16 f = (u16)((15 - song_row) * 4);
        if (f < fade16) fade16 = f;
    }
    cur_buf ^= 1;
    u8 b = cur_buf;
    u16 *v = pal_v[b];
    for (u16 k = 0; k < 8; k++, v += 2) *v = col_lerp(0x001, pal[k], fade16);
    u16 glow = (u16)(beat_pulse >> 2);
    for (u16 k = 0; k < (KEF_LINES + 7) / 8; k++)
        *bg_v[b][k] = col_lerp(0x001, (u16)(0x013 + (((k >> 2) + glow) & 3)), fade16);
    // twisting helix: x = 152 + 78 sin(15t + 6i) + 54 cos(23t - 9i)
    u16 a1 = (u16)(t * 15), a2 = (u16)(t * 23);
    u16 lb = (u16)((u32)line_buf & 0xffff);
    u16 **lv = line_v[b];
    for (u16 i = 0; i < KEF_LINES; i++, a1 += 6, a2 -= 9) {
        s16 x = (s16)(152 + tx1[a1 & 1023] + tx2[a2 & 1023]);
        if (x < 8) x = 8;
        if (x > 296) x = 296;
        u16 sh = (u16)((x & 15) << 12);
        u16 d = (u16)(lb + ((x >> 4) << 1));
        u16 *w = lv[i];
        w[0] = (u16)(0x07ca | sh); w[2] = sh; w[6] = d; w[8] = d;
    }
    cop_swap(cop[b]);
}
