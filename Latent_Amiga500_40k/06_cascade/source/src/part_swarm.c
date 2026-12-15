// Part 3 (Bars 28..41): The Swarm (Unlimited Bobs)
// - 7 individual un-cleared 320x160 1-bpl ring buffers (44.8 KB total, max 6,400 B/block)
// - Stamped via Blitter D = A | C without clearing; Copper rotates 3 time-lagged planes!
#include "parts.h"

#define SWM_LINES 112
#define NRINGS    5

static u8  *rings[NRINGS];
static u16 *orb_spr; // 16 rows x 2 words (padded 0 for shift tail)
static u16 *cop[2];
static u8  cur_buf;

static void stamp_orb(u8 *plane, s16 x, s16 y) {
    if (x < 0 || x > SCREEN_W - 16 || y < 0 || y > SWM_LINES - 16) return;
    u16 shift = (u16)(x & 15);
    u32 off = (u32)mulu16((u16)y, SCREEN_BPL) + (u32)((x >> 4) << 1);
    u8 *dst = plane + off;
    wait_blit();
    CUST(BLTCON0) = (u16)(0x0bfa | (shift << 12)); // D = A | C
    CUST(BLTCON1) = 0x0000;
    CUST(BLTAFWM) = 0xffff;
    CUST(BLTALWM) = 0x0000;
    CUST(BLTAMOD) = 0;
    CUST(BLTCMOD) = SCREEN_BPL - 4;
    CUST(BLTDMOD) = SCREEN_BPL - 4;
    CUSTL(BLTAPT) = (u32)orb_spr;
    CUSTL(BLTCPT) = (u32)dst;
    CUSTL(BLTDPT) = (u32)dst;
    CUST(BLTSIZE) = (u16)((16 << 6) | 2);
}

static void build_copper(u16 *p, u16 t, u16 fade16) {
    u8 *disp[3];
    // unlimited bobs: show the ring stamped this frame, plus the two before it as a motion trail
    // (the next frame stamps ring t + 1, which is not on screen)
    disp[0] = rings[t % NRINGS];
    disp[1] = rings[(t + NRINGS - 1) % NRINGS];
    disp[2] = rings[(t + NRINGS - 2) % NRINGS];

    p = cop_std_header(p, 0x3200, 3, disp, 0, 0x3481, 0x2cc1, 0x0038, 0x00d0);
    cop_set_sprites_null(&p, null_spr);

    // Translucent layered cyan -> teal -> electric white depth palette
    u16 pshift = (u16)(beat_pulse >> 2);
    u16 hi = (u16)(0xbff | (pshift << 8));       // any colour with plane 0: the newest stamp
    u16 pal[8] = {
        0x001, hi, 0x17a, hi, 0x047, hi, 0x28c, (u16)(0xfff)
    };
    cop_palette_fade(&p, pal, 8, fade16, 0x001, 0);

    // Full-screen negative-modulo deep indigo reflection (lines 164..275)
    CWAIT(p, 163, 0x07);
    CMOVE(p, BPL1MOD, (u16)(-80));
    CMOVE(p, BPL2MOD, (u16)(-80));
    for (u16 i = 0; i < 8; i++) {
        u16 ref_c = col_lerp(0x002, pal[i], 10);
        CMOVE(p, COLOR(i), col_lerp(0x001, ref_c, fade16));
    }
    u8 wrapped = 0;
    for (u16 r = 0; r < 110; r += 3) {
        u16 sy = (u16)(164 + r);
        u16 w = (u16)((fsin((u16)(t * 14 + r * 45)) + 16384) >> 12);
        cwait_pal(&p, sy, 0x07, &wrapped);
        CMOVE(p, BPLCON1, (u16)((w & 15) | ((w & 15) << 4)));
    }
    cwait_pal(&p, 274, 0x07, &wrapped);
    CMOVE(p, BPLCON0, 0x0200);
    CMOVE(p, BPLCON1, 0x0000);
    CMOVE(p, COLOR(0), 0x001);
    CEND(p);
}

u8 swarm_enter(void) {
    chip_reset_part();
    for (u8 i = 0; i < NRINGS; i++) {
        rings[i] = chip_alloc_part(SCREEN_BPL * SWM_LINES);
        if (!rings[i]) return 0;
        blit_clear(rings[i], 20, SWM_LINES);
    }
    orb_spr = chip_alloc_part(64);
    if (!orb_spr) return 0;
    static const u16 orb16[16] = {
        0x03c0, 0x0ff0, 0x1ff8, 0x3c3c,
        0x781e, 0x700e, 0xf00f, 0xe007,
        0xe007, 0xf00f, 0x700e, 0x781e,
        0x3c3c, 0x1ff8, 0x0ff0, 0x03c0
    };
    for (u8 r = 0; r < 16; r++) {
        orb_spr[r * 2] = orb16[r];
        orb_spr[r * 2 + 1] = 0x0000;
    }
    for (u8 i = 0; i < 2; i++) {
        cop[i] = chip_alloc_part(1024);
        if (!cop[i]) return 0;
    }

    cur_buf = 0;
    build_copper(cop[0], 0, 0);
    cop_show(cop[0]);
    return 1;
}

void swarm_frame(u16 t) {
    u16 fade16 = (t < 16) ? t : 16;
    if (song_bar >= 41 && song_row >= 12) {
        u16 f = (u16)((15 - song_row) * 4);
        if (f < fade16) fade16 = f;
    }

    u8 w = (u8)(t % NRINGS);
    // Clean rolling transition wipe across bar 35 to switch Lissajous -> 5-petal rose mandala
    if (song_bar == 35 && song_row < 3) {
        blit_clear(rings[w], 20, SWM_LINES);
    }

    // Each ring gets every NRINGS-th position of the same fixed path, so the rings shown in turn
    // look like a chain of orbs that grows and moves. The path must depend on the phase only and
    // move about 3 px a frame: then the stamps in one ring sit an orb's width apart.
    u8 mode2 = (song_bar >= 35);
    for (u8 k = 0; k < 2; k++) {
        u16 ph = (u16)(t * 2 + k * 512);
        s16 x, y;
        if (!mode2) {
            x = (s16)(152 + ((muls16(fsin((u16)(ph * 2)), 118)) >> 14));
            y = (s16)(48  + ((muls16(fcos((u16)(ph * 3)), 38)) >> 14));
        } else {
            s16 r = (s16)(34 + ((muls16(fcos((u16)(ph * 5)), 38)) >> 14));
            x = (s16)(152 + ((muls16(r, fsin(ph)) * 5) >> 16));
            y = (s16)(48  + ((muls16(r, fcos(ph)) * 3) >> 16));
        }
        stamp_orb(rings[w], x, y);
    }

    cur_buf ^= 1;
    build_copper(cop[cur_buf], t, fade16);
    cop_swap(cop[cur_buf]);
}
