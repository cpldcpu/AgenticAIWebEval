// SLOWER: a trackmo for the Amiga 500. An eye, a galaxy in its pupil, an island in the galaxy, a glass on the island; then the zoom goes
// on into time until even light crawls, and everything runs backwards. The vertical blank shows, main() loads, unpacks and builds.
#include "hw.h"
#include "loader.h"
#include "files.h"
#include "zoom.h"
#include "show.h"
#define SCREEN 24120                    // three interleaved planes, 200 lines and one for dots that fall off the bottom
#define H0 140                          // the first mirrored line
#include "art.h"
#include "song.h"
static inline u16 divu16(u32 a, u16 b) { __asm__("divu.w %1,%0" : "+d"(a) : "dmi"(b)); return a; }
volatile u16 frame_count; static volatile u16 dbg[128];
static volatile u16 clock50, running, vrun, gone; static u8 *pcm;
enum { DARK, NOISE, ZOOM, GLASS };
static volatile u8 part;
#include "times.h"
#include "music.h"
#define WAITB while (CUST(DMACONR) & 0x4000) { }
static u16 *q;
#define PUT(r, v) (*q++ = (r), *q++ = (v))
void copy_longs(const void *src, void *dst, u32 n);
// ================================================================ the zoom
#define TOP 0x40
#define SB 54                           // bytes a line of a stored picture, and of one in between
#define BB 42
#define PL 5
#define SRCSIZE (SB * PL * 256L)
#define BASESIZE (BB * PL * 256L)
#define BASES 4
#define LINE 74                         // words a line in the Copper list
#define STEPS (SRCS * 5)
static u8 *block, *src[2], *base[BASES]; static volatile s16 srcof[2] = {-1, -1}, baseof[BASES] = {-1, -1, -1, -1};      // which picture is in which buffer
static u16 *list[2], kof[2], lidof[2]; static volatile u16 pos; static volatile s16 dir = 1;      // pos: steps * 256
static volatile u16 lid;                // how far the eye is open: 0 to 32
static u8 *letters; static u16 *nospr;
static u16 *patch;                      // a sprite, one pixel wide, in the place of the title's first letter: a closed line cannot be narrower than that
static void lids(u16 *l, u16 b) {
    u16 o = lid; if (o == lidof[b]) return; lidof[b] = o; u16 *z = patch + 2 + b * 404;
    u16 *p = l + 128 + 3; const u8 *h = half[o];         // the window's edges, on every line; closed: it opens behind its end
    for (u16 y = 0; y < 200; y++, p += LINE) { u16 w = *h; if (y & 1 && y < 199) { h++; w = w && *h ? (w + *h) >> 1 : 0; } *z = w ? 0 : 0xf000; z += 2; if (w) { p[0] = TOP << 8 | (0x81 + 160 - w); p[2] = ((TOP + 200) & 255) << 8 | (u8)(0x121 + w); } else { p[0] = TOP << 8 | 0xff; p[2] = ((TOP + 200) & 255) << 8; } }
}
static void titles(u16 *p, u16 b) {            // six letters come from below, one after the other, ever slower
    static const u8 way[64] = TITLEWAY; s16 t = clock50 - T_TITLE;
    for (u16 i = 0; i < 8; i++, p += 4) {
        const u16 *s = !i && (t < 0 || t > T_CLOSE - 99 - T_TITLE) ? patch + b * 404 : nospr; s16 k = t - i * 12, y = TITLEY;
        if (i < 6 && k >= 0 && t < T_TITLEOUT - T_TITLE + 70) {
            u16 *w = (u16 *)(letters + i * (TH * 4 + 8)); s = w;
            if (k < 128) y += way[k >> 1]; s16 o = t - (T_TITLEOUT - T_TITLE) - i * 4; if (o > 0) y += mulu16(o, o) >> 3;
            if (y > 245 + 24) s = nospr; else { u16 x = 0x81 + 160 - 6 * 13 + i * 27, e = y + TH; w[0] = y << 8 | x >> 1; w[1] = (u16)(e << 8) | (y > 255 ? 4 : 0) | (e > 255 ? 2 : 0) | (x & 1); }
        }
        p[1] = (u32)s >> 16; p[3] = (u32)s;
    }
}
static void build(u16 *l) {
    q = l;
    for (u16 i = 0; i < PL; i++) { PUT(BPLPT(i), 0); PUT(BPLPT(i) + 2, 0); }
    PUT(DIWSTRT, TOP << 8 | 0x81); PUT(DIWSTOP, ((TOP + 200) & 255) << 8 | 0xc1); PUT(DDFSTRT, 0x30); PUT(DDFSTOP, 0xd0); PUT(BPLCON2, 0x24);
    for (u16 i = 0; i < 32; i++) PUT(COLOR(i), pal32[i]);
    for (u16 i = 0; i < 8; i++) { PUT(SPRPT(i), 0); PUT(SPRPT(i) + 2, 0); }
    PUT(BPLCON0, 0x5200);                               // 20 + 10 + 64 + 32 + 2 words
    for (u16 y = 0; y < 200; y++) {
        *q++ = (TOP + y) << 8 | 0x07; *q++ = 0xfffe; PUT(DIWSTRT, TOP << 8 | 0x81); PUT(DIWSTOP, ((TOP + 200) & 255) << 8 | 0xc1); PUT(BPLCON1, 0x88); PUT(BPL1MOD, 0); PUT(BPL2MOD, 0);
        *q++ = (TOP + y) << 8 | 0x41; *q++ = 0xfffe;
        for (u16 u = 0; u < 30; u++) PUT(BPLCON1, 0x88);
    }
    PUT(BPLCON0, 0x200); *q++ = 0xffff; *q++ = 0xfffe;
}
#define HEAD 128
static void column(u16 *p, u16 v) { WAITB; CUST(BLTADAT) = v; CUSTL(BLTDPT) = (u32)p; CUST(BLTSIZE) = 200 << 6 | 1; }
void moduli(u16 *p, u32 at, u32 step, u32 mods);
static void show(void) {
    static u16 b; u16 p = pos, j = p >> 8, f = (p & 255) >> 3, i = divu16(j, 5), m = 4 - (j - i * 5), w = m * SUB + f;
    const u8 *s; u16 stride;
    if (!m) { s = srcof[0] == i ? src[0] : srcof[1] == i ? src[1] : 0; stride = SB; if (s) s += 6; } else { s = 0; for (u16 n = 0; n < BASES; n++) if (baseof[n] == j) s = base[n]; stride = BB; }
    if (!s) { dbg[18]++; return; }                       // not ready: the last picture stays
    u16 *l = list[b]; lids(l, b); titles(l + 94, b); u16 k = lose[f], ko = kof[b];
    if (k != ko) {
        const u8 *a = slots[k], *o = slots[ko & 15]; u16 all = ko > 15;
        WAITB; CUST(BLTCON0) = 0x01f0; CUST(BLTCON1) = 0; CUST(BLTAFWM) = 0xffff; CUST(BLTALWM) = 0xffff; CUST(BLTDMOD) = LINE * 2 - 2;
        if (all || first[k] != first[ko]) column(l + HEAD + 7, first[k] * 17);
        for (u16 u = 0; u < 30; u++) if (all || a[u] != o[u]) column(l + HEAD + 15 + u * 2, a[u] * 17);
        kof[b] = k;
    }
    u32 z = vz[w], at = (128L << 16) - ((z >> 2) * 50 << 3) + 32768; u16 r = at >> 16;       // the top line; 100 lines above the middle
    s += mulu16(r, stride * PL);
    u16 *d = l; for (u16 n = 0; n < PL; n++, s += stride, d += 4) { d[1] = (u32)s >> 16; d[3] = (u32)s; }
    u16 gap = stride * (PL - 1) + stride - 42; moduli(l + HEAD + 9, at << 16, (z - 65536) << 16, (u32)(gap + stride * PL) << 16 | gap);
    CUSTL(COP1LC) = (u32)l; b ^= 1;
    WAITB;
}
static void strips(const u8 *s, u8 *d, u16 m) {          // stored picture -> R^m narrower
    const Piece *p = pieces[m]; u16 n = rows[m], top = (256 - n) >> 1; u16 h = mulu16(n, PL) >> 1; u32 so = mulu16(top, SB * PL), dd = mulu16(top, BB * PL);
    for (u16 c = npieces[m]; c--; p++) {
        u8 down = p->con1 & 2; u32 a = so + p->src * 2, e = dd + p->dst * 2;
        if (down) { a += mulu16(h * 2 - 1, SB); e += mulu16(h * 2 - 1, BB); }
        WAITB; CUST(INTENA) = 0x4000;                    // the vertical blank uses the blitter too
        WAITB; CUST(BLTCON0) = p->con0; CUST(BLTCON1) = p->con1; CUST(BLTAFWM) = p->mask; CUST(BLTALWM) = p->mask;
        CUST(BLTAMOD) = SB - 2; CUST(BLTCMOD) = BB - 2; CUST(BLTDMOD) = BB - 2; CUSTL(BLTAPT) = (u32)(s + a); CUSTL(BLTCPT) = (u32)(d + e); CUSTL(BLTDPT) = (u32)(d + e); CUST(BLTSIZE) = h << 6 | 1;
        u32 a2 = mulu16(h, SB), e2 = mulu16(h, BB); if (down) a -= a2, e -= e2; else a += a2, e += e2;
        CUST(INTENA) = 0xc000;
        WAITB; CUST(INTENA) = 0x4000;
        WAITB; CUST(BLTCON0) = p->con0; CUST(BLTCON1) = p->con1; CUST(BLTAFWM) = p->mask; CUST(BLTALWM) = p->mask;
        CUST(BLTAMOD) = SB - 2; CUST(BLTCMOD) = BB - 2; CUST(BLTDMOD) = BB - 2; CUSTL(BLTAPT) = (u32)(s + a); CUSTL(BLTCPT) = (u32)(d + e); CUSTL(BLTDPT) = (u32)(d + e); CUST(BLTSIZE) = h << 6 | 1;
        CUST(INTENA) = 0xc000;
    }
    WAITB;
}
const u8 *unpic(const u8 *src, u8 *dst, u32 columns);
// A packed picture lies in one piece or in several, wherever there is room: how much is free, and where, depends on the Kickstart.
// A piece repeats the last two sectors of the one before it, and a column is shorter than that: so every column is whole in one of them.
typedef struct { u8 *at; u16 from, n; } Part;            // sectors of the file
#define PARTS 6
#define COLS (27 * PL)
static Part parts[SRCS + 1][PARTS];                      // the last one: more room for 0 and 1 on the way back
static void unpack(u16 i, u8 *dst) {
    const Part *p = parts[i]; const u8 *s = p->at, *edge = s + ((u32)p->n << 9) - 1024;
    for (u16 c = 0; c < COLS; c++, dst += 2) {
        if (s >= edge && p < parts[i] + PARTS - 1 && p[1].n) { s = p[1].at + (s - edge); p++; edge = p->at + ((u32)p->n << 9) - 1024; }
        s = unpic(s, dst, 1);
    }
}
#define SECTORS(f) ((load_size(f) + 511) >> 9)
static u16 have(s16 i, s16 keep) {                       // stored picture i in chip RAM
    if (srcof[0] == i) return 0; if (srcof[1] == i) return 1;
    u16 b = srcof[0] == keep ? 1 : 0; srcof[b] = -1; { u16 t0 = frame_count; unpack(i, src[b]); t0 = frame_count - t0; if (t0 > dbg[30]) dbg[30] = t0; } srcof[b] = i; return b;
}
static u16 base_keep;                   // the first buffers that are not free yet
static u16 make(s16 j, s16 shown) {                      // the picture for step j; 1: something was done
    if (j < 0 || j >= STEPS) return 0;
    s16 i = divu16(j, 5), m = 4 - (j - i * 5), si = divu16(shown, 5);
    if (!m) { if (srcof[0] == i || srcof[1] == i) return 0; have(i, si); return 1; }
    u16 b = 0, n; s16 far = -1;
    for (n = 0; n < BASES; n++) if (baseof[n] == j) return 0;
    for (n = base_keep; n < BASES; n++) {                // over the one that will be needed last
        s16 d = baseof[n]; if (d < 0) { b = n; break; }
        if (d == shown || d == shown - dir) continue;
        d = (d - shown) * dir; if (d < 0) d = 40 - d; if (d > far) { far = d; b = n; }
    }
    u16 t0 = frame_count, c = have(i, si); baseof[b] = -1; strips(src[c], base[b], m); baseof[b] = j;
    (void)t0; return 1;
}
// ================================================================ the glass
const u8 *vec_step(const u8 *s, u16 *pal);
void vec_reset(void), vec_lines(u8 *screen), vec_clear(void *dst, u32 modulo, u32 bltsize), vec_fill(void *last, u32 modulo, u32 bltsize), lev1(void);
const u8 *drops(const u8 *s, u8 *plane, u32 *state, const u16 *rows, const u32 *table, u32 n);
#define ROWS 143                        // the last one, never shown, takes the drops that are out of sight
#define SRING (9 * 5632L)
#define SPARE 2048
static u8 *check, *ring, *dplane; static u32 *state, change[256]; static u16 rowat[256];
#undef TOP
#define TOP 0x40
// ---- the show: a stream of pictures from the disk
static volatile u32 loaded, eaten;      // bytes since the start of the stream
typedef struct { u8 *screen; u16 *list, *pal, *mirror, *lines; u16 scene, hold; u16 y0, y1, w0, w1; } Buf;
static Buf buf[3];
static volatile u16 drawn, onscreen, next, finished;     // pictures drawn; the one displayed now; the one the Copper is told
#define LEFT 0x3f                       // where colour 0 turns from the border's black to the background and back
#define RIGHT 0xdd
static u16 scene, hold, pal[16];
static u16 headcopy[8 + 800 + 16];

