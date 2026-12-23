// A sea of folded paper: eight strips of zigzag waves, each cut from its own sheet, each with its own
// speed and a shadow on the strip behind it. All of it is three bitplanes and a Copper list: where a strip
// begins, the Copper points the planes at that strip's bitmap and moves the colours one strip on (what
// was "this strip" becomes "behind"). The boat and the sun are sprites; the Copper changes their priority
// from strip to strip, so the boat sits between the fourth and the fifth wave.
#include "parts.h"

#define BANDS 8
#define WSTR 56                                  // 448 pixels: a 128-pixel pattern and room to scroll
#define WROWS 56
static u8 *wmask[3], *wfacet[3];
static u16 *cop[2];
static Canvas crane[2];
static Movie mv = { m_crane, M_CRANE_FRAMES, 0 };
#define BOATS 8
#define BOATH 46
#define BIRDS 6
#define BIRDH 14
static u16 *boat[BOATS], *bird[BIRDS], *sun[2][4], *mspr[2][4];
extern volatile u8 r_sea;

// four sprites side by side out of two bitplanes of a 40-byte wide picture at (0, 0)
static void to_sprites(u16 *d, u16 stride_words, const u8 *a, const u8 *b, u16 rows) {
    for (int s = 0; s < 4; s++) {
        u16 *o = d + s * stride_words;
        const u16 *p = (const u16 *)a + s, *q = (const u16 *)b + s;
        for (u16 y = rows; y; y--) { *o++ = *p; *o++ = *q; p += ROWB / 2; q += ROWB / 2; }
    }
}

static const u8 crest[3][5][2] = {               // (x, height) of valley, peak, valley, peak, valley in 128 pixels
    { {0, 0}, {24, 9}, {58, 1}, {96, 8}, {128, 0} },
    { {0, 0}, {38, 14}, {64, 3}, {90, 10}, {128, 0} },
    { {0, 0}, {30, 13}, {56, 3}, {98, 21}, {128, 0} },
};
static const u8 amp[3] = { 9, 14, 21 };

