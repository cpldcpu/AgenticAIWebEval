// Developer: part table, shared pictures and the background precalc order.
#include "parts.h"
#include "art.h"

const Part parts_table[] = {
    { 0, title_enter, title_frame, &title_ready },
    { 8, strip_enter, strip_frame, &strip_ready },
    { 20, tray_enter, tray_frame, &tray_ready },
    { 36, sheet_enter, sheet_frame, &sheet_ready },
    { 48, focus_enter, focus_frame, &focus_ready },
    { 56, line_enter, line_frame, &line_ready },
};
#define NPARTS (sizeof(parts_table) / sizeof(parts_table[0]))

const Part *part_for(u16 bar, u8 playing) {
    (void)playing;
    const Part *p = &parts_table[0];
    for (u16 i = 0; i < NPARTS; i++) if (bar >= parts_table[i].bar) p = &parts_table[i];
    return p;
}

// canvas slots: 0 title -> sheet display -> drying line; 1 crane print -> sheet display;
// 2 street print -> stairs (enlarger); 3 contact sheet (clean copy)
Canvas cv[4];
u8 *thumb[3];

u16 ease(u16 t, u16 f0, u16 sh) {
    if (t <= f0) return 0;
    u32 u = ((u32)(t - f0) << 8) >> sh;
    if (u >= 256) return 256;
    return (u16)(mulu16((u16)mulu16((u16)u, (u16)u) >> 8, (u16)(768 - 2 * u)) >> 8);
}

void thumb_put(const Canvas *c, int i, u16 x, u16 y) {
    const u8 *s = thumb[i];
    for (int k = 0; k < 3; k++) {
        u8 *d = c->pl[k] + mulu16(y, CROWB) + (x >> 3);
        for (u16 r = 0; r < TH; r++, d += CROWB, s += TW / 8)
            for (u16 j = 0; j < TW / 8; j++) d[j] = s[j];
    }
}

// the photos are stored as runs of one grey (art.py) and unpacked to 3 planes into the synth's work
// space: one at a time for the thumbnails into its per-step area while it is between steps, all three
// once it is done
unsigned char *photo_crane, *photo_street, *photo_stairs;
static const u8 *const photo_rle[3] = { photo_crane_rle, photo_street_rle, photo_stairs_rle };
#define PHOTO_BYTES (36 * 192 * 3)
static void photo_unpack3(const u8 *s, u8 *d0, u8 *d1, u8 *d2, u16 stride) {
    u8 row[288];
    u16 run = 0; u8 v = 0;
    for (u16 y = 0; y < 192; y++, d0 += stride, d1 += stride, d2 += stride) {
        for (u16 x = 0; x < 288; x++) {
            if (!run) { u8 c = *s++; v = c >> 5; run = (u16)((c & 31) + 1); }
            row[x] = v; run--;
        }
        const u8 *r = row;
        for (u16 j = 0; j < 36; j++) {
            u8 b0 = 0, b1 = 0, b2 = 0;
            for (u16 i = 0; i < 8; i++) {
                u8 g = *r++;
                b0 = (u8)((b0 << 1) | (g & 1)); b1 = (u8)((b1 << 1) | ((g >> 1) & 1)); b2 = (u8)((b2 << 1) | (g >> 2));
            }
            d0[j] = b0; d1[j] = b1; d2[j] = b2;
        }
    }
}
static void photo_unpack(const u8 *s, u8 *d) { photo_unpack3(s, d, d + 36 * 192, d + 2 * 36 * 192, 36); }
void photo_canvas(int i, const Canvas *c, u16 x, u16 y) {
    u16 o = (u16)mulu16(y, CROWB) + (x >> 3);
    photo_unpack3(photo_rle[i], c->pl[0] + o, c->pl[1] + o, c->pl[2] + o, CROWB);
}
static void photos_unpack(void) {
    u8 *d = (u8 *)synth_scratch;
    photo_crane = d; photo_street = d + PHOTO_BYTES; photo_stairs = d + 2 * PHOTO_BYTES;
    for (int i = 0; i < 3; i++) photo_unpack(photo_rle[i], d + i * PHOTO_BYTES);
}

