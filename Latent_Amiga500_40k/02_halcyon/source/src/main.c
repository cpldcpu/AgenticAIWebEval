// Halcyon (Latent 02) — A 40k intro for a stock PAL Amiga 500.
// Written by Gemini 4 Neon in Antigravity; generated bitmap artwork via Nano Banana + img2amiga.
#include "parts.h"

volatile u16 frame_count;
void (*volatile vbl_hook)(void);
static volatile u8 audio_on;

u16 *cop_a, *cop_b;
u8  cop_tog;
u32 *null_spr;
u32 *spr_buf[8];
u16 part_frame;
u8  is_dawn_part;

static u16 rng = 0x51a7;
u16 rand16(void) {
    u16 x = rng;
    x ^= x << 7;
    x ^= x >> 9;
    x ^= x << 8;
    return rng = x;
}

void vbl_interrupt(void) {
    frame_count++;
    if (audio_on) player_frame();
    if (vbl_hook) vbl_hook();
}

#define CIAA_PRA (*(volatile u8 *)0xbfe001)
static int mouse_left(void) { return !(CIAA_PRA & 0x40); }

static u16 *black_cop;

typedef struct {
    u16 bar;
    void (*enter)(void);
    void (*frame)(void);
} Part;

static const Part parts[] = {
    {  0, lighthouse_enter,  lighthouse_frame },
    { 10, astrolabe_enter,   astrolabe_frame },
    { 22, archipelago_enter, archipelago_frame },
    { 34, corona_enter,      corona_frame },
    { 46, observatory_enter, observatory_frame },
    { 56, dawn_enter,        lighthouse_frame },
};
#define NPARTS (sizeof(parts) / sizeof(parts[0]))

int main(void) {
    // Free Workbench screen bitmap first, then allocate small individual Chip blocks
    // (each <= 7.2 KB, peak ~89 KB total) so both KS 1.3 and AROS 512K+512K run cleanly.
    sys_close_wb();

    cop_a = chip_alloc_perm(4096);
    cop_b = chip_alloc_perm(4096);
    black_cop = chip_alloc_perm(32);
    null_spr = chip_alloc_perm(16);
    for (u8 i = 0; i < 8; i++) spr_buf[i] = chip_alloc_perm(64);
    if (!cop_a || !cop_b || !black_cop || !null_spr || !spr_buf[7]) {
        chip_free_all();
        sys_open_wb();
        return 20;
    }
    {
        u16 *bp = black_cop;
        CMOVE(bp, BPLCON0, 0x0200);
        CMOVE(bp, COLOR(0), 0x000);
        CEND(bp);
    }

    sys_take();
    // Enable DMA: master + raster + copper + blitter + sprites (audio later)
    CUST(DMACON) = 0x8000 | 0x0200 | 0x0100 | 0x0080 | 0x0040 | 0x0020;

    boot_enter();
    vbl_hook = boot_vbl;
    if (!synth_render()) {
        vbl_hook = 0;
        sys_restore();
        chip_free_all();
        sys_open_wb();
        return 20;
    }
    boot_finish();
    vbl_hook = 0;

    player_init();
    CUST(DMACON) = 0x8000 | 0x000f; // audio DMA on
    audio_on = 1;

    int cur = -1;
    u16 last_frame = frame_count;
    while (!song_end && !mouse_left()) {
        wait_vbl();
        // Smooth music fade-out on bar 63
        if (song_bar >= 63) {
            u16 rem = (u16)((95 - (song_row * 6)) * 64 / 96);
            master_fade = (u8)(rem > 64 ? 64 : rem);
        }
        int want = 0;
        for (int i = 0; i < (int)NPARTS; i++) {
            if (song_bar >= parts[i].bar) want = i;
        }
        if (want != cur) {
            cur = want;
            part_frame = 0;
            wait_vbl();
            cop_show(black_cop);
            chip_reset_part();
            parts[cur].enter();
            wait_vbl();
            cop_show((cop_tog) ? cop_a : cop_b);
        }
        parts[cur].frame();
        u16 now = frame_count;
        part_frame += (u16)(now - last_frame);
        last_frame = now;
    }

    audio_on = 0;
    sys_restore();
    chip_free_all();
    sys_open_wb();
    return 0;
}
