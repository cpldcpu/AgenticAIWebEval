// KHEPRI: a trackmo for the stock Amiga 1200. Two pictures of 16 tones share one screen of 8 bitplanes; the palette holds a colour for every pair.
// Three layers: the vertical blank shows finished pictures and plays, level 1 draws ahead, main() loads and prepares in the time that is left.
#pragma GCC optimize("no-optimize-sibling-calls")     // no bra.l: vAmiga jumps to a wrong place
#include "hw.h"
#include "loader.h"
#include "files.h"
#include "tables.h"
#include "sizes.h"
#include "wolf_data.h"
u8 *lz_unpack(const u8 *src, u32 bytes, u8 *dst);
#define INLINE inline __attribute__((always_inline))
#define FAST_ __attribute__((optimize("O3")))
#define PUT(r, v) (*q++ = (r), *q++ = (v))
#define SIN(a) sine[(a) & 1023]
#define COS(a) sine[((a) & 1023) + 256]
#define NOP_REG 0x1fe
volatile u16 frame_count;
struct { char tag[4]; u16 late, worst, now, scene, lag, skip; s8 log[4096]; u32 prof[12]; u16 pics; } dbg = { "DBG!" };
static volatile u8 running; static volatile u16 clock50;
#ifdef PROF
static u32 stamp; static u32 now_(void) { u16 a; u32 l; do { a = frame_count; l = raster_line(); } while (a != frame_count); return a * 313L + l; }
#define P(n) { u32 z = now_(); dbg.prof[n] += z - stamp; stamp = z; }
#else
#define P(n)
#endif
void lev1(void), lev3(void);
static INLINE s16 divs16(s32 a, s16 b) { __asm__("divs.w %1,%0" : "+d"(a) : "dmi"(b)); return a; }
static INLINE u16 divu16(u32 a, u16 b) { __asm__("divu.w %1,%0" : "+d"(a) : "dmi"(b)); return a; }
static INLINE s16 mulq(s16 a, s16 b) { return muls16(a, b) >> 14; }

// ---- rotator. One screen line is a line of u (planes 1 3 5 7) and a line of v (2 4 6 8). Bit k of a rising number is a square wave of period
// 2^(k+1) texels: row j of the waves has a period of 4 * 2^(j/128) hires pixels. Lengths on screen are counted in units of 35 ns, a quarter of a lores pixel.
#define OCT 128
#define ROWS (OCT * 10 + 64)
#define BELOW (6 * OCT)                                      // rows below index 0 are too fine to show: the zero row
#define FAR 937                                              // from here on a texel is wider than half a screen (rot.asm)
#define ABOVE 1910
#define ZERO 11264
#define BANKS 8
struct par { u16 t16, off; u8 bank[4]; u16 low[4]; }; struct cen { u16 ld, u, ld2, v; };
static struct par par[BELOW + ABOVE] __attribute__((aligned(4))); static u16 low[BELOW + ROWS + 3 * OCT], logden[4300]; static struct cen cen[264] __attribute__((aligned(4))); static u32 delay[2][5300];
static u8 *waves, *lights;
#define LINES 232
#define TOP (0x2c + (256 - LINES) / 2)
void rot_centres(struct cen *to, s32 den, s32 dstep, s32 yd, s32 D, s32 su, s32 sv, u32 u, u32 v, const u16 *logden);
void rot_clear(u32 *used); void rot_light(u16 *q, struct cen *c, s32 psi, s32 ly);
typedef u32 Rot(u16 *q, struct cen *c, s32 index, u32 xor, u32 banks, const u32 *delay, const void *par); extern Rot rot_u, rot_v, rot_ul, rot_vl, rot_uf, rot_vf;
static u16 *nothing;
// ---- blits that run one after the other behind the CPU. A marker says that a picture is finished
typedef struct { u16 con0, con1; u32 c, b, a, d; s16 mc, mb, ma, md; u16 h, w; } Blit;      // in the order of the registers: long words
static Blit bq[32]; static volatile u8 bqin, bqout, bqbusy; static u32 bqfrom; static volatile s16 done; static u16 *volatile fifo[16]; static s16 drawn;
static void bq_next(void) {
    while (bqout != bqin) { const Blit *p = &bq[bqout & 31]; bqout++; if (!p->con0) { done = p->h; continue; }
        const u32 *l = (const u32 *)p; volatile u32 *c = (volatile u32 *)0xdff040; c[0] = l[0]; c[1] = 0xffffffff; c[2] = l[1]; c[3] = l[2]; c[4] = l[3]; c[5] = l[4]; c[8] = l[5]; c[9] = l[6]; CUST(0x05c) = p->h; 
#ifdef PROF
        bqfrom = now_(); dbg.prof[11]++;
#endif
        bqbusy = 1; CUST(0x05e) = p->w; return; }
    bqbusy = 0;
}
void blit_done(void) { if (bqbusy && !(CUST(DMACONR) & 0x4000)) {
#ifdef PROF
    dbg.prof[10] += now_() - bqfrom;
#endif
    bq_next(); } }
