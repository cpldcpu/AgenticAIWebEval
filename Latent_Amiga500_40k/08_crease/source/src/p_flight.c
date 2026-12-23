// The flight. A sheet on a cutting mat folds itself into a dart: the folds are a movie made beforehand (hidden
// parts cut away). From the last fold on the dart is computed: six corners, turned in space, three outlines.
// Which side covers which is not decided by drawing: every bitplane holds one part of the dart, and the
// palette says what is seen where two of them overlap. The country below is one picture of straight furrows
// that meet at the horizon: the Copper shifts every line by its own amount and changes the colours of the
// fields where the next row begins.
#include "parts.h"

#define ROWS 202
#define CPLANE (ROWS * 40)
#define AIR_TOP 54                          // display line of the canvas in the air, where the mountains begin
#define MROWS 50                            // lines of mountains, then the fields
#define FROWS (ROWS - MROWS)
#define LSTR 70                             // the country is 560 pixels wide
#define FOLDS 96
#define LAUNCH (FOLDS + M_DART_FRAMES)
#define AIR (4 * BAR_FRAMES)
#define SKY_IN (AIR - 44)                   // the sky slides down over the mat
#define SHEET_OUT (16 * BAR_FRAMES - 64)    // the last sheet slides up over everything

static Movie mv = { m_dart, M_DART_FRAMES, 0 };
static Canvas cv[2];
static u16 *mat[2], *air[2], *grid, *bridge, *matrec[65];
static u16 *c_col[2], *c_dart[2], *c_land[2], *c_line[2], *c_field[2];
static u8 *blank;
static u8 *land[2];
static u16 tab_mat[64], tab_ring[64], tab_sky[104], *rowtab, rowcol[64], rows[3 * 88];
static u32 *shifts;
#define HAZE 8                              // the first lines of the fields are one colour
u16 *type_tail(u16 line);

// the sky and the mountains: a list that stays, but for a few words
static void air_lists(void) {
    for (int b = 0; b < 2; b++) {
        u16 *p = cop_sprites(air[b], 0);
        CMOVE(p, 0x084, 0); CMOVE(p, 0x086, 0);             // COP2LC: where a cut goes on
        p = cop_header(p, 0, 0);
        CMOVE(p, DDFSTRT, 0x0030); CMOVE(p, BPL1MOD, 0xfffe); CMOVE(p, BPL2MOD, LSTR - 42);
        c_col[b] = p; for (u16 i = 1; i < 16; i++) if (i & 5) CMOVE(p, COLOR(i), 0);
        CMOVE(p, COLOR(0), tab_sky[0]); CMOVE(p, COLOR(2), 0xb9d); CMOVE(p, COLOR(8), 0x86a); CMOVE(p, COLOR(10), 0xeef);
        c_dart[b] = p; CPTR(p, BPLPT(0), 0); CPTR(p, BPLPT(2), 0);
        c_land[b] = p; CPTR(p, BPLPT(1), 0); CPTR(p, BPLPT(3), 0); CMOVE(p, BPLCON1, 0);
        c_line[b] = p;
        for (u16 i = 0; i < AIR_TOP + MROWS; i++) {
            CWAIT(p, 0x2b + i, 0xe0); CMOVE(p, COLOR(0), tab_sky[i]);
            if (i == AIR_TOP) CMOVE(p, BPLCON0, 0x4200);
        }
        c_field[b] = p;
    }
}

