// OVERLOAD, a 40k intro for a stock Amiga 1200. 256 colours are read as a texture of 16 x 16 texels: a picture holds for every pixel only the
// number of a texel, dithered between its neighbours, and the palette of each field is the texture. So whole screens and turning solids are
// mapped, lit and moved at 50 fields a second without touching a pixel. In the drawn pictures the light is numbered by its distance from the
// reactor, and pulses run through the cables. The CPU has nine tenths of its time left, for the pictures that come next.
//   vbl_interrupt()  music, palettes, pointers: the show      main()  unpacks and draws ahead of it
#pragma GCC optimize("no-optimize-sibling-calls")     // no bra.l: vAmiga jumps to a wrong place
#include "hw.h"
#include "data.h"
volatile u16 frame_count;
#include "sound.h"
#ifdef DEBUG
struct { char tag[4]; u16 late, worst, done[10], by[16]; } dbg = { "DBG!" };
#define DONE(k) dbg.done[k] = frame_count
#else
#define DONE(k)
#endif
#define PUT(r, v) (*q++ = (r), *q++ = (v))
#define PIC (40L * 256 * 8)
#define TROW 64
#define TH 320
#define TUN (TROW * (u32)TH * 8)
#define RW 256
#define RH 192
#define RING (32L * RH * 8)
#define FRAMES 18
#define KNOTS 14
#define STEPS 16                                             // between two rows of a texture
#define SHADES (2L * STEPS * 1024)
#define LOGO (40L * LOGOH * 8)
#define SIZE1 (PIC * 3 + LOGO + TUN + 512L * TH + SHADES * 4 + SAMPLES + 18000)
#define SIZE2 (RING * (FRAMES + 2) + 16)
enum { HEAD, HALL, BURST, MARK, FLIGHT, SOLID, WALL };
static u8 *mem1, *mem2, *pic[3], *logo, *tun, *chunky, *ring; static u16 *shades[4];
static struct { u16 *list, *col, *bpl, *shift; } L[4];
static u8 steel[16][3], heat[256][3], tex[16][16][3]; static volatile u8 running, over; static u8 quit;
static const u8 bayer[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
static INLINE u16 udiv(u32 a, u16 b) { __asm__("divu.w %1,%0" : "+d"(a) : "dmi"(b)); return a; }
static INLINE s16 sdiv(s32 a, s16 b) { __asm__("divs.w %1,%0" : "+d"(a) : "dmi"(b)); return a; }
static void poll(void) {
#ifdef EXITAFTER
    if (frame_count > EXITAFTER) quit = 1;
#else
    if (!(*(volatile u8 *)0xbfe001 & 0x40)) quit = 1;
#endif
}
#include "cm.h"

void c2p(const u8 *src, u8 *dst, u32 plane, u32 row, u32 w32, u32 h);
// ---- colours
static INLINE u8 mix(u8 a, u8 b, u16 m) { return a + (muls16(b - a, m) >> 8); }
static const u8 cool[5][3] = { { 0, 0, 0 }, { 8, 10, 26 }, { 34, 40, 84 }, { 98, 112, 176 }, { 214, 226, 255 } }, hot[5][3] = { { 0, 0, 0 }, { 90, 20, 4 }, { 235, 80, 8 }, { 255, 170, 40 }, { 255, 250, 210 } },
    acid[5][3] = { { 0, 0, 0 }, { 0, 50, 60 }, { 0, 150, 150 }, { 90, 240, 200 }, { 230, 255, 245 } }, rust[5][3] = { { 0, 0, 0 }, { 26, 10, 14 }, { 84, 34, 40 }, { 176, 104, 98 }, { 255, 224, 210 } };
static void ramp(u8 *d, const u8 (*c)[3], u16 t) { if (t > 255) t = 255; u16 k = t >> 6, f = (t & 63) << 2; for (u16 i = 0; i < 3; i++) d[i] = mix(c[k][i], c[k + 1][i], f); }
static INLINE void after_colours(void) { while (raster_line() < 12 || raster_line() > 300) { } }     // the Copper has read the last ones
// a drawn picture: steel (0..256), 8 levels of light at 16 distances. A pulse leaves the reactor with every kick. The words go straight to the list.
static u16 beats[4], hhi[256], hlo[256];
#define HI(c) ((c)[0] >> 4) << 8 | ((c)[1] & 0xf0) | (c)[2] >> 4
#define LOW(c) ((c)[0] & 15) << 8 | ((c)[1] & 15) << 4 | ((c)[2] & 15)
FAST static void picture_colours(u16 *q, u16 st, u16 base, u16 gain, u16 dim, u16 white) {
    u16 m = mulu16(st, dim) >> 8, lo[16], hi[16]; u8 e[3]; for (u16 i = 0; i < 16; i++) { for (u16 c = 0; c < 3; c++) { e[c] = mulu16(steel[i][c], m) >> 8; if (white && i) e[c] = (e[c] >> 1) + 127; } hi[i] = HI(e); lo[i] = LOW(e); }
    u16 l1[128], l2[128], *d1 = l1, *d2 = l2; s16 k[4]; for (u16 j = 0; j < 4; j++) k[j] = beats[j] > 60 ? 999 : beats[j] * 6;
    for (u16 p = 0; p < 16; p++) {
        u16 amp = base; for (u16 j = 0; j < 4; j++) { s16 a = k[j]; if (a < 999) { if (a >= 0 && a < 80) amp += mulu16(80 - a, gain) >> 4; k[j] = a - 20; } }
        amp = (mulu16(amp, dim) >> 8) * 9; u16 l = 0; for (u16 i = 0; i < 8; i++) { u16 h = l >> 6; if (h > 255) h = 255; if (white) h = 255; *d1++ = hhi[h]; *d2++ = hlo[h]; l += amp; }
    }
    after_colours(); u16 *z = q + 3; for (u16 i = 0; i < 16; i++, z += 2) { z[0] = hi[i]; z[66] = lo[i]; }
    d1 = l1; d2 = l2; q += 4 * 132 + 3; for (u16 b = 0; b < 4; b++) { for (u16 i = 0; i < 32; i++, q += 2) { q[0] = *d1++; q[66] = *d2++; } q += 68; }
}
static void make_shades(u16 *w) {                      // per flash and step: 16 rows of 16 colours, upper and lower digits
    for (u16 fl = 0; fl < 2; fl++) for (u16 s = 0; s < STEPS; s++, w += 256) for (u16 v = 0; v < 16; v++) for (u16 u = 0; u < 16; u++, w++) {
        u16 c[3]; for (u16 i = 0; i < 3; i++) { u16 a = tex[v][u][i], b = tex[(v + 1) & 15][u][i]; a += muls16(b - a, s * (256 / STEPS)) >> 8; if (fl) a += (a >> 1) + 12; c[i] = a > 255 ? 255 : a; }
        w[0] = (c[0] >> 4) << 8 | (c[1] & 0xf0) | c[2] >> 4; w[256] = (c[0] & 15) << 8 | (c[1] & 15) << 4 | (c[2] & 15);
    }
}
FAST static void flow(u16 *q, const u16 *w, u16 pos, u16 flash) {      // the texture, moved in v by 1/256 texel
    w += (flash * STEPS + (pos >> 4 & 15)) * 512L; u16 r = pos >> 8, *z = q; after_colours();
    for (u16 b = 0; b < 8; b++) for (u16 l = 0; l < 2; l++) { q += 2; for (u16 h = 0; h < 2; h++) { const u16 *s = w + l * 256 + ((r + b * 2 + h) & 15) * 16; for (u16 i = 0; i < 16; i++) { q++; *q++ = *s++; } } }
    z[3] = z[69] = 0;                                       // texel 0 is the dark
}
static void texture(u8 k) {
    static const u8 pipe[8] = { 0, 60, 130, 235, 160, 100, 50, 12 }, plate[8] = { 10, 255, 190, 130, 110, 100, 90, 50 };
    for (u16 v = 0; v < 16; v++) for (u16 u = 0; u < 16; u++) {
        u8 *c = tex[v][u]; u16 e, a = u & 7, b = v & 7; const u8 (*m)[3] = cool;
        if (k == 0) {                                       // pipes, clamps around them, and light that runs through every other one
            e = pipe[a]; if (b == 0) e = e * 3 >> 2; if (b == 1 || b == 3) e = 20; if (b == 2) e = e + 60;
            if (u >= 8 && b > 3) { m = hot; e = v < 8 ? (pipe[a] * 5 >> 2) + 20 : pipe[a] >> 1; }
        } else if (k == 1) {                                // plates with a lit edge, glowing slots
            e = (plate[a] + plate[b]) >> 1; if (a == 0 || b == 0) e = 8;
            if (a > 2 && a < 6 && b > 2 && b < 6 && ((u ^ v) & 8)) { m = hot; e = v < 8 ? 250 - (a != 4) * 60 - (b != 4) * 50 : 120; }
        } else if (k == 2) {                                // the trench: a lit gutter in the middle, ribs, windows on the walls
            e = 40 + ((u * 5 ^ v * 3) & 7) * 6; if ((v & 3) == 0) e = 130; if ((v & 3) == 1) e = 14; if (u < 1) { m = acid; e = v < 6 ? 250 - v * 26 : 90; } if (u == 7 || u == 9) e = 200; if (u == 8) { m = acid; e = (v & 7) < 4 ? 210 : 60; }
            if (u > 10 && u < 14 && (v & 3) == 2) { m = acid; e = ((u * 7 + v * 5) & 15) < 7 ? 230 : 50; }
        } else {                                            // the knot: segments of rust and steel, a thread of light around
            e = 60 + (sine[(u * 32 + 200) & 255] >> 8) + (sine[(v * 32 + 30) & 255] >> 8) + 40; m = v & 8 ? cool : rust; if (b == 0) e = 6; if (b == 1) e += 60; if (((u + v) & 15) < 2) { m = acid; e = (u + v) & 1 ? 255 : 190; }
        }
        ramp(c, m, e);
    }
    make_shades(shades[k]);
}

// ---- texel numbers
static u32 dith[4][8];                                      // added to v:u (16 texels = 65536), and the limit of the dark
#define TEXEL(vu) ({ u32 t_ = (vu); u8 i_ = (t_ >> 12 & 15) | (t_ >> 24 & 0xf0); i_ ? i_ : 1; })
FAST static void make_tunnel(void) {
    for (u16 y = 0; y < TH / 2 && !quit; y++) {
        poll(); u8 *d1 = chunky + (TH / 2 + y) * 512L + 256, *d0 = d1, *e1 = chunky + (TH / 2 - 1 - y) * 512L + 256, *e0 = e1; const u32 *m = dith[y & 3], *n = dith[~y & 3]; u16 b = y * 2 + 1;
        for (u16 x = 0; x < 256; x++) {
            u16 a = x * 2 + 1, s = a < b, q, r, g; if (s) { q = udiv((u32)a << 8, b); r = mulu16(b, secant[q]) >> 8; g = 2048 - atn[q]; } else { q = udiv((u32)b << 8, a); r = mulu16(a, secant[q]) >> 8; g = atn[q]; }
            u16 z = udiv(150000L, r + 3), i = (x & 3) * 2, j = 6 - i, u = z << 3; u32 v = (u32)(u16)(z << 5) << 16; g <<= 5;     // g: a quarter turn is 65536
            s16 k = z > 4000 ? (z - 4000) >> 4 : -1; k = k > 255 ? 32767 : k << 7; *d1++ = k >= (s16)m[i + 1] ? 0 : TEXEL(v + (u16)(u + g) + m[i]); *--d0 = k >= (s16)m[j + 1] ? 0 : TEXEL(v + (u16)(u - g) + m[j]); *e1++ = k >= (s16)n[i + 1] ? 0 : TEXEL(v + (u16)(u - g) + n[i]); *--e0 = k >= (s16)n[j + 1] ? 0 : TEXEL(v + (u16)(u + g) + n[j]);
        }
    }
    c2p(chunky, tun, TUN / 8, TROW, 16, TH);
}
static void make_trench(void) {                        // floor and walls of a ditch, half as wide as 256, the eye 180 above its floor
    u32 r = 0x7654321;
    for (u16 y = 0; y < TH && !quit; y++) {
        poll(); s16 b = (s16)y - 130; u8 *d1 = chunky + y * 512L + 256, *d0 = d1; const u32 *m = dith[y & 3]; u16 f = b > 2 ? b : 3, vf = udiv(162000L, f), uf = udiv(180L * 256, f); s32 edge = b > 0 ? b * 256L : 0;
        for (u16 x = 0; x < 256; x++) {
            u16 a = x + 1, u, v, i = (x & 3) * 2, j = 6 - i; r = r << 1 | ((r >> 30 ^ r >> 27) & 1);
            if (edge > (s32)mulu16(a, 180)) { v = vf; u = mulu16(a, uf) >> 5; }
            else { v = udiv(230400L, a < 4 ? 4 : a); s16 h = 180 - sdiv(b * 256L, a < 4 ? 4 : a); if (h > 400) { *d1++ = (r & 0x1ff) == 0 ? 0xf8 : 0; *--d0 = (r & 0x1ff) == 1 ? 0xf8 : 0; continue; } u = 2048 + h * 6; }
            s16 k = v > 9000 ? (v - 9000) >> 5 : -1; k = k > 255 ? 32767 : k << 7; u32 vu = (u32)(u16)(v << 4) << 16 | (u16)(u << 4); *d1++ = k >= (s16)m[i + 1] ? 0 : TEXEL(vu + m[i]); *--d0 = k >= (s16)m[j + 1] ? 0 : TEXEL(vu + m[j]);
        }
    }
    c2p(chunky, tun, TUN / 8, TROW, 16, TH);
}
struct vert { s16 x, y, z; u16 u, v; s16 l; };
#define NU 72
#define NV 12
static struct vert V[NU + 1][NV + 1]; static s16 lx[RH], rx[RH]; static s32 lu[RH], ru[RH], lv[RH], rv[RH], ll[RH], rl[RH];
FAST static void edge(const struct vert *a, const struct vert *b) {
    s16 left = b->y < a->y ? 1 : 0; if (a->y == b->y) return; if (left) { const struct vert *t = a; a = b; b = t; }
    s16 h = b->y - a->y; s32 x = (s32)a->x << 16, u = (s32)(s16)a->u << 12, v = (s32)(s16)a->v << 12, l = (s32)a->l << 12, dx = ((s32)(b->x - a->x) << 16) / h, du = ((s32)(s16)(b->u - a->u) << 12) / h, dv = ((s32)(s16)(b->v - a->v) << 12) / h, dl = ((s32)(b->l - a->l) << 12) / h;
    for (s16 y = a->y; y < b->y; y++, x += dx, u += du, v += dv, l += dl) if (y >= 0 && y < RH) { if (left) { lx[y] = x >> 16; lu[y] = u; lv[y] = v; ll[y] = l; } else { rx[y] = x >> 16; ru[y] = u; rv[y] = v; rl[y] = l; } }
}
void span(u8 *to, u32 n, const u32 *dither, u32 x, u32 vu, s32 dvu, s32 light, s32 dlight);
FAST static void spans(s16 y0, s16 y1) {
    if (y0 < 0) y0 = 0; if (y1 > RH) y1 = RH;
    for (s16 y = y0; y < y1; y++) {
        s16 a = lx[y], n = rx[y] - a; if (n <= 0 || a < 0 || a + n > RW) continue; s32 u = lu[y], v = lv[y], l = ll[y], du = 0, dv = 0, dl = 0;
        if (n > 1) { du = (ru[y] - u) / n; dv = (rv[y] - v) / n; dl = (rl[y] - l) / n; }
        span(chunky + y * (s32)RW + a, n, dith[y & 3], a, (u32)(v >> 8) << 16 | (u16)(u >> 8), (s32)((u32)(dv >> 8) << 16) + (du >> 8), l >> 5, dl >> 5);
    }
}
static INLINE s16 mulq(s16 a, s16 b) { return muls16(a, b) >> 14; }
#define COS(a) sine[((a) & 255) + 64]
#define SIN(a) sine[(a) & 255]
// a ring that turns over, or a trefoil knot that turns by a third: after FRAMES steps both look as at the start
static u8 *frame(u8 what, u16 f) { return !what ? ring + f * RING : f < 2 ? chunky + (f + 1) * RING : ring + (f < 4 ? f + FRAMES - 2 : f - 4) * RING; }      // four of the knot's wait elsewhere
static void make_solid(u8 what, u16 f) {
    { u32 *p = (u32 *)chunky; for (u16 i = 0; i < RW * RH / 4; i++) *p++ = 0; }
    u16 an = what ? 38 : f * 128 / FRAMES, bn = what ? 0 : 24, zn = what ? f * 128 / 21 : 0, nu = what ? 72 : 24, nv = what ? 8 : 12; s16 ca = COS(an), sa = SIN(an), cb = COS(bn), sb = SIN(bn);
    for (u16 i = 0; i <= nu; i++) {
        const s8 *k = knot + (i % 24) * 9; u16 za = zn + (i / 24 * 256 + 128) / 3; s16 cz = COS(za), sz = SIN(za);
        for (u16 j = 0; j <= nv; j++) {
            s16 a = i * 256 / nu, b = j * 256 / nv, x, y, z, nx, ny, nz, c = COS(b), s = SIN(b);
            if (what) {
                s16 n0 = (muls16(k[3], c) + muls16(k[6], s)) >> 7, n1 = (muls16(k[4], c) + muls16(k[7], s)) >> 7, p0 = k[0] * 3 + (n0 >> 8), p1 = k[1] * 3 + (n1 >> 8);
                nz = (muls16(k[5], c) + muls16(k[8], s)) >> 7; z = k[2] * 3 + (nz >> 8); x = mulq(p0, cz) + mulq(p1, sz); y = mulq(p1, cz) - mulq(p0, sz); nx = mulq(n0, cz) + mulq(n1, sz); ny = mulq(n1, cz) - mulq(n0, sz);
            } else { nx = mulq(COS(a), c); ny = s; nz = mulq(SIN(a), c); x = (COS(a) >> 6) + (nx >> 7); y = ny >> 7; z = (SIN(a) >> 6) + (nz >> 7); }
            s16 y1 = mulq(y, ca) - mulq(z, sa), z1 = mulq(y, sa) + mulq(z, ca), m1 = mulq(ny, sa) + mulq(nz, ca), x2 = mulq(x, cb) - mulq(y1, sb), y2 = mulq(x, sb) + mulq(y1, cb), w = 900 + z1;
            struct vert *v = &V[i][j]; v->z = z1; v->x = RW / 2 + sdiv(muls16(x2, 206), w); v->y = RH / 2 + sdiv(muls16(y2, 206), w);
            v->u = what ? j * 4096 / nv : j * 3072 / nv * 4; v->v = what ? i * 341 + (i / 3) : i * 1024; s16 l = 150 + (m1 >> 6); v->l = l < 0 ? 0 : l > 255 ? 255 : l;       // dark towards the edges
        }
    }
    static u16 ord[NU * NV], head_[128], next_[NU * NV]; u16 n = 0; for (u16 i = 0; i < 128; i++) head_[i] = 0xffff;
    for (u16 i = 0; i < nu; i++) for (u16 j = 0; j < nv; j++) {
        struct vert *a = &V[i][j], *b = &V[i + 1][j], *c = &V[i + 1][j + 1], *d = &V[i][j + 1];
        if (muls16(c->x - a->x, d->y - b->y) - muls16(c->y - a->y, d->x - b->x) <= 0) continue;
        u16 z = (u16)(a->z + b->z + c->z + d->z + 2048) >> 5; if (z > 127) z = 127; ord[n] = i << 8 | j; next_[n] = head_[z]; head_[z] = n++;
    }
    for (s16 z = 127; z >= 0; z--) for (u16 k = head_[z]; k != 0xffff; k = next_[k]) {
        u16 i = ord[k] >> 8, j = ord[k] & 255; struct vert *q[5] = { &V[i][j], &V[i + 1][j], &V[i + 1][j + 1], &V[i][j + 1], &V[i][j] }; s16 t = 999, b = -999;
        for (u16 e = 0; e < 4; e++) { if (q[e]->y < t) t = q[e]->y; if (q[e]->y > b) b = q[e]->y; edge(q[e], q[e + 1]); }
        spans(t, b);
    }
    c2p(chunky, frame(what, f), RING / 8, 32, 8, RH);
}

// ---- the drawn pictures: tones 0-15 steel, 17-23 light; the light gets the number of its distance
static u8 *tones; static s8 which = -1; static u8 line[320];
FAST static void cm_row(u8 *r, u16 y) {
    static const u8 far[4] = { 15, 12, 15, 21 }; u8 k = which, dv = far[k];
    if (k == MARK) { for (u16 x = 0; x < 320; x++) { u8 c = r[x]; if (c > 15) c = 128 + (x / dv & 15) * 8 + (c & 7); line[x] = c; } c2p(line, logo + y * 40, LOGO / 8, 40, 10, 1); return; }
    s16 dy = y - (k == HALL ? 128 : 50); if (dy < 0) dy = -dy;
    for (u16 x = 0; x < 160; x++) {
        u8 c = r[x]; if (c > 15) { s16 dx = 160 - x; u16 m = dx > dy ? dx : dy, n = dx > dy ? dy : dx, a = m + (n * 3 >> 3); c = 128 + (a / dv & 15) * 8 + (c & 7); }
        line[x] = c; line[319 - x] = c;
    }
    u8 *to = pic[k == BURST ? HALL : k]; c2p(line, to + y * 40L, PIC / 8, 40, 10, 1); if (k == HALL) c2p(line, pic[k] + (255 - y) * 40L, PIC / 8, 40, 10, 1);
}
static void unpack(u8 k, u8 *to, u16 w, u32 n, const u8 *ref) { which = k; cm_code(to, w, n, ref); DONE(k); }
// the title on the hall: letters of blocks, 32-47: the light sweeps over them
static void put_title(void) {
    for (u16 y = 0; y < 44; y++) {
        for (u16 x = 0; x < 320; x++) { u16 a = x - 16; s16 c = -1; if (a < 288 && y > 0 && y < 43) { u16 l = a / 36, i = a % 36, col = i / 6, row = (y - 1) / 6; if (col < 5 && i % 6 != 5 && (y - 1) % 6 != 5 && (font[title[l] * 7 + row] >> (4 - col) & 1)) c = 32 + (x + y) / 24; } line[x] = c < 0 ? 0 : c; }
        c2p(line, pic[HALL] + (190 + y) * 40L, PIC / 8, 40, 10, 1);
    }
}
// the wall: 64 x 51 lamps. The number of a lamp says on which of five pages it is lit (bits 3-7) and in which of eight strips it lies.
static void make_wall(void) {
    for (u16 y = 0; y < 256; y++) {
        u16 r = y / 5, dy = y % 5, row = r / 10, fy = r % 10 - 1;
        for (u16 x = 0; x < 320; x++) {
            u16 cx = x / 5, dx = x % 5; u8 c = 0;
            if (dx < 4 && dy < 4 && !((dx == 0 || dx == 3) && (dy == 0 || dy == 3)) && r < 50) {
                c = (cx + r) * 8 / 115; u16 a = cx - 2; if (a < 60 && fy < 7 && a % 6 < 5) for (u16 p = 0; p < 5; p++) if (font[wall[p * 50 + row * 10 + a / 6] * 7 + fy] >> (4 - a % 6) & 1) c |= 8 << p;
                if (!c) c = 1;
            }
            line[x] = c;
        }
        c2p(line, pic[BURST] + y * 40L, PIC / 8, 40, 10, 1);
    }
}
static void wall_colours(u16 *q, u16 t, u16 page, u16 dim, u16 white) {   // the new page comes strip by strip
    u16 h1[16], l1[16], bit[8]; for (u16 s = 0; s < 8; s++) {
        s16 g = t - s * 3, at = (t * 3 - s * 14) & 127, n = g > 0 ? page : page - 1; bit[s] = n >= 0 && n < 5 ? 8 << n : 0;
        for (u16 o = 0; o < 2; o++) { u16 h = o ? 150 + (at < 48 ? (48 - at) * 2 : 0) + (since < 6 ? 20 : 0) : 14; if (g > -3 && g < 4) h = 230; if (white) h = 255; h = mulu16(h, dim) >> 8; if (h > 255) h = 255; const u8 *c = o || h > 100 ? heat[h] : steel[h >> 4]; h1[s + o * 8] = HI(c); l1[s + o * 8] = LOW(c); }
    }
    after_colours(); u16 *z = q; q += 3; u16 i = 0; for (u16 b = 0; b < 8; b++) { for (u16 k = 0; k < 32; k += 8) for (u16 s = 0; s < 8; s++, i++, q += 2) { u16 o = i & bit[s] ? s + 8 : s; q[0] = h1[o]; q[66] = l1[o]; } q += 68; }
    z[3] = z[69] = 0;
}

// ---- the show
static const struct { u8 bars, kind; } scenes[] = { { 8, MARK }, { 14, HEAD }, { 4, HALL }, { 8, FLIGHT }, { 8, WALL }, { 4, HEAD }, { 8, FLIGHT }, { 8, SOLID }, { 8, BURST }, { 8, SOLID }, { 6, WALL }, { 2, HEAD } };
static void set_list(u16 k, const u8 *p, u32 plane) { u16 *q = L[k].bpl; for (u16 i = 0; i < 8; i++, q += 4, p += plane) { q[1] = (u32)p >> 16; q[3] = (u32)p; } }
static void view(u16 x, u16 y) { u16 h = 63 - (x & 63); set_list(1, tun + y * (u32)TROW + (x >> 6) * 8, TUN / 8); h = (h & 15) | (h >> 4) << 10; *L[1].shift = h | h << 4; }
static u16 *glow;
static void set_glow(const u8 (*m)[3]) { u16 *q = glow; for (u16 y = 0; y < RH; y++, q += 10) { u8 c[3]; s16 a = (s16)y - RH / 2; a = 62 - (a < 0 ? -a : a) * 2 / 3; ramp(c, m, a < 0 ? 0 : a); q[5] = HI(c); q[9] = LOW(c); } }
static u16 scene, start, stop_ = 8 * 96;
void vbl_interrupt(void) {
    if (!running) return; u16 now = frame_count++; if (now >= BARS * 96u) { over = 1; return; }
    if (now >= stop_) { scene++; start = stop_; stop_ += scenes[scene].bars * 96; }
    play_music(now); for (u16 i = 0; i < 4; i++) if (beats[i] < 200) beats[i]++; if (!since) { beats[3] = beats[2]; beats[2] = beats[1]; beats[1] = beats[0]; beats[0] = 0; }
    u16 t = now - start, k = scenes[scene].kind, bar = t / 96, fl = since < 3, white = t < 3 && scene > 1 && scene < 10, l = 0;
    if (k == BURST) { u16 b = t / 24; if (t > 192 && (b & 3) == 3) k = FLIGHT; else if (t > 288 && (b & 7) == 1) k = HEAD; }       // cuts on the beat
    if (k <= BURST) {
        u16 st = 256, base = 60, gain = 80, dim = 256; const u8 *p = pic[k == BURST ? HALL : k];
        if (k == HEAD) { if (scene == 1) st = t < 384 ? 90 : t < 480 ? 90 + (t - 384) * 5 / 3 : 256; else if (scene == 5) { st = t < 288 ? 70 : 256; base = 40; } else if (scene == 11) { dim = t < 192 ? 256 - t * 4 / 3 : 0; st = t < 90 ? 90 - t : 0; } }
        if (k == BURST) { base = 110 + (sine[now * 9 & 255] >> 10); gain = 130; p += (since < 8 ? (since & 2 ? 3 : 0) : 0) * 40; }
        u16 *q = L[0].col; picture_colours(q, st, base, gain, dim, white);
        q += 132 + 3; for (u16 i = 0; i < 16; i++, q += 2) { u16 e = (t * 2 - i * 8) & 127, h = k != HALL || t < 40 + i * 6 ? 0 : 130 + (e < 40 ? (40 - e) * 3 : 0); q[0] = hhi[h]; q[66] = hlo[h]; }
        set_list(0, p, PIC / 8);
    } else if (k == MARK) { l = 3; picture_colours(L[3].col, t < 256 ? t / 2 + 128 : 256, 50, 100, t > 736 ? (767 - t) * 8 : 256, white); }
    else if (k == FLIGHT) { u8 tr = scene != 3; l = 1; flow(L[1].col, shades[tr ? 2 : 0], tr ? t * 64 : t * 40, fl); if (tr) view(96 + mulq(sine[t & 255], 60), 24 + mulq(sine[t * 3 / 2 & 255], 22)); else view(96 + mulq(sine[t * 2 & 255], 80), 32 + mulq(sine[t * 3 & 255], 30)); }
    else if (k == SOLID) { u8 kn = scene > 7; l = 2; flow(L[2].col, shades[t < 384 ? kn * 2 + 1 : 3 - kn * 2], t * (kn ? 40 : 48), fl); set_list(2, frame(kn, (t >> 1) % (kn ? KNOTS : FRAMES)), RING / 8); }
    else { u16 page = scene == 10 ? 4 : bar >> 1; wall_colours(L[0].col, scene == 10 ? t : t % 192, page, scene == 10 && t > 511 ? (575 - t) * 4 : 256, white); set_list(0, pic[BURST], PIC / 8); }
    CUSTL(COP1LC) = (u32)L[l].list;
#ifdef DEBUG
    if (frame_count != (u16)(now + 1)) dbg.late++; u16 r = raster_line(); if (r > dbg.by[scene]) dbg.by[scene] = r;
#endif
}
static void blank(u8 *z) { u32 *c = (u32 *)(z - 1024); for (u16 i = 0; i < 256; i++) *c++ = 0; }
static u8 until(u16 bar) { while (frame_count < bar * 96 && !quit) poll(); return !quit; }
int main(void) {
    mem1 = sys_alloc(SIZE1, MEMF_CHIP | MEMF_CLEAR); if (!mem1) return 20; mem2 = sys_alloc(SIZE2, MEMF_CHIP | MEMF_CLEAR); if (!mem2) { sys_free(mem1, SIZE1); return 20; }
    u8 *p = (u8 *)((u32)(mem1 + 7) & ~7L); for (u16 k = 0; k < 3; k++) { pic[k] = p; p += PIC; } logo = p; p += LOGO; tun = p; p += TUN; chunky = p; p += 512L * TH; for (u16 k = 0; k < 4; k++) { shades[k] = (u16 *)p; p += SHADES; }
    s8 *smp = (s8 *)p; p += SAMPLES; silence = (s8 *)p; p += 8; out[0] = (s8 *)p; p += 640; out[1] = (s8 *)p; p += 640; ring = (u8 *)((u32)(mem2 + 7) & ~7L);
    for (u16 k = 0; k < 4; k++) {                           // Copper lists: pictures, tunnel (scrolls), solids (a window), logo (a few lines)
        u16 *q = (u16 *)p; L[k].list = q; PUT(FMODE, 3); PUT(DIWSTRT, k == 2 ? 0x4ca1 : k == 3 ? 0x8381 : 0x2c81); PUT(DIWSTOP, k == 2 ? 0x0ca1 : k == 3 ? ((0x83 + LOGOH) & 255) << 8 | 0xc1 : 0x2cc1); PUT(DDFSTRT, k == 1 ? 0x18 : 0x38); PUT(DDFSTOP, k == 2 ? 0x80 : 0xa0);
        PUT(BPLCON1, k == 2 ? 0x8800 : 0); L[k].shift = q - 1; PUT(BPLCON2, 0); s16 mod = k == 1 ? TROW - 48 : 0; PUT(BPL1MOD, mod); PUT(BPL2MOD, mod); PUT(BPLCON4, 0); PUT(BPLCON0, 0x0211);
        L[k].bpl = q; for (u16 i = 0; i < 8; i++) { PUT(BPLPT(i), 0); PUT(BPLPT(i) + 2, 0); }
        L[k].col = q; for (u16 b = 0; b < 8; b++) for (u16 l = 0; l < 2; l++) { PUT(BPLCON3, b << 13 | 0xc00 | l << 9); for (u16 i = 0; i < 32; i++) PUT(COLOR(i), 0); }
        if (k == 2) { glow = q; for (u16 y = 0; y < RH; y++) { PUT((0x4c + y) << 8 | 7, 0xfffe); PUT(BPLCON3, 0xc00); PUT(COLOR(0), 0); PUT(BPLCON3, 0xe00); PUT(COLOR(0), 0); } }
        PUT(0xffff, 0xfffe); p = (u8 *)q;
    }
    set_list(3, logo, LOGO / 8); for (u16 i = 0; i < 4; i++) beats[i] = 200;
    for (u16 i = 0; i < 256; i++) { ramp(heat[i], hot, i); hhi[i] = HI(heat[i]); hlo[i] = LOW(heat[i]); } for (u16 i = 0; i < 16; i++) ramp(steel[i], cool, i * 17); make_sounds(smp);
    cm.t = (u16 *)ring; cm.stretch = (s16 *)cm.t + 3 * 32768L; cm.sq = (u16 *)cm.stretch + 4096; cm_tables(); cm.src = packed + 4; cm.range = 0xffffffff; for (u16 i = 0; i < 4; i++) cm.x = cm.x << 8 | packed[i];
    for (u16 y = 0; y < 4; y++) for (u16 x = 0; x < 4; x++) { u32 *d = &dith[y][x * 2]; *d++ = ((u32)bayer[x * 4 + y] << 24) + (bayer[y * 4 + x] << 8); *d = (bayer[y * 4 + x] * 16 + 9) << 7; }
    sys_take(); CUSTL(COP1LC) = (u32)L[0].list; CUST(COPJMP1) = 0; CUST(DMACON) = 0x8380; volatile u8 *cia = (u8 *)0xbfe001; u8 led = *cia & 2; *cia |= 2; running = 1;
    tones = ring + 300000L; u8 *z = tones + 45000; unpack(MARK, z, 320, 320L * LOGOH, 0);
    if (!quit) unpack(HEAD, tones, 160, 40960, 0);
    if (!quit) { blank(z); unpack(HALL, z, 160, 20480, 0); put_title(); }
    texture(0); texture(1); texture(2); texture(3); make_tunnel(); DONE(4);
    set_glow(hot); if (!quit) make_wall(); if (until(26)) { blank(z); unpack(BURST, z, 160, 40960, tones); }
    if (until(34)) { make_trench(); DONE(6); }
    for (u16 f = 0; f < FRAMES && !quit; f++) { make_solid(0, f); poll(); } DONE(5);
    for (u16 f = 0; f < KNOTS && !quit; f++) { if (f == 4 && until(62)) set_glow(acid); make_solid(1, f); poll(); } DONE(7);
    while (!over && !quit) poll();
    running = 0; *cia = (*cia & ~2) | led; sys_restore(); sys_free(mem1, SIZE1); sys_free(mem2, SIZE2); return 0;
}