static void bq_go(void) { bqin++; if (!bqbusy) { CUST(INTENA) = 0x4000; if (!bqbusy) bq_next(); CUST(INTENA) = 0xc000; } }
static void blit(u16 con0, u16 con1, void *a, void *b, void *d, s16 ma, s16 mb, s16 md, u16 h, u16 w) {
    while ((u8)(bqin - bqout) > 30) { } Blit *p = &bq[bqin & 31]; p->con0 = con0; p->con1 = con1; p->a = (u32)a; p->b = (u32)b; p->c = 0; p->d = (u32)d; p->ma = ma; p->mb = mb; p->mc = 0; p->md = md; p->h = h; p->w = w; bq_go();
}
static u8 passed(u8 i) { u8 n = bqout - 1 - i; return n < 128 && (n || !bqbusy); }      // blit number i is done
static void bq_wait(void) { while (bqbusy || bqin != bqout) { } wait_blit(); }
static s16 ilog(u32 x) { s16 n = 0; while (x >= 8192) { x >>= 1; n += OCT; } while (x < 4096) { x <<= 1; n -= OCT; } return n + log_m[x - 4096]; }      // OCT * log2(x / 4096)
extern u16 edges[768]; extern u8 spread2[16];
static u8 row_bank[BELOW + ROWS];
static void make_waves(void) {
    for (u16 b = 0; b < BANKS; b++) for (u32 *z = (u32 *)(waves + b * 65536L + ZERO), *e = z + 100; z < e; ) *z++ = 0;      // the zero rows: pictures lay here before
    for (u32 *z = (u32 *)lights, *e = z + 32768; z < e; ) *z++ = 0;      // around the lamp it is dark
    for (u16 b = 0; b < BANKS; b++) for (u16 r = 0; r < 64; r++) { u8 *s = waves + b * 65536L + r * 176; for (u16 i = 0; i < 176; i++) { s16 e = i * 8 - 704 - r; s[i] = e >= 0 ? 0xff : e <= -8 ? 0 : 0xff >> -e; } }      // zeros, ones from 704 + r on: 64 pixels lie before the picture
    for (u16 i = 0; i < 768; i++) { u16 r = -i & 63; edges[i] = r * 176 + ((i + r) >> 3); } for (u16 i = 0; i < 16; i++) spread2[i] = (i & 1) | (i & 2) << 1 | (i & 4) << 2 | (i & 8) << 3;
    u32 at = ZERO + 400; for (u16 i = 0; i < BELOW; i++) { low[i] = ZERO; row_bank[i] = (u32)waves >> 16; }
    for (u16 j = 0; j < ROWS; j++) {
        u32 per = (u32)exp_m[j & 127] << (j >> 7); per <<= 2; /* 1/32768 hires pixel */ u32 pix = per >> 15, len = 960 + (pix < 660 ? pix * 4 : 2640); u16 n = (len + 63) / 64 * 2;
        if ((at & 65535) + n * 4L > 65535) at = (at & ~65535L) + 65536 + ZERO + 400;
        u32 *a = (u32 *)(waves + at); low[BELOW + j] = at; row_bank[BELOW + j] = (u32)a >> 16; at += n * 4L;
        for (u16 i = 0; i < n; i++) a[i] = 0;                // edges first, then a running exclusive-or
        for (u32 half = per >> 1, x = half; ; x += half) { u32 e = (x + 16384) >> 15; if (e >= (u32)n << 5) break; a[e >> 5] ^= 0x80000000u >> (e & 31); }
        u32 c = 0; for (u16 i = 0; i < n; i++) { u32 w = a[i]; w ^= w >> 1; w ^= w >> 2; w ^= w >> 4; w ^= w >> 8; w ^= w >> 16; w ^= c; c = w & 1 ? 0xffffffff : 0; a[i] = w; }
    }
    for (u16 i = 0; i < BELOW + ABOVE; i++) {                // a texel is 4 * 2^(j/128) units
        s16 j = i - BELOW; struct par *p = &par[i]; u32 e = exp_m[j & 127]; s16 o = j >> 7;
        if (j < FAR) { u32 t = o >= 9 ? e << (o - 9) : e >> (9 - o); p->t16 = t; p->off = t ? (768UL << 16) / t : 0; }      // 640 units, and the word before the picture
        else { u32 t = o >= 13 ? e << (o - 13) : e >> (13 - o); if (t > 65535) t = 65535; p->t16 = t; p->off = (640UL << 12) / t; }
        for (u16 k = 0; k < 4; k++) { u16 n = i + k * OCT; p->bank[k] = n < BELOW + ROWS ? row_bank[n] : row_bank[BELOW]; p->low[k] = n < BELOW + ROWS ? low[n] : ZERO; }
        if (j >= FAR && o < 12) { u32 per = e << o << 2; p->low[1] = ((per >> 1) * 3 + 16384) >> 15; p->low[2] = (per * 2 + 16384) >> 15; }      // the wave's third and fourth edge, as above
    }
    for (u16 i = 0; i < 5300; i++) { u16 d = -i & 127, v = (d & 3) << 8 | (d >> 2 & 15) | (d >> 6) << 10; u32 o = (u32)((i + 127) >> 7 << 3) << 16; delay[0][i] = o | v; delay[1][i] = o | (u16)(v << 4); }
    for (u16 i = 0; i < 4300; i++) logden[i] = ilog(i ? i * 8L + 4 : 4);
    static const u8 bayer[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
    for (u16 r = 0; r < 50; r++) {                           // the lamp: 2 bits, dithered; 8 copies, 4 lores pixels apart
        u8 lev[1024]; u16 y = r * 2 + 1; for (u16 x = 0; x < 512; x++) { s32 dx = x + 1, d = (dx * dx >> 2) * 3 / 4 + (u32)y * y; s32 l = 0; if (d < 10000) { l = (10000 - d) * 56 / 10000; if (l > 48) l = 48; } lev[512 + x] = (l + bayer[(r & 3) * 4 + (x & 3)]) >> 4; lev[511 - x] = (l + bayer[(r & 3) * 4 + (~x & 3)]) >> 4; }
        for (u16 c = 0; c < 8; c++) { u8 *a = lights + c * 8192L + r * 128L, *b = a + 65536L; for (u16 i = 0; i < 128; i++) { u8 m = 0, n = 0; for (u16 k = 0; k < 8; k++) { s16 x = i * 8 + k + c * 8; u8 v = x > 1023 ? 0 : lev[x]; m = m << 1 | (v & 1); n = n << 1 | v >> 1; } a[i] = m; b[i] = n; } }
    }
}
static struct { u16 ang, zoom, tilt; u16 u, v; u8 lamp; s16 lx, ly; } R;      // zoom: a tile in lores pixels; tilt 0..255 = 0..90 degrees; u, v: 65536 a tile
static u16 *list[3], *line_part[3]; static u32 used[3][520];
static void rotator(u16 *q, u16 back) {
    s16 c = COS(R.ang), s = SIN(R.ang), ct = COS(R.tilt), st = SIN(R.tilt);
    // den = f cos - Y sin, f = 384, times 64. b = Y * D / den, 2048 units a tile
    s32 dstep = (s32)st * 256, den = (384L * 64 * ct << 2) + LINES / 2 * dstep; /* 16 bits behind the point */ u32 D = 2048UL * 384 * 64 / R.zoom;
    // a texel is 4 * 128 * den / (D cos |c|) units; index = OCT log2(texel / 4). Each log is relative to 4096: 2 octaves more
    s16 cu, cv; { u32 dc = (D >> 7) * (u32)ct >> 14; s16 base = 2 * OCT - ilog(dc ? dc : 1); u16 ac = c < 0 ? -c : c, as = s < 0 ? -s : s; cu = base - ilog(ac ? ac : 1); cv = base - ilog(as ? as : 1); }
    if (cu > ABOVE - 600) cu = ABOVE - 600; if (cv > ABOVE - 600) cv = ABOVE - 600;
    u16 nu = c < 0, nv = s > 0;                              // u = X c + Y s rises with x if c > 0; v = Y c - X s
    rot_clear(used[back]); rot_centres(cen, den, dstep * 4, -(LINES / 2) * (s32)D, D * 4, nu ? -s : s, nv ? -c : c, (u16)(nu ? -R.u : R.u), (u16)(nv ? -R.v : R.v), logden);
    u32 bank[2]; for (u16 k = 0; k < 2; k++) {               // the upper halves for the first line
        s16 i = cen[0].ld + (k ? cv : cu); if (i >= FAR) i = FAR - 1; union { u32 l; u8 b[4]; } w; w.l = *(u32 *)par[BELOW + i].bank; if (R.lamp) w.b[3] = (u32)(lights + k * 65536L) >> 16;
        bank[k] = w.l; for (u16 j = 0; j < 4; j++) q[-32 + (j * 2 + k) * 4 + 1] = w.b[j];
    }
    (R.lamp ? rot_ul : rot_u)(q, cen, cu, nu ? R.lamp ? 0x15 : 0x55 : 0, bank[0], delay[0], par + BELOW); (R.lamp ? rot_vl : rot_v)(q, cen, cv, nv ? R.lamp ? 0x2a : 0xaa : 0, bank[1], delay[1], par + BELOW);
    if (R.lamp) { rot_light(q, cen, (512 - R.lx * 2) * 2 - 128, R.ly); }
}

// ---- lists
static u16 *q;
static void head_(u16 con4, u16 fmode) {
    PUT(0x1a01, 0xfffe); PUT(FMODE, fmode); PUT(DIWSTRT, TOP << 8 | 0x81); PUT(DIWSTOP, ((TOP + LINES) & 255) << 8 | 0xc1); PUT(DDFSTRT, 0x28); PUT(DDFSTOP, 0xc8); PUT(BPLCON2, 0x24); PUT(BPL1MOD, 0); PUT(BPL2MOD, 0); PUT(BPLCON1, 0); PUT(BPLCON4, con4); PUT(BPLCON0, 0x8211);
}
#define HEAD 32                                              // words of sprite pointers before that
static void head(u16 con4, u16 fmode) { for (u16 i = 0; i < 8; i++) { PUT(SPRPT(i), (u32)nothing >> 16); PUT(SPRPT(i) + 2, (u32)nothing); } head_(con4, fmode); }
static void colour_part(const u16 *p, u16 a, u16 e) { for (u16 n = a; n < e; n++) { u16 b = n >> 1, l = n & 1; PUT(BPLCON3, b << 13 | 0xc20 | l << 9); for (u16 i = 0; i < 32; i++) PUT(COLOR(i), p[(b * 32 + i) * 2 + l]); } }
static void colours(const u16 *p) { for (u16 b = 0; b < 8; b++) for (u16 l = 0; l < 2; l++) { PUT(BPLCON3, b << 13 | 0xc20 | l << 9); for (u16 i = 0; i < 32; i++) PUT(COLOR(i), p[(b * 32 + i) * 2 + l]); } }
#define COLS (HEAD + 24)                                              // words before the colours
#define PTRS (COLS + 16 * 66)                                // and before the pointers
static void pointers(void) { for (u16 i = 0; i < 8; i++) { PUT(BPLPT(i), 0); PUT(BPLPT(i) + 2, 0); } }
static void make_list(u16 k) {
    q = list[k]; head(0, 3); colours(pal_turn); pointers(); line_part[k] = q;
    for (u16 y = 0; y < LINES; y++) {
        PUT(((TOP - 1 + y) & 255) << 8 | 0xd1, 0xfffe); PUT(NOP_REG, 0); PUT(NOP_REG, 0); for (u16 i = 0; i < 8; i++) PUT(BPLPT(i) + 2, 0); PUT(BPLCON1, 0); PUT(BPLCON4, 0);
    }
    PUT(0xffff, 0xfffe);
}
// from the maze to the turning floor: the picture closes on the horizon and opens again
#define LID 20
#define BAR 96
static void lid(u16 *l, u16 t) { u16 n = t < LID ? LID - t : 0, h = LINES / 2 - divu16(mulu16(n, n) * (LINES / 2 - 1), LID * LID); l[HEAD + 5] = (u16)(TOP + LINES / 2 - h) << 8 | 0x81; l[HEAD + 7] = (u16)(TOP + LINES / 2 + h) << 8 | 0xc1; }
static void set_palette(u16 *l, const u16 *p) { u16 *q = l + COLS; for (u16 b = 0; b < 8; b++) for (u16 lo = 0; lo < 2; lo++) { q += 2; for (u16 i = 0; i < 32; i++, q += 2) q[1] = p[(b * 32 + i) * 2 + lo]; } }
static INLINE void aim(u16 *l, u16 plane, const u8 *p) { u16 *z = l + PTRS + plane * 4; z[1] = (u32)p >> 16; z[3] = (u32)p; }
static INLINE u16 shift_bits(u16 d) { return (d & 3) << 8 | (d >> 2 & 15) | (d >> 6) << 10; }
#include "pal_xray.h"
#include "pal_water.h"
#define P4 (80L * LINES)
static u8 *lamp_map, *shell, *inside, *pool, *ripple[2];
static INLINE void col(u16 *z, const u8 *l, u16 hi, u16 lo) { u16 r = l[(hi >> 4 & 240) | lo >> 8], g = l[(hi & 240) | (lo >> 4 & 15)], b = l[(u8)(hi << 4) | (lo & 15)]; z[0] = (r & 240) << 4 | (g & 240) | b >> 4; z[66 * 1] = (r & 15) << 8 | (g & 15) << 4 | (b & 15); }
FAST_ static void fade(u16 *l, const u16 *p, u16 level, u8 to) {      // 0..64: from the colour to (black or white) to the palette
    static u8 lut[256]; u16 a = level << 2, v = mulu16(256 - a, to); u8 *w = lut; for (u16 i = 0; i < 64; i++) { *w++ = v >> 8; v += a; *w++ = v >> 8; v += a; *w++ = v >> 8; v += a; *w++ = v >> 8; v += a; }
    u16 *q = l + COLS + 3; for (u16 b = 0; b < 8; b++, q += 68) for (u16 i = 0; i < 32; i++, q += 2, p += 2) col(q, lut, p[0], p[1]);
}
static u8 level_of(u16 t, u16 len, u16 in, u16 out) { return t < in ? divu16(t * 64, in) : t + out >= len ? divu16((len - 1 - t) * 64, out) : 64; }
// ---- a lamp over a relief: the lower 4 bits say where the surface looks, the upper 4 which light falls on it. 0 is dark; the other 15 are different ones on
// every line: light number tint_order[e % 15] gets its 16 colours on lines 2e - 30 (upper bits) and 2e - 29 (lower bits) of the light map, where no pixel uses it.
// So the colours go up and down with the lamp: each picture's list gets 262 lines of them from a table, 30 of which run through before the screen begins.
static u16 *l_relief[2]; static u8 *carved[6]; static const u32 *tints;
static u16 *volatile tone[17];                               // the table at 1/16 .. 16/16 of the brightness. Four are always there, more for the long fades: working them out during a fade would be too slow
#define EVENTS 247
#define TROW 36                                              // words: 2 banks, 8 colours each
#define LROW (TROW + 2)                                      // in the list with a wait, or nothing before the screen
#define TLINES 264                                           // one to spare at both ends, as fades write pairs of lines
#define TLIST (PTRS + 32 + TLINES * LROW + 2)
#define TABLE (EVENTS * 4L * TROW)                          // bytes
#define RELIEF_SIZE (RAW_TINTS + 700L + 4 * TABLE + 4L * TLIST)
u32 fade_r[256], fade_g[256], fade_b[256]; 
void tint_line(const u32 *rgb, u32 *upper, u32 *lower, u32 con, u32 reg);      // relief.asm
static void make_tone(u8 *m, u16 n) {                        // n sixteenths, to m
    static const u8 tint_order[15] = { 1, 6, 7, 12, 13, 2, 3, 8, 9, 14, 15, 4, 5, 10, 11 }; const u32 *p = tints; u16 *to = (u16 *)m, v = 128;
    for (u16 i = 0; i < 256; i++, v += n << 4) { u16 w = v >> 8; u32 z = (u32)(w >> 4) << 16 | (w & 15); fade_b[i] = z; fade_g[i] = z << 4; fade_r[i] = z << 8; }
    for (u16 e = 0, i = 0; e < EVENTS; e++, to += TROW * 2, p += 16) {
        u16 c = tint_order[i]; if (++i == 15) i = 0;
        tint_line(p, (u32 *)to, (u32 *)(to + TROW), (u32)BPLCON3 << 16 | (c & 4) << 11 | (u32)(c & 8) << 12 | 0xc20, (u32)(COLOR(0) + ((c & 1) << 1 | (c & 2) << 2) * 2) << 16);
    }
    tone[n] = (u16 *)m;
}
static void more_tones(u8 *m, const u8 *n) { for (; *n; n++, m += TABLE) make_tone(m, *n); }
static void fewer_tones(void) { for (u16 i = 0; i < 16; i++) if (i & 3) tone[i] = 0; }
static u16 had_relief[2];
static void relief_lists(u8 *m) {                            // the tints are at m already
    static u16 black[512]; tints = (u32 *)m; m += (RAW_TINTS + 700L) & ~7L; fewer_tones(); more_tones(m, (const u8 *)"\20\14\10\4"); m += 4 * TABLE;
    for (u16 k = 0; k < 2; k++) {
        q = l_relief[k] = (u16 *)m + k * (u32)TLIST; had_relief[k] = 0xffff; head(0, 3); colours(black); pointers(); l_relief[k][HEAD + 15] = -8; l_relief[k][HEAD + 17] = 160 - 88;
        for (s16 y = -31; y <= LINES; y++) { if (y < 0) PUT(NOP_REG, 0); else PUT(((TOP - 1 + y) & 255) << 8 | 0xdd, 0xfffe); for (u16 i = 0; i < TROW / 2; i++) PUT(NOP_REG, 0); } PUT(0xffff, 0xfffe);
    }
}
static u16 *carving(u16 k, const u8 *pic, s16 x, s16 y, u16 level) {      // the lamp, in hires pixels and lines
    u16 *l = l_relief[k], n = (level + 2) >> 2; if (x < 0) x = 0; if (x > 639) x = 639; if (y < 0) y = 0; if (y > 231) y = 231;
    s16 u = 640 - x, v = LINES - y; u16 ph = u * 2, d = -ph & 127, o = (ph + 127) >> 7 << 3; const u8 *b = lamp_map + v * 160L + o - 8;
    if (n) { u16 i = 0; while (!tone[n + i] && !(n > i && tone[n - i])) i++; n = tone[n + i] ? n + i : n - i; }      // the nearest there is
    if (had_relief[k] != n) {                                // light 0: banks 0 and 2, colours 0 1 4 5 16 17 20 21. No light at all: no picture
        had_relief[k] = n; l[HEAD + 23] = n ? 0x8211 : 0x0201; static const u8 at[8] = { 0, 1, 4, 5, 16, 17, 20, 21 }; const u8 *p = (u8 *)(tints + EVENTS * 16L);
        for (u16 i = 0; i < 16; i++, p += 4) { u16 *z = l + COLS + 3 + at[i & 7] * 2 + (i & 8 ? 4 * 66 : 0), r = mulu16(p[1], n) >> 4, g = mulu16(p[2], n) >> 4, c = mulu16(p[3], n) >> 4; z[0] = (r & 240) << 4 | (g & 240) | c >> 4; z[66] = (r & 15) << 8 | (g & 15) << 4 | (c & 15); }
    }
    if (n) blit(0x09f0, 0, tone[n] + v * (u32)TROW, 0, l + PTRS + 32 + LROW + 2, 0, 0, 4, TLINES - 2, TROW);
    for (u16 i = 0; i < 4; i++) { aim(l, i * 2, pic + i * P4 - 8); aim(l, i * 2 + 1, b + i * 74240L); }
    l[HEAD + 19] = shift_bits(d) << 4; return l;
}
static u16 *draw_logo(u16 t, u16 k) { u16 l = level_of(t, 768, 96, 16); if (t < 96 && (t >> 2) * 37 % 11 < 4) l >>= 2; return carving(k, carved[0], 320 - mulq(COS(t * 4), 290) + mulq(SIN(t * 11), 30), 110 + mulq(SIN(t * 7), 70), l); }
static u16 *draw_scarab(u16 t, u16 k) { return carving(k, carved[1], 320 + mulq(SIN(t * 5), 250) + mulq(SIN(t * 11 + 90), 40), 116 + mulq(SIN(t * 7 + 200), 92), level_of(t, 768, 12, 6)); }
#define PAGE 192
static u16 *draw_credits(u16 t, u16 k) {
    u16 p = divu16(t, PAGE); if (p > 3) p = 3; t -= p * PAGE; u16 last = p == 3; return carving(k, carved[2 + p], 320 - mulq(COS(t * 8 / 3), 270) + mulq(SIN(t * 9), 24), 116 + mulq(SIN(t * 8 + p * 256), 62), level_of(t, last ? PAGE + 48 : PAGE, 14, last ? 90 : 14)); }

// ---- the X-ray lens: the blitter cuts a disc out of the inner picture
#define LW 19
#define LH 144
static u16 *l_xray[2], *mask; static u8 *lens[2], *ring[2][2];
static void make_lens(void) {
    for (u16 y = 0; y < LH; y++) {
        s16 dy = y * 2 - LH + 1, w = -1; for (s16 x = 0; x < 64; x++) if ((s32)(x * 2 + 1) * (x * 2 + 1) + (s32)dy * dy < 124L * 124) w = x;      // half width in lores pixels
        u16 *m = mask + y * 4 * LW; for (u16 i = 0; i < LW; i++) { u16 v = 0; for (u16 b = 0; b < 16; b++) { s16 x = i * 16 + b - 16 - 128; v = v << 1 | (x >= -2 * (w + 1) && x < 2 * (w + 1)); } for (u16 p = 0; p < 4; p++) m[p * LW + i] = v; }
    }
    for (u16 s = 0; s < 2; s++) { u32 *z = (u32 *)(ring[0][s] + 16); for (u16 y = 0; y < 128; y++, z += 4) { z[0] = z[1] = z[2] = z[3] = 0; for (u16 x = 0; x < 64; x++) {
        s16 X = (s ? x : x - 64) * 2 + 1, Y = y * 2 - 127; s32 r = (s32)X * X + (s32)Y * Y; u16 c = 0; if (r < 128L * 128 && r > 118L * 118) c = r > 125L * 125 || r < 120L * 120 ? 1 : X + Y < -60 ? 3 : 2; else if (r < 106L * 106 && r > 100L * 100 && X < 0 && Y < 0 && X - Y < 50 && Y - X < 50) c = 3;
        u32 b = 0x80000000u >> (x & 31); if (c & 1) z[x >> 5] |= b; if (c & 2) z[2 + (x >> 5)] |= b; } } z[0] = z[1] = z[2] = z[3] = 0; z = (u32 *)ring[0][s]; u32 *y = (u32 *)ring[1][s]; for (u16 i = 0; i < 4 * 130; i++) *y++ = *z++; }
}
static u16 *draw_xray(u16 t, u16 k) {
    u16 *l = l_xray[k];
    if (t < 2) CUST(DMACON) = 0x8400;                         // here the blitter goes first: its disc takes most of a field
    { static u8 had[2] = { 64, 64 }; u16 f = level_of(t, 768, 8, 24); if (had[k] != f) { had[k] = f; fade(l, pal_xray, f, t < 100 ? 0 : 255); } }
    s16 x = 160 + mulq(SIN(t * 6), 84), y = 116 + mulq(SIN(t * 9 + 100), 62);      // centre of the lens, in lores pixels
    s16 left = x * 2 - 128 - 16, top = y - LH / 2, skip = 0, h = LH; if (top < 0) { skip = -top; h += top; top = 0; } if (top + h > LINES) h = LINES - top;
    if (left < 0) left = 0; if (left > 640 - 16 * LW) left = 640 - 16 * LW; u16 *m = mask + skip * 4 * LW; u32 at = top * 320L + (left >> 4) * 2;
    bq_wait(); CUST(BLTCON0) = 0x0788; CUST(BLTCON1) = (left & 15) << 12; CUSTL(BLTAFWM) = 0xffffffff; CUST(BLTADAT) = 0xffff; CUST(BLTBMOD) = 0; CUST(BLTCMOD) = CUST(BLTDMOD) = 80 - LW * 2;
    CUSTL(BLTBPT) = (u32)m; CUSTL(BLTCPT) = (u32)(inside + at); CUSTL(BLTDPT) = (u32)(lens[k] + at); CUST(0x05c) = h * 4; CUST(0x05e) = LW;
    for (u16 i = 0; i < 4; i++) { aim(l, i * 2, shell + i * P4 - 8); aim(l, i * 2 + 1, lens[k] + i * 80 - 8); }
    for (u16 s = 0; s < 2; s++) { u16 *r = (u16 *)ring[k][s], hx = 0x80 + x + (s ? 0 : -64), vy = TOP + y - 64, ve = vy + 128; r[0] = vy << 8 | hx >> 1; r[4] = (u16)(ve << 8) | (vy > 255) << 2 | (ve > 255) << 1 | (hx & 1); }
    return l;
}
// ---- light through water: a floor of 16 colours, and two nets of light with 4 levels each, moving against each other
static u16 *l_water[2], *lines_w[2];
FAST_ static u16 *draw_water(u16 t, u16 k) {
    u16 *l = l_water[k], *z = lines_w[k]; if (t < 2) CUST(DMACON) = 0x0400;
    for (u16 i = 0; i < 4; i++) aim(l, i * 2, pool + i * 88L * LINES);
    u16 v1 = t & 255, v2 = 255 - (t * 3 / 4 & 255); for (u16 i = 0; i < 2; i++) { aim(l, i * 4 + 1 - i * 2, ripple[0] + v1 * 96L + i * 49152L); aim(l, i * 2 + 5, ripple[1] + v2 * 96L + i * 49152L); }
    { static u8 had[2] = { 64, 64 }; u16 f = level_of(t, 768, 24, 12); if (had[k] != f) { had[k] = f; fade(l, pal_water, f, t < 100 ? 255 : 0); } }
    u16 a = t * 9, b = t * 6 + 300, c = t * 13; for (u16 y = 0; y < LINES; y++, z += 4, a += 14, b += 9, c += 37) { u16 d = 64 + (SIN(a) >> 10) + (SIN(c) >> 12), e = 64 + (SIN(b) >> 9); z[3] = shift_bits(d) | shift_bits(e) << 4; }
    return l;
}
#include "music.h"
#include "wolf.h"
#include "flat.h"
static void make_lists(void) {
    make_list(0); make_list(1); make_list(2);
    for (u16 k = 0; k < 2; k++) {
        q = l_xray[k]; head(0x00ff, 15); for (u16 i = 0; i < 2; i++) { l_xray[k][i * 4 + 1] = (u32)ring[k][i] >> 16; l_xray[k][i * 4 + 3] = (u32)ring[k][i]; } colours(pal_xray); pointers(); l_xray[k][HEAD + 15] = -8; l_xray[k][HEAD + 17] = 320 - 88; PUT(0xffff, 0xfffe);
        q = l_water[k]; head(0, 3); colours(pal_water); pointers(); l_water[k][HEAD + 17] = 8; lines_w[k] = q; for (u16 y = 0; y < LINES; y++) { PUT(((TOP - 1 + y) & 255) << 8 | 0xd1, 0xfffe); PUT(BPLCON1, 0); } PUT(0xffff, 0xfffe);
    }
}
static u16 *turner(u16 k, const u16 *p) { static const u16 *had[3] = { pal_turn, pal_turn, pal_turn }; if (had[k] != p) set_palette(list[k], had[k] = p); rotator(line_part[k], k); return list[k]; }
#define T_TURN 960
static u16 *draw_turn(u16 t, u16 k) {                        // down from the horizon, then turning, nearer and farther with the beat
    R.lamp = 0; if (t < 384) { R.ang = t + (SIN(t * 3) >> 6); R.zoom = 150; R.tilt = t < 192 ? 176 + (SIN(t * 5) >> 11) : t < 336 ? 176 - mulu16(t - 192, t - 192) * 176UL / 20736 : 0; R.u = t * 300; R.v = t * 200; }
    else { u16 s = t - 384; R.ang = 384 + (SIN(384 * 3) >> 6) + s * 3 + (SIN(s * 4) >> 5); R.tilt = 0; R.zoom = 150 + (SIN(s * 16 / 3) >> 7) + (SIN(s * 32 / 3) >> 10); R.u = 384 * 300 + s * 150; R.v = 384 * 200 + s * 90; }
    R.tilt = -R.tilt; lid(list[k], t); return turner(k, pal_turn);      // the far end is at the top, as in the maze
}
static u16 *draw_night(u16 t, u16 k) {
    R.lamp = 1; R.ang = t * 2 + (SIN(t * 3) >> 6); R.zoom = 150; R.tilt = 160 + (SIN(t * 4) >> 10); R.u = t * 300; R.v = t * 200; R.lx = 160 + mulq(SIN(t * 7), 55); R.ly = 116 + mulq(COS(t * 9), 50); return turner(k, pal_night);
}

// ---- the show
typedef struct { u16 *(*draw)(u16 t, u16 k); u16 from; u8 bufs; } Scene;
enum { LOGO, SCARAB, XRAY, WATER, MAZE1, MAZE2, TURN, NIGHT, CREDITS, END };
static const Scene play[] = { { draw_logo, 0, 2 }, { draw_scarab, 8 * BAR, 2 }, { draw_xray, 16 * BAR, 2 }, { draw_water, 24 * BAR, 2 }, { draw_maze1, 32 * BAR, WBUFS }, { draw_maze2, 44 * BAR, FBUFS },
    { draw_turn, 62 * BAR, 3 }, { draw_night, 72 * BAR, 3 }, { draw_credits, 78 * BAR, 2 }, { 0, 86 * BAR + 24, 0 } };
static volatile u8 ready;                                    // scenes 0 .. ready - 1 may be drawn
void draw_job(void) {                                        // level 1: as far ahead as there are buffers
    static const Scene *s = play; while (running) {
        s16 g = drawn + 1; if (g <= (s16)clock50 && clock50) { dbg.skip += clock50 + 1 - g; g = clock50 + 1; }
        while (s->draw && g >= (s16)s[1].from) s++; if (!s->draw || g > (s16)clock50 + s->bufs - 1 || ready <= s - play) return;
        u16 t = g - s->from; dbg.scene = s - play; fifo[g & 15] = s->draw(t, t % s->bufs); drawn = g; Blit *p = &bq[bqin & 31]; p->con0 = 0; p->h = g; bq_go();
    }
}
void vbl_interrupt(void) {
    frame_count++; if (!running || clock50 == 86 * BAR + 23) return; s16 c = clock50 + 1; clock50 = c; static s16 shown = -1; s16 n = done; if (n < c) dbg.late++; else n = c;
    if (n > shown) { shown = n; CUSTL(0x084) = (u32)fifo[n & 15]; }      // late: the newest there is
    music(c); dbg.now = c; dbg.log[c >> 1 & 4095] = done - c; CUST(INTREQ) = 0x8004;
}
static struct { u8 *p, *e; } gap[2];                         // what is left before and behind the waves, which need whole 64 KB
static u8 *aligned(u32 n) { for (u16 i = 0; i < 2; i++) if (gap[i].p + n + 8 <= gap[i].e) { u8 *p = gap[i].p; gap[i].p += (n + 7) & ~7L; return p; }
    u8 *p = sys_alloc(n + 8, MEMF_CHIP | MEMF_CLEAR); if (!p) for (;;) CUST(0x180) = 0xf00; return (u8 *)(((u32)p + 7) & ~7L); }
static volatile u16 marks[24] = { 0x4d41, 0x524b }, nmarks = 2;                                // when what was done, for the plan
static void mark(void) { marks[nmarks++] = clock50; }
static void get(u16 f, u8 *to, u32 raw) { u32 n = load_size(f); u8 *p = (u8 *)((u32)(to + raw + 640 - n) & ~1L); load_file(f, p); lz_unpack(p, n, to); }      // packed data arrives behind its place, unpacking runs after it
// the light: only its left half is on the disk. Light 2p is the mirror image of 2p + 1, so bit 0 turns over where any higher bit is set
static void make_light(const u8 *q, u8 *to) {
    static u8 rev[256]; for (u16 i = 0; i < 256; i++) { u8 v = 0; for (u16 b = 0; b < 8; b++) if (i >> b & 1) v |= 128 >> b; rev[i] = v; }
    for (u16 y = 0; y < 464; y++, to += 160, q += 80) for (u16 x = 0; x < 80; x += 4) {
        u32 r[4]; for (u16 k = 0; k < 4; k++) { u32 w = *(u32 *)(q + x + k * 37120L); *(u32 *)(to + x + k * 74240L) = w; r[k] = (u32)rev[w & 255] << 24 | (u32)rev[w >> 8 & 255] << 16 | (u16)rev[w >> 16 & 255] << 8 | rev[w >> 24]; }
        r[0] ^= r[1] | r[2] | r[3]; for (u16 k = 0; k < 4; k++) *(u32 *)(to + 156 - x + k * 74240L) = r[k];
    }
}
static void until(u16 t) { while ((s16)(clock50 - t) < 0) { } }
#define A_SIZE (296960L + 1200)
#define PAGE_B (74240L + 640)                               // a page, and what unpacking needs behind it
#define B_SIZE (4 * PAGE_B)
#define MEM_FLAT (FBUFS * (WALLS + FLIST * 2L) + WALLS + 80)
#define MEM_SIZE (MEM_FLAT > RELIEF_SIZE ? MEM_FLAT : RELIEF_SIZE)     // the second and third maze, then the credits
void main(void) {
    waves = sys_alloc(655360L + 65535, MEMF_CHIP | MEMF_CLEAR); gap[0].p = (u8 *)(((u32)waves + 7) & ~7L); gap[1].e = waves + 655360L + 65535; waves = (u8 *)(((u32)waves + 65535) & ~65535L); gap[0].e = waves; gap[1].p = waves + 655360L; lights = waves + BANKS * 65536L;
    u8 *A = aligned(A_SIZE), *B = aligned(B_SIZE), *mem = aligned(MEM_SIZE); pcm[1] = aligned(RAW_SND1 + 700); pcm[0] = aligned(RAW_SND0 + 700);      // the largest first: free chip memory comes in pieces
    void *track = aligned(LOAD_TRACKBUF); nothing = (u16 *)aligned(64);
    for (u16 i = 0; i < 3; i++) list[i] = (u16 *)aligned(14800);
    for (u16 i = 0; i < 2; i++) { l_xray[i] = (u16 *)aligned(2500); l_water[i] = (u16 *)aligned(4400); ring[0][i] = aligned(16 * 131); ring[1][i] = aligned(16 * 131); } mask = (u16 *)aligned(LW * 8L * LH);      // later: ends
    dbg.lag = sys_avail(MEMF_CHIP) >> 10;
    sys_take(); *(void (**)(void))(sys_vbr + 0x64) = lev1; *(void (**)(void))(sys_vbr + 0x6c) = lev3; load_init(track, 0);
    static const u16 dark[] = { BPLCON0, 0x0201, COLOR(0), 0, 0xffff, 0xfffe, 0x1001, 0xfffe, 0x08a, 0 }; for (u16 i = 0; i < 10; i++) nothing[8 + i] = dark[i];      // ... and the list that always runs: from line 16 on the picture's own. A jump by the CPU could disturb a blit
    CUSTL(COP1LC) = (u32)(nothing + 8); CUST(COPJMP1) = 0; CUST(DMACON) = 0x83e0; 
#ifdef FROM                                                  // tests: start with maze 1 (32 * BAR), maze 2 (44 * BAR) or later
    make_lists(); make_flat(mem); make_waves(); drawn = done = FROM - 1; clock50 = FROM - 1; CUSTL(0x084) = (u32)(nothing + 8); CUSTL(COP1LC) = (u32)(nothing + 14); goto later;
#endif
    lamp_map = waves; get(FILE_LAMPMAP, A, RAW_LAMPMAP); make_light(A, lamp_map); get(FILE_TINTS, waves + 296960 + 150000, RAW_TINTS); relief_lists(waves + 296960 + 150000); get(FILE_SND0, pcm[0], RAW_SND0); carved[0] = waves + 296960; get(FILE_LOGO, carved[0], RAW_LOGO); more_tones(A, (const u8 *)"\1\2\3\5\6\7\12\16"); make_lists();
    CUSTL(0x084) = (u32)(nothing + 8); CUSTL(COP1LC) = (u32)(nothing + 14);
    while (raster_line() != 40) { }                          // a whole field for the first picture
    ready = SCARAB; drawn = done = -1; clock50 = 0xffff; running = 1; CUST(INTENA) = 0xc064; CUST(INTREQ) = 0x8004; mark();
    carved[1] = carved[0] + 75000; get(FILE_SND1, pcm[1], RAW_SND1); mark(); get(FILE_RELIEF, carved[1], RAW_RELIEF); ready = XRAY; mark();
    shell = B; inside = B + RAW_SHELL; lens[0] = inside + RAW_INSIDE; lens[1] = lens[0] + 74240; make_lens(); get(FILE_SHELL, shell, RAW_SHELL); get(FILE_INSIDE, inside, RAW_INSIDE);
    for (u32 *z = (u32 *)lens[0]; z < (u32 *)(lens[1] + 74240); ) *z++ = 0; ready = WATER; mark();
    until(8 * BAR); fewer_tones(); pool = A; ripple[0] = A + RAW_POOL; ripple[1] = ripple[0] + RAW_WAVES; get(FILE_POOL, pool, RAW_POOL); get(FILE_WAVES, ripple[0], RAW_WAVES); get(FILE_WAVES2, ripple[1], RAW_WAVES2); load_motor_off(); ready = MAZE1; mark();
    make_flat(mem); mark(); until(16 * BAR + 1); make_waves(); mark();      // the light map and the first two pictures are gone
#ifdef FROM
later:
#endif
    until(24 * BAR + 1); ready = MAZE1; for (u16 i = 0; i < WBUFS; i++) { vbuf[i] = B + i * (HALF + 1) * (u32)VROW; ubuf[i] = B + 56400 + i * 160; l_wolf[i] = (u16 *)(B + 57040 + i * 20000L); } ends = (void *)mask; make_wolf(); ready = NIGHT + 1; mark();
#ifdef FROM
    get(FILE_STONE, B, RAW_STONE); stone_data = (const u16 *)B; stone_there = 1; load_motor_off();
    running = 1; CUST(INTENA) = 0xc064; CUST(INTREQ) = 0x8004;
#endif
#ifdef FROM
    for (;;) { }
#endif
    for (u16 i = 0; i < 4; i++) carved[2 + i] = B + i * PAGE_B; until(32 * BAR + 1); get(FILE_STONE, carved[4], RAW_STONE); stone_data = (const u16 *)carved[4]; stone_there = 1; load_motor_off(); mark();      // the first maze needs only the first half of B
    until(44 * BAR + 1); lamp_map = A; get(FILE_LAMPMAP, carved[2], RAW_LAMPMAP); make_light(carved[2], A); get(FILE_TINTS, carved[2], RAW_TINTS); load_motor_off(); mark();
    until(62 * BAR + 1); for (u32 i = 0; i < RAW_TINTS / 4; i++) ((u32 *)mem)[i] = ((u32 *)carved[2])[i]; relief_lists(mem); get(FILE_CRED1, carved[2], RAW_CRED1); get(FILE_CRED2, carved[3], RAW_CRED2); get(FILE_CRED3, carved[4], RAW_CRED3); get(FILE_CRED4, carved[5], RAW_CRED4); load_motor_off(); ready = END; mark();
    until(78 * BAR + 3 * PAGE + 2); more_tones(carved[2], (const u8 *)"\1\2\3\6\12\16"); mark();      // the first pages are gone
    until(86 * BAR + 23); CUSTL(COP1LC) = (u32)(nothing + 8); for (;;) { }
}
