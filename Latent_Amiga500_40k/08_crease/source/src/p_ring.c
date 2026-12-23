// The kaleidocycle: a ring of six paper tetrahedra that turns through itself for ever. The visible
// faces of one third of it come from a table made beforehand (hidden parts already cut away); the 68000
// turns and scales the corners, draws the outlines three times, 120 degrees apart, and the blitter fills.
// Two of its three planes are shown a second time, shifted, as the shadow on the table.
#include "parts.h"

static Movie mv = { m_ring, M_RING_FRAMES, 0 };
static u16 *cop[2], *c_ptr[2], *c_pal[2];
static u8 *pl[2][3];
static Canvas cv[2];

static const char *const names[] = { "MIURA", "HEIGHWAY", "WALKER", "YOSHIZAWA", 0 };
#define SHADOW 0xa72
#define TOP 44

void ring_enter(void) { for (int b = 0; b < 2; b++) { cv[b].p = pl[b][0]; cv[b].rows = RING_ROWS; cv[b].size = RING_PLANE; cv[b].x0 = 999; cv[b].x1 = -999; } }
void ring_precalc(void) {
    movie_index(&mv);
    for (int b = 0; b < 2; b++) cop[b] = chip(1000);
    for (int b = 0; b < 2; b++) {
        for (int i = 0; i < 3; i++) pl[b][i] = shared[0] + 4 * ROWB + (b * 3 + i) * RING_PLANE;
        u16 *p = cop_sprites(cop[b], 0);
        p = cop_header(p, 0, 0);
        CMOVE(p, BPLCON1, 0x0050); CMOVE(p, COLOR(0), BG_RING);
        c_ptr[b] = p;
        CPTR(p, BPLPT(0), pl[b][0]); CPTR(p, BPLPT(2), pl[b][1]); CPTR(p, BPLPT(4), pl[b][2]);
        CPTR(p, BPLPT(1), pl[b][0] - 4 * ROWB); CPTR(p, BPLPT(3), pl[b][1] - 4 * ROWB);
        c_pal[b] = p; for (int i = 1; i < 32; i++) CMOVE(p, COLOR(i), i & 1 || i & 4 ? 0x234 : SHADOW);
        // the table: a light gradient, the planes switched on for the ring's lines, the shadow planes
        // seven lines later (their pointers do not move before that)
        for (u16 i = 0; i < 64; i++) {
            u16 l = 0x2c + i * 4;
            if (l == 0x100) { *p++ = 0xffdf; *p++ = 0xfffe; } else CWAIT(p, l, 7);
            CMOVE(p, COLOR(0), i < 32 ? mix_d(0xfc5, BG_RING, i * 8, i & 1) : mix_d(BG_RING, 0xd93, (i - 32) * 8, i & 1));
            if (i == TOP / 4) CMOVE(p, BPLCON0, 0x5200);
            if (i == (TOP + RING_ROWS) / 4) CMOVE(p, BPLCON0, 0x0200);
        }
        CEND(p);
    }
}

void ring_frame(u16 t) {
    u8 b = t & 1;
    // names of the people whose folds these are, a segment every two frames, once into each buffer (first,
    // while the blitter is still free)
    if (t >= 2 * BAR_FRAMES && t < 6 * BAR_FRAMES) {
        static Writer w; static u8 k;
        if (t == 2 * BAR_FRAMES) k = 0;
        if (t == (2 + k) * BAR_FRAMES) { writer_start(&w, names[k], 194, 18 + k * 36); k++; }
        writer_step(&w, pl[t & 1], 3, 7, 3, t & 1);
    }
    movie_clear(&cv[b]);
    u16 fr = t % M_RING_FRAMES, half = (t / M_RING_FRAMES) & 1;
    u16 sc = (u16)(mulu16(ease(t, 0, 80), 185) >> 8), gone = ease(t, 10 * BAR_FRAMES - 60, 56);
    if (t < 80) sc += mulf(16, fsin(t * 6));
    sc = (u16)(mulu16(sc, 256 - gone) >> 8);
    if (sc > 8) movie_draw(&mv, fr, &cv[b], 100, RING_ROWS / 2, sc, t << 1, 3);
    show(cop[b]);
    // the light on each kind of face follows its slope; the pairs of strips change places every half turn
    static const u16 paper[4] = { 0xfff, 0xf53, 0x5ab, 0x347 };
    u16 *c = c_pal[b];
    const u8 *l = ring_light + ((fr >> 2) << 2);
    static const u8 code[4] = { 1, 2, 5, 6 };
    for (int i = 0; i < 4; i++) {
        u16 v = mix(0x213, paper[half ? i ^ 2 : i], 116 + ((l[i] * 140) >> 8));
        u8 k = code[i], x = (k & 1) | (k & 2) << 1 | (k & 4) << 2;        // planes 1, 3, 5
        for (int s = 0; s < 4; s++) c[((x | (s & 1) << 1 | (s & 2) << 2) - 1) * 2 + 1] = v;
    }
}