// half-size thumbnails straight from the runs: two rows decoded, 2x2 box average, 8 pixels to 3 bytes
static void make_thumbs(void) {
    for (int i = 0; i < 3; i++) {
        const u8 *s = photo_rle[i];
        u8 *t = thumb[i];
        u16 run = 0; u8 v = 0;
        u8 row[2][288];
        for (u16 y = 0; y < TH; y++, t += TW / 8) {
            for (int r = 0; r < 2; r++)
                for (u16 x = 0; x < 288; x++) {
                    if (!run) { u8 c = *s++; v = c >> 5; run = (u16)((c & 31) + 1); }
                    row[r][x] = v; run--;
                }
            const u8 *a = row[0], *b = row[1];
            for (u16 j = 0; j < TW / 8; j++) {
                u8 b0 = 0, b1 = 0, b2 = 0;
                for (u8 m = 0x80; m; m >>= 1, a += 2, b += 2) {
                    u8 g = (u8)((a[0] + a[1] + b[0] + b[1] + 2) >> 2);
                    if (g & 1) b0 |= m;
                    if (g & 2) b1 |= m;
                    if (g & 4) b2 |= m;
                }
                t[j] = b0; t[j + TW / 8 * TH] = b1; t[j + 2 * TW / 8 * TH] = b2;
            }
        }
    }
}

static const Canvas *tc; static u8 tgrey;
u8 canvas_get(const Canvas *c, u16 x, u16 y) {
    u16 o = (u16)mulu16(y, CROWB) + (x >> 3); u8 m = (u8)(0x80 >> (x & 7)), g = 0;
    for (int k = 0; k < 3; k++) if (c->pl[k][o] & m) g |= (u8)(1 << k);
    return g;
}
void canvas_set(const Canvas *c, u16 x, u16 y, u8 g) {
    u16 o = (u16)mulu16(y, CROWB) + (x >> 3); u8 m = (u8)(0x80 >> (x & 7));
    for (int k = 0; k < 3; k++) { if (g & (1 << k)) c->pl[k][o] |= m; else c->pl[k][o] &= (u8)~m; }
}
static void blend_px(u16 x, u16 y, u8 cov) {        // grey under the pixel towards the text grey
    s16 g0 = canvas_get(tc, x, y);
    s16 g = (s16)(g0 + ((s16)(tgrey - g0) * cov + (tgrey > g0 ? 1 : -1)) / 3);
    canvas_set(tc, x, y, (u8)g);
}
void canvas_text(const Canvas *c, u16 x, u16 y, const char *s, u8 big, u8 grey) {
    tc = c; tgrey = grey;
    text_render(x, y, s, big, blend_px);
}
u16 canvas_text_c(const Canvas *c, u16 y, const char *s, u8 big, u8 grey) {
    u16 x = (u16)((320 - text_width(s, big)) >> 1);
    canvas_text(c, x, y, s, big, grey);
    return x;
}

void parts_alloc(void) {
    for (int i = 0; i < 4; i++) cv[i] = canvas_new();
    for (int i = 0; i < 3; i++) thumb[i] = slow(TW / 8 * TH * 3);
    dev_init();
    dbg[11] = (u16)(chip_used() >> 10);
}

void precalc_all(void) {
    dbg[2] = 1;
    title_precalc();
    while (synth_done < 8) synth_step();             // bass, snare, drips: the title's music
    make_thumbs();
    dbg[2] = 2;
    strip_precalc();
    dbg[2] = 3;
    while (!audio_on || song_bar < 8) { synth_step(); }   // slot 1 holds the title's second logo until bar 8
    tray_precalc();                                       // the prints straight from their runs
    dbg[2] = 4;
    while (synth_step()) { }
    photos_unpack();                                      // into the synth's space, now free
    sheet_precalc();
    dbg[2] = 5;
    while (!audio_on || song_bar < 29) { }          // the crane print has gone: its slot becomes a sheet buffer
    sheet_copy(1);
    while (!audio_on || song_bar < 36) { }          // the street print's slot becomes the stairs
    focus_precalc();
    dbg[2] = 6;
    while (song_bar < 48) { }                        // the title slot is the sheet's display until 48
    line_precalc();
    dbg[2] = 7;
    dbg[10] = (u16)(chip_used() >> 10);
}
