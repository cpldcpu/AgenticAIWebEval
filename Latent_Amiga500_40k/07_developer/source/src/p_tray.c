// Part 3, bars 20-36: the developer tray. A print develops from white paper to the full picture
// while the tray rocks and the image ripples; at bar 28 the second print. Each print goes back to
// paper white through the grain, and the last one hands over to the contact sheet (p_sheet.c).
#include "parts.h"
#include "art.h"

volatile u8 tray_ready;

void tray_precalc(void) {
    canvas_clear(&cv[1], 7); photo_canvas(0, &cv[1], 16, 32);
    canvas_clear(&cv[2], 7); photo_canvas(1, &cv[2], 16, 32);
    tray_ready = 1;
}

static Dev d;
void tray_enter(void) {
    d.ax = 0; d.bmode = B_GRAIN;
    d.base = 255; d.grain = 44; d.film = 10; d.light = 256;
    d.tone_r = 256; d.tone_g = 112; d.tone_b = 84;      // paper under the safelight
}

void tray_frame(u16 t) {
    (void)t;
    s16 st = (s16)(song_pos() - 20 * BAR_FRAMES);
    u16 rel = st < 0 ? 0 : (u16)st;                     // frames since bar 20
    // print 1: develops bars 20-25, back to white over bar 27.5-28; print 2 from bar 28
    if (rel < 8 * BAR_FRAMES) {
        d.a = &cv[1];
        d.t = (u16)(ease(rel, 16, 9) - ease(rel, 7 * BAR_FRAMES + 48, 6));
    } else {
        u16 r2 = rel - 8 * BAR_FRAMES;
        d.a = &cv[2];
        d.t = (u16)(ease(r2, 16, 9) - ease(r2, 7 * BAR_FRAMES, 7));
    }
    // the tray rocks: the ripple swells and calms over two bars, the liquid lifts the print a little
    s16 rock = fsin((u16)mulu16(rel, 4));             // a cycle every 256 frames
    u16 ar = (u16)((rock < 0 ? -rock : rock) >> 12);   // 0..7
    d.ripple = (u8)(1 + (ar >> 1));
    d.rphase += 40;
    d.ay = (s16)(muls16(rock, 3) >> 15);
    dev_frame(&d);
}
