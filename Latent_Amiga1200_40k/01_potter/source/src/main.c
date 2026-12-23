// POTTER, a 40k intro for a stock Amiga 1200. A pot turns, stretches, leans and is glazed in 256 colours at 50 fields a second, and no picture
// of it exists: in memory lie 144 widths by 16 turns of single raster lines. For every line of the screen the Copper picks one of them, a bank
// of colours for the slope (BPLCON4) and a shift in quarter pixels for the lean (BPLCON1). The CPU steps along the curve of the pot and writes
// that list; the blitter only merges some twenty lines at the rim, where one looks into the pot.
//   frame()    level 1, once per field: the show and the Copper list      vbl_interrupt()  level 3: the music
//   main()     what is left of the time: strips, tiles, then palettes and rooms
#pragma GCC optimize("no-optimize-sibling-calls")     // no bra.l: vAmiga jumps to a wrong place
#include "hw.h"
#include "data.h"
#define ROW 48                          // bytes of a line and plane: 320 pixels and 64 for the shift
#define STRIP (ROW * 5)
#define WMIN 6
#define WMAX 149
#define GROUP (STRIP * 16)              // 16 turns of one width: never across a 64K border
#define SETSIZE (GROUP * 150L + 65536)
#define LINES 256
#define TABLE 202                       // the line where the pots stand
#define GAPLINE 212                     // raster line 255: the wait for line 256 comes after five pointer moves
#define W (76 / 2)
#define LISTSIZE (LINES * 76 + 128)
#define PALSIZE (16 * 66 + 8)           // words
#define NODES 12
volatile u16 frame_count;
u16 shifts[256];                        // BPLCON1 for a shift in quarter pixels
struct seg { s16 n; s32 w, d1, d2, d3; } __attribute__((packed, aligned(2)));
struct { u16 *list; s32 third; u16 *aux; u32 *rows; u16 *banks; s16 *sine; u16 *phases; struct seg *segs; s32 shift, vel, acc; u16 phase, step; s16 sway; } dr;
extern u32 blitq[2];
void line_loop(void); void blit_next(void); void mirror_loop(u16 *dst, u16 *src, u32 n, const u8 *show, u32 empty);
void strip_loop(u32 bytes, const u8 *pos, const u8 *shade, u8 *dst, const u32 *spread, u32 noise);
static u8 *mem1, *mem2; static u32 rows[2][512], ready[2]; static u16 banks[4096], phases[16], aux[LINES + 8]; static s16 sine[512]; static u8 circle[65];
static u16 *list[2], *lines[2], *pal[2]; static u8 *comp[2], *inside[2], *mask, *tile[3]; static u32 empty;
static struct { s16 a, b, c, d; u8 set; } used[2];
struct { char tag[4]; u16 worst, late, setb, alltiles, by[16]; } dbg = { "DBG!" };
#define PUT(r, v) (*q++ = (r), *q++ = (v))
#include "sound.h"