static void copper(Buf *b) {            // the list of a scene: worked out for one screen, copied for the others
    static Buf *model; static u16 made, size;
    if (made == scene) {
        copy_longs(model->list, b->list, size); q = b->list; const u8 *s = b->screen + 120;
        for (u16 i = 0; i < 3; i++, s += 40) { PUT(BPLPT(i), (u32)s >> 16); PUT(BPLPT(i) + 2, (u32)s); }
        { const u8 *z = dplane + (b - buf) * 40 + 120; q[4] = BPLPT(4); q[5] = (u32)z >> 16; q[6] = BPLPT(4) + 2; q[7] = (u32)z; }
        b->pal = b->list + (model->pal - model->list); b->mirror = model->mirror ? b->list + (model->mirror - model->list) : 0; return;
    }
    made = scene; model = b;
    const u16 *h = headcopy + 2; u16 mode = headcopy[0] & 255, water = headcopy[1] >> 8;
    q = b->list; const u8 *s = b->screen + 120;
    for (u16 i = 0; i < 3; i++, s += 40) { PUT(BPLPT(i), (u32)s >> 16); PUT(BPLPT(i) + 2, (u32)s); }
    PUT(BPLPT(3), (u32)check >> 16); PUT(BPLPT(3) + 2, (u32)check);
    { const u8 *z = dplane + (b - buf) * 40 + 120; PUT(BPLPT(4), (u32)z >> 16); PUT(BPLPT(4) + 2, (u32)z); } for (u16 i = 16; i < 32; i++) PUT(COLOR(i), i == 23 || i == 31 ? 0xfcd : i & 8 ? 0xf46 : 0xe35);
    PUT(DIWSTRT, TOP << 8 | 0x84); PUT(DIWSTOP, ((TOP + 200) & 255) << 8 | 0xbc); PUT(DDFSTRT, 0x38); PUT(DDFSTOP, 0xd0); PUT(BPL1MOD, 80); PUT(BPL2MOD, 80);
    PUT(BPLCON0, 0x5200); PUT(BPLCON1, 0); PUT(BPLCON2, 0); PUT(COLOR(0), 0);
    b->pal = q; for (u16 i = 1; i < 16; i++) if (i != 8) PUT(COLOR(i), 0);
    PUT(COLOR(8), h[1]); if (mode & 1) { PUT(COLOR(1), h[2]); PUT(COLOR(9), h[3]); }
    b->mirror = 0;
    for (u16 y = 0; y < 200; y++) {
        u16 v = (u8)(y + TOP) << 8;
        *q++ = v | LEFT; *q++ = 0xfffe; PUT(COLOR(0), h[0]); h += 4;
        if (water && y + 1 == water) { PUT(BPL1MOD, -160); PUT(BPL2MOD, -160); }
        *q++ = v | RIGHT; *q++ = 0xfffe; PUT(COLOR(0), 0);
                PUT(COLOR(8), y < 199 ? h[1] : 0);
        if (mode & 1 && y < 199) { PUT(COLOR(1), h[2]); PUT(COLOR(9), h[3]); }
        if (water && y + 1 == water) { const u16 *m = headcopy + 802; for (u16 i = 1; i < 8; i++) PUT(COLOR(i), m[i]); }
        if (water && y == water) { const u16 *m = headcopy + 802; for (u16 i = 1; i < 8; i++) PUT(COLOR(i + 8), m[i + 8]); }
        if (water && y == water + 1) { PUT(COLOR(16), 0x724); PUT(COLOR(24), 0x823); }
    }
    PUT(BPLCON0, 0x200); *q++ = 0xffff; *q++ = 0xfffe; size = (((u16)(q - b->list) + 15) >> 4) * 8;
}
void draw_job(void) {
    static Buf *b; static u16 last; static u32 tot[16];
    if (!vrun) return;
    while ((s16)(drawn - onscreen) < 2 && !finished) {
        u16 t0 = now(); u32 have = loaded - eaten;
        if (have < 2) { return; }
        u32 at = eaten; while (at >= SRING) at -= SRING;
        const u8 *s = ring + at; u16 n = *(const u16 *)s;
        if (!n) { finished = 1; return; }
        if (have < n) return;                       // the disk was too slow; the vertical blank will count it
        if (s[2]) {                                 // a new scene
            for (u16 i = 0; i < 818; i++) headcopy[i] = ((const u16 *)s)[i + 2];
            hold = headcopy[0] >> 8; scene++; vec_reset(); eaten += n; continue;
        }
        b = &buf[last]; if (++last == 3) last = 0;
        u16 w = b->w1 - b->w0 + 1, i;
        if (b->y1 >= b->y0) vec_clear(b->screen + mulu16(b->y0, 120) + b->w0 * 2, 40 - w * 2, (mulu16(b->y1 - b->y0 + 1, 3) << 6) | w);
        const u8 *tail = s + ((const u16 *)s)[2]; s += 6; b->y0 = s[0]; b->y1 = s[1]; b->w0 = s[2]; b->w1 = s[3]; w = b->w1 - b->w0 + 1;
        vec_step(s + 4, pal);
        wait_blit(); CUSTL(BLTCON0) = 0x01000000; CUST(BLTDMOD) = 80; CUSTL(BLTDPT) = (u32)(dplane + (b - buf) * 40); CUST(BLTSIZE) = (ROWS - 1) << 6 | 20;
        if (b->scene != scene) { b->scene = scene; copper(b); }
        u16 *p = b->pal + 1; for (i = 1; i < 16; i++) if (i != 8) { *p = pal[i]; p += 2; }
        vec_lines(b->screen);
        if (b->y1 >= b->y0) vec_fill(b->screen + mulu16(b->y1, 120) + 80 + b->w1 * 2, 40 - w * 2, (mulu16(b->y1 - b->y0 + 1, 3) << 6) | w);
        drops(tail, dplane + (b - buf) * 40, state, rowat, change, DROPS);
        wait_blit();
        b->hold = hold; eaten += n; drawn++;
        u16 used = t0 - now(), k = 32 + scene * 4;
        if (k < 80) { if (dbg[k] < used) { dbg[k] = used; dbg[k + 1] = drawn; } dbg[k + 2]++; tot[scene] += used >> 4; dbg[k + 3] = tot[scene] / dbg[k + 2]; }
    }
}

