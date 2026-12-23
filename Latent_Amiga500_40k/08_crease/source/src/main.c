// CREASE: a 40k Amiga 500 intro by Latent.
// The level-3 interrupt runs the replayer and the current part; the main program renders the
// instruments and the parts' tables in the background, in the order they are needed.
#include "parts.h"

volatile u16 frame_count;
volatile u8 audio_on;
static volatile u8 quit;
#define CIAA_PRA (*(volatile u8 *)0xbfe001)

static const Part *cur;
static u16 *blank_cop;
// debug block, found in RAM dumps by its marker: [2] precalc stage, [3] synth steps done,
// [4 + part] latest raster line at which that part's frame ended, [12] overruns, [13] bar, [14] part
void precalc_late(void);
volatile u16 dbg[16] = { 0x4442, 0x4721 };
u32 chip_left(void); u32 slow_left(void);

void vbl_interrupt(void) {
    PROFILE(0);
    frame_count++;
    in_vbl = 1;
    if (audio_on) player_frame();
    if (audio_on) {
        const Part *p = cur ? cur : parts_table;
        while (p[1].bar <= song_bar && *p[1].ready) p++;
        static u16 part_t;
        if (p != cur) { cur = p; part_t = 0; p->enter(); PROFILE(100 + (u16)(cur - parts_table)); PROFILE(1); }
        cur->frame(part_t);
        PROFILE(part_t ? 9 : 8);
        u16 l = raster_line(), i = (u16)(cur - parts_table);
        if (part_t > 1 && l > dbg[4 + i]) dbg[4 + i] = l;
        part_t++;
        dbg[14] = i;
    }
    dbg[12] = notes_skipped; dbg[10] = chip_left() >> 4; dbg[11] = slow_left() >> 4;
    dbg[3] = synth_done; dbg[13] = song_bar; dbg[15] = frame_count;
    if (!(CIAA_PRA & 0x40) || song_end) quit = 1;
    in_vbl = 0;
}

int main(void) {
    u32 cn = CHIP_POOL + synth_chip_size(), sn = SLOW_POOL + synth_scratch_size();
    u8 *c = sys_alloc(cn, MEMF_CHIP | MEMF_CLEAR), *s = sys_alloc(sn, MEMF_CLEAR);
    if (!c || !s) { if (c) sys_free(c, cn); if (s) sys_free(s, sn); return 20; }
    pools_init(c, cn, s, sn);
    null_sprite = chip(16);
    blank_cop = chip(16);
    { u16 *q = blank_cop; CMOVE(q, BPLCON0, 0x0200); CMOVE(q, COLOR(0), 0); CEND(q); }
    s8 *samples = chip(synth_chip_size());
    synth_init(samples, slow(synth_scratch_size()));
    parts_alloc();

    sys_take();
    show(blank_cop);
    CUST(DMACON) = 0x83e0;                 // master, bitplanes, copper, blitter, sprites
    while (synth_done < FIRST_INSTRUMENTS) synth_step();
#ifdef START_BAR
    song_bar = START_BAR;
    precalc_all();
#endif
    player_init();
#ifdef START_BAR
    song_row = START_BAR * 16; song_bar = START_BAR;
#endif
    audio_on = 1;
#ifndef START_BAR
    precalc_all();                         // background work in the order it is needed (parts.c)
#endif
    precalc_late();
    while (!quit) { }
    for (int i = 0; i < 4; i++) CUST(AUDVOL(i)) = 0;
    sys_restore();
    sys_free(c, cn); sys_free(s, sn);
    return 0;
}