static u16 l_t;                                            // 0..512 through the three lights
static void pal_step(u16 n); static void head_build(u8 b);
enum { C_ALL = 13 + 4 * BANDS + 32 };
void sea_precalc(void) {
    u8 *w[3] = { shared[4], shared[5], shared[6] };
    // the waves: one period drawn with polygons, then repeated along the strip
    for (int k = 0; k < 3; k++) {
        wmask[k] = chip(WSTR * (WROWS + 8)) + 8 * WSTR; wfacet[k] = chip(WSTR * WROWS);
        for (int i = 0; i < 2; i++) blit_clear(w[i], 64, 20, 0);
        s16 base = 6 + amp[k];
        for (int j = 0; j < 4; j++) {
            s16 x0 = crest[k][j][0], y0 = base - crest[k][j][1], x1 = crest[k][j + 1][0], y1 = base - crest[k][j + 1][1];
            Pt q[4] = { {x0, y0}, {x1, y1}, {x1, WROWS}, {x0, WROWS} };
            poly_paint(w, 2, q, 4, 1);
            if (j & 1) {                                            // the side away from the light: a folded triangle
                Pt f[3] = { {x0, y0}, {x1, y1}, {x0 + ((x1 - x0) >> 2), base + (amp[k] >> 1)} };
                poly_paint(w, 2, f, 3, 3);
            }
        }
        wait_blit();
        for (u16 y = 0; y < WROWS; y++) for (u16 x = 0; x < WSTR; x++) {
            wmask[k][mulu16(y, WSTR) + x] = w[0][mulu16(y, ROWB) + (x & 15)];
            wfacet[k][mulu16(y, WSTR) + x] = w[1][mulu16(y, ROWB) + (x & 15)];
        }
    }
    // the boat: a hull, its inner side and the folded peak in the middle, rocking in eight positions
    static const s8 shape[4][4][2] = {
        { {-30, 2}, {30, 2}, {19, 19}, {-19, 19} },                 // hull
        { {-30, 2}, {0, -8}, {30, 2}, {0, 6} },                     // inside
        { {0, -23}, {16, 6}, {0, 6}, {0, 6} },                      // peak, right side
        { {0, -23}, {-16, 6}, {0, 6}, {0, 6} },                     // peak, left side
    };
    static const u8 col[4] = { 1, 3, 2, 1 };
    for (int f = 0; f < BOATS; f++) {
        boat[f] = slow(4 * BOATH * 4);
        for (int i = 0; i < 2; i++) blit_clear(w[i], 64, 20, 0);
        s16 a = (s16)(f * 14) - 49, c = fcos(a), s = fsin(a);
        static const u8 order[4] = { 1, 2, 3, 0 };
        for (int j = 0; j < 4; j++) {
            Pt q[4]; int o = order[j];
            for (int i = 0; i < 4; i++) {
                s16 x = shape[o][i][0], y = shape[o][i][1];
                q[i].x = 32 + mulf(x, c) - mulf(y, s); q[i].y = 25 + mulf(x, s) + mulf(y, c);
                if (q[i].x > 63) q[i].x = 63;
                if (q[i].x < 0) q[i].x = 0;
            }
            poly_paint(w, 2, q, 4, col[o]);
        }
        wait_blit(); to_sprites(boat[f], 2 * BOATH, w[0], w[1], BOATH);
    }
    // the sun: a disc of paper with a smaller one on top and its shadow
    for (int i = 0; i < 2; i++) blit_clear(w[i], 64, 20, 0);
    for (int r = 0; r < 3; r++) {
        static const u8 rad[3] = { 31, 22, 21 }, sc[3] = { 1, 2, 3 };
        Pt q[32];
        for (int i = 0; i < 32; i++) {
            q[i].x = 32 + mulf(rad[r], fcos(i * 32)); q[i].y = 32 + mulf(rad[r], fsin(i * 32)) + (r == 1 ? 2 : 0);
            if (q[i].x > 63) q[i].x = 63;
        }
        poly_paint(w, 2, q, 32, sc[r]);
    }
    wait_blit();
    { u16 *t = slow(4 * 64 * 4); to_sprites(t, 128, w[0], w[1], 64);
      for (int s = 0; s < 4; s++) { for (int b = 0; b < 2; b++) { sun[b][s] = chip(4 + 64 * 4 + 4); for (u16 i = 0; i < 128; i++) sun[b][s][2 + i] = t[s * 128 + i]; } } }
    // far birds: the crane very small, wings only
    movie_index(&mv);
    for (int f = 0; f < BIRDS; f++) {
        static const s8 up[BIRDS] = { -5, -2, 2, 4, 2, -2 };
        bird[f] = slow(BIRDH * 4);
        blit_clear(w[0], 16, 20, 0); blit_clear(w[1], 16, 20, 0);
        Pt l[4] = { {0, 7 + up[f]}, {6, 6}, {8, 8}, {7, 10} }, r[4] = { {15, 7 + up[f]}, {8, 6}, {6, 8}, {8, 10} };
        poly_paint(w, 2, l, 4, 2); poly_paint(w, 2, r, 4, 1);
        wait_blit();
        for (u16 y = 0; y < BIRDH; y++) { bird[f][y * 2] = *(u16 *)(w[0] + y * ROWB); bird[f][y * 2 + 1] = *(u16 *)(w[1] + y * ROWB); }
    }
    for (int b = 0; b < 2; b++) {
        cop[b] = chip(3000);
        for (int s = 0; s < 4; s++) mspr[b][s] = chip(4 + BIRDH * 4 + 4 + BOATH * 4 + 4);
    }
    for (int b = 0; b < 2; b++) head_build(b);
    l_t = 0; pal_step(C_ALL);
    r_sea = 1;
}

static void spr_ctl(u16 *s, u16 x, u16 y, u16 h) {      // x, y in screen pixels
    u16 hx = x + 0x80, v = y + 0x2c, e = v + h;
    s[0] = (v << 8) | (hx >> 1);
    s[1] = (e << 8) | ((v >> 8) << 2) | ((e >> 8) << 1) | (hx & 1);
}

