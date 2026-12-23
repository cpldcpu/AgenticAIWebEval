// Fold a strip of paper in half eight times, always the same way, and open every crease to a right
// angle: it lies down as the dragon curve. The strip is 256 lines drawn afresh every frame, with the
// crease angle as the only variable. Then each segment becomes a square of paper on its diagonal: these
// squares never overlap, and four such curves, turned by 90 degrees, cover the plane without a gap.
#include "parts.h"

typedef struct { s32 dx, dy; u16 con1; s16 apt, bmod, amod; u16 size; } StripVec;
void strip_draw(u8 *p0, u8 *p1, const StripVec *const *segs, const u16 *rows, s32 x, s32 y, u16 n);
static StripVec vec[10];
static const StripVec **segs; static u16 *rows;
extern volatile u8 r_dragon;
static u16 *cop_a[2], *cop_b, *pal_b;
static Box box[2];
typedef struct { u16 off; u8 vertical, colour; } Tile;
static Tile *tiles; static u16 ntiles, *upto;                     // upto[i]: tiles on the screen after i steps
#define STEPS 4096
#define TW 44                                       // two bytes and one row of tiles to spare on each side
#define TPLANE (TW * 280UL)
#define TILE_BASE 44400                             // behind the strip's and the ring's buffers in the shared memory

static const u16 papers[5] = { 0xfdb, 0xeb4, 0xe53, 0x926, 0x378 };
static u16 *wheel;                                   // the papers mixed in a circle: 240 lit and shaded pairs

void dragon_precalc(void) {
    for (int b = 0; b < 2; b++) cop_a[b] = chip(400);
    cop_b = chip(500);
    segs = slow(1024); rows = slow(512);
    for (u16 i = 0; i < 256; i++) { segs[i] = &vec[strip_dir[i]]; rows[i] = mulu16(i, ROWB); }
    tiles = slow(sizeof(Tile) * 2700); upto = slow((STEPS / 16 + 1) * 2);
    // four curves from one point, one step of each in turn; a tile is on the screen or left out
    static s16 px[4], py[4]; static u8 dir[4];
    for (int a = 0; a < 4; a++) { px[a] = DRAGON_X >> 3; py[a] = DRAGON_Y >> 3; dir[a] = a; }
    static const s8 dx[4] = { 1, 0, -1, 0 }, dy[4] = { 0, 1, 0, -1 };
    u16 n = 0;
    for (u16 i = 1; i <= STEPS; i++) {
        for (int a = 0; a < 4; a++) {
            u8 d = dir[a]; s16 x = px[a], y = py[a], nx = x + dx[d], ny = y + dy[d];
            px[a] = nx; py[a] = ny;
            if (nx < x) x = nx;
            if (ny < y) y = ny;
            if (x >= 0 && x <= 40 && y >= 0 && y <= 32 && n < 2700) {
                Tile *t = &tiles[n];
                t->off = mulu16(y, 8 * TW) + x; t->vertical = d & 1;
                t->colour = 2 + (((((i >> 3) + a * 4) % 15) << 1) | (d & 1));
                n++;
            }
            u8 left = (u8)(((i & -i) << 1) & i ? 3 : 1);
            dir[a] = (d + left) & 3;
        }
        if (!(i & 15)) upto[i >> 4] = n;
    }
    ntiles = n;
    wheel = slow(960);
    for (u16 i = 0, k = 0, f = 0; i < 240; i++) {
        u16 c = mix(papers[k], papers[k == 4 ? 0 : k + 1], (f * 11) >> 1);
        wheel[i * 2] = c; wheel[i * 2 + 1] = mix(c, 0x113, 90);
        if (++f == 48) { f = 0; k++; }
    }
    r_dragon = 1;
}

