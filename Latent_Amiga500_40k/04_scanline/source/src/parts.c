#include "parts.h"

static volatile u8 always = 1;
const Part parts_table[] = {
    { 0, intro_enter, intro_frame, &intro_ready },
    { 8, twister_enter, twister_frame, &twister_ready },
    { 20, kefrens_enter, kefrens_frame, &kefrens_ready },
    { 36, moire_enter, moire_frame, &moire_ready },
    { 48, bobs_enter, bobs_frame, &bobs_ready },
    { 60, tunnel_enter, tunnel_frame, &tunnel_ready },
    { 68, finale_enter, finale_frame, &finale_ready },
};
#define NPARTS (sizeof(parts_table) / sizeof(parts_table[0]))

const Part *part_for(u16 bar, u8 playing) {
    (void)playing;
    const Part *p = &parts_table[0];
    for (u16 i = 0; i < NPARTS; i++) if (bar >= parts_table[i].bar) p = &parts_table[i];
    return p;
}

extern volatile u16 dbg[16];
static u8 *late;                                   // the parts after bar 36 reuse this memory
void parts_alloc(void) {
    moire_alloc();
    late = chip_mark();
    intro_alloc(); twister_alloc(); kefrens_alloc();
    dbg[11] = (u16)(chip_used() >> 10);            // KB of the chip pool in use
}

void precalc_all(void) {
    dbg[2] = 1;
    intro_precalc();
    while (synth_done < 10) synth_step();          // through the lead
    dbg[2] = 2;
    twister_precalc();
    dbg[2] = 3;
    kefrens_precalc();
    dbg[2] = 4;
    while (synth_step()) { }                       // the Kefrens part leaves no time: all before bar 20
    moire_precalc();
    dbg[2] = 5;
    while (!audio_on || song_bar < 36) { }         // intro, twister and Kefrens are done with their memory
    chip_reset(late);
    bobs_precalc();
    dbg[2] = 6;
    tunnel_precalc();
    dbg[2] = 7;
    finale_precalc();
    dbg[2] = 8;
    dbg[10] = (u16)(chip_used() >> 10);
    (void)always;
}
