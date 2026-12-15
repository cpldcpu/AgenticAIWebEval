// Minimal Copper horizon gauge shown while synth_render() precalculates Paula samples.
#include "parts.h"

volatile u8 boot_stage;

static u16 *boot_cop;
static u16 *bar_colors[16];

void boot_enter(void) {
    boot_cop = chip_alloc_perm(512);
    u16 *p = boot_cop;
    CMOVE(p, BPLCON0, 0x0200); // 0 bitplanes (pure Copper display)
    CMOVE(p, COLOR(0), 0x001);

    // Horizon line & 16-segment progress bar in the center (scanlines 148..156)
    CWAIT(p, 146, 0x07);
    CMOVE(p, COLOR(0), 0x124);
    CWAIT(p, 148, 0x07);
    CMOVE(p, COLOR(0), 0x012);
    for (u16 i = 0; i < 16; i++) {
        // 16 horizontal steps across line 150 (beam x from 0x39 to 0xd1, step 0x08..0x0a)
        u16 hx = (u16)(0x39 + i * 10);
        CWAIT(p, 150, hx);
        CMOVE(p, COLOR(0), 0x123);
        bar_colors[i] = p - 1;
    }
    CWAIT(p, 150, 0xd9);
    CMOVE(p, COLOR(0), 0x012);
    CWAIT(p, 156, 0x07);
    CMOVE(p, COLOR(0), 0x124);
    CWAIT(p, 158, 0x07);
    CMOVE(p, COLOR(0), 0x001);
    CEND(p);
    cop_show(boot_cop);
}

void boot_vbl(void) {
    u16 prog = synth_progress;
    for (u16 i = 0; i < 16; i++) {
        if (i < prog) {
            // Warm Mediterranean amber-to-gold gradient for completed steps
            *bar_colors[i] = (i < 8) ? 0xeb5 : 0xfd8;
        } else if (i == prog) {
            *bar_colors[i] = 0xfff;
        } else {
            *bar_colors[i] = 0x123;
        }
    }
}

void boot_finish(void) {
    for (u16 i = 0; i < 16; i++) *bar_colors[i] = 0xfd8;
}
