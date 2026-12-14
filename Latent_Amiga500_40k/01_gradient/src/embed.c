// EMBEDDINGS: 192 points in 3D that morph between a random cloud, words, a sphere and clusters.
// Double-buffered 2-plane dots (colour by depth) under a text plane; drawn at 25 Hz.
#include "parts.h"
#include "gfxdata.h"

#define NP 192
#define NSHAPE 6
static s16 shape[NSHAPE][3][NP];
static u8 *buf[2][3];
static u16 *cops[2];
static u8 cur;
static s16 recip[512];                   // 256 * 300 / z for z = 100..611

static const char *const words[3] = { "LATENT", "A500", "YOU" };
static const u8 seq[8] = { 0, 1, 4, 2, 3, 4, 5, 5 };        // shape per 2 bars
static const char *const labels[8] = {
    "RANDOM INIT", "TOKEN: LATENT", "THREE CLUSTERS", "THE SPACE BETWEEN WORDS",
    "TOKEN: A500", "THREE CLUSTERS", "TOKEN: YOU", "TOKEN: YOU",
};

static s16 gauss(s16 s) { return (s16)((((s32)(rand16() & 255) + (rand16() & 255) + (rand16() & 255) - 384) * s) >> 7); }

static void make_word(int k, const char *w, int scale) {
    static u8 px[200], py[200];
    int n = 0, len = 0;
    while (w[len]) len++;
    for (int c = 0; c < len; c++) {
        const u8 *g = font8 + ((w[c] - 32) << 3);
        for (int r = 0; r < 7; r++) for (int b = 0; b < 8; b++)
            if (g[r] & (0x80 >> b) && n < 200) { px[n] = (u8)(c * 6 + b); py[n] = (u8)r; n++; }
    }
    int wpx = len * 6;
    for (int i = 0; i < NP; i++) {
        int j = i % n;
        shape[k][0][i] = (s16)((px[j] * 2 - wpx) * scale / 2 + gauss(scale / 5));
        shape[k][1][i] = (s16)((py[j] - 3) * scale + gauss(scale / 5));
        shape[k][2][i] = gauss(6);
    }
}

void embed_enter(void) {
    for (int z = 0; z < 512; z++) recip[z] = (s16)(76800L / (z + 100));
    for (int i = 0; i < NP; i++) {                              // 0: random cloud
        shape[0][0][i] = gauss(70); shape[0][1][i] = gauss(70); shape[0][2][i] = gauss(70);
    }
    make_word(1, words[0], 7);
    for (int i = 0; i < NP; i++) {                              // 2: sphere, 12 rings of 16
        u16 th = (u16)(((i >> 4) * 2 + 1) * 512 / 24), ph = (u16)((i & 15) * 64 + (i >> 4) * 21);
        s16 r = (s16)((s32)fsin(th) * 95 >> 14);
        shape[2][1][i] = (s16)((s32)fcos(th) * 95 >> 14);
        shape[2][0][i] = (s16)((s32)fcos(ph) * r >> 14);
        shape[2][2][i] = (s16)((s32)fsin(ph) * r >> 14);
    }
    make_word(3, words[1], 11);
    for (int i = 0; i < NP; i++) {                              // 4: three clusters
        static const s16 cx[3] = { -70, 60, 10 }, cy[3] = { -30, -40, 55 }, cz[3] = { 20, -30, 10 };
        int c = i % 3;
        shape[4][0][i] = cx[c] + gauss(16); shape[4][1][i] = cy[c] + gauss(16); shape[4][2][i] = cz[c] + gauss(16);
    }
    make_word(5, words[2], 13);

    for (int b = 0; b < 2; b++) {
        buf[b][0] = plane[b * 2]; buf[b][1] = plane[b * 2 + 1]; buf[b][2] = plane[4];
        blit_clear(buf[b][0], PLANE_SIZE); blit_clear(buf[b][1], PLANE_SIZE);
        cops[b] = b ? cop_b : cop_a;
        u16 *p = cop_screen(cops[b], 3, buf[b], 0);
        static const u16 pal[8] = { 0x001, 0x358, 0x6be, 0xeff, 0xfb5, 0xfb5, 0xfc7, 0xfd9 };
        p = cop_palette(p, pal, 8);
        CEND(p);
    }
    blit_clear(plane[4], PLANE_SIZE);
    text(plane[4], 1, 8, "EMBEDDINGS");
    text(plane[4], 1, 20, "192 POINTS IN 3D");
    cur = 0;
}