// ---- background work -----------------------------------------------------------------------------
static const s16 peaks[][2] = { { 60, 8 }, { 196, 2 }, { 330, 10 }, { 452, 0 }, { 544, 12 }, { 0, 20 }, { 128, 18 }, { 262, 22 }, { 392, 17 }, { 502, 24 } };
void flight_precalc(void) {
    movie_index(&mv);
    for (int b = 0; b < 2; b++) { mat[b] = chip(1500); air[b] = chip(4200); land[b] = chip64(LSTR * ROWS + 8); }
    grid = chip(16 * ROWB); blank = chip(56 * ROWB); bridge = chip(160);
    for (u16 x = 0; x < 320; x++) for (u16 y = 0; y < 16; y++)
        if (y == 8 || x % 18 == 16 || x % 90 == 17) grid[y * (ROWB / 2) + (x >> 4)] |= 0x8000 >> (x & 15);
    for (u16 i = 0; i < 64; i++) {
        tab_mat[i] = mix_d(0x3a7, 0x164, i << 2, i & 1);
        tab_ring[i] = i < 32 ? mix_d(0xfc5, BG_RING, i * 8, i & 1) : mix_d(BG_RING, 0xd93, (i - 32) * 8, i & 1);
        rowcol[i] = rand16();
    }
    for (u16 i = 0; i < 104; i++) tab_sky[i] = mix_d(0x37c, 0xcef, mulu16(i, i) / 42, i & 1);
    static const u16 field[16] = { 0x6a3, 0x8b4, 0x582, 0xcc5, 0x7a2, 0xdb5, 0x493, 0x9c5, 0xb94, 0x5a4, 0xed7, 0x7b3, 0x482, 0xac4, 0xc84, 0x693 };
    air_lists();
    // the four colours of 64 rows of fields, ready as Copper moves: in eight distances, and dark for the edge of a row
    u16 *q = rowtab = slow(9 * 64 * 16);
    for (u16 h = 0; h < 9; h++) for (u16 i = 0; i < 64; i++) {
        u16 r = i ? rowcol[i] : 0;
        for (u16 k = 0; k < 4; k++, r >>= 4) {
            *q++ = COLOR(k == 1 ? 2 : k == 2 ? 8 : k ? 10 : 0);
            *q++ = h < 8 ? mix(field[r & 15], 0xbde, (7 - h) * 32) : mix(field[r & 15], 0x132, 110);
        }
    }
    // the records of the list: every line near the horizon, every second one nearer
    u16 *r = rows;
    for (u16 y = HAZE; y < FROWS; y += y < 40 ? 1 : 2) {
        *r++ = (u16)(95600UL / y); u16 l = (u16)(y > 111 ? 7 : y >> 4) << 10; *r++ = l; *r++ = y > 20 ? 8 << 10 : l;
    }
    shifts = slow(256 * 4);
    for (u16 x = 0; x < 256; x++) { u16 k = -x & 15; shifts[x] = (u32)((x + k) >> 3) << 16 | k << 4; }
    for (u16 y = 0; y < ROWS; y++) {
        u16 *a = (u16 *)(land[0] + y * LSTR), *c = (u16 *)(land[1] + y * LSTR);
        u32 step = y > MROWS ? (152UL << 16) / (56UL * (y - MROWS)) : 0, ph = 0x800000UL * 0 - 176 * step;
        for (u16 x = 0; x < 560; x++, ph += step) {
            u16 k = 0;
            if (step) k = (u16)(ph >> 16);
            else for (u16 i = 0; i < 10; i++) {                       // mountains: a crease that zigzags down from the top
                s16 h = (s16)y - peaks[i][1], d = (s16)x - peaks[i][0], w = h + (h >> 1);
                if (h < 0 || d < -w || d > w) continue;
                s16 z = (h & 15) < 8 ? (h & 7) : 7 - (h & 7);
                k = d < z - (h >> 2) ? 1 : 2;
                if (h < 5 + (d & 7) && i < 5) k = d < z ? 3 : 1;
                break;
            }
            if (k & 1) a[x >> 4] |= 0x8000 >> (x & 15);
            if (k & 2) c[x >> 4] |= 0x8000 >> (x & 15);
        }
    }
}