// ---- the show: scenes of so many bars (96 fields), and the shapes by the beat (24 fields)
enum { POT, TILE };
struct scene { u8 bars, kind, set, a, b, room, deco, blend; s8 bend, sway, twist; u8 spin; };      // set 0: clay, 1: glaze, two materials
static const struct scene scenes[] = {
    { 2, POT, 0, G_WET, 0, R_ROOM, 0, 90, 10, 4, 0, 20 },
    { 6, POT, 0, G_WET, 0, R_ROOM, 0, 1, 34, 10, 0, 22 },
    { 8, POT, 0, G_CLAY, 0, R_ROOM, 0, 90, 26, 6, 0, 18 },
    { 4, TILE, 0, 0, 0, R_COOL, 0, 80, 0, 0, 0, 0 }, { 4, TILE, 0, 1, 0, R_COOL, 0, 0, 0, 0, 0, 0 },
    { 8, POT, 0, G_GLOW, 0, R_KILN, 0, 170, 12, 26, 0, 12 },
    { 4, POT, 1, G_COBALT, G_WHITE, R_COOL, 1, 0, 24, 5, 22, 7 },
    { 4, POT, 1, G_JADE, G_GOLD, R_MINT, 2, 0, 36, 8, 50, 8 },
    { 4, POT, 1, G_RED, G_BLACK, R_PLUM, 1, 0, 60, 12, 90, 9 },
    { 8, POT, 0, G_NIGHT, 0, R_PAPER, 0, 60, 0, 0, 0, 6 },
    { 4, POT, 1, G_BRONZE, G_BRONZE, R_DAWN, 0, 0, 0, 0, 0, 5 },
    { 2, POT, 1, G_CHROME, G_CHROME, R_DAWN, 0, 40, 30, 4, 0, 12 },
    { 2, POT, 1, G_CHROME, G_COPPER, R_DAWN, 2, 0, 44, 6, 80, 12 },
    { 4, POT, 1, G_GOLD, G_COBALT, R_PLUM, 1, 0, 60, 10, 60, 9 },
    { 1, POT, 0, G_WET, 0, R_ROOM, 0, 0, 30, 8, 0, 14 },
    { 4, TILE, 0, 2, 0, R_ROOM, 0, 30, 0, 0, 0, 0 },
};
#define SLOW 128
static const u8 keys[] = {
    8, S_LUMP, 8, S_CONE | SLOW, 8, S_LUMP | SLOW, 8, S_CYLINDER | SLOW,
    4, S_VASE, 4, S_BOWL, 4, S_BOTTLE, 4, S_JAR, 4, S_GOURD, 4, S_AMPHORA, 4, S_BOWL, 4, S_PLATE | SLOW,
    32, S_PLATE,
    8, S_CYLINDER | SLOW, 8, S_AMPHORA | SLOW, 8, S_GOURD | SLOW, 8, S_JAR | SLOW,
    4, S_VASE, 4, S_BOTTLE, 4, S_GOURD, 4, S_AMPHORA, 2, S_JAR, 2, S_BOWL, 2, S_VASE, 2, S_BOTTLE, 4, S_GOURD, 4, S_QUEEN,
    2, S_AMPHORA, 2, S_JAR, 2, S_BOTTLE, 2, S_UFO, 2, S_GOURD, 2, S_VASE, 4, S_CYLINDER,
    8, S_FACE, 1, S_TALK, 1, S_FACE, 1, S_TALK, 1, S_FACE, 1, S_TALK, 1, S_FACE, 1, S_TALK, 1, S_FACE, 1, S_TALK, 1, S_FACE, 1, S_TALK, 1, S_FACE, 1, S_TALK, 1, S_FACE, 1, S_TALK, 1, S_FACE, 1, S_TALK, 1, S_FACE, 6, S_KISS | SLOW,
    16, S_BELL, 4, S_UFO, 4, S_TOP, 4, S_QUEEN, 4, S_UFO,
    1, S_VASE, 1, S_BOWL, 1, S_BOTTLE, 1, S_JAR, 1, S_GOURD, 1, S_QUEEN, 1, S_AMPHORA, 1, S_BOWL, 1, S_BOTTLE, 1, S_UFO, 1, S_CYLINDER, 1, S_JAR, 2, S_QUEEN, 2, S_BOWL,
    2, S_LUMP, 2, S_PLATE | SLOW, 200, S_PLATE,
};
#define END (68 * 96 + 40)
static volatile u16 now, over; static u16 room[LINES * 2]; static volatile u8 room_new; static volatile u8 scene_at, running, pal_next, pal_new, pal_for;
static u16 scene_t0, scene_end, key_t0, key_end, turn; static u8 key_i, from_shape, to_shape;

static s16 wave(u16 t) { t &= 1023; s16 x = t & 511; s16 v = mulu16(x, 512 - x) >> 8; return t & 512 ? -v : v; }      // -256..256
static inline s32 quot(s32 a, s16 b) { __asm__("divs.l %1,%0" : "+d"(a) : "d"((s32)b)); return a; }
static inline u16 udiv(u32 a, u16 b) { __asm__("divu.w %1,%0" : "+d"(a) : "dmi"(b)); return a; }
static inline s32 prod(s32 a, s32 b) { __asm__("muls.l %1,%0" : "+d"(a) : "dmi"(b)); return a; }
static inline u16 *at(u16 k, u16 y) { return lines[k] + y * W + (y > GAPLINE ? 2 : 0); }

FAST static void put_line(u16 k, u16 y, u32 s, u16 bank, u16 shift) {
    u16 *q = at(k, y), g = y == GAPLINE;
    for (u16 i = 0; i < 5; i++, s += ROW) { q[1] = s >> 16; if (i == 2 && g) q += 2; q[3] = s; q += 4; }
    q[1] = shift; q[3] = bank; q[5] = (bank & 0xe000) | 0xc20; q[11] = (bank & 0xe000) | 0xe20;
}
static void clear(u16 k, s16 a, s16 b) { for (; a < b; a++) put_line(k, a, empty, 0, 0); }

