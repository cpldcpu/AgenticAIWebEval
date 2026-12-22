// Decoder for the movie stream; the format is in proto/scene.py's module notes.
#include "movie.h"

Pic pic;
const u8 *dec_body(const u8 *p, u32 mode, s16 *pt, u16 *counts, u8 *seg, s16 *tmp, const s32 *steps);
static s32 steps[256];                  // nibble pair d -> (d >> 4) << 16 + (d << 28 >> 28)
static s16 tmp[2 * MAXPT];
static const u8 *data, *cur;
static u16 nframes, done;               // frames decoded

static inline u16 rd16(const u8 *p) { return (u16)((p[0] << 8) | p[1]); }

static void empty(void) { pic.npt = pic.nseg = pic.nband = 0; pic.ver++; }

void movie_start(const u8 *d) {
    if (!steps[0x11]) for (u16 k = 0; k < 256; k++) steps[k] = (s32)(((s32)(s8)k >> 4) * 65536) + ((s8)(k << 4) >> 4);
    data = d; done = 0; empty();
    nframes = d ? rd16(d) : 0;
    cur = d ? d + 6 : 0;
}

u16 movie_frames(void) { return nframes; }


static void decode(void) {
    const u8 *p = cur;
    u8 mode = *p++;
    u16 n = *p++, y = 0;
    u8 changed = n != pic.nband;
    if (n) { y = rd16(p); p += 2; }
    u16 *b = pic.band[0];
    for (u16 k = 0; k < n; k++, b += 4) {
        u16 w0 = p[0], w1 = p[1], y1 = y + p[2];
        if (b[0] != w0 || b[1] != w1 || b[2] != y || b[3] != y1) changed = 1;
        b[0] = w0; b[1] = w1; b[2] = y; b[3] = y1;
        p += 3;
        if (k + 1 < n) y = y1 + 1 + *p++;
    }
    pic.nband = n;
    pic.ramp[0] = rd16(p); pic.ramp[1] = rd16(p + 2); pic.ramp[2] = rd16(p + 4);
    p += 6;
    if (mode != 2 || p[0]) changed = 1;
    u16 counts[2] = { pic.npt, pic.nseg };
    cur = dec_body(p, mode, pic.pt, counts, pic.seg, tmp, steps);
    pic.npt = counts[0]; pic.nseg = counts[1];
    done++;
    if (changed) pic.ver++;
}

void movie_seek(u16 frame) {
    if (!data) return;
    if (frame >= nframes) frame = nframes - 1;
    if (frame + 1 < done) { done = 0; cur = data + 6; }   // back: from the start (frame 0 is all new)
    while (done <= frame) decode();
}