// ---- drawing ---------------------------------------------------------------------------------------
// cut a polygon at the canvas borders, one side after the other
FAST static u16 clip(Pt *p, u16 n) {
    static Pt q[16];
    for (u8 side = 0; side < 4; side++) {
        s16 lim = side == 0 ? 0 : side == 1 ? 319 : side == 2 ? 0 : ROWS - 1;
        u16 m = 0, any = 0;
        #define VAL(a) (side < 2 ? (a).x : (a).y)
        #define IN(v) (side & 1 ? (v) <= lim : (v) >= lim)
        for (u16 i = 0; i < n; i++) if (!IN(VAL(p[i]))) any = 1;
        if (!any) continue;
        Pt a = p[n - 1];
        for (u16 i = 0; i < n; i++) {
            Pt b = p[i]; s16 va = VAL(a), vb = VAL(b);
            if (IN(va) != IN(vb)) {
                s16 num = lim - va, den = vb - va;
                Pt c; c.x = a.x + muls16(b.x - a.x, num) / den; c.y = a.y + muls16(b.y - a.y, num) / den;
                if (side < 2) c.x = lim; else c.y = lim;
                q[m++] = c;
            }
            if (IN(vb)) q[m++] = b;
            a = b;
        }
        n = m;
        if (n < 3) return 0;
        for (u16 i = 0; i < n; i++) p[i] = q[i];
    }
    return n;
}
static void outline(u8 *plane, Pt *p, u16 n) { if ((n = clip(p, n))) xpoly(plane, p, n); }

// the dart: nose, notch of the flaps, tail, wing tips, end of the keel; x right, y forward, z up
enum { NOSE, NOTCH, TAIL, LEFT, RIGHT, KEEL };
static const s16 model[6][3] = { { 0, 158, 0 }, { 0, -52, 0 }, { 0, -154, 0 }, { -87, -165, 0 }, { 87, -165, 0 }, { 0, -148, -40 } };
static s16 vx[6], vy[6];                    // seen, before scaling: x right, y down
static s16 from_above;                      // sign: which side of the wings we see
static u16 shade_l, shade_r;                // light on the left and right wing, 0..256
FAST static void turn(s16 *a, s16 *b, s16 ang) {
    s16 c = fcos(ang), s = fsin(ang), x = *a, y = *b;
    *a = mulf(x, c) - mulf(y, s); *b = mulf(x, s) + mulf(y, c);
}
static void attitude(s16 *v, s16 roll, s16 pitch, s16 yaw, s16 tilt) {
    turn(&v[2], &v[0], roll); turn(&v[1], &v[2], pitch); turn(&v[0], &v[1], yaw);
    turn(&v[2], &v[1], tilt);               // the camera: v[1] up on the screen, v[2] towards the viewer
}
FAST static void dart_turn(s16 roll, s16 pitch, s16 yaw, s16 tilt) {
    for (int i = 0; i < 6; i++) {
        s16 v[3] = { model[i][0], model[i][1], model[i][2] };
        attitude(v, roll, pitch, yaw, tilt);
        vx[i] = v[0]; vy[i] = -v[1];
    }
    s16 n[3] = { 0, 0, 256 }, r[3] = { 60, 0, 0 };         // up from the wings; and a little sideways: they lean
    attitude(n, roll, pitch, yaw, tilt); attitude(r, roll, pitch, yaw, tilt);
    from_above = n[2];
    s16 l = (muls16(n[0], -120) + muls16(n[1], 60) + muls16(n[2], 210)) >> 8, d = (muls16(r[0], -120) + muls16(r[1], 60) + muls16(r[2], 210)) >> 8;
    if (from_above < 0) { l = -l; d = -d; }
    s16 a = 96 + (muls16(l - d, 160) >> 8), b = 96 + (muls16(l + d, 160) >> 8);
    shade_l = a < 70 ? 70 : a > 256 ? 256 : a; shade_r = b < 70 ? 70 : b > 256 ? 256 : b;
}
// The outline is cut into parts that need few edges: a dart takes two planes and at most nine edges.
static const u8 part_wings[4] = { NOSE, LEFT, NOTCH, RIGHT }, part_all[4] = { NOSE, LEFT, TAIL, RIGHT };
static const u8 part_right[5] = { NOSE, NOTCH, LEFT, TAIL, RIGHT }, part_keel[3] = { NOSE, TAIL, KEEL };
static const u8 part_rwing[3] = { NOSE, NOTCH, RIGHT }, part_tail[4] = { NOTCH, RIGHT, TAIL, LEFT };
static Pt pt[6];
static u8 inside;                           // no corner lies beyond the canvas
FAST static void part(u8 *pl, const u8 *v, u16 n) {
    Pt p[16]; u16 i = 0;
    for (; i < n; i++) p[i] = pt[*v++];
    if (inside) xpoly(pl, p, n); else outline(pl, p, n);
}
FAST static void project(Box *b, s16 cx, s16 cy, u16 sc) {
    s16 x0 = 999, x1 = -999, y0 = 999, y1 = -999;
    for (int i = 0; i < 6; i++) {
        s16 x = cx + (s16)(muls16(vx[i], sc) >> 8), y = cy + (s16)(muls16(vy[i], sc) >> 8);
        pt[i].x = x; pt[i].y = y;
        if (x < x0) x0 = x;
        if (x > x1) x1 = x;
        if (y < y0) y0 = y;
        if (y > y1) y1 = y;
    }
    inside = x0 >= 0 && x1 < 320 && y0 >= 0 && y1 < ROWS;
    b->x0 = x0 < 0 ? 0 : x0; b->x1 = x1 > 319 ? 319 : x1; b->y0 = y0 < 0 ? 0 : y0; b->y1 = y1 >= ROWS ? ROWS - 1 : y1;
}

