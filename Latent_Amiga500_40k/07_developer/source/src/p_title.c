// Part 1, bars 0-8: Safelight. A switch clicks, the red safelight flickers on over a field of
// grain, LATENT develops out of it and goes back, then the title DEVELOPER develops and stays,
// where the film strip's leader will carry it on (p_strip.c).
#include "parts.h"
#include "art.h"

volatile u8 title_ready;
#define LOGO_Y 110
#define SUB_Y 156

void title_precalc(void) {
    canvas_clear(&cv[0], 0);
    canvas_put(&cv[0], logo_latent, LOGO_LATENT_W, LOGO_LATENT_H, (320 - LOGO_LATENT_W) / 2, LOGO_Y);
    canvas_clear(&cv[1], 0);
    canvas_put(&cv[1], logo_developer, LOGO_DEVELOPER_W, LOGO_DEVELOPER_H, (320 - LOGO_DEVELOPER_W) / 2, LOGO_Y);
    canvas_text_c(&cv[1], SUB_Y, "A 40K INTRO FOR THE AMIGA 500", 0, 5);
    title_ready = 1;
}

static Dev d;
void title_enter(void) {
    d.a = &cv[0]; d.ax = 0; d.ay = 0; d.bmode = B_GRAIN;
    d.base = 30; d.grain = 64; d.film = 14;
    d.tone_r = 256; d.tone_g = 60; d.tone_b = 44;       // under the safelight everything is red
}

void title_frame(u16 t) {
    (void)t;
    u16 pos = song_pos();
    // the safelight: off, a few flickers while it warms up, then a steady glow with a faint hum
    u16 light;
    if (!audio_on || pos < 20) light = 0;
    else if (pos < 76) light = (rand16() & 3) ? 0 : 140 + (rand16() & 63);
    else light = 236 + (rand16() & 15);
    if (pos >= 76 && pos < 140) light = (u16)(mulu16(light, ease(pos, 76, 6)) >> 8);
    d.light = light;
    // LATENT (bars 1-3) and back to grain, then DEVELOPER (from bar 4) on the second slot
    if (pos < 400) {
        d.a = &cv[0];
        d.t = (u16)(ease(pos, 112, 7) - ease(pos, 336, 6));
    } else {
        d.a = &cv[1];
        d.t = ease(pos, 448, 8);
    }
    dev_frame(&d);
}