static void glass_init(void) {          // in the buffers of the zoom, whose last picture is shown from a stored one
    for (u16 b = 0; b < BASES; b++) baseof[b] = -1;
    buf[0].screen = base[0]; buf[1].screen = base[0] + SCREEN; buf[2].screen = base[1]; check = base[1] + SCREEN; dplane = base[2] + 21000; ring = base[3]; state = (u32 *)(base[2] + BASESIZE - DROPS * 8);
    for (u16 b = 0; b < 3; b++) { buf[b].list = (u16 *)(base[2] + b * 7000); buf[b].y0 = 1; buf[b].y1 = 0; }
    for (u16 b = 0; b < 3; b++) { u32 *p = (u32 *)base[b]; for (u16 i = 0; i < BASESIZE / 16; i++) { *p++ = 0; *p++ = 0; *p++ = 0; *p++ = 0; } }
    for (u16 y = 0; y < 200; y++) for (u16 i = 0; i < 20; i++) ((u16 *)check)[mulu16(y, 60) + i] = y & 1 ? 0xaaaa : 0x5555;
    for (u16 y = 0; y < 256; y++) rowat[y] = mulu16(y < 142 ? y : 142, 120);
    for (s16 a = -7; a < 8; a++) for (s16 c = -7; c < 8; c++) change[(a + 8) << 4 | (c + 8)] = ((s32)c << 16) + a;
}
// ---- time stands still: no picture changes any more, only a front of light comes down through them, line by line
static u16 *lighthead, *lightat[200], ltab[9][16], lmir[9][16]; static u8 shown[200]; static Buf *still; static volatile u8 lightready;
static u16 shade(u16 c, s16 l) {        // l: 0 dark .. 3 as before .. 8 glaring
    static const u8 mul[9] = {4, 7, 11, 16, 17, 18, 19, 20, 21}, add[9] = {0, 0, 0, 0, 1, 2, 3, 5, 7}; u16 o = 0;
    for (u16 s = 0; s < 12; s += 4) { u16 v = c >> s & 15; v = (mulu16(v, mul[l]) >> 4) + add[l]; if (s == 0 && l > 3) v -= (l - 3) >> 1; o |= (v > 15 ? 15 : v) << s; }
    return o;
}
static void lightlist(void) {           // the frozen picture's list again, with every colour on every other line
    Buf *b = still; const u16 *h = headcopy + 2; q = (u16 *)(base[2] + 21000 + ROWS * 120L); u16 slot = b - buf;
    const u8 *s = b->screen + 120, *z = dplane + slot * 40 + 120;
    for (u16 i = 0; i < 3; i++, s += 40) { PUT(BPLPT(i), (u32)s >> 16); PUT(BPLPT(i) + 2, (u32)s); }
    PUT(BPLPT(3), (u32)check >> 16); PUT(BPLPT(3) + 2, (u32)check); PUT(BPLPT(4), (u32)z >> 16); PUT(BPLPT(4) + 2, (u32)z);
    for (u16 i = 16; i < 32; i++) PUT(COLOR(i), i == 23 || i == 31 ? 0xfcd : i & 8 ? 0xf46 : 0xe35);
    PUT(DIWSTRT, TOP << 8 | 0x84); PUT(DIWSTOP, ((TOP + 200) & 255) << 8 | 0xbc); PUT(DDFSTRT, 0x38); PUT(DDFSTOP, 0xd0); PUT(BPLCON0, 0x5200); PUT(BPLCON1, 0); PUT(BPLCON2, 0);
    PUT(BPL1MOD, 80); PUT(BPL2MOD, 80); PUT(COLOR(0), 0); lighthead = q + 1; for (u16 i = 1; i < 16; i++) PUT(COLOR(i), i == 8 ? h[1] : pal[i]);
    for (u16 y = 0; y < 200; y++) {
        u16 v = (u8)(y + TOP) << 8; const u16 *c = h + y * 4; lightat[y] = q; shown[y] = 3;
        *q++ = v | LEFT; *q++ = 0xfffe; PUT(COLOR(0), c[0]); if (y + 1 == H0) { PUT(BPL1MOD, -160); PUT(BPL2MOD, -160); }
        *q++ = v | RIGHT; *q++ = 0xfffe; PUT(COLOR(0), 0); PUT(COLOR(8), y < 199 ? c[5] : 0);
        const u16 *m = y + 1 >= H0 ? headcopy + 802 : pal; u16 o = y & 1 ? 9 : 1; for (u16 i = 0; i < 7; i++) PUT(COLOR(o + i), m[o + i]);
        if (y == H0 + 1) { PUT(COLOR(16), 0x724); PUT(COLOR(24), 0x823); }
    }
    PUT(BPLCON0, 0x200); *q++ = 0xffff; *q++ = 0xfffe;
    for (u16 l = 0; l < 9; l++) for (u16 i = 0; i < 16; i++) { ltab[l][i] = shade(pal[i], l); lmir[l][i] = shade(headcopy[802 + i], l); }
    lightready = 1;
}
static void lightline(u16 y, u16 l) {
    if (shown[y] == l) return; shown[y] = l; if (!y) for (u16 i = 1; i < 16; i++) lighthead[i * 2 - 2] = i == 8 ? shade(headcopy[3], l) : ltab[l][i];
    u16 *p = lightat[y] + 3; const u16 *c = headcopy + 2 + y * 4;
    *p = shade(c[0], l); p += y + 1 == H0 ? 8 : 4; p += 0; p[2] = y < 199 ? shade(c[5], l) : 0;
    const u16 *m = (y + 1 >= H0 ? lmir[l] : ltab[l]) + (y & 1 ? 9 : 1); p += 4; for (u16 i = 0; i < 7; i++, p += 2) *p = *m++;
}
static void light(u16 t) {              // t: fields since the stop
    static u16 told; if (!lightready) return; if (!told) { told = 1; CUSTL(COP1LC) = (u32)(base[2] + 21000 + ROWS * 120L); }
    static const u8 rev[16] = {0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15};
    if (t < 64) { u16 l = 3 - (t >> 4); if (l < 4) for (u16 y = rev[t & 15]; y < 200; y += 16) lightline(y, l > 0 ? l - 1 : 0); return; }
    // the front: 140 lines above the table, and its mirror picture. Dark before it, glaring at it, a long tail
static const u8 tail[4][64] = {{1,2,4,6,8,8,8,7,7,7,7,7,7,7,6,6,6,6,6,6,6,6,6,5,5,5,5,5,5,5,5,5,5,4,4,4,4,4,4,4,4,4,4,4,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3},{1,2,4,6,8,8,8,8,8,8,7,7,7,7,7,7,7,7,7,6,6,6,6,6,6,6,6,6,5,5,5,5,5,5,5,5,5,5,4,4,4,4,4,4,4,4,4,4,4,4,4,3,3,3,3,3,3,3,3,3,3,3,3,3},{1,2,4,6,8,8,8,8,7,7,7,7,7,7,7,7,6,6,6,6,6,6,6,6,6,5,5,5,5,5,5,5,5,5,5,4,4,4,4,4,4,4,4,4,4,4,4,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3},{1,2,4,6,8,8,8,8,8,8,8,8,7,7,7,7,7,7,7,7,7,6,6,6,6,6,6,6,6,6,5,5,5,5,5,5,5,5,5,5,5,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,3,3,3,3,3,3,3,3}};
    s16 f = (s16)(t - 64) * 5 >> 3;
    for (s16 d = 0; d < 68; d++) { s16 y = f - d; if (y < 0 || y >= H0) continue; u16 l = d < 64 ? tail[y & 3][d] : 3; lightline(y, l); y = 2 * H0 - 1 - y; if (y < 200) lightline(y, l); }
}
// ================================================================ noise: a logo that only motion shows
static u8 *noise, *nmask, *nscr[2], *lplanes; static u16 *nlist[2], *npal[2]; static volatile u8 npage, nlogo; static volatile u16 nstart;
static u32 seed = 0x2545f491;
static u16 rnd(void) { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return seed; }
static void noise_init(void) {          // noise repeats after 256 lines, so that it can run for ever
    noise = base[0]; lplanes = base[0] + 18400; nmask = base[1]; nscr[0] = base[1] + 8000; nscr[1] = base[1] + 16000;
    static const u8 wide[16] = {0, 3, 12, 15, 48, 51, 60, 63, 192, 195, 204, 207, 240, 243, 252, 255};
    for (u16 y = 0; y < 456; y += 2) { u8 *p = noise + mulu16(y, 40); if (y < 256) { for (u16 i = 0; i < 40; i += 4) { u16 r = rnd(); p[i] = p[i + 40] = wide[r & 15]; p[i + 1] = p[i + 41] = wide[r >> 4 & 15]; p[i + 2] = p[i + 42] = wide[r >> 8 & 15]; p[i + 3] = p[i + 43] = wide[r >> 12]; } } else for (u16 i = 0; i < 80; i++) p[i] = p[i - 256 * 40]; }
}
static void noise_lists(void) {
    for (u16 b = 0; b < 2; b++) {
        q = nlist[b] = (u16 *)(base[1] + 24000 + b * 4000);
        for (u16 i = 0; i < 4; i++) { u32 s = (u32)lplanes + mulu16(i, 8000); PUT(BPLPT(i), s >> 16); PUT(BPLPT(i) + 2, s); }
        PUT(BPLPT(4), (u32)nscr[b] >> 16); PUT(BPLPT(4) + 2, (u32)nscr[b]);
        for (u16 i = 0; i < 8; i++) { PUT(SPRPT(i), (u32)nospr >> 16); PUT(SPRPT(i) + 2, (u32)nospr); }
        PUT(DIWSTRT, TOP << 8 | 0x81); PUT(DIWSTOP, ((TOP + 200) & 255) << 8 | 0xc1); PUT(DDFSTRT, 0x38); PUT(DDFSTOP, 0xd0); PUT(BPL1MOD, 0); PUT(BPL2MOD, 0); PUT(BPLCON1, 0); PUT(BPLCON2, 0);
        npal[b] = q + 1; for (u16 i = 0; i < 32; i++) PUT(COLOR(i), 0); PUT(BPLCON0, 0x5200);
        *q++ = 0xffff; *q++ = 0xfffe;
    }
}
static u16 mix(u16 a, u16 b, u16 k) {   // k: 0..16
    u16 o = 0; for (u16 s = 0; s < 12; s += 4) { s16 x = a >> s & 15, y = b >> s & 15; o |= (u16)((mulu16(x, 16 - k) + mulu16(y, k) + 8) >> 4) << s; } return o;
}
static void noise_show(u16 bright, u16 glow, u16 frozen, u16 blank) { // bright 0..16, glow 0..16; blank: no letters in the noise
    static u16 b, t; if (!frozen) t++; u16 up = t & 255, down = 255 - up;
    WAITB; CUSTL(BLTCON0) = blank ? 0x09f00000 : 0x0fca0000; CUST(BLTAFWM) = 0xffff; CUST(BLTALWM) = 0xffff; CUST(BLTAMOD) = 0; CUST(BLTBMOD) = 0; CUST(BLTCMOD) = 0; CUST(BLTDMOD) = 0;
    CUSTL(BLTAPT) = (u32)(blank ? noise + mulu16(down, 40) : nmask); CUSTL(BLTBPT) = (u32)(noise + mulu16(up, 40)); CUSTL(BLTCPT) = (u32)(noise + mulu16(down, 40)); CUSTL(BLTDPT) = (u32)nscr[b]; CUST(BLTSIZE) = 200 << 6 | 20;
    u16 c = mix(0, NOISECOL, bright), bg = 0, *p = npal[b];
    for (u16 i = 0; i < 32; i++, p += 2) { u16 v = i & 16 ? c : bg; if (i & 15 && glow) v = mix(v, nlogo ? logopal[i & 15] : 0xfeb, glow); *p = v; }
    CUSTL(COP1LC) = (u32)nlist[b]; b ^= 1;
}
// ================================================================ the show, field by field
static s16 ramp(s16 t, s16 a, s16 n) { t -= a; return t < 0 ? 0 : t >= n ? 16 : divu16(mulu16(t, 16), n); }     // 0..16
static void flash(u16 k) { (void)k; }
void vbl_interrupt(void) {
    static u16 due, slot, held, zt; frame_count++; if (!running) return;
    u16 t = clock50, t0 = now(); if (t >= T_END) { CUST(DMACON) = 0x000f; CUST(COLOR(0)) = 0; return; }
    clock50 = t + 1; music(t); dbg[19] = t;
    { static u8 was; if (part != was) { was = part; CUST(DMACON) = part == ZOOM ? 0x8020 : 0x0020; if (part != ZOOM) for (u16 i = 0; i < 8; i++) CUST(0x144 + i * 8) = CUST(0x146 + i * 8) = 0; } }     // sprites only over the zoom: nobody sets their pointers elsewhere
    if (vrun && t == T_FLASH) { part = GLASS; gone = 1; if (!drawn) dbg[18]++; }
    if (vrun && t == T_GLASSEND) { if (!finished) dbg[18]++; vrun = 0; dir = -1; part = ZOOM; }
    if (part == NOISE) {
        if (t < T_OPEN) {
            noise_show(ramp(t, 0, 50) - ramp(t, T_OPEN - 40, 38), ramp(t, T_GLOW, 60) - ramp(t, T_OPEN - 60, 40), t >= T_STOP1 && t < T_GO1, t < T_LOGO);
        } else {
            u16 u = t - T_CREDITS, g = u / PAGELEN, v = u - mulu16(g, PAGELEN); if (npage != g) v = 0;
            noise_show(t < T_CREDITS ? 0 : ramp(u, 0, 40) - ramp(t, T_END - 60, 50), ramp(v, 60, 30) - ramp(v, PAGELEN - 40, 34), 0, npage != g || v < 4 || v > PAGELEN - 5);
        }
    } else if (part == ZOOM) {
        // where the zoom is: a slow drift with the eye open, then the dive; at the end the same backwards
        s16 v = 0; u16 last = STEPS * 256 - 1;
        if (dir > 0) { if (t >= T_DIVE) v = t - T_DIVE < 56 ? 1 + ((t - T_DIVE) >> 2) : 14; else if (t >= T_OPEN && pos < 480) v = t & 1; }
        else if (t >= T_BACK) { u16 u = t - T_BACK; v = u < 56 ? u >> 2 : 14; if (pos < 480 + 512) { v = ((s16)(pos - 480) >> 5) + 1; if (v < 1) v = t & 1; } }
        if (dir > 0) { u16 left = last - pos; if (left < 512 && v > (s16)(left >> 5) + 1) v = (left >> 5) + 1; pos = left < (u16)v ? last : pos + v; } else pos = pos < (u16)v ? 0 : pos - v;
        u16 o = 32; if (t < T_OPEN + 60) o = t < T_OPEN ? 0 : divu16(mulu16(t - T_OPEN, 32), 60); else if (t >= T_BLINK && t < T_BLINK + 20) { s16 k = t - T_BLINK - 10; o = (k < 0 ? -k : k) * 3 + 2; if (o > 32) o = 32; }
        else if (t >= T_CLOSE) { s16 k = 32 - divu16(mulu16(t - T_CLOSE, 32), 80); o = k < 0 ? 0 : k; }
        lid = o; show();
        if (t >= T_FLASH - 6 && dir > 0) { u16 k = t - (T_FLASH - 6), *l = list[0] + 31; for (u16 b = 0; b < 2; b++, l = list[1] + 31) for (u16 i = 1; i < 32; i++) l[i * 2] = mix(pal32[i], 0xfff, k * 3 > 16 ? 16 : k * 3); }
        if (dir < 0 && t < T_GLASSEND + 20) { u16 k = divu16(mulu16(T_GLASSEND + 20 - t, 16), 20), *l = list[0] + 31; for (u16 b = 0; b < 2; b++, l = list[1] + 31) for (u16 i = 1; i < 32; i++) l[i * 2] = mix(pal32[i], 0xfff, k); }
    } else if (part == GLASS && vrun) {
        onscreen = next; if (!due) due = t;
        if (t >= T_FREEZE && t < T_THAW) { if (next == STILLAT) { if (!held) held = t; light(t - held); } }
        if (t >= T_THAW && held) { held = 0; due = t; }
        if (t >= due && !(next >= STILLAT && t < T_THAW)) {
            if (drawn > next) { CUSTL(COP1LC) = (u32)buf[slot].list; still = &buf[slot]; due += buf[slot].hold; if (++slot == 3) slot = 0; next++; }
            else if (!finished) { dbg[18]++; dbg[25]++; }
        }
        CUST(INTREQ) = 0x8004;
    }
    u16 u = t0 - now(); if (part < 4 && u > dbg[60 + part]) { dbg[60 + part] = u; dbg[64 + part] = t; } dbg[2] = t; dbg[3] = load_retries; dbg[17] = pos; (void)zt;
}
static u16 nextpic = 2;
static void loadparts(u16 i) { for (const Part *p = parts[i]; p < parts[i] + PARTS && p->n; p++) load_part(FILE_P0 + i, p->from, p->n, p->at); }
static u16 loadnext(void) { if (nextpic == SRCS) return 0; loadparts(nextpic); return ++nextpic < SRCS; }
static void *alloc(u32 n, u32 type) { void *p = sys_alloc(n, type | MEMF_CLEAR); if (!p) for (;;) CUST(COLOR(0)) = type & MEMF_CHIP ? 0xf00 : 0xf0f; return p; }
static void find(Part *p, u16 all) {     // room for so many sectors
    for (u16 have = 0; have < all; p++) {
        p->from = have ? have - 2 : 0; u32 want = (u32)(all - p->from) << 9, slow = sys_avail(MEMF_FAST | 0x20000), chip = sys_avail(MEMF_CHIP | 0x20000), most = slow > chip ? slow : chip;
        if (want > most) want = most & ~511L; p->n = want >> 9; p->at = p->n > 3 ? sys_alloc(want, most == slow ? MEMF_FAST : MEMF_CHIP) : 0;
        if (!p->at) for (;;) CUST(COLOR(0)) = 0xff0; have = p->from + p->n;
    }
}
static u16 cut(u16 i, u16 have, u8 *at, u16 room, Part *p) {    // the next piece of picture i: at most so many sectors here
    p->from = have ? have - 2 : 0; p->at = at; u16 n = SECTORS(FILE_P0 + i) - p->from; p->n = n > room ? room : n; return p->n;
}
static void wayback(void) {              // 0 and 1 go where 7 and 8 were, and into the extra room
    u8 *at = block; u16 room = SECTORS(FILE_P0 + 7) + SECTORS(FILE_P0 + 8); const Part *more = parts[SRCS];
    for (u16 i = 0; i < 2; i++) {
        Part *p = parts[i]; for (u16 k = 0; k < PARTS; k++) p[k].n = 0;
        for (u16 have = 0; have < SECTORS(FILE_P0 + i); ) {
            if (room < 4) { at = more->at; room = more->n; more++; if (!room) for (;;) CUST(COLOR(0)) = 0x0f0; continue; }
            u16 n = cut(i, have, at, room, p); have = p->from + n; at += (u32)n << 9; room -= n; p++;
        }
    }
}
static void load(u16 f, u8 *dst) { load_part(f, 0, SECTORS(f), dst); }
static void until(u16 t) { while (clock50 < t) { } }
static u16 sdone;
static u16 more(void) {                 // one more piece of the glass into the ring; 0: nothing to do now
    u16 total = SECTORS(FILE_SHOW), at = sdone % (SRING / 512), n = 11 - (u16)(sdone + load_first(FILE_SHOW)) % 11;
    if (sdone >= total) return 0;
    if (n > total - sdone) n = total - sdone; if (n > SRING / 512 - at) n = SRING / 512 - at;
    if (loaded + mulu16(n, 512) - eaten > SRING) return 0;
    load_part(FILE_SHOW, sdone, n, ring + mulu16(at, 512));
    if (at < SPARE / 512) copy_longs(ring, ring + SRING, SPARE / 4);
    sdone += n; loaded += mulu16(n, 512); return 1;
}
static void ahead(void) { s16 j = pos >> 8; for (s16 a = 0; a < 4; a++) if (make(j + (dir > 0 ? a : -a), j)) break; }
void main(void) {
    for (u16 b = 0; b < 2; b++) { src[b] = alloc(SRCSIZE, MEMF_CHIP); list[b] = alloc(HEAD * 2 + LINE * 400L + 8, MEMF_CHIP); kof[b] = 99; lidof[b] = 99; }
    for (u16 b = 0; b < BASES; b++) base[b] = alloc(BASESIZE, MEMF_CHIP);
    nospr = alloc(16, MEMF_CHIP); patch = alloc(404 * 4, MEMF_CHIP); for (u16 b = 0; b < 2; b++) { patch[b * 404] = TOP << 8 | 0xfd >> 1; patch[b * 404 + 1] = (u16)((TOP + 200) << 8) | 2 | 1; } letters = alloc(6 * (TH * 4 + 8), MEMF_CHIP); pcm = alloc(PCM + 512, MEMF_CHIP); void *track = alloc(LOAD_TRACKBUF, MEMF_CHIP);
    // 7 and 8 lie in one block, where 0 and 1 are unpacked first and most of them goes on the way back
    { u16 a = SECTORS(FILE_P0 + 7), b = SECTORS(FILE_P0 + 8); block = alloc((u32)(a + b) << 9, 0); parts[7][0] = (Part){block, 0, a}; parts[8][0] = (Part){block + ((u32)a << 9), 0, b};
      parts[0][0] = (Part){block, 0, SECTORS(FILE_P0)}; parts[1][0] = (Part){block, 0, SECTORS(FILE_P1)};
      // stage 2 gave us 16 KB of stack, of which 3 are plenty: 11 KB of it are the first extra room
      register u32 sp __asm__("sp"); parts[SRCS][0] = (Part){(u8 *)((sp - 14336) & ~7L), 0, 22};
      find(parts[SRCS] + 1, SECTORS(FILE_P0) + SECTORS(FILE_P1) - a - b + 8 - 22); }
    for (u16 i = 2; i < 7; i++) find(parts[i], SECTORS(FILE_P0 + i));
    for (u16 i = 2; i < 7; i++) for (u16 k = 0; k < PARTS; k++) if (parts[i][k].n) dbg[70 + i]++;
    { register u32 sp __asm__("sp"); dbg[93] = sp >> 16; dbg[94] = sp; for (volatile u32 *z = (volatile u32 *)parts[SRCS][0].at + 2816; (u32)z < sp - 64; z++) *z = 0x51ac51ac; }      // to see how deep the stack gets
    dbg[0] = 0x4442; dbg[1] = 0x4721; dbg[6] = sys_avail(MEMF_CHIP) >> 4; dbg[7] = sys_avail(MEMF_FAST) >> 4;
    sys_take(); load_init(track, 0); CRA = 0; LO = 0xff; HI = 0xff; CRA = 0x11; CUST(COLOR(0)) = 0;
    *(void (**)(void))(sys_vbr + 0x64) = lev1; CUST(INTENA) = 0xc024;
    static const u16 dark[6] = {BPLCON0, 0x200, COLOR(0), 0, 0xffff, 0xfffe}; u16 *d = nospr + 2; for (u16 i = 0; i < 6; i++) d[i] = dark[i];
    CUSTL(COP1LC) = (u32)d; CUST(COPJMP1) = 0; CUST(DMACON) = 0x87c0;
    build(list[0]); build(list[1]);
    // the logo: four planes of the picture, the mask, the title's letters
    load(FILE_ART, src[0]); noise_init(); u8 *a = src[0];
    for (u16 i = 0; i < 4; i++, a += LH * 40) copy_longs(a, lplanes + mulu16(i, 8000) + LOGOTOP * 40, LH * 10);
    copy_longs(a, nmask + LOGOTOP * 40, LH * 10); a += LH * 40;
    for (u16 i = 0; i < 6; i++, a += TH * 4) for (u16 y = 0; y < TH * 2; y++) ((u16 *)(letters + i * (TH * 4 + 8) + 4))[y] = ((u16 *)a)[y];
    noise_lists(); nlogo = 1; load(FILE_SND, pcm); dbg[8] = frame_count;
    part = NOISE; running = 1;
    // behind the noise: the pictures
    for (u16 i = 0; i < 2; i++) { loadparts(i); unpack(i, src[i]); srcof[i] = i; }
    base_keep = 2; make(0, 0); make(1, 0);
    dbg[9] = clock50; while (clock50 < T_OPEN && loadnext()) { }
    until(T_OPEN); part = ZOOM; base_keep = 0; while (loadnext()) { } load_motor_off(); dbg[10] = clock50;
    while (pos < STEPS * 256 - 1) ahead();
    have(SRCS - 2, SRCS - 1); dbg[11] = clock50;
    // the last picture stays, shown from a stored one; the glass moves into the other buffers
    glass_init(); for (u16 i = 0; i < 4; i++) more(); dbg[12] = clock50;
    wayback(); u16 pic = 0, piece = 0, got = 0, first = load_first(FILE_P0);
    vrun = 1; part = ZOOM; CUST(INTREQ) = 0x8004;
    while (!finished || clock50 <= T_GLASSEND + 1 || pic < 2) {    // the Copper list set at T_GLASSEND shows a field later; until then the glass is on the screen
        if (gone && next == STILLAT && !lightready && clock50 >= T_FREEZE) lightlist();
        if (more()) continue;
        if (pic < 2) {                                   // up to the end of a track
            const Part *p = &parts[pic][piece]; u16 at = p->from + got, n = 11 - (at + first) % 11; if (n > p->n - got) n = p->n - got;
            load_part(FILE_P0 + pic, at, n, p->at + ((u32)got << 9)); got += n; dbg[13] = clock50;
            if (got == p->n) { got = 0; if (++piece == PARTS || !parts[pic][piece].n) { piece = 0; pic++; first = load_first(FILE_P1); } }
            continue;
        }
        if (clock50 > T_FREEZE) load_motor_off();
    }
    dbg[14] = clock50; if (clock50 > T_BACK - 100) dbg[18]++; load_motor_off();
    while (clock50 < T_SHUT) ahead();
    part = DARK; CUSTL(COP1LC) = (u32)d; { u16 f = frame_count; while ((u16)(frame_count - f) < 2) { } }
    // the eye is closed: noise again, with words in it
    noise_init(); { u32 *p = (u32 *)lplanes; for (u16 i = 0; i < 8000; i++) *p++ = 0; } npage = 255; nlogo = 0; noise_lists(); part = NOISE;
    load(FILE_CREDITS, src[0]); load_motor_off(); dbg[15] = clock50;
    for (u16 g = 0; g < NPAGES; g++) { until(T_CREDITS + mulu16(g, PAGELEN) + (g ? 1 : 0)); copy_longs(src[0] + mulu16(g, 8000), nmask, 2000); copy_longs(src[0] + mulu16(g, 8000), lplanes, 2000); npage = g; }
    for (;;) { }
}