#define WHITE 0xfff
#define RED 0xe43
#define DARK 0x336
// k[1..3] in the air: the colour where these planes are set (left wing, tail, right wing; from below: wings, keel)
static void dart_colours(u16 *k) {
    k[1] = mix(DARK, WHITE, shade_l); k[3] = mix(DARK, WHITE, shade_r);
    k[2] = mix(DARK, RED, (shade_l + shade_r) >> 1);
    if (from_above <= 0) k[2] = k[3] = 0xccd;
}

// ---- on the mat --------------------------------------------------------------------------------------
static u16 *l_scroll[2], *l_col[2], *l_dart[2], *l_shadow[2];
#define SHADOWS 28                          // the shadow may begin at any of the first even lines
// top: the mat covers the display from this line on; 0: it lies there, with everything on it
static void mat_list(u8 b, s16 top) {
    u16 *p = cop_sprites(mat[b], 0);
    p = cop_header(p, top ? 0 : 5, 0);
    l_scroll[b] = p; CMOVE(p, BPLCON1, 0x40);
    l_dart[b] = p; CPTR(p, BPLPT(0), blank); CPTR(p, BPLPT(2), blank); CPTR(p, BPLPT(4), blank);
    CPTR(p, BPLPT(3), blank); CPTR(p, BPLPT(1), grid);
    l_col[b] = p; for (u16 i = 0; i < 32; i++) CMOVE(p, COLOR(i), i == 2 ? 0x5b8 : i == 8 ? 0x043 : 0x154);
    l_col[b][1] = top ? tab_ring[0] : tab_mat[0];
    for (s16 l = 0; l < 256; l += 2) {
        if ((l & 3) && l != (top & ~1) && l != ROWS && (top || l >= 2 * SHADOWS)) continue;
        CWAIT(p, 0x2b + l, 0xe0);                            // in the line before, after its last fetch
        if (!(l & 3)) matrec[l >> 2] = p - 2;
        if (l < top) { CMOVE(p, COLOR(0), tab_ring[l >> 2]); continue; }
        if (!top && l < 2 * SHADOWS) { if (!l) l_shadow[b] = p; CPTR(p, BPLPT(3), 0); }
        CMOVE(p, COLOR(0), top && l < top + 2 ? 0x8eb : tab_mat[l >> 2]);
        if (!(l & 15) && l) CPTR(p, BPLPT(1), grid);
        if (l == ROWS && !top) { CPTR(p, BPLPT(0), blank); CMOVE(p, BPLCON0, 0x2200); }
    }
    CEND(p);
}
static void mat_frame(u16 t, u8 b) {
    static Box box[2][2];
    if (t <= 42) { mat_list(b, t > 40 ? 0 : 256 - ease(t, 0, 40)); return; }
    u16 pal[4]; Box bx;
    u8 *pl = cv[b].p; s16 up = 4;                          // how far away the shadow falls
    u8 *const all[3] = { pl, pl + 2 * CPLANE, pl + CPLANE };
    poly_stride = ROWB;
    if (t < LAUNCH + 2) movie_clear(&cv[b]); else { planes_clear(all, 2, &box[b][0]); planes_clear(all + 2, 1, &box[b][1]); }
    for (int i = 0; i < 4; i++) pal[i] = dart_pal[i];
    if (t < FOLDS) {                                        // the sheet glides in; its outline is enough
        s16 e = 256 - ease(t, 40, 50), dx = e + (e >> 1), dy = e >> 2;
        static const s16 cor[4][2] = { { -75, -81 }, { 75, -81 }, { 75, 81 }, { -75, 81 } };
        Pt p[16];
        for (int i = 0; i < 4; i++) {
            s16 x = cor[i][0], y = cor[i][1]; turn(&x, &y, e >> 1);
            p[i].x = 160 + dx + x; p[i].y = 116 + dy + y;
        }
        poly_setup(); outline(all[1], p, 4);
        bx.x0 = 50; bx.x1 = 319; bx.y0 = 0; bx.y1 = ROWS - 1;
        planes_fill(all + 1, 1, &bx);
        cv[b].x0 = bx.x0; cv[b].x1 = bx.x1;
        up += e >> 4;
    } else if (t < LAUNCH) {
        movie_draw(&mv, t - FOLDS, &cv[b], 160, 116, 256, 0, 1);
        for (int i = 0; i < 4; i++) pal[i] = dart_pal[((t - FOLDS) << 2) + i];
    } else {
        // it stirs, rises (the shadow falls behind) and is gone at the top
        u16 u = t - LAUNCH, e = ease(u, 8, 60); s16 away = u < 16 ? 0 : (s16)(muls16(u - 16, u - 16) >> 3);
        dart_turn(mulf(36, fsin(u * 14)), (s16)(e >> 3), -(s16)(e >> 3), 77);
        u16 k[4]; dart_colours(k); pal[0] = k[1]; pal[1] = k[3]; pal[2] = pal[3] = k[2];
        project(&bx, 160 + (away >> 2), 117 - away, 150 + (e >> 3));
        up += (e >> 3) + (away >> 3);
        if (bx.y1 > 0) {
            poly_setup();
            part(pl, part_rwing, 3); part(all[2], part_tail, 4); part(all[1], part_all, 4);
            box[b][0] = box[b][1] = bx;
            s16 y = pt[NOTCH].y; for (int i = LEFT; i <= RIGHT; i++) if (pt[i].y < y) y = pt[i].y;
            if (y > 0) box[b][1].y0 = y;
        } else box[b][0].y1 = box[b][1].y1 = -1;
        planes_fill(all, 2, &box[b][0]); planes_fill(all + 2, 1, &box[b][1]);
    }
    if (up > 2 * SHADOWS - 2) up = 2 * SHADOWS - 2;
    l_scroll[b][1] = (up & 15) << 4;
    u16 *p = l_dart[b]; CPTR(p, BPLPT(0), pl); CPTR(p, BPLPT(2), all[2]); CPTR(p, BPLPT(4), all[1]);
    p = l_col[b] + 1;
    for (u16 i = 0; i < 32; i++, p += 2) if (i & 0x15) *p = pal[(i & 1) | (i >> 1 & 2)];
    p = l_shadow[b];
    for (s16 l = 0; l < 2 * SHADOWS; l += 2) {
        u32 a = (u32)(l < up ? blank : all[1] + (l - up) * ROWB);
        p[1] = a >> 16; p[3] = (u16)a;
        p += l && !(l & 15) ? 12 : 8;
    }
}

