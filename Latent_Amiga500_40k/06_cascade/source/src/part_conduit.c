// Part 2 (Bars 14..27): The Conduit
// - Blitter self-shift feedback (upward hydro plume + D=A&B narrowing wisps, 50 fps)
// - 4 spinning 32x32 3-bpl golden brass & cyan turbine BOBs (cookie-cut interleaved masks)
#include "parts.h"
#include "art_bobs.h"

#define CND_LINES 100

static u8  *buf[2][3];
static u8  *bob_data;
static u8  *bob_mask;
static u16 *cop[2];
static u8  cur_buf;

// Feedback pass: shift back buffer up 2 px; every 3rd frame erode wisps with A & (B >> 1)
static void step_feedback(u8 dst_idx, u16 t) {
    u8 src_idx = (u8)(dst_idx ^ 1);
    u16 rows = (u16)(CND_LINES - 2);
    u16 bsize = (u16)((rows << 6) | 20);
    for (u8 p = 0; p < 3; p++) {
        u8 *dst = buf[dst_idx][p];
        const u8 *src = buf[src_idx][p] + 80; // row 2
        if (((t + p) % 3) == 0) {
            wait_blit();
            CUST(BLTCON0) = 0x0dc0; // USEA | USEB | USED, D = A & B
            CUST(BLTCON1) = 0x1000; // shift B right 1 px
            CUST(BLTAFWM) = 0xffff;
            CUST(BLTALWM) = 0xffff;
            CUST(BLTAMOD) = 0;
            CUST(BLTBMOD) = 0;
            CUST(BLTDMOD) = 0;
            CUSTL(BLTAPT) = (u32)src;
            CUSTL(BLTBPT) = (u32)src;
            CUSTL(BLTDPT) = (u32)dst;
            CUST(BLTSIZE) = bsize;
        } else {
            blit_copy(dst, 0, src, 0, 20, rows);
        }
        // Clear bottom 2 rows cleanly via CPU before seeding bottom hydro nozzles
        wait_blit();
        u32 *tail = (u32 *)(dst + (CND_LINES - 2) * SCREEN_BPL);
        for (u8 k = 0; k < 20; k++) tail[k] = 0;
    }

    // Seed 3 bottom glowing mist nozzle pulses synced to beat_pulse
    for (u8 n = 0; n < 3; n++) {
        s16 nx = (s16)(64 + n * 96 + (fsin((u16)(t * 17 + n * 310)) >> 10));
        if (nx < 8) nx = 8;
        if (nx > 304) nx = 304;
        u16 bx = (u16)(nx >> 3);
        u8  sh = (u8)(nx & 7);
        u16 m  = (u16)(0xff00 >> sh);
        for (u8 y = 0; y < 2; y++) {
            u32 off = (u32)((CND_LINES - 2 + y) * SCREEN_BPL) + bx;
            buf[dst_idx][0][off] |= (u8)(m >> 8);
            buf[dst_idx][0][off + 1] |= (u8)(m & 0xff);
            if ((beat_pulse > 4) || ((t + n) & 1)) {
                buf[dst_idx][1][off] |= (u8)(m >> 8);
                buf[dst_idx][1][off + 1] |= (u8)(m & 0xff);
            }
            if (beat_pulse > 8) {
                buf[dst_idx][2][off] |= (u8)(m >> 8);
                buf[dst_idx][2][off + 1] |= (u8)(m & 0xff);
            }
        }
    }
}