static struct seg segs[NODES + 2];
// the curve between two points as additions only: 9.23 fixed point; returns the first line
FAST static s16 curve(const s16 *a, const s16 *b, s16 m, s16 base, s16 *top, s16 *wtop, s16 *wend) {
    struct seg *g = segs; s16 y0 = 0, w0 = 0, m0 = 0, first = 0;
    for (u16 i = 0; i < NODES; i++, a += 3, b += 3) {
        s16 h = a[0] + (muls16(b[0] - a[0], m) >> 8), w1 = a[1] + (muls16(b[1] - a[1], m) >> 8), m1 = a[2] + (muls16(b[2] - a[2], m) >> 8);
        if (w1 < 1280 && b[1] >= 1280) w1 = 1280;          // a neck stays a neck when the shape overshoots
        s16 y1 = base - h;                                 // 1/32 lines; widths 1/128
        if (!i) { *top = y1; *wtop = w1; first = (y1 + 31) >> 5; }
        else {
            s16 l = y1 - y0, c0 = (y0 + 31) >> 5, n = ((y1 + 31) >> 5) - c0;
            if (n > 0 && l > 0) {
                s32 q0 = (s32)m0 << 8, q1 = (s32)m1 << 8, d = quot((s32)(w1 - w0) << 14, l);               // 16.16 per line
                if (d > 0xff0000) d = 0xff0000; if (d < -0xff0000) d = -0xff0000;               // steeper does not fit 9.23
                if (l < 96) q0 = q1 = d;                                             // under three lines: straight
                s32 x = 3 * d - 2 * q0 - q1, z = q0 + q1 - 2 * d;
                s32 c2 = quot(x << 5, l) << 7, c3 = l > 512 ? quot(quot(z << 5, l) << 12, l) : quot(quot(z << 5, l) << 7, l) << 5;     // 9.23
                s16 f = (c0 << 5) - y0;                                                           // where the first line lies, 1/32
                s32 t = c2 + (prod(c3 >> 5, f)), p = (q0 << 7) + prod(t >> 5, f), k2 = c2 + 3 * prod(c3 >> 5, f), sl = (q0 << 7) + prod((c2 + k2) >> 5, f) ;
                g->n = n; g->w = l < 32 ? (s32)(s16)(w0 + quot(prod(w1 - w0, f), l)) << 16 : ((s32)w0 << 16) + prod(p >> 5, f); g->d1 = sl + k2 + c3; g->d2 = 2 * k2 + 6 * c3; g->d3 = 6 * c3; g++;
            }
        }
        y0 = y1; w0 = w1; m0 = m1;
    }
    g->n = 0; *wend = w0; return first;
}
static const u8 fade_out[48] = { 1,1,1,1,1,1,1,1,1,1,1,1,0,1,1,1,1,0,1,1,1,0,1,1,0,1,1,0,1,0,1,0,1,0,1,0,0,1,0,0,1,0,0,0,1,0,0,0 };
FAST static void retune(u16 k, u8 set) {                   // glaze: colour 16 of a bank is the room as well
    u16 r = set ? COLOR(16) : 0x1fe, *q = lines[k] + 28; for (u16 y = 0; y < LINES; y++, q += W) { if (y == GAPLINE) q += 2; q[0] = r; q[6] = r; }
}
FAST static void paint_room(u16 k) {                       // a whole room at once, into the list that is not on show
    u16 *q = lines[k] + 27, *r = room; for (u16 y = 0; y < LINES; y++, q += W) { if (y == GAPLINE) q += 2; u16 c = *r++; q[0] = c; q[2] = c; c = *r++; q[6] = c; q[8] = c; }
}
FAST static void draw_pot(u16 k, const struct scene *s, u16 t) {
    u16 u = now - key_t0; s16 m, base = TABLE << 5, slide = 0, bend, swing = 0; u8 face = s->room == R_PAPER, bell = to_shape == S_BELL && s->set;
    if (keys[key_i * 2 + 1] & SLOW) { u >>= face ? 1 : 2; m = u > 47 ? 256 : ramp_soft[u]; } else { u = u * 5 >> 2; m = u > 47 ? 256 : face ? ramp_soft[u] : ease[u]; }
    bend = muls16(wave(t * 21 + (t >> 1)), s->bend) >> 8;   // about two beats
    if (bell) { swing = muls16(wave(t * 21 + 256), 84) >> 8; bend = -swing; slide = swing; base = 184 << 5; }
    s16 top, wtop, wend; s16 first = curve(shape + from_shape * NODES * 3, shape + to_shape * NODES * 3, m, base, &top, &wtop, &wend), end = (base + 31) >> 5;
    s16 h = end - first; if (h < 4) h = 4;
    wtop >>= 7; wend >>= 7; u16 most = ready[s->set]; if (wtop > (s16)most) wtop = most; if (wend > (s16)most) wend = most; if (wtop < 0) wtop = 0;
    s16 open = opening[from_shape] + (muls16(opening[to_shape] - opening[from_shape], m) >> 8); if (open < 0) open = 0; if (open > 256) open = 256;
    s16 e = face ? 0 : muls16(muls16(wtop, open) >> 8, 23) >> 3;                               // half height of the opening, 1/32 lines
    if (wtop < 10 || e < 32) e = 0;
    s16 a = first; if (e) a = (top - e + 31) >> 5; if (a < 0) a = 0;
    s16 eb = 0, b = end + eb, c = face ? 256 : TABLE + eb, d = face ? 256 : 250;
    s16 rfirst = 2 * TABLE + eb - end; if (rfirst > c) c = rfirst; { s16 z = 2 * TABLE + eb - a; if (d > z + 1) d = z + 1; if (d < c || (bell && t < 30)) d = c; }
    clear(k, used[k].a, used[k].b < a ? used[k].b : a); clear(k, b > used[k].a ? b : used[k].a, used[k].b);
    clear(k, used[k].c, used[k].d < c ? used[k].d : c); clear(k, d > used[k].c ? d : used[k].c, used[k].d);
    used[k].a = a; used[k].b = b; used[k].c = c; used[k].d = d;
    dr.list = at(k, first); dr.aux = aux + first; dr.rows = rows[s->set]; dr.banks = banks; dr.phases = phases; dr.segs = segs;
    dr.sine = sine + (t * 3 & 255); dr.sway = s->sway * 100;
    s32 bb = (s32)bend << 16; dr.shift = ((128L + slide) << 16) + bb; dr.vel = quot(-2 * bb, h); dr.acc = quot(-dr.vel, h);
    turn += s->spin << 7; u16 step = s->set ? muls16(wave(t * 5), s->twist) >> 2 : 0x700; dr.step = step; dr.phase = turn; dr.third = 0;
    line_loop();
    // the opening: the clay outside, the hollow inside
    u32 *bq = (u32 *)(comp[k]), *b0 = bq; u8 *cb = comp[k] + 64 * 16; u16 sh = at(k, first)[21], turnrow = phases[(u16)(turn + step) >> 12];
    if (e >= 32) {
        s16 ei = e - 44, wi = wtop - 3 - (wtop >> 5); u32 r0 = quot(65536L * 32, e), r1 = ei > 16 ? quot(65536L * 32, ei) : 0;
        for (s16 y = a; y < first + (ei > 0 ? ei >> 5 : 0) && y < end; y++) {
            s16 dy = (y << 5) - top; if (dy < 0) dy = -dy; u16 i0 = mulu16(dy, r0 >> 5) >> 10, i1 = r1 ? mulu16(dy, r1 >> 5) >> 10 : 99;
            u16 *q = at(k, y); u32 src;
            if (y < first) { u16 co = i0 > 64 ? 6 : mulu16(circle[i0], wtop) >> 8; src = rows[s->set][co] + turnrow; put_line(k, y, src, 5 << 13, sh); }
            else src = (u32)q[1] << 16 | q[3];
            u16 ci = i1 > 63 ? 0 : mulu16(circle[i1], wi) >> 8;
            if (ci >= WMIN && src != empty && bq < b0 + 4 * 60) {
                *bq++ = src; *bq++ = (u32)mask + (ci - WMIN) * ROW; *bq++ = (u32)inside[s->set] + mulu16(ci - WMIN, STRIP); *bq++ = (u32)cb;
                u32 z = (u32)cb; for (u16 i = 0; i < 5; i++, z += ROW, q += 4) { q[1] = z >> 16; q[3] = z; }
                cb += STRIP;
            }
        }
    }
    u16 sb = at(k, end - 1)[21];
    for (s16 i = 0; i < eb; i++) put_line(k, end + i, rows[s->set][mulu16(circle[(i * 64 + 32) / eb], wend) >> 8] + turnrow, 2 << 13, sb);
    if (d > c) {
        s16 y = c, src = 2 * TABLE + eb - c;
        while (y < d) {
            s16 n = (y < GAPLINE ? GAPLINE : d) - y; if (n > d - y) n = d - y;
            if (y == GAPLINE) { u16 *q = at(k, src); put_line(k, y, (u32)q[1] << 16 | q[3], 0, q[21]); n = 1; }
            else mirror_loop(at(k, y), at(k, src), n, fade_out + (y - TABLE > 47 ? 47 : y - TABLE), empty);
            for (s16 i = y; i < y + n && i < GAPLINE; i++) { u16 *q = at(k, i); q[23] = 0; q[25] = 0xc20; q[31] = 0xe20; }
            y += n; src -= n;
        }
    }
    blitq[1] = (u32)b0; blitq[0] = (bq - b0) >> 2;
    if (blitq[0]) blit_next();
}
FAST static void draw_tile(u16 k, const struct scene *s, u16 t) {
    s16 c = 256; u8 side = s->a; u16 len = s->bars * 96;
    if (t < 40) c = ease[t]; else if (side == 0 && t > len - 20) c = wave((t - len + 20) * 12 + 256);
    if (side == 1 && t < 20) c = wave(t * 12); if (side == 1 && t > len - 24) c = wave((t - len + 24) * 10 + 256);
    if (c < 1) c = 1; s16 half = muls16(c, 65) >> 8, mid = 104, a = mid - half, b = mid + half; if (half < 1) { a = b = mid; }
    clear(k, used[k].a, used[k].b < a ? used[k].b : a); clear(k, b > used[k].a ? b : used[k].a, used[k].b); clear(k, used[k].c, used[k].d);
    used[k].a = a; used[k].b = b; used[k].c = used[k].d = 0;
    u16 bank = c > 250 ? 5 : 2 + (c >> 7); u32 r = 0, inc = half ? (130L << 16) / (2 * half) : 0; u16 sh = shifts[128 + (wave(t * 4) >> 5)];
    for (s16 y = a; y < b; y++, r += inc) put_line(k, y, (u32)tile[side] + mulu16(r >> 16, STRIP), bank << 13, sh);
}
void frame(void);
void frame(void) {
    static u16 k; u16 t = frame_count; now = t; if (t >= END) { over = 1; return; }
    while (t >= scene_end) { scene_at++; scene_t0 = scene_end; scene_end += scenes[scene_at].bars * 96; }
    while (t >= key_end) { from_shape = to_shape; key_i++; to_shape = keys[key_i * 2 + 1] & 127; if (to_shape == S_BELL) from_shape = S_BELL; key_t0 = key_end; key_end += keys[key_i * 2] * 24; }
    const struct scene *s = scenes + scene_at; 
    if (used[k].set != s->set) { retune(k, s->set); used[k].set = s->set; }
    if (room_new) { paint_room(k); room_new--; }
    if (s->kind == POT) draw_pot(k, s, t - scene_t0); else draw_tile(k, s, t - scene_t0);
    if (pal_new && scene_at >= pal_for) { pal_next ^= 1; pal_new = 0; }
    u16 *p = pal[pal_next]; p += PALSIZE - 7; p[0] = (u32)list[k] >> 16; p[2] = (u32)list[k]; CUSTL(COP1LC) = (u32)pal[pal_next]; k ^= 1;
    if (frame_count != t) dbg.late++; else { u16 l = raster_line(); if (l > dbg.worst) dbg.worst = l; if (l > dbg.by[scene_at]) dbg.by[scene_at] = l; }
}
void vbl_interrupt(void) { if (!running) return; frame_count++; play_music(frame_count); CUST(INTREQ) = 0x8004; }