// ---- in the air ----------------------------------------------------------------------------------------
typedef struct { u8 at; s8 x, y, dist, bank, roll, pitch, yaw, spread, ring; } Key;     // at: in beats
static const Key keys[] = {
    //  x    y  dist bank roll ptch yaw sprd ring
    { 0,   0, 100,  8,   0,   0,  20,   0,  90,  0 },
    { 4,   0,  34, 20,   0,   0,   4,   0,  90,  0 },
    { 8,   0,  22, 25,   0,   0,   0,   0,  32,  0 },
    { 12, -20, 24, 27,  -3, -11,   4,  -6,  34,  0 },
    { 17,  20, 22, 28,   3,  11,   4,   6,  34,  0 },
    { 20,  0,  20, 27,   0,   0,   8,   0,  32,  0 },
    { 22,  0,  16, 28,   0, 127,   0,   0,  32,  0 },
    { 25,  0,  26, 28,   0, 127,   0,   0,  32, 64 },
    { 33,  0,  28, 29,   0, 127,   0,   0,  32, 64 },
    { 36,  0,  20, 32,   0, 127,   0,   0,  32,  0 },
    { 38,  0,  18, 29,   0,   0,   0,   0,  32,  0 },
    { 41, 18,  20, 31,   3,  10,   2,   5,  32,  0 },
    { 48,  0,  20, 127,  0,   0,   0,   0,  32,  0 },
    { 255, 0,  20, 127,  0,   0,   0,   0,  32,  0 },
};
#define N 7
static u32 camx; static u16 camz;