#define TILES_AT (5 * BAR_FRAMES)
static u8 *tp[5];
#define STRIP(b, i) (shared[0] + 4 * ROWB + (b) * 20480UL + (i) * PLANE)
static u16 done;
void dragon_enter(void) {
    done = 0;
    for (int b = 0; b < 2; b++) { box[b].x0 = 0; box[b].x1 = 319; box[b].y0 = 0; box[b].y1 = 255; }
}
void dragon_lists(void) {
    for (int b = 0; b < 2; b++) {
        box[b].x0 = 0; box[b].x1 = 319; box[b].y0 = 0; box[b].y1 = 255;
        u16 *p = cop_sprites(cop_a[b], 0);
        // plane 1: every other segment, plane 3: the rest; planes 2 and 4: the same again as a shadow
        p = cop_header(p, 4, 0);
        CMOVE(p, BPLCON1, 0x0040);
        u8 *a = STRIP(b, 0), *c = STRIP(b, 1);
        CPTR(p, BPLPT(0), a); CPTR(p, BPLPT(1), a - 4 * ROWB); CPTR(p, BPLPT(2), c); CPTR(p, BPLPT(3), c - 4 * ROWB);
        CMOVE(p, COLOR(0), BG_DRAGON);
        for (int i = 1; i < 32; i++) CMOVE(p, COLOR(i), i & 1 ? 0xfed : i & 4 ? 0xe53 : 0x012);
        CEND(p);
    }
    for (int i = 0; i < 5; i++) tp[i] = shared[0] + TILE_BASE + i * TPLANE + 8 * TW + 2;
    u16 *p = cop_sprites(cop_b, 0);
    p = cop_header(p, 5, 0);
    CMOVE(p, BPL1MOD, TW - ROWB); CMOVE(p, BPL2MOD, TW - ROWB);
    for (int i = 0; i < 5; i++) CPTR(p, BPLPT(i), tp[i]);
    CMOVE(p, COLOR(0), BG_DRAGON); CMOVE(p, COLOR(1), BG_DRAGON);
    pal_b = p; for (int i = 2; i < 32; i++) CMOVE(p, COLOR(i), BG_DRAGON);
    CEND(p);
}


static void tile_put(const Tile *t) {
    static const u8 h[8] = { 0x18, 0x3c, 0x7e, 0xff, 0xff, 0x7e, 0x3c, 0x18 };
    static const u8 vl[8] = { 0x01, 0x03, 0x07, 0x0f, 0x0f, 0x07, 0x03, 0x01 }, vr[8] = { 0x80, 0xc0, 0xe0, 0xf0, 0xf0, 0xe0, 0xc0, 0x80 };
    u8 c = t->colour;
    for (int i = 0; i < 5; i++, c >>= 1) {
        if (!(c & 1)) continue;
        u8 *p = tp[i] + t->off;
        if (t->vertical) for (int y = 0; y < 8; y++, p += TW) { p[-1] |= vl[y]; p[0] |= vr[y]; }
        else { p -= 4 * TW; for (int y = 0; y < 8; y++, p += TW) p[0] |= h[y]; }
    }
}

static void tile_palette(u16 t) {
    // the colours travel outwards along the curves: fifteen steps through five papers
    u16 in = ease(t, 0, 20), out = ease(t, 8 * BAR_FRAMES - 8, BAR_FRAMES), k = 239 - t % 240;
    if (out == 256 && t & 7) return;
    for (u16 i = 0; i < 15; i++) {
        const u16 *w = wheel + (k << 1);
        u16 c = w[0], d = w[1];
        if ((k += 16) >= 240) k -= 240;
        if (in < 256) { c = mix(0xfff, c, in); d = mix(0xe53, d, in); }
        else if (out) { if ((i ^ t) & 1) continue; c = mix(c, BG_RING, out); d = mix(d, BG_RING, out); }
        pal_b[i * 4 + 1] = c; pal_b[i * 4 + 3] = d;
    }
    if (out) { pal_b[-1] = pal_b[-3] = mix(BG_DRAGON, BG_RING, out); }
}