static void plot(u8 *const *b, int x, int y, int c, int big) {
    if (x < 0 || x > 318 || y < 0 || y > 254) return;
    u16 off = (u16)(y * ROWB + (x >> 3));
    u8 bit = (u8)(0x80 >> (x & 7));
    u8 bit2 = (u8)(bit >> 1);
    for (int p = 0; p < 2; p++) if (c & (1 << p)) {
        u8 *d = b[p] + off;
        *d |= bit;
        if (big) { d[ROWB] |= bit; if (bit2) { *d |= bit2; d[ROWB] |= bit2; } }
    }
}

static u8 shown_label = 0xff;
void embed_frame(void) {
    static u8 fl;
    if (chan_trig[0] == I_BREAK_A || chan_trig[0] == I_BREAK_B || chan_trig[0] == I_KICK) fl = 10; else if (fl > 1) fl -= 2;

    u16 bar = song_bar - 40, seg = bar >> 1;
    if (seg > 7) seg = 7;
    u16 from = seq[seg ? seg - 1 : 0], to = seq[seg];
    u16 t = (u16)((bar & 1) * 16 + (song_row & 15));        // rows into the 2-bar segment
    s16 e = t >= 12 ? 256 : (s16)(t * 256 / 12);            // morph over the first 3/4 bar
    e = (s16)((s32)e * e * (768 - 2 * e) >> 16);            // smoothstep
    if (seg != shown_label) {
        shown_label = (u8)seg;
        u8 *pl = plane[4] + 232 * ROWB;
        for (int i = 0; i < 8 * ROWB; i++) pl[i] = 0;
        text_center(plane[4], 232, labels[seg]);
    }

    u8 back = cur ^ 1;
    u8 *const *b = buf[back];
    wait_blit();
    CUST(BLTCON0) = 0x0100; CUST(BLTCON1) = 0; CUSTL(BLTDPT) = (u32)b[0]; CUST(BLTDMOD) = 0;
    CUST(BLTSIZE) = (256 << 6) | 20;
    u16 ay = (u16)(fsin(frame_count * 3) >> 7), ax = (u16)(fsin(frame_count * 2 + 300) >> 8);   // sway, so words stay readable
    s16 cy = fcos(ay), sy = fsin(ay), cx = fcos(ax), sx = fsin(ax);
    s16 zoom = 256 + fl * 4;
    static s16 qx[NP], qy[NP], qz[NP];
    const s16 *ax0 = shape[from][0], *ay0 = shape[from][1], *az0 = shape[from][2];
    const s16 *ax1 = shape[to][0], *ay1 = shape[to][1], *az1 = shape[to][2];
    for (int i = 0; i < NP; i++) {
        s16 x = ax0[i] + (s16)(muls16(ax1[i] - ax0[i], e) >> 8);
        s16 y = ay0[i] + (s16)(muls16(ay1[i] - ay0[i], e) >> 8);
        s16 z = az0[i] + (s16)(muls16(az1[i] - az0[i], e) >> 8);
        s16 x1 = (s16)((muls16(x, cy) + muls16(z, sy)) >> 14);
        s16 z1 = (s16)((muls16(z, cy) - muls16(x, sy)) >> 14);
        s16 y1 = (s16)((muls16(y, cx) - muls16(z1, sx)) >> 14);
        s16 z2 = (s16)((muls16(y, sx) + muls16(z1, cx)) >> 14);
        s16 sc = (s16)(muls16(recip[z2 + 200], zoom) >> 8);
        qx[i] = 160 + (s16)(muls16(x1, sc) >> 8);
        qy[i] = 128 + (s16)(muls16(y1, sc) >> 8);
        qz[i] = z2;
    }
    wait_blit();
    CUSTL(BLTDPT) = (u32)b[1]; CUST(BLTSIZE) = (256 << 6) | 20;
    wait_blit();
    for (int i = 0; i < NP; i++) {
        s16 z = qz[i];
        plot(b, qx[i], qy[i], z < -30 ? 3 : z < 40 ? 2 : 1, z < 60);
    }
    show(cops[back]);
    cur = back;
}