// one step of the formation takes two frames: first the places and three darts, then the others and the fills
static u8 back;
static u16 kc[2][4];
FAST static void formation(u16 t) {
    static Box boxes[2][N]; static u8 nbox[2], n; static u16 spin;
    static s16 v[9], X, Y, ring;
    u8 *pl = cv[back].p; u8 *const planes[2] = { pl, pl + CPLANE };
    u8 i0 = 3, i1 = N;
    if (!t) { nbox[0] = nbox[1] = 0; spin = 0; back = 0; }
    if (!(t & 1)) {
        i0 = 0; i1 = 3; n = 0;
        const Box *old = boxes[back]; u8 left = nbox[back] << 1;      // cleared on the way: the blitter works while the CPU calculates
        #define CLEAR_ONE if (left) { left--; planes_clear(planes + (left & 1), 1, old + (left >> 1)); }
        CLEAR_ONE
        // where the leader is and how they fly
        const Key *k = keys; u16 beat = t / 24;
        while (k[1].at <= beat) k++;
        u16 e = ease(t, k->at * 24, (k[1].at - k->at) * 24);
        for (int i = 0; i < 9; i++) { s8 a = (&k->x)[i], c = (&k[1].x)[i]; v[i] = (s16)(a << 3) + (s16)(muls16(c - a, e) >> 5); }     // times 8
        X = v[0] >> 3; Y = v[1] >> 3; ring = v[8] >> 1;
        spin = ease(t, 25 * 24, 8 * 24) << 2;              // once round, while the circle stands (see the keys)
        camx += (s32)v[6] << 10;
        CLEAR_ONE
        dart_turn((s16)(muls16(v[4], 129) >> 7), v[5], v[6], 190);
        CLEAR_ONE
        dart_colours(kc[back]);
        while (left) CLEAR_ONE
    }
    poly_stride = ROWB; poly_setup();
    if (!ring) { if (i0) i0 = 2, i1 = 5; else i1 = 2; }                           // five fly in the wedge, two more join for the circle
    for (u8 i = i0; i < i1; i++) {
        s16 q = (i + 1) >> 1, px = q * 12, py = q > 2 ? 56 : q * 14, vz = q * 3, ang = q * 146;
        if (i & 1) { px = -px; ang = -ang; }                 // each to the nearest place in the circle
        ang += spin - 256;
        px = (s16)(muls16(px, v[7]) >> 6);
        if (ring) { px += (s16)(muls16(mulf(74, fcos(ang)) - px, ring) >> 8); py += (s16)(muls16(mulf(44, fsin(ang)) - py, ring) >> 8); vz = (s16)(muls16(vz, 256 - ring) >> 8); }
        turn(&px, &py, v[3]);
        s16 d = v[2] - (vz << 3); if (d < 24) d = 24;
        u16 sc = 51200UL / (u16)d;                           // 256 at a distance of 200
        Box bx; project(&bx, 160 + (s16)(muls16(X + px, sc) >> 8), MROWS - 4 + (s16)(muls16(Y + py, sc) >> 8), (u16)(mulu16(sc, 66) >> 8));
        if (bx.x1 <= bx.x0 || bx.y1 <= bx.y0) continue;
        if (from_above > 0) { part(pl, part_wings, 4); part(planes[1], part_right, 5); }
        else { part(pl, part_all, 4); part(planes[1], part_keel, 3); }
        // boxes that touch are filled together
        bx.x0 &= ~15; bx.x1 |= 15;
        for (u8 j = 0; j < n;) {
            Box *o = &boxes[back][j];
            if (o->x0 > bx.x1 || o->x1 < bx.x0 || o->y0 > bx.y1 || o->y1 < bx.y0) { j++; continue; }
            if (o->x0 < bx.x0) bx.x0 = o->x0;
            if (o->x1 > bx.x1) bx.x1 = o->x1;
            if (o->y0 < bx.y0) bx.y0 = o->y0;
            if (o->y1 > bx.y1) bx.y1 = o->y1;
            *o = boxes[back][--n]; j = 0;
        }
        boxes[back][n++] = bx;
    }
    if (t & 1) {
        nbox[back] = n;
        for (u8 i = 0; i < n; i++) planes_fill(planes, 2, &boxes[back][i]);
        back ^= 1;
    }
}