// ---- light: dusk, night, dawn ------------------------------------------------------------------------
typedef struct { u16 sky0, sky1, far, near, sun, sun2, crane; } Light;
static const Light lights[3] = {
    { 0x457, 0xfa6, 0xc78, 0x237, 0xe42, 0xfc7, 0x000 },     // sunset
    { 0x013, 0x147, 0x269, 0x024, 0xedb, 0xfff, 0x013 },     // moon
    { 0x59b, 0xfdc, 0x9cc, 0x145, 0xfd8, 0xffe, 0x59b },     // morning
};
static const u16 crane_cols[7] = { 0x876, 0xba9, 0xdcb, 0xffe, 0x811, 0xb22, 0xe43 };

static u16 lit(u16 off) {
    const u16 *a = (const u16 *)&lights[l_t >= 256 ? 1 : 0], *b = (const u16 *)&lights[l_t >= 256 ? 2 : 1];
    return mix(a[off], b[off], l_t >= 512 ? 256 : l_t & 255);
}

// Every colour of the picture, renewed eight a frame: the light changes too slowly to see that.
enum { C_CRANE = 0, C_SUN = 7, C_BOAT = 10, C_BAND = 13, C_SKY = 13 + 4 * BANDS, C_N = 13 + 4 * BANDS + 32 };
static u16 pal[C_N + 1], pal_at, rise_now;
static void pal_step(u16 n) {
    static u16 s0, s1, farc, nearc;
    for (; n; n--) {
        u16 i = pal_at, c;
        if (++pal_at >= C_N) pal_at = 0;
        if (i == 0) { s0 = lit(0); s1 = lit(1); farc = lit(2); nearc = lit(3); }
        if (i < C_SUN) c = mix(crane_cols[i], lit(6), l_t < 256 ? l_t >> 2 : (512 - l_t) >> 2);
        else if (i < C_BOAT) { c = lit(i == C_SUN + 2 ? 5 : 4); if (i == C_SUN + 1) c = mix(c, 0x000, 60); }
        else if (i < C_BAND) { static const u8 d[3] = { 90, 170, 0 }; c = mix(mix(0xfff, s1, 40), nearc, d[i - C_BOAT]); }
        else if (i < C_SKY) {
            // four for each strip: its paper, the shaded fold, and behind it the shadow and the paper before
            u16 k = (i - C_BAND) >> 2, j = (i - C_BAND) & 3;
            if (j == 0) c = mix(farc, nearc, k * 36);
            else if (j == 1) c = mix(pal[i - 1], 0x012, 70);
            else { u16 h = k ? pal[C_BAND + k * 4 - 4] : s1; c = j == 3 ? h : k ? mix(h, 0x012, 90) : mix(h, pal[C_BAND], 60); }
            if (rise_now) c = mix(c, BG_DRAGON, rise_now);
        } else {                                                   // sixteen steps of sky, each rounded up and down
            u16 k = (i - C_SKY) >> 1; c = mix_d(s0, s1, k * 17, i & 1);
            if (rise_now > 128) c = mix(c, BG_DRAGON, (rise_now - 128) << 1);
        }
        pal[i] = c;
    }
}

void sea_enter(void) {
    for (int b = 0; b < 2; b++) {
        crane[b].p = shared[0] + b * 15360; crane[b].rows = 128; crane[b].size = 5120; crane[b].x0 = 999; crane[b].x1 = -999;
    }
}

// the flight: far away on the left, a wide curve past the viewer, off into the distance
static void crane_draw(u16 t, u8 b) {
    if (t < 60 || t > 10 * BAR_FRAMES + 40) return;
    u16 u = t - 60;
    u16 near = ease(u, 0, 260), away = ease(u, 9 * BAR_FRAMES - 60, 160);
    s16 scale = 24 + (s16)((mulu16(near, 124)) >> 8);
    scale -= (s16)((mulu16(away, 126)) >> 8);
    scale += mulf(7, fsin(u * 3));
    s16 cx = 40 + (s16)(mulu16(near, 110) >> 8) + mulf((s16)(near >> 3), fsin(u * 2)) + (s16)(mulu16(away, 110) >> 8);
    s16 cy = 40 + (s16)(mulu16(near, 34) >> 8) + mulf(4, fsin(u * 5)) - (s16)(mulu16(away, 50) >> 8);
    u16 roll = (u16)mulf(26, fcos(u * 2));
    movie_draw(&mv, (u >> 1) % M_CRANE_FRAMES, &crane[b], cx, cy, scale, roll, 1);
}

