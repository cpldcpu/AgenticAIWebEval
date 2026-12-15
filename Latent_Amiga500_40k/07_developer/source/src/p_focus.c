// Part 5, bars 48-56: the enlarger. The circled frame, the stairs, is projected onto the dark easel
// as a negative, out of focus: the picture doubled (B is the same canvas, offset) and every other
// line jittered, both swapping sides as the focus hunts and settles. Sharp; the lamp goes off with
// the timer bell. Under the safelight the print develops, in focus this time, and the lights come
// on: the first neutral black and white of the intro, handing over to the drying line.
#include "parts.h"
#include "art.h"

volatile u8 focus_ready;
static Dev d;
// the stairs canvas has no grey 0 (colour 0 is the border): its blacks are grey 1
static const u8 LV[8] = { 0, 0, 62, 104, 146, 186, 224, 255 };

void focus_precalc(void) {
    const Canvas *c = &cv[2];
    canvas_clear(c, 7);
    photo_canvas(2, c, 16, 32);
    for (u16 o = 0; o < CROWB * CROWS; o++) c->pl[0][o] |= (u8)~(c->pl[1][o] | c->pl[2][o]);   // 0 -> 1
    focus_ready = 1;
}

void focus_enter(void) {
    d.a = d.b = &cv[2]; d.ax = d.ay = 0; d.four = 0; d.spr = 0; d.red = 0; d.ripple = 0;
    d.lv = LV; d.neg = 1; d.bmode = B_IMAGE; d.base = 0; d.light = 256;
    d.tone_r = 256; d.tone_g = 236; d.tone_b = 190;     // the enlarger's warm white
}

#define F_LAMP 8                        // frames since bar 48: lamp on
#define F_HUNT 24                       // focus hunting from here ...
#define F_SHARP 480                     // ... to sharp
#define F_OFF 560                       // lamp off: bar 53, the timer bell
#define F_SAFE 588                      // safelight on, the print in the developer
#define F_LIGHTS 784                    // the room lights: bar 55

void focus_frame(u16 t_) {
    (void)t_;
    s16 st = (s16)(song_pos() - 48 * BAR_FRAMES);
    u16 t = st < 0 ? 0 : (u16)st;
    u16 dfc = 0;                                       // defocus, 0..256
    if (t < F_SAFE) {
        // projection: lamp on, the focus hunts (2.2 swings, shrinking), sharp, lamp off. The defocus
        // is palette work, so it moves smoothly at any speed: a ghost of the picture 4 pixels aside
        // (B, the same canvas) whose weight follows the hunt, changing sides where it is invisible
        // as the focus passes through; and a line jitter that flips every frame while out of focus
        d.t = (u16)(ease(t, F_LAMP, 4) - ease(t, F_OFF, 3));
        s16 side = 1;
        if (t < F_HUNT) dfc = 256;
        else if (t < F_SHARP) {
            u16 u = t - F_HUNT;
            s16 c = fsin((u16)(mulu16(u, 5) + 256));
            // 256 -> 64 over the hunt's 456 frames: still visible on the last swing, which ends on
            // a zero of the cosine (u = 51 + 4*102) right at F_SHARP, so the focus lands, not fades
            u16 env = (u16)(256 - (mulu16(u, 108) >> 8));
            dfc = (u16)(mulu16((u16)((c < 0 ? -c : c) >> 7), env) >> 8);
            if (c < 0) side = -1;
        }
        d.bx = (s16)(side * 4); d.by = (s16)(side * 2);
        d.wb = dfc >> 1;
    } else {
        // the print: from white paper under the safelight, then the lights
        if (d.bmode != B_GRAIN) {
            d.bmode = B_GRAIN; d.neg = 0; d.base = 255; d.grain = 44; d.film = 8;
            d.tone_g = 112; d.tone_b = 84;
        }
        u16 r = t - F_SAFE;
        d.light = ease(r, 0, 4);
        d.t = ease(r, 12, 7);
        u16 on = ease(t, F_LIGHTS, 5);
        d.tone_g = (u16)(112 + (mulu16(on, 140) >> 8)); d.tone_b = (u16)(84 + (mulu16(on, 150) >> 8));
        d.film = (u8)(8 - (on >> 6));
    }
    dev_frame(&d);
    u16 j = dfc >> 6;
    if (j) {
        // out of focus: every other line shifted the other way, swapping each frame
        u16 *lc = dev_line_con1();
        u16 bd = (u16)(8 + d.bx);
        u16 a0 = 8 + j, a1 = 8 - j, b0 = bd >= j ? bd - j : 0, b1 = bd + j > 15 ? 15 : bd + j;
        u16 v0 = (u16)(a0 | (b0 << 4)), v1 = (u16)(a1 | (b1 << 4));
        if (t & 1) { u16 x = v0; v0 = v1; v1 = x; }
        wait_blit();
        for (u16 y = 0; y < CROWS; y += 2, lc += 2 * DEV_LSTRIDE / 2) { lc[0] = v0; lc[DEV_LSTRIDE / 2] = v1; }
    }
}