// the end of the picture: from here on another list, after a bright paper edge
#define CUT_AT(p) do { CMOVE(p, BPLCON0, 0x0200); CMOVE(p, COLOR(0), 0xfff); CMOVE(p, 0x08a, 0); } while (0)

typedef struct { u16 *p; const u16 *r, *col; const u32 *shift; u32 x, step, wait, wstep; u16 addr, astep, plane, cam, n; } LandArgs;
u16 *land_lines(const LandArgs *a);

// cut: the display line where the picture ends and the list `next` takes over
FAST static void air_list(u8 b, u8 front, s16 cut, u16 *next) {
    static u16 *hole[2], held[2][8];                       // what the last cut has overwritten
    if (hole[b]) for (int i = 0; i < 8; i++) hole[b][i] = held[b][i];
    hole[b] = 0;
    u16 *p = air[b] + 33; *p = (u32)next >> 16; p[2] = (u16)(u32)next;
    const u16 *k = kc[front]; p = c_col[b] + 1;
    for (u16 i = 1; i < 16; i++) if (i & 5) { *p = k[(i & 1) | (i >> 1 & 2)]; p += 2; }
    u8 *pl = cv[front].p - 2;
    p = c_dart[b]; CPTR(p, BPLPT(0), pl); CPTR(p, BPLPT(2), pl + CPLANE);
    s16 mx = 112 + (s16)(camx >> 17); if (mx < 16) mx = 16; if (mx > 238) mx = 238;
    u16 sh = -mx & 15, wd = ((mx + sh) >> 3) - 2;
    p = c_land[b]; CPTR(p, BPLPT(1), land[0] + wd); CPTR(p, BPLPT(3), land[1] + wd); CMOVE(p, BPLCON1, sh << 4);
    if (cut < AIR_TOP + MROWS) {
        if (cut < 1) cut = 1;
        p = c_line[b] + cut * 4 + (cut > AIR_TOP ? 2 : 0) + 2;          // over this line's colour and the next line
        hole[b] = p; for (int i = 0; i < 8; i++) held[b][i] = p[i];
        CUT_AT(p);
        return;
    }
    // the fields
    p = c_field[b];
    s16 ye = cut - (AIR_TOP + MROWS);
    u32 step = (camx & 0x3fffff) >> 8; step += step >> 1;
    u16 a0 = (u16)(u32)land[0] + MROWS * LSTR - 2;
    CWAIT(p, 0x2b + AIR_TOP + MROWS, 0xe0);
    const u32 *g = (const u32 *)rowtab; for (int i = 0; i < 4; i++) { *(u32 *)p = *g++; p += 2; }
    LandArgs a = { p, rows, rowtab, shifts, (16UL << 16) + (step << 3), step, ((u32)(0x2b + AIR_TOP + MROWS + HAZE) << 24) | 0x00e1fffeUL, 0x01000000UL,
                   a0 + HAZE * LSTR, LSTR, (u16)(u32)land[1] - (u16)(u32)land[0], camz, 0 };
    s16 n = ye > 40 ? 40 : ye;
    if ((a.n = n > HAZE ? n - HAZE : 0)) p = land_lines(&a);
    if (ye > 41) {
        a.p = p; a.r = rows + 3 * (40 - HAZE); a.x += (step << 5); a.wait += 0x20000000UL; a.addr += 32 * LSTR;
        a.step += a.step; a.wstep += a.wstep; a.astep += a.astep;
        a.n = (ye > FROWS ? FROWS - 40 : ye - 40) >> 1;
        p = land_lines(&a);
    }
    if (ye < FROWS) { CWAIT(p, 0x2b + cut, 0xe0); CUT_AT(p); }
    CEND(p);
}

