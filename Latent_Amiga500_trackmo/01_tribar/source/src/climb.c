// The climbers (climb.h). Their paths are precomputed (proto/gen_gfx.py): one step a beat. Each
// frame they are sorted by height and handed to the first sprite channel that is free at that
// height (a sprite can show a new figure one line after the last one ended).
#include "climb.h"
#include "show.h"
#include "gfx.h"

#define N 16

void climb_frame(u16 f, u16 shown) {
    u16 beat = 0, p = f;
    while (p >= CLIMB_BEAT) { p -= CLIMB_BEAT; beat++; }
    s16 xs[N], ys[N], im[N];
    u16 n = 0;
    for (u16 i = 0; i < shown && i < N; i++) {
        const s16 *e = climb_path[(((beat + i) & (CLIMB_STEPS - 1)) * CLIMB_BEAT) + p];
        // insertion by y
        u16 j = n++;
        while (j && ys[j - 1] > e[1]) { xs[j] = xs[j - 1]; ys[j] = ys[j - 1]; im[j] = im[j - 1]; j--; }
        xs[j] = e[0]; ys[j] = e[1]; im[j] = e[2];
    }
    u16 *w[8];
    s16 end[8];
    for (u16 c = 0; c < 8; c++) { w[c] = show_sprites(c); end[c] = -100; }
    for (u16 k = 0; k < n; k++) {
        s16 y = ys[k];
        u16 c = 0;
        while (c < 8 && y < end[c]) c++;
        if (c == 8) continue;           // no sprite free at this height: this figure skips a frame
        end[c] = y + 17;
        u16 vs = (u16)(0x2c + y), ve = vs + 16, hs = (u16)(0x80 + xs[k]);
        u16 *o = w[c];
        *o++ = (u16)((vs << 8) | ((hs >> 1) & 0xff));
        *o++ = (u16)((ve << 8) | ((vs >> 8) << 2) | ((ve >> 8) << 1) | (hs & 1));
        const u16 *src = climber[im[k]][0];
        for (u16 r = 0; r < 32; r++) *o++ = *src++;
        w[c] = o;
    }
    for (u16 c = 0; c < 8; c++) { w[c][0] = 0; w[c][1] = 0; }
}