static u8 have_bird[2], have_boat[2];
#define SUN_IN 110                                // the sheet's edge has passed the sun's lower edge
static u16 sun_cut[2]; static u32 sun_row[2][4];
#define SKYN 27                                   // lines 4 to 108
static u16 *head_pal[2], *head_sky[2], *tail[2], sky_cut[2];
static u16 *cp;
static inline void put(u16 reg, u16 v);
static void sky_waits(u8 b) { u16 *q = head_sky[b]; for (u16 i = 0; i < SKYN; i++) { *q++ = (u16)((0x30 + i * 4) << 8) | 7; *q++ = 0xfffe; *q++ = COLOR(0); *q++ = 0; }
    for (int i = 0; i < 3; i++) { *q++ = 0x1fe; *q++ = 0; } }                       // room for a jump over the sky's rest
static void head_build(u8 b) {
    cp = cop[b];
    // sprites 0-3: birds and boat, 4-7: the sun; so BPLCON2 can put a wave between the two
    for (int s = 0; s < 8; s++) { u32 a = (u32)(s < 4 ? mspr[b][s] : sun[b][s - 4]); put(SPRPT(s), a >> 16); put(SPRPT(s) + 2, (u16)a); }
    cp = cop_header(cp, 3, 0);
    for (int i = 0; i < 3; i++) CPTR(cp, BPLPT(i), shared[0] + b * 15360 + i * 5120);
    put(BPLCON2, 0x0000);                                 // the sun is behind the crane
    head_pal[b] = cp + 1;
    static const u8 regs[20] = { 1, 2, 3, 4, 5, 6, 7, 25, 26, 27, 17, 18, 19, 29, 30, 31, 21, 22, 23, 0 };
    for (int i = 0; i < 20; i++) put(COLOR(regs[i]), 0);
    head_sky[b] = cp; sky_waits(b); cp += SKYN * 4 + 6;
    tail[b] = cp;
}
static inline void put(u16 reg, u16 v) { *cp++ = reg; *cp++ = v; }