void flight_enter(void) { for (int b = 0; b < 2; b++) { cv[b].p = shared[0] + 4 * ROWB + b * 3UL * CPLANE; cv[b].rows = ROWS; cv[b].size = CPLANE; cv[b].x0 = 0; cv[b].x1 = 319; } camx = 0x200000; camz = 0; }
void flight_frame(u16 t) {
    u8 b = t & 1;
    if (t < SKY_IN) { mat_frame(t, b); show(mat[b]);  return; }
    if (t < SKY_IN + 2) { cv[b].x0 = 0; cv[b].x1 = 319; movie_clear(&cv[b]); }
    s16 cut = 999; u16 *next = 0;
    camz += 11;
    if (t < AIR) {
        // the sky slides down over the mat: below it the mat's list goes on, after a few registers
        cut = (s16)((mulu16(ease(t, SKY_IN, 44), 252) >> 8) & ~3);
        u16 *p = bridge + b * 40; next = p;
        CMOVE(p, DDFSTRT, 0x0038); CMOVE(p, BPL1MOD, 0); CMOVE(p, BPL2MOD, 0); CMOVE(p, BPLCON1, 0);
        CPTR(p, BPLPT(0), cv[0].p); CMOVE(p, COLOR(2), 0x5b8);
        CWAIT(p, 0x2d + cut, 0xe0);
        CMOVE(p, COLOR(0), tab_mat[cut >> 2]); CPTR(p, BPLPT(1), grid + ((cut + 2) & 15) * (ROWB / 2)); CMOVE(p, BPLCON0, 0x2200);
        u32 at = (u32)matrec[(cut >> 2) + 1];
        CMOVE(p, 0x084, at >> 16); CMOVE(p, 0x086, at); CMOVE(p, 0x08a, 0);
    } else if (t >= SHEET_OUT) { cut = 255 - (s16)((mulu16(ease(t, SHEET_OUT, 60), 255) >> 8)); next = type_tail(cut + 3 > 255 ? 255 : cut + 3); }
    // In the first frame of a step the last picture stays. In the second one the list comes first and shows the
    // new picture: it is finished long before the beam gets there.
    if (t >= AIR && !(t & 1)) formation(t - AIR);
    air_list(b, t & 1 ? back : back ^ 1, cut, next); show(air[b]);
    if (t >= AIR && (t & 1)) formation(t - AIR);
}
