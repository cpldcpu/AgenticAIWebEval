// Main entry & 72-bar timeline controller for Cascade (Latent 06).
#include "parts.h"

u32 *null_spr;
volatile u16 frame_count;
static volatile u8 in_main;
static u16 local_t;
static u16 *black_cop;

#define CIAA_PRA (*(volatile u8 *)0xbfe001)

static u8 bar_to_part(u16 bar) {
    if (bar < 14) return 1;
    if (bar < 28) return 2;
    if (bar < 42) return 3;
    if (bar < 56) return 4;
    return 5;
}

void vbl_irq(void) {
    frame_count++;
    if (!in_main) {
        boot_vbl();
        return;
    }
    player_frame();
}

int main(void) {
    // Free Workbench screen bitmap so AROS 512K+512K has max Chip RAM headroom
    sys_close_wb();

    null_spr = chip_alloc_perm(16);
    black_cop = chip_alloc_perm(32);
    if (!null_spr || !black_cop) {
        chip_free_all();
        sys_open_wb();
        return 20;
    }
    {
        u16 *bp = black_cop;
        CMOVE(bp, BPLCON0, 0x0200);
        CMOVE(bp, COLOR(0), 0x001);
        CEND(bp);
    }

    in_main = 0;
    sys_take();
    boot_enter();

    if (!synth_render()) {
        sys_restore();
        chip_free_all();
        sys_open_wb();
        return 20;
    }

    player_init();
    u8 cur_part = 0;
    u8 fail = 0;
    in_main = 1;

    while (!song_end && (CIAA_PRA & 0x40)) {
        wait_vbl();
        u8 wanted = bar_to_part(song_bar);
        if (wanted != cur_part) {
            cur_part = wanted;
            local_t = 0;
            wait_blit();
            cop_show(black_cop);
            wait_vbl();
            if (cur_part == 1) fail = !cataract_enter();
            else if (cur_part == 2) fail = !conduit_enter();
            else if (cur_part == 3) fail = !swarm_enter();
            else if (cur_part == 4) fail = !kefrens_enter();
            else fail = !sluice_enter();
            if (fail) break;
        }
        if (cur_part == 1) cataract_frame(local_t);
        else if (cur_part == 2) conduit_frame(local_t);
        else if (cur_part == 3) swarm_frame(local_t);
        else if (cur_part == 4) kefrens_frame(local_t);
        else if (cur_part == 5) sluice_frame(local_t);
        local_t++;
    }

    in_main = 0;
    sys_restore();
    chip_free_all();
    sys_open_wb();
    return 0;
}