FAST void sea_frame(u16 t) {
    static u8 b; b ^= 1;
    movie_clear(&crane[b]);
    // for the first two bars the sheet is still sliding away downwards
    s16 edge = 256;
    if (t < 2 * BAR_FRAMES) {
        edge = (s16)(((u32)ease(t, 0, 2 * BAR_FRAMES - 8) * 256) >> 8) & ~1;
        if (edge < 2) edge = 2;
        if (edge == 212) edge = 214;                      // the hand-over does not work across raster line 255
        if (edge < 256) sheet_draw(t + 12 * BAR_FRAMES, edge);
    }
    u16 rise = 0;
    if (t < 3 * BAR_FRAMES) l_t = 0;
    else l_t = ease(t, 3 * BAR_FRAMES, 2 * BAR_FRAMES) + ease(t, 7 * BAR_FRAMES, 3 * BAR_FRAMES);
    if (t >= 10 * BAR_FRAMES) rise = ease(t, 10 * BAR_FRAMES, 2 * BAR_FRAMES - 24);
    rise_now = rise;     // at the end the waves climb over everything
    const u8 covered = edge < 112;                       // only sky above the sheet: leave out the rest
    if (covered) ;
    else if (rise) { if (rise < 120 && (pal_at < C_BAND || pal_at >= C_SKY)) pal_at = C_BAND; pal_step(8); } else pal_step(t >= 3 * BAR_FRAMES ? 9 : 1);

    // the head of the list never changes but for its colours
    { u16 *h = head_pal[b]; const u16 *c = pal; for (int i = 13; i; i--, h += 2) *h = *c++; h[0] = pal[C_SUN]; h[2] = pal[C_SUN + 1]; h[4] = pal[C_SUN + 2];
      h[6] = pal[C_BOAT]; h[8] = pal[C_BOAT + 1]; h[10] = pal[C_BOAT + 2]; h[12] = pal[C_SKY]; }

    // where each strip begins
    s16 y[BANDS + 1], pos = 118 - (s16)(((u32)rise * 128) >> 8); u16 sp = 13;
    if (pos < 0) pos = 0;
    y[0] = 118;
    if (!covered) for (int k = 0; k < BANDS; k++) {
        y[k] = pos + (rise ? (s16)(muls16(mulf(5, fsin(t * 7 + k * 190)), 256 - (s16)rise) >> 8) : mulf(5, fsin(t * 7 + k * 190)));
        if (k && y[k] < y[k - 1] + 4) y[k] = y[k - 1] + 4;
        pos += sp; sp += 2;
    }
    y[BANDS] = 256;
    // the sky, a dithered gradient every four lines down to the first strip
    { s16 end = (y[0] < edge ? y[0] : edge) - 1; const u16 *c = pal + C_SKY + 1; u16 *q = head_sky[b];
      if (sky_cut[b]) {                                      // take back the last jump
          u16 *z = q + (sky_cut[b] - 1) * 4;
          for (u16 i = sky_cut[b] - 1; i < sky_cut[b] + 1; i++)
              if (i < SKYN) { *z++ = (u16)((0x30 + i * 4) << 8) | 7; *z++ = 0xfffe; *z++ = COLOR(0); *z++ = 0; }
              else { *z++ = 0x1fe; *z++ = 0; }
          sky_cut[b] = 0;
      }
      s16 n = (end - 1) >> 2; if (n > SKYN) n = SKYN;
      if (n < 0) n = 0;
      for (s16 i = n; i; i--, q += 4) q[3] = *c++;
      if (n < SKYN) { CMOVE(q, 0x084, (u32)tail[b] >> 16); CMOVE(q, 0x086, (u16)(u32)tail[b]); CMOVE(q, 0x08a, 0); sky_cut[b] = n + 1; }
      cp = tail[b]; }

    u8 wrapped = 0;
    for (int k = 0; !covered && k < BANDS && y[k] < edge; k++) {
        if (y[k] < 0) continue;
        u16 v = 0x2c + y[k] - 1;
        if (v >= 0x100 && !wrapped) { *cp++ = 0xffdf; *cp++ = 0xfffe; wrapped = 1; }
        int w = k < 2 ? 0 : k < 5 ? 1 : 2;
        const u16 *c = pal + C_BAND + k * 4;
        // nearer strips move faster, and every other one the other way
        static const u8 speed[BANDS] = { 6, 13, 20, 27, 34, 41, 48, 55 };
        u16 sx = (u16)(mulu16(k & 1 ? 0x7fff - t : t, speed[k]) >> 4) & 127, sc = 15 - (sx & 15);
        u16 off = (sx >> 4) << 1;
        CWAIT(cp, v, 0xd9);
        put(COLOR(0), c[3]);
        CPTR(cp, BPLPT(0), wmask[w] + off); CPTR(cp, BPLPT(1), wmask[w] + off - 4 * WSTR); CPTR(cp, BPLPT(2), wfacet[w] + off);
        put(BPLCON1, sc | (sc > 11 ? 15 : sc + 4) << 4);
        put(COLOR(1), c[0]); put(COLOR(2), c[2]); put(COLOR(3), c[0]); put(COLOR(5), c[1]); put(COLOR(7), c[1]);
        put(BPLCON2, k < 4 ? 0x0012 : 0x0000);
        put(BPL1MOD, WSTR - ROWB); put(BPL2MOD, WSTR - ROWB);
        s16 next = k < BANDS - 1 ? y[k + 1] : 256;
        if (next > edge) next = edge;
        if (next - y[k] > 44) {                           // higher than its bitmap: show one solid row again and again
            v += 44;
            if (v >= 0x100 && !wrapped) { *cp++ = 0xffdf; *cp++ = 0xfffe; wrapped = 1; }
            CWAIT(cp, v, 7); put(BPL1MOD, (u16)-ROWB); put(BPL2MOD, (u16)-ROWB);
        }
    }
    if (edge < 256) {
        u16 v = 0x2c + edge - 1;
        put(0x084, (u32)sheet_setup >> 16); put(0x086, (u16)(u32)sheet_setup);
        if (v >= 0x100 && !wrapped) { *cp++ = 0xffdf; *cp++ = 0xfffe; }
        CWAIT(cp, v, 1); put(0x08a, 0);
    }
    CEND(cp);

    // sun and moon: down behind the first wave, up again as the moon, and once more as the sun
    s16 sy;
    if (l_t < 128) sy = 34 + (s16)(((u32)ease(t, BAR_FRAMES, 3 * BAR_FRAMES) * 90) >> 8);
    else if (l_t <= 256 && t < 8 * BAR_FRAMES) sy = 124 - (s16)(((u32)ease(t, 4 * BAR_FRAMES, BAR_FRAMES) * 106) >> 8);
    else sy = l_t < 384 ? 18 + (s16)(((u32)(l_t - 256) * 106) >> 7) : 124 - (s16)(((u32)(l_t - 384) * 90) >> 7);
    // cut out of paper too: it slides in from the right once the sheet has left the sky. It ends at the
    // horizon: the row there becomes the end mark of the sprite and is put back in the next frame
    s16 in = edge > 104 ? ease(t, SUN_IN, 70) : 0, h = y[0] + 5 - sy;
    if (h > 64) h = 64;
    if (sun_cut[b]) for (int s = 0; s < 4; s++) *(u32 *)(sun[b][s] + 2 * sun_cut[b]) = sun_row[b][s];
    sun_cut[b] = 0;
    if (h > 1 && in) {
        for (int s = 0; s < 4; s++) {
            if (h < 64) { u32 *r = (u32 *)(sun[b][s] + 2 * (h + 1)); sun_row[b][s] = *r; *r = 0; }
            spr_ctl(sun[b][s], 326 + s * 16 - ((112 * in) >> 8), sy, h);
        }
        if (h < 64) sun_cut[b] = h + 1;
    } else for (int s = 0; s < 4; s++) *(u32 *)sun[b][s] = 0;
    // the birds, and below them in the same four sprites the boat; both come in from the left
    if (!covered) {
        u16 u = t - 100;
        u16 bx = (u16)(mulu16(ease(t, 150, 200), 130) >> 8) + (t >> 2) - 64 - 37 + mulf(12, fsin(t * 3)), by = y[4] - 27 + (s16)(rise >> 1);
        u8 fr = 4 + mulf(3, fsin(t * 7 + 700)), wing = (t >> 2) & 63;
        for (int s = 0; s < 4; s++) {
            u16 *q = mspr[b][s];
            static const u8 ox[4] = { 0, 19, 40, 62 }, oy[4] = { 10, 0, 7, 17 };
            spr_ctl(q, (u >> 1) % 420 + ox[s] - 80, 22 + oy[s], BIRDH); q += 2;
            if (have_bird[b] != wing + 1) { const u32 *g = (const u32 *)bird[(wing + s * 2) % BIRDS]; u32 *o = (u32 *)q; for (u16 i = BIRDH; i; i--) *o++ = *g++; }
            q += 2 * BIRDH;
            if (edge < 230) { *(u32 *)q = 0; continue; }
            spr_ctl(q, bx + s * 16, by, BOATH); q += 2;
            if (have_boat[b] != fr + 1) { const u32 *d = (const u32 *)(boat[fr] + s * 2 * BOATH); u32 *o = (u32 *)q; for (u16 i = BOATH; i; i--) *o++ = *d++; }
        }
        have_bird[b] = wing + 1; if (edge >= 230) have_boat[b] = fr + 1;
    } else for (int s = 0; s < 4; s++) *(u32 *)mspr[b][s] = 0;
    if (t >= 2 * BAR_FRAMES) crane_draw(t - 120, b);
    show(cop[b]);
}
