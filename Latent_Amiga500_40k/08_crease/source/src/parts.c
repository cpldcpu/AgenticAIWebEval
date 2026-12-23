#include "parts.h"

u8 *shared[8];
volatile u8 r_yes = 1, r_sheet, r_sea, r_dragon, r_flight, r_end;

const Part parts_table[] = {
    { 0, title_enter, title_frame, &r_yes },
    { 10, sheet_enter, sheet_frame, &r_sheet },
    { 20, sea_enter, sea_frame, &r_sea },
    { 32, dragon_enter, dragon_frame, &r_dragon },
    { 46, ring_enter, ring_frame, &r_dragon },
    { 56, flight_enter, flight_frame, &r_flight },
    { 72, end_enter, end_frame, &r_end },
    { 0xffff, 0, 0, 0 }
};

void parts_alloc(void) {
    shared[0] = chip(SHARED_SIZE);
    for (int i = 1; i < 8; i++) shared[i] = shared[0] + i * (u32)SHARED_STEP;
    poly_init(); type_alloc(); title_prepare();
}
void precalc_all(void) {
    while (synth_done < SYNTH_EARLY && synth_step()) dbg[2] = 1;
    sheet_precalc(); dbg[2] = 2;
    while (synth_step()) dbg[2] = 3;
    ring_precalc(); sea_precalc(); dbg[2] = 4;
    dragon_precalc(); dragon_lists(); dbg[2] = 5;
    flight_precalc(); r_flight = 1;
}
void precalc_late(void) {                   // the credits use memory that the tiles need until bar 46
    while (song_bar < 47) if (song_end) return;
    end_prepare(); r_end = 1; dbg[2] = 6;
}