// ---- the time that is left: colours
static u8 mixed[64][3]; static const u8 gain[8] = { 20, 38, 47, 54, 59, 64, 70, 79 };
static u8 lerp(u8 a, u8 b, u16 m) { return a + (muls16(b - a, m) >> 8); }
static void ramp(u8 a, u8 b, u16 m) {
    const u8 *p = ramps + a * 15, *q = ramps + b * 15;
    for (u16 i = 0; i < 64; i++) { u16 z = i * 65; u16 f = z & 1023, n = (z >> 10) * 3; if (n > 9) n = 9; for (u16 c = 0; c < 3; c++) mixed[i][c] = lerp(lerp(p[n + c], p[n + 3 + c], f >> 2), lerp(q[n + c], q[n + 3 + c], f >> 2), m); }
}
static u8 rgb[256][3];
static void shade(u16 i, u16 z, u16 m) { if (z > 63) z = 63; for (u16 c = 0; c < 3; c++) rgb[i][c] = mulu16(mixed[z][c], m) >> 8; }
static void send_palette(void) {
    u16 *q = pal[pal_next ^ 1]; const u8 *p;
    for (u16 low = 0; low < 2; low++) for (u16 b = 0; b < 8; b++) {
        PUT(BPLCON3, b << 13 | 0xc20 | low << 9); p = rgb[b * 32];
        for (u16 i = 0; i < 32; i++, p += 3) PUT(COLOR(i), low ? (p[0] & 15) << 8 | (p[1] & 15) << 4 | (p[2] & 15) : (p[0] >> 4) << 8 | (p[1] & 0xf0) | p[2] >> 4);
    }
    pal_new = 1;
}
static u8 room_now[12], deco_now = 255;
static void send_room(void) {
    for (u16 y = 0; y < LINES; y++) {
        u8 c[3]; const u8 *r = room_now; u16 m; if (y < TABLE) m = y * 324 >> 8; else { r += 6; m = (y - TABLE) * 1210 >> 8; } if (m > 256) m = 256;
        for (u16 i = 0; i < 3; i++) c[i] = lerp(r[i], r[i + 3], m);
        u16 hi = (c[0] >> 4) << 8 | (c[1] & 0xf0) | c[2] >> 4, lo = (c[0] & 15) << 8 | (c[1] & 15) << 4 | (c[2] & 15);
        room[y * 2] = hi; room[y * 2 + 1] = lo;
    }
    room_new = 2;
}
static void send_deco(u8 d) {
    static const u8 dith[4] = { 0, 4, 2, 6 };
    for (s16 y = 0; y < LINES; y++) { u16 z = TABLE - y, on = d == 1 ? z / 18 & 1 : d == 2 ? (z % 34) > 25 || (z % 34 > 18 && z % 34 < 21) : 0; aux[y] = on << 12 | dith[y & 3]; }
    deco_now = d;
}
static void tile_colours(u16 t, u8 side, u16 dim) {        // 1-3 clay, 4-19 slopes by direction, 20-31 the floor of the letters by the time the glaze comes
    s16 light = t * 3; s16 fill = side == 2 ? (s16)(t - 60) >> 2 : side ? 99 : (s16)(t - 190) >> 3;
    for (u16 b = 0; b < 8; b++) {
        for (u16 i = 1; i < 20; i++) { s16 z = i < 4 ? 29 + i : 32 + (wave((i - 4) * 64 - light) >> 3) + (wave((i - 4) * 64 - 640) >> 4); if (z < 3) z = 3; shade(b * 32 + i, mulu16(z, gain[b]) >> 6, dim); }
        for (u16 i = 20; i < 32; i++) shade(b * 32 + i, 12 + (i & 1), dim);
    }
    if (fill > 0) { const u8 *g = ramps + (side == 2 ? G_GOLD : side ? G_JADE : G_COBALT) * 15; for (u16 i = 20; i < 32 && i - 20 < fill; i++) {
        s16 z = 100 + (wave(i * 60 - t * 9) >> 1); if (z < 0) z = 0; for (u16 b = 0; b < 8; b++) for (u16 c = 0; c < 3; c++) rgb[b * 32 + i][c] = mulu16(lerp(lerp(g[3 + c], g[6 + c], 160), g[9 + c], z), dim) >> 8; } }
}
static u8 quit;
static void service(void) {
#ifdef EXITAFTER
    if (now > EXITAFTER) quit = 1;
#else
    if (!(*(volatile u8 *)0xbfe001 & 0x40)) quit = 1;
#endif
    static u8 seen = 255, last_a = G_WET, last_room = R_OFF; static u16 mixed_at = 999, room_at = 999; static u8 old_a, old_room; static u16 last_t;
    if (!running || pal_new || room_new) return;
    u8 at_ = scene_at, ahead = scene_end - now < 10 && at_ < 15; if (ahead) at_++; const struct scene *s = scenes + at_; u16 t = ahead ? 0 : now - scene_t0, m;     // the next scene's colours wait for its first field
    pal_for = at_;
    if (at_ != seen) { old_a = last_a; old_room = last_room; last_a = s->kind == TILE ? G_WET : s->a; last_room = s->room; seen = at_; mixed_at = room_at = 999; }
    if (deco_now != s->deco && !ahead) send_deco(s->deco);
    m = !s->blend ? 256 : t >= s->blend ? 256 : udiv(mulu16(t, 256), s->blend);
    u16 dim = 256; if (now > END - 60) dim = (END - now) * 4; if (now < 90) dim = udiv(mulu16(now, 256), 90);
    if (s->kind == TILE) { if (now == last_t && !ahead) return; last_t = now; ramp(G_CLAY, G_CLAY, 0); tile_colours(t, s->a, dim); send_palette(); }
    else if (m != mixed_at || dim != 256) {
        for (u16 half = 0; half <= s->set; half++) {
            ramp(s->set ? (half ? s->b : s->a) : old_a, half ? s->b : s->a, m);
            for (u16 b = 0; b < 8; b++) for (u16 i = 0; i < (s->set ? 16 : 32); i++) shade(b * 32 + half * 16 + i, (mulu16(gain[b], i) * (s->set ? 15 : 7)) >> 8, dim);
        }
        send_palette(); mixed_at = m;
    }
    if (ahead) return;
    u8 rb = s->blend > 16 ? s->blend : 16; m = t >= rb ? 256 : udiv(mulu16(t, 256), rb);
    if (m != room_at || dim != 256) {
        for (u16 i = 0; i < 12; i++) room_now[i] = mulu16(lerp(rooms[old_room * 12 + i], rooms[s->room * 12 + i], m), dim) >> 8;
        send_room(); room_at = m;
    }
}

