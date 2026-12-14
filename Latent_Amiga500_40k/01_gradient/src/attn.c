// ATTENTION: six tokens as queries (top) and keys (bottom). On every beat the next query attends
// to the keys; arcs grow from it, brightness = attention weight. The head changes every bar; its
// 6x6 attention matrix is drawn in the corner.
#include "parts.h"

#define NT 6
static const char *const tok[NT] = { "WE", "LEARNED", "IT", "ALL", "FROM", "YOU" };
static const char *const heads[4] = { "HEAD 1/4  ATTEND TO SELF", "HEAD 2/4  PREVIOUS TOKEN",
                                      "HEAD 3/4  EVERYTHING ABOUT YOU", "HEAD 4/4  WHO LEARNED" };
static s16 tx[NT];
static u8 *ap[3];
static u8 cur_q = 0xff, cur_h = 0xff;
static u16 grow;
#define NA 48
static s16 arc_x[NT][NT][NA], arc_y[NT][NT][NA];    // precomputed Bezier arcs query -> key

static u8 weight(int h, int q, int k) {          // 0..3
    switch (h) {
    case 0: return k == q ? 3 : (k == q - 1 || k == q + 1) ? 1 : 0;
    case 1: return k == (q ? q - 1 : 0) ? 3 : k == q ? 1 : 0;
    case 2: return k == 5 ? 3 : k == q ? 2 : 0;
    default: return k == 0 ? 3 : k == 1 ? 2 : k == q ? 1 : 0;
    }
}

static void pset(int x, int y, int c) {
    if (x < 0 || x > 319 || y < 0 || y > 255) return;
    u16 off = (u16)(y * ROWB + (x >> 3));
    u8 bit = (u8)(0x80 >> (x & 7));
    if (c & 1) ap[0][off] |= bit;
    if (c & 2) ap[1][off] |= bit;
}

void attn_enter(void) {
    ap[0] = plane[0]; ap[1] = plane[1]; ap[2] = plane[2];
    for (int i = 0; i < 3; i++) blit_clear(ap[i], PLANE_SIZE);
    u16 *p = cop_screen(cop_a, 3, ap, 0);
    static const u16 pal[8] = { 0x102, 0x748, 0xb6e, 0xfaf, 0xeee, 0xeee, 0xfff, 0xfff };
    p = cop_palette(p, pal, 8);
    CEND(p);
    show(cop_a);
    int col = 4;
    for (int i = 0; i < NT; i++) {
        int n = 0; while (tok[i][n]) n++;
        text(ap[2], col, 60, tok[i]);
        text(ap[2], col, 188, tok[i]);
        tx[i] = (s16)(col * 8 + n * 4);
        col += n + 2;
    }
    for (int q = 0; q < NT; q++) for (int k = 0; k < NT; k++) {
        s32 x0 = tx[q], y0 = 74, x2 = tx[k], y2 = 184;
        s32 x1 = (x0 + x2) >> 1, y1 = 129 + ((x2 - x0 > 0 ? x2 - x0 : x0 - x2) >> 2);
        for (int i = 0; i < NA; i++) {
            s32 t = (i * 256) / (NA - 1), u = 256 - t;     // Q8
            arc_x[q][k][i] = (s16)((u * u * x0 + 2 * u * t * x1 + t * t * x2) >> 16);
            arc_y[q][k][i] = (s16)((u * u * y0 + 2 * u * t * y1 + t * t * y2) >> 16);
        }
    }
    text(ap[2], 1, 8, "ATTENTION");
    text(ap[2], 1, 40, "QUERIES");
    text(ap[2], 1, 208, "KEYS");
    cur_q = cur_h = 0xff;
}

void attn_frame(void) {
    u8 h = (u8)((song_bar - 56) & 3);
    u8 q = (u8)((song_row >> 2) % NT);
    if (h != cur_h) {
        cur_h = h;
        u8 *t = ap[2] + 20 * ROWB;
        for (int i = 0; i < 8 * ROWB; i++) t[i] = 0;
        text(ap[2], 1, 20, heads[h]);
    }
    if (q != cur_q) {                                 // new beat: clear arcs, matrix and marker
        cur_q = q;
        blit_clear(ap[0], PLANE_SIZE); blit_clear(ap[1], PLANE_SIZE);
        grow = 0;
        for (int r = 0; r < NT; r++) for (int k = 0; k < NT; k++) {   // matrix, 6x6 cells of 7 px
            int c = weight(h, r, k);
            if (r == q && c == 0) c = 1;
            for (int y = 0; y < 6; y++) for (int x = 0; x < 6; x++) pset(260 + k * 8 + x, 8 + r * 8 + y, c);
        }
        int n = 0; while (tok[q][n]) n++;
        for (int x = tx[q] - n * 4; x < tx[q] + n * 4; x++) { pset(x, 70, 3); pset(x, 71, 3); }
        for (int r = 0; r < NT; r++) for (int k = 0; k < NT; k++)     // the whole head, faint
            if (r != q && weight(h, r, k) >= 2)
                for (int i = 0; i < NA; i++) pset(arc_x[r][k][i], arc_y[r][k][i], 1);
    }
    // grow the arcs of the current query a bit further every frame
    u16 g0 = grow, g1 = grow + 5; if (g1 > NA) g1 = NA;
    grow = g1;
    for (int k = 0; k < NT; k++) {
        u8 w = weight(h, q, k);
        if (!w) continue;
        const s16 *ax = arc_x[q][k], *ay = arc_y[q][k];
        for (u16 i = g0; i < g1; i++) {
            int x = ax[i], y = ay[i];
            pset(x, y, w); pset(x + 1, y, w);
            if (w >= 2) { pset(x, y + 1, w); pset(x + 1, y + 1, w); }
            if (i) {                                   // fill the gap to the previous point
                int mx = (x + ax[i - 1]) >> 1, my = (y + ay[i - 1]) >> 1;
                pset(mx, my, w); pset(mx + 1, my, w);
            }
        }
    }
}