static void strip_vec(StripVec *v, s16 L, u16 angle) {
    v->dx = (muls16(L, fcos(angle)) + 64) >> 7; v->dy = (muls16(L, fsin(angle)) + 64) >> 7;
    s16 x = (s16)((v->dx + 32768) >> 16), y = (s16)((v->dy + 32768) >> 16);
    u16 c = 1; u8 left = x < 0, up = y < 0;
    if (left) x = -x;
    if (up) y = -y;
    if (x >= y) c |= 16 | (left ? 4 : 0) | (up ? 8 : 0);          // x is the long side
    else { s16 z = x; x = y; y = z; c |= (up ? 4 : 0) | (left ? 8 : 0); }
    v->bmod = y << 2; v->apt = (y << 2) - (x << 1); v->amod = (y - x) << 2;
    if (v->apt < 0) c |= 0x40;
    v->con1 = c; v->size = ((x + 1) << 6) | 2;
}

void dragon_frame(u16 t) {
    if (t >= 2 && t < 7) blit_clear(shared[0] + TILE_BASE + (t - 2) * TPLANE, 280, TW / 2, 0);
    if (t < TILES_AT) {
        u8 b = t & 1;
        u8 *const pl[2] = { STRIP(b, 0), STRIP(b, 1) };
        planes_clear(pl, 2, &box[b]);
        // the crease angle, 0 to 90 degrees as 0..64 with 8 bits of fraction
        u16 a = (u16)(((u32)ease(t, BAR_FRAMES, 3 * BAR_FRAMES + 48) * 64)), i = a >> 8, f = a & 255;
        if (t > 4 * BAR_FRAMES + 48) { i = 64; f = 0; }
        const u16 *q = strip_tab + i * 3, *r = i < 64 ? q + 3 : q;
        s16 L = (s16)(q[0] + (muls16(r[0] - q[0], f) >> 8));
        s16 x = (s16)(q[1] + (muls16(r[1] - q[1], f) >> 8)), y = (s16)(q[2] + (muls16(r[2] - q[2], f) >> 8));
        for (u16 d = 0; d <= 9; d++) strip_vec(&vec[d], L, (u16)(mulu16(a, d) >> 6));   // 64 << 8 = a quarter turn = 256
        u16 n = t < 64 ? (t << 2) & ~1 : 256;                          // it first rolls out from the left
        if (n) strip_draw(pl[0], pl[1], segs, rows, (s32)x << 10, (s32)y << 10, n);
        const u8 *e = strip_box + i * 4;                          // the box the strip keeps to at this angle, in steps of two pixels
        box[b].x0 = e[0] << 1; box[b].y0 = e[1] << 1; box[b].x1 = (e[2] << 1) + 1; box[b].y1 = (e[3] << 1) + 1;
        show(cop_a[b]);
        // what is happening, above and below: a strip of a letter every other frame, into both buffers
        static Writer w;
        if (t == 40) writer_start(&w, "EIGHT FOLDS IN HALF", 28, 6);
        if (t == 3 * BAR_FRAMES - 40) writer_start(&w, "OPEN TO NINETY DEGREES", 7, 231);
        if (t >= 40) writer_step(&w, pl, 2, 1, 2, t & 1);
        // the first tiles are laid out of sight, one to each segment
        if (t >= TILES_AT - 80) for (int k = 0; k < 4 && done < upto[1]; k++) tile_put(&tiles[done++]);
        return;
    }
    u16 u = t - TILES_AT;
    show(cop_b);
    tile_palette(u);
    u16 s = (u16)(((u32)ease(u, 0, 5 * BAR_FRAMES) * (STEPS / 16)) >> 8), want = upto[s];
    if (u < 200 && want < (u << 2)) want = u << 2;
    if (want > ntiles) want = ntiles;
    for (int k = 0; k < 14 && done < want; k++) tile_put(&tiles[done++]);
    // room for the ring, a sixth at a time, once the strip is off the screen
    if (u >= 100 && u < 106) blit_clear(shared[0] + (u - 100) * RING_PLANE, RING_ROWS + 4, ROWB / 2, 0);
}
