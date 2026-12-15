// Developer: a 40k Amiga 500 intro by Latent.
// The level-3 interrupt runs the replayer and the current part; the main program renders the
// instruments and the parts' tables in the background, in the order they are needed.
#include "parts.h"

volatile u16 frame_count;
volatile u8 audio_on;
static volatile u8 quit;
#define CIAA_PRA (*(volatile u8 *)0xbfe001)

static const Part *cur;
static u16 *blank_cop;                     // chip: lowres, no planes, black, end
// debug block, found in RAM dumps by its marker: [2] precalc stage, [3] synth steps done,
// [4 + part] latest raster line at which that part's frame ended
s16 *synth_scratch;                        // the synth's work space; the photos once it is done
volatile u16 dbg[16] = { 0x4442, 0x4721 };
extern const Part parts_table[];
static u16 part_t;                         // frames since the part started
u16 demo_bar(void) { return audio_on ? song_bar : 0; }

void vbl_interrupt(void) {
    frame_count++;
    if (audio_on) player_frame();
    const Part *p = part_for(audio_on ? song_bar : 0, audio_on);
    if (p != cur && *p->ready) {
        // a cut shows one black frame: show() takes effect next frame, so this frame would
        // otherwise run the old part's copper list without the old part's per-frame work
        CUSTL(COP1LC) = (u32)blank_cop; CUST(COPJMP1) = 0;
        cur = p; part_t = 0; p->enter();
    }
    if (cur) {
        cur->frame(part_t++);
        u16 l = raster_line(); volatile u16 *m = &dbg[4 + (cur - parts_table)];
        if (part_t > 1 && l > *m) *m = l;           // the latest end line each part reached (not its entry)
        if (l < 20) dbg[12]++;                       // overruns: the work ran past the end of the frame
    }
    dbg[3] = synth_done; dbg[13] = song_bar; dbg[14] = cur ? (u16)(cur - parts_table) : 99; dbg[15] = frame_count;
    if (!(CIAA_PRA & 0x40) || song_end) quit = 1;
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
    synth_scratch = slow(synth_scratch_size());
    synth_init(samples, synth_scratch);
    parts_alloc();

    sys_take();
    CUST(DMACON) = 0x83e0;                 // master, bitplanes, copper, blitter, sprites
    // the first instruments, then music; the rest renders while the demo runs
    while (synth_done < FIRST_INSTRUMENTS) synth_step();
    player_init();
    CUST(DMACON) = 0x800f;
    audio_on = 1;
    precalc_all();                         // background work in need order (parts.c)
    while (!quit) { }
    for (int i = 0; i < 4; i++) CUST(AUDVOL(i)) = 0;
    sys_restore();
    sys_free(c, cn); sys_free(s, sn);
    return 0;
}
