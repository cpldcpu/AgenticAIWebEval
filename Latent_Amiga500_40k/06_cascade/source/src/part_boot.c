// Zero-wait animated Copper pressure wave & 16-segment gauge shown during synth_render().
#include "parts.h"

static u16 *boot_cop;
static u16 *wave_cols[32];
static u16 *bar_cols[16];
static u16 boot_t;

void boot_enter(void) {
    boot_cop = chip_alloc_part(1536);
    if (!boot_cop) return;
    u16 *p = boot_cop;
    CMOVE(p, BPLCON0, 0x0200); // pure Copper 0-plane display
    CMOVE(p, COLOR(0), 0x001);

    // Upper animated hydraulic Copper wave (32 strips x 2 lines = lines 76..139)
    for (u16 i = 0; i < 32; i++) {
        CWAIT(p, (u16)(76 + i * 2), 0x07);
        CMOVE(p, COLOR(0), 0x012);
        wave_cols[i] = p - 1;
    }

    // Horizon & 16-segment progress gauge (lines 146..158)
    CWAIT(p, 146, 0x07);
    CMOVE(p, COLOR(0), 0x046);
    CWAIT(p, 148, 0x07);
    CMOVE(p, COLOR(0), 0x012);
    for (u16 i = 0; i < 16; i++) {
        u16 hx = (u16)(0x39 + i * 10);
        CWAIT(p, 150, hx);
        CMOVE(p, COLOR(0), 0x023);
        bar_cols[i] = p - 1;
    }
    CWAIT(p, 150, 0xd9);
    CMOVE(p, COLOR(0), 0x012);
    CWAIT(p, 156, 0x07);
    CMOVE(p, COLOR(0), 0x046);
    CWAIT(p, 158, 0x07);
    CMOVE(p, COLOR(0), 0x001);
    CEND(p);

    cop_show(boot_cop);
    CUST(DMACON) = 0x83e0; // DMAEN | BPLEN | COPEN | BLTEN | SPREN
}

void boot_vbl(void) {
    if (!boot_cop) return;
    boot_t++;
    u16 prog = synth_progress;
    for (u16 i = 0; i < 32; i++) {
        s16 s = sine[((i << 5) + (boot_t << 4)) & 1023];
        u16 lvl = (u16)((s + 32768L) >> 13); // 0..7
        u16 g = (u16)(lvl + 1);
        u16 b = (u16)(lvl + 3);
        if (b > 12) b = 12;
        *wave_cols[i] = (u16)((g << 4) | b);
    }
    for (u16 i = 0; i < 16; i++) {
        if (i < prog) *bar_cols[i] = (i < 8) ? 0x19b : 0x5ef;
        else if (i == prog) *bar_cols[i] = 0xfff;
        else *bar_cols[i] = 0x023;
    }
}