// ---- the time that is left: strips and tiles
static u32 spread[256]; static u8 pos_[ROW * 8];
static u8 *place(u32 *p, u32 size) { u8 *q = (u8 *)*p; if (((u32)q >> 16) != (((u32)q + size - 1) >> 16)) q = (u8 *)(((u32)q + 65535) & 0xffff0000); *p = (u32)q + size; return q; }
static u16 positions(u16 w) {                              // the bytes of a line that a strip touches
    u16 x = ROW * 4 - w, a = x & 7, n = (a + 2 * w + 7) & ~7; u32 step = (254L << 16) / (2 * w), p = step >> 1;
    for (u16 i = 0; i < a; i++) pos_[i] = 0;
    for (u16 i = 0; i < 2 * w; i++, p += step) pos_[a + i] = 1 + (p >> 16);
    pos_[a] = 1; pos_[a + 2 * w - 1] = 255; for (u16 i = a + 2 * w; i < n; i++) pos_[i] = 0;
    return x >> 3 | n >> 3 << 8;
}
static u8 shades[17][256];
static void make_set(u8 set, u32 *p) {
    for (u16 j = 0; j < 17; j++) for (u16 i = 1; i < 256; i++) {
        s16 v; if (j == 16) v = set ? hollow[i] : hollow[i] + 8;
        else if (!set) { v = light[i] + (muls16(grain[i], groove[(u8)(angle[i] + j * 16)]) >> 7); if (v > 247) v = 247; if (v < 8) v = 8; if (i == 1 || i == 255) v = 8 + (v >> 1); }
        else { u8 mat = (u8)(angle[i] + j * 16) & 128; v = gloss[i]; if (v < 8) v = 8; if (v > 119) v = 119; v += mat; }
        shades[j][i] = v;
    }
    for (u16 w = WMIN; w <= WMAX; w++) {
        u16 z = positions(w); u8 *d = place(p, GROUP); u16 x = z & 255, n = z >> 8;
        for (u16 j = 0; j < 16; j++) strip_loop(n, pos_, shades[j], d + j * STRIP + x, spread, 0x05010400 + 0x01010101 * ((w * 5 + j * 3) & 1));
        strip_loop(n, pos_, shades[16], inside[set] + (w - WMIN) * STRIP + x, spread, 0x05010400);
        if (!set) for (u16 i = 0; i < ROW; i++) { u8 *q = inside[0] + (w - WMIN) * STRIP + i; mask[(w - WMIN) * ROW + i] = q[0] | q[48] | q[96] | q[144] | q[192]; }
        for (u16 i = w == WMIN ? 3 : w; i < 256; i++) rows[set][i] = (u32)d;
        ready[set] = w; service(); if (quit) return;
    }
}
FAST static void blur(u8 *a, u8 *b, u16 step, u16 other, u16 n, u16 m, u8 thin) {       // five in a row, along step
    for (u16 j = 0; j < m; j++) { u8 *p = a + (u32)j * other, *q = b + (u32)j * other; for (u16 i = 0; i < n; i++, p += step, q += step) *q = i < 2 || i > n - 3 ? *p : thin ? (p[-step] + 2 * p[0] + p[step]) >> 2 : (p[-2 * step] + p[-step] + 2 * p[0] + p[step] + p[2 * step]) * 43 >> 8; }
}
#define TW 304
#define TH 130
FAST static void make_tile(u8 k, u8 *a, u8 *b) {
    const u8 *src = tiles + k * (TW / 8 * TH); u8 *d = tile[k]; static const u8 same[2] = { 0, 0 }; (void)same;
    #define SOLID(x, y) ((x) > 2 && (x) < TW - 3 && (y) > 2 && (y) < TH - 3 && !(((x) < 10 || (x) > TW - 11) && ((y) < 10 || (y) > TH - 11) && corner(x, y)))
    #define corner(x, y) ({ s16 cx = (x) < 10 ? 10 - (x) : (x) - (TW - 11), cy = (y) < 10 ? 10 - (y) : (y) - (TH - 11); cx * cx + cy * cy > 60; })
    for (u16 y = 0; y < TH; y++) for (u16 x = 0; x < TW; x++) a[mulu16(y, TW) + x] = !SOLID((s16)x, (s16)y) ? 0 : src[mulu16(y, TW / 8) + (x >> 3)] << (x & 7) & 128 ? 40 : 240;
    service(); blur(a, b, 1, TW, TW, TH, k); service(); blur(b, a, TW, 1, TH, TW, k); service();
    for (u16 i = 0; i < 32; i++) shades[0][i] = i * 8;
    u32 r = 0x7654321;
    for (u16 y = 0; y < TH; y++, d += STRIP) {
        u8 *h = a + mulu16(y, TW);
        for (u16 x = 0; x < TW; x++, h++) {
            r = r << 1 | ((r >> 30 ^ r >> 27) & 1); u8 v = 0;
            if (SOLID((s16)x, (s16)y)) {
                s16 gx = x > 1 && x < TW - 2 ? h[-1] - h[1] : 0, gy = y > 1 && y < TH - 2 ? h[-TW] - h[TW] : 0, ax = gx < 0 ? -gx : gx, ay = gy < 0 ? -gy : gy;
                u8 ink = src[mulu16(y, TW / 8) + (x >> 3)] << (x & 7) & 128;
                if (ax + ay > (k ? 40 : 22) && !(k && ink)) {                        // the direction it faces, in sixteenths
                    u16 o = ax > ay ? (ay * 5 > ax * 3 ? 2 : ay * 5 > ax ? 1 : 0) : (ax * 5 > ay * 3 ? 2 : ax * 5 > ay ? 3 : 4);
                    if (gx < 0) o = 8 - o; if (gy < 0) o = (16 - o) & 15; v = 4 + o;
                } else if (k ? ink : *h < 120) v = 20 + ((x >> 5) + (r & 3) > 11 ? 11 : (x >> 5) + (r & 3)); else v = 1 + ((r & 7) > 1) + ((r & 7) > 5);
            }
            pos_[x] = v;
        }
        strip_loop(TW / 8, pos_, shades[0], d + 5, spread, 0); if (!(y & 3)) { service(); if (quit) return; }
    }
}
static void make_list(u16 k) {
    u16 *q = list[k];
    PUT(FMODE, 3); PUT(DIWSTRT, 0x2c81); PUT(DIWSTOP, 0x2cc1); PUT(DDFSTRT, 0x18); PUT(DDFSTOP, 0xa0); PUT(BPLCON2, 0); PUT(BPL1MOD, 0); PUT(BPL2MOD, 0); PUT(BPLCON0, 0x5201);
    for (u16 i = 0; i < 5; i++) { u32 s = empty + i * ROW; PUT(BPLPT(i), s >> 16); PUT(BPLPT(i) + 2, s); }
    lines[k] = q + 2;
    for (u16 y = 0; y < LINES; y++) {   // the pointers after the last fetch ($c1), the rest left of the picture
        u16 v = 0x2b + y; *q++ = (v & 255) << 8 | 0xc1; *q++ = 0xfffe;
        for (u16 i = 0; i < 10; i++) { if (y == GAPLINE && i == 5) PUT(0xffdf, 0xfffe); PUT(BPLPT(0) + i * 2, 0); }
        PUT(BPLCON1, 0); PUT(BPLCON4, 0); PUT(BPLCON3, 0xc20); PUT(COLOR(0), 0); PUT(0x1fe, 0); PUT(BPLCON3, 0xe20); PUT(COLOR(0), 0); PUT(0x1fe, 0);
    }
    PUT(0xffff, 0xfffe); clear(k, 0, LINES);
}
#define EXTRA (65536L + GROUP * 2 + LISTSIZE * 2 + PALSIZE * 4 + (STRIP * 64L + 1024) * 2 + STRIP * 145L * 2 + ROW * 145L + STRIP * 131L * 3 + SAMPLES + 64 + TW * 131L * 2)
#define SIZE1 (SETSIZE)
int main(void) {
    mem1 = sys_alloc(SETSIZE, MEMF_CHIP | MEMF_CLEAR); if (!mem1) return 20;
    mem2 = sys_alloc(SETSIZE + EXTRA, MEMF_CHIP | MEMF_CLEAR); if (!mem2) { sys_free(mem1, SETSIZE); return 20; }
    u32 p1 = ((u32)mem1 + 7) & ~7L, p2 = ((u32)mem2 + 7) & ~7L; u8 *work = (u8 *)p2;
#define TAKE(n) ({ u8 *z = (u8 *)p2; p2 = (p2 + (n) + 7) & ~7L; z; })
    work = TAKE(TW * 131L * 2); { u8 *z = TAKE(65536L + GROUP); empty = ((u32)z + 65535) & 0xffff0000; } for (u16 k = 0; k < 2; k++) { list[k] = (u16 *)TAKE(LISTSIZE); pal[k] = (u16 *)TAKE(PALSIZE * 2); comp[k] = TAKE(STRIP * 64L + 1024); inside[k] = TAKE(STRIP * 144L); }
    mask = TAKE(ROW * 144L); for (u16 i = 0; i < 3; i++) tile[i] = TAKE(STRIP * 130L); silence = (s8 *)TAKE(8); s8 *smp = (s8 *)TAKE(SAMPLES);
    for (u16 i = 0; i < 256; i++) { u16 h = (i >> 2 & 15) | (i & 3) << 8 | (i >> 6) << 10; shifts[i] = h | h << 4; sinus[i] = wave(i * 4) * 127 >> 8; u32 s = 0; for (u16 b = 0; b < 4; b++) if (i >> (b + 3) & 1) s |= 1L << b * 8; spread[i] = s; }
    for (u16 i = 0; i < 16; i++) phases[i] = i * STRIP;
    for (u16 i = 0; i < 512; i++) sine[i] = wave(i * 4) >> 1;
    for (u16 i = 0; i < 65; i++) { u16 v = 0; while ((v + 1) * (v + 1) <= 4096 * 15 - i * i * 15) v++; v = v * 33 >> 5; circle[i] = v > 255 ? 255 : v; }
    for (s16 i = 0; i < 1024; i++) { s16 s = i - 512; s = muls16(s, 256) / (180 + (s < 0 ? -s : s)); s16 g = 60 * 16 + (s * 19 >> 4); if (g < 38 * 16) g = 38 * 16; if (g > 78 * 16) g = 78 * 16;   // brightness by slope, between two banks
        u16 b = 1; while (g >= gain[b + 1] * 16) b++; s16 f = muls16(g - gain[b] * 16, 4) / ((gain[b + 1] - gain[b]) * 4);
        for (u16 j = 0; j < 4; j++) banks[i * 4 + j] = (b + (f > (s16)(j * 4 + 2))) << 13; }
    for (u16 k = 0; k < 2; k++) for (u16 i = 0; i < 512; i++) rows[k][i] = empty;
    make_list(0); make_list(1); send_deco(0);
    for (u16 k = 0; k < 2; k++) { pal_next = k; send_palette(); u16 *q = pal[k ^ 1] + PALSIZE - 8; PUT(COP1LC + 4, 0); PUT(COP1LC + 6, 0); PUT(COPJMP1 + 2, 0); PUT(0xffff, 0xfffe); }
    pal_new = 0; scene_end = scenes[0].bars * 96; key_end = keys[0] * 24;
    { u16 *q = pal[pal_next] + PALSIZE - 8; q[1] = (u32)list[0] >> 16; q[3] = (u32)list[0]; }
    sys_take(); CUSTL(COP1LC) = (u32)pal[pal_next]; CUST(COPJMP1) = 0; CUST(DMACON) = 0x83c0;
    CUSTL(BLTCON0) = 0x0fba0000; CUSTL(BLTAFWM) = 0xffffffff; CUST(BLTBMOD) = -ROW; CUST(BLTAMOD) = CUST(BLTCMOD) = CUST(BLTDMOD) = 0;
    volatile u8 *cia = (u8 *)0xbfe001; u8 led = *cia & 2; *cia |= 2;      // without the low-pass filter
    make_sounds(smp); running = 1;
    make_set(0, &p1); for (u16 i = 0; i < 2 && !quit; i++) make_tile(i, work, work + TW * TH); dbg.alltiles = now;
    if (!quit) make_set(1, &p2); dbg.setb = now; if (!quit) make_tile(2, work, work + TW * TH);
    while (!over && !quit) service();
    running = 0; *cia = (*cia & ~2) | led; sys_restore(); sys_free(mem1, SETSIZE); sys_free(mem2, SETSIZE + EXTRA); return 0;
}