static void build_copper(u16 *p, u8 disp_idx, u16 t, u16 fade16) {
    p = cop_std_header(p, 0x3200, 3, buf[disp_idx], 0, 0x3c81, 0x2cc1, 0x0038, 0x00d0);
    cop_set_sprites_null(&p, null_spr);

    // 8-color hydro + brass turbine palette
    static const u16 base_pal[8] = {
        0x001, 0x035, 0x168, 0x2ae, 0x6ef, 0x952, 0xd94, 0xffd
    };
    cop_palette_fade(&p, base_pal, 8, fade16, 0x001, 0);
    u16 glow = (u16)(beat_pulse >> 1);
    for (u16 i = 0; i < 4; i++) {
        u16 sy = (u16)(60 + i * 24);
        u16 bg = col_lerp(0x001, (i & 1) ? 0x013 : 0x024, (u16)(4 + glow));
        CWAIT(p, sy, 0x07);
        CMOVE(p, COLOR(0), col_lerp(0x001, bg, fade16));
    }

    // Full-screen negative-modulo shimmering reservoir mirror (lines 160..257)
    CWAIT(p, 159, 0x07);
    CMOVE(p, BPL1MOD, (u16)(-80));
    CMOVE(p, BPL2MOD, (u16)(-80));
    for (u16 i = 0; i < 8; i++) {
        u16 ref_c = col_lerp(0x002, base_pal[i], 10);
        CMOVE(p, COLOR(i), col_lerp(0x001, ref_c, fade16));
    }
    u8 wrapped = 0;
    for (u16 r = 0; r < 98; r += 3) {
        u16 sy = (u16)(160 + r);
        u16 w = (u16)((fsin((u16)(t * 14 + r * 45)) + 16384) >> 12);
        cwait_pal(&p, sy, 0x07, &wrapped);
        CMOVE(p, BPLCON1, (u16)((w & 15) | ((w & 15) << 4)));
    }
    cwait_pal(&p, 258, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x0200);
    CMOVE(p, BPLCON1, 0x0000);
    CMOVE(p, COLOR(0), 0x001);
    CEND(p);
}

u8 conduit_enter(void) {
    chip_reset_part();
    for (u8 b = 0; b < 2; b++) {
        for (u8 p = 0; p < 3; p++) {
            buf[b][p] = chip_alloc_part(SCREEN_BPL * CND_LINES);
            if (!buf[b][p]) return 0;
        }
    }
    bob_data = chip_alloc_part(ART_BOBS_SIZE + 4);
    bob_mask = chip_alloc_part(ART_BOBS_MASK_SIZE + 4);
    if (!bob_data || !bob_mask) return 0;
    for (u32 i = 0; i < ART_BOBS_SIZE; i++) bob_data[i] = art_bobs_data[i];
    for (u32 i = 0; i < ART_BOBS_MASK_SIZE; i++) bob_mask[i] = art_bobs_mask[i];

    for (u8 i = 0; i < 2; i++) {
        cop[i] = chip_alloc_part(1024);
        if (!cop[i]) return 0;
    }

    cur_buf = 0;
    build_copper(cop[0], 0, 0, 0);
    cop_show(cop[0]);
    return 1;
}

void conduit_frame(u16 t) {
    u16 fade16 = (t < 16) ? t : 16;
    if (song_bar >= 27 && song_row >= 12) {
        u16 f = (u16)((15 - song_row) * 4);
        if (f < fade16) fade16 = f;
    }

    cur_buf ^= 1;
    step_feedback(cur_buf, t);

    // Stamp 4 rotating 32x32 golden-brass turbine BOBs via Blitter cookie-cut
    u16 fidx = (u16)((t >> 2) & 3);
    const u8 *bsrc = bob_data + (u32)fidx * ART_BOBS_FRAME_BYTES;
    const u8 *bmsk = bob_mask + (u32)fidx * ART_BOBS_FRAME_BYTES;
    for (u8 k = 0; k < 4; k++) {
        u16 a = (u16)(t * 11 + k * 256);
        s16 x = (s16)(144 + ((muls16(fsin(a), 104)) >> 14));
        s16 y = (s16)(34 + ((muls16(fcos((u16)(a * 2)), 28)) >> 14));
        blit_bob3(buf[cur_buf], SCREEN_BPL, bsrc, bmsk, ART_BOBS_TILE_H, x, y);
    }

    build_copper(cop[cur_buf], cur_buf, t, fade16);
    cop_swap(cop[cur_buf]);
}
