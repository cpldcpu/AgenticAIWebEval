// COLOURFAST: a trackmo for the Amiga 500 about HAM, "hold and modify". Music and one scene run in the
// vertical blank; main() loads, unpacks and writes code behind the show. scene(t) builds field t + 1.
#include "hw.h"
#include "loader.h"
#include "files.h"
#include "tables.h"

#define BAR 112
#define B(n) ((n) * BAR)
#define END B(103)
#define PLANE 10240L
#define PIC 61440L                      // six planes
#define PICX 69120L                     // ... and what follows them in a file
#define ARENA 122400L
#define POOL 208000L
#define PICCOP 22800
#ifndef FROM
#define FROM 0
#endif

u16 *map_run(const void *code, u16 *dst, const u32 *bases);
u16 *roto_rows(const void *code, u16 *dst, const u8 *tex, const u16 *starts, u32 n);
void span_clear(s16 (*lim)[2]);
void edge_span(s16 *lim, s32 x, s32 step, u32 n);
void span_clip(s16 *lim, u32 n);
void span_bands(const s16 *lim, u8 *out, u32 bands);
void tex_nodes(const s16 *p, s16 *out, s32 num, u32 n, u32 c);
void tex_cells(u16 *dst, const s16 *lim, const s16 *top, const s16 *bot, const u16 *tex, u32 x0, u32 cols);
void vine_rows(u8 *buf, u16 *cop, u32 ang, u32 step, const s16 *cx, u32 mid, const u16 *tab, u32 n, u32 which);
void edge_rows(u8 *buf, const s16 *s1, const s16 *s2, u32 c, u32 n, u32 colour);
void ray_run(const void *code, u16 *dst, const u16 *map, const u16 *xt, const u16 *col, u32 n, u32 raybytes);
void solid_run(const u16 *pieces, u8 *buf, u32 n, u32 mirror);
void blit_next(void);
void lev3_install(void);
extern u16 *volatile blit_queue;
void copy_longs(const void *src, void *dst, u32 n);
u8 *lz_unpack(const u8 *src, u32 bytes, u8 *dst);

typedef u32 __attribute__((may_alias)) l32;
typedef u16 __attribute__((may_alias)) w16;

volatile u16 frame_count;
static volatile u16 dbg[128];
static volatile u16 clock50, running;
static u8 *arena, *pic, *pcm, *pool, *pack, *stage, *code, *nosprite, *flies, *sprcap[2];
static u16 *hd[2], *piclist[2], *huetab, *pending, *q;
static u16 swz[4096];                   // RGB4 -> four pixels of G R B B, one nibble a plane
static u8 kick;

// ---- small maths
static inline s32 divs16(s32 a, s16 b) { __asm__("divs.w %1,%0" : "+d"(a) : "dmi"(b)); return (s16)a; }
static inline s16 sn(u16 a) { return sine[a & 1023]; }
static inline s16 cs(u16 a) { return sine[(a + 256) & 1023]; }
static inline s16 m14(s16 a, s16 b) { return (s16)((muls16(a, b) << 2) >> 16); }
static inline s16 imin(s16 a, s16 b) { return a < b ? a : b; }
static inline s16 imax(s16 a, s16 b) { return a > b ? a : b; }
static s16 ease(s16 t, s16 len) {           // 0..256, smooth
    if (t <= 0) return 0;
    if (t >= len) return 256;
    return (16384 - cs(divs16((s32)t << 9, len))) >> 7;
}
static void mat(s16 *m, u16 a, u16 b, u16 c) {
    s16 sa = sn(a), ca = cs(a), sb = sn(b), cb = cs(b), sc = sn(c), cc = cs(c);
    s16 ss = m14(sa, sb), cs_ = m14(ca, sb);
    m[0] = m14(cb, cc);          m[1] = m14(ss, cc) - m14(ca, sc); m[2] = m14(cs_, cc) + m14(sa, sc);
    m[3] = m14(cb, sc);          m[4] = m14(ss, sc) + m14(ca, cc); m[5] = m14(cs_, sc) - m14(sa, cc);
    m[6] = -sb;                  m[7] = m14(sa, cb);               m[8] = m14(ca, cb);
}
static void wipe(void *p, u32 n) { for (l32 *d = p; n; n -= 4) *d++ = 0; }

// ---- copper. A field's list is a short head, built anew, that jumps into a long body
static inline void put(u16 r, u16 v) { *q++ = r; *q++ = v; }
static inline void ptr(u16 r, const void *v) { u32 a = (u32)v; put(r, a >> 16); put(r + 2, a); }
// from the end of the line before y: one wait works for every line, 256 too
static inline void before(u16 y) { put(((y - 1) << 8) | 0xdf, 0xfffe); }
static void mods(u16 m) { put(BPL1MOD, m); put(BPL2MOD, m); }
static u16 mix(u16 a, u16 b, u16 k) {       // k 0..16
    u16 n = 16 - k;
    return (((mulu16(a & 0xf0f, n) + mulu16(b & 0xf0f, k)) >> 4) & 0xf0f)
         | (((mulu16(a & 0x0f0, n) + mulu16(b & 0x0f0, k)) >> 4) & 0x0f0);
}

// ---- sprites: the butterfly (48 x 80, three attached pairs) or a caption (128 x 30)
static void spritepos(u16 *s, s16 x, s16 y, u16 h, u16 att) {
    x += 128; y += 44; h += y;
    s[0] = (y << 8) | ((x >> 1) & 255);
    s[1] = (h << 8) | att | ((y >> 8) << 2) | ((h >> 8) << 1) | (x & 1);
}
static void nosprites(void) { for (u16 i = 0; i < 8; i++) ptr(SPRPT(i), nosprite); }
#define FLYSIZE (3 * 2 * (FLYH * 4 + 8))
static void butterfly(s16 x, s16 y, u16 t) {
    static const u8 seq[8] = {0, 1, 2, 3, 3, 2, 1, 0};
    if (x < -47 || x > 319 || y < -40 || y > 200) { nosprites(); return; }
    u8 *f = flies + mulu16(seq[(t >> 1) & 7], FLYSIZE);
    for (u16 i = 0; i < 6; i++, f += FLYH * 4 + 8) {
        s16 sx = x + (i >> 1) * 16;
        if (sx < -15 || sx > 319) { ptr(SPRPT(i), nosprite); continue; }
        spritepos((u16 *)f, sx, y, FLYH, i & 1 ? 0x80 : 0);
        ptr(SPRPT(i), f);
    }
    ptr(SPRPT(6), nosprite); ptr(SPRPT(7), nosprite);
    for (u16 i = 1; i < 16; i++) put(COLOR(16 + i), flypal[i]);
}
static void captions(u16 t) {
    static s16 capnow = -1; static u8 capbuf;
    s16 c = -1; u16 i;
    for (i = 0; i < NCUE; i++) if (t >= cues[i].t0 && t < cues[i].t1) { c = i; break; }
    if (c < 0) { capnow = -1; nosprites(); return; }
    if (c != capnow) {
        capnow = c; capbuf ^= 1;
        const u16 *s = capdata + cues[c].id * (8 * 2 * CAPH);
        u16 *d = (u16 *)sprcap[capbuf];
        for (i = 0; i < 8; i++) {
            spritepos(d, cues[c].x + i * 16, cues[c].y, CAPH, 0); d += 2;
            for (u16 n = CAPH; n; n--) { *(l32 *)d = *(const l32 *)s; d += 2; s += 2; }
            *(l32 *)d = 0; d += 2;
        }
    }
    for (i = 0; i < 8; i++) ptr(SPRPT(i), sprcap[capbuf] + i * (CAPH * 4 + 8));
    u16 k = imin(imin(t - cues[c].t0, cues[c].t1 - 1 - t), 16);
    for (i = 17; i < 32; i += 4) { put(COLOR(i), mix(0x112, 0xffe, k)); put(COLOR(i + 1), 0x000); }
}
static void head(u16 con0, u16 mod) {
    put(BPLCON0, con0); put(BPLCON1, 0); put(BPLCON2, 0x24);
    put(DIWSTRT, 0x2c81); put(DIWSTOP, 0x2cc1); put(DDFSTRT, 0x38); put(DDFSTOP, 0xd0);
    mods(mod); put(COLOR(0), 0);
}
static void body(const void *list) { ptr(0x084, list); put(0x08a, 0); }     // COP2LC, COPJMP2
static void endlist(void) { put(0xffff, 0xfffe); }
static void dark(void) { head(0x200, 0); nosprites(); endlist(); }

// ---- blitter
static inline void blitgo(void) { wait_blit(); }
static void bl_set(void *d, u16 mod, u16 size, u16 v) {
    wait_blit();
    CUST(BLTCON0) = v ? 0x01ff : 0x0100; CUST(BLTCON1) = 0; CUST(BLTDMOD) = mod; CUSTL(BLTDPT) = (u32)d; CUST(BLTSIZE) = size;
}

#include "music.h"
#include "scenes.h"

// ---- the show
static void scene(u16 t) {
    u16 *p = hd[t & 1];
    q = p;
    if (t < B(4)) aurora(t);
    else if (t < B(8)) picture(0, t - B(4), B(4));
    else if (t < B(12)) picture(1, t - B(8), B(4));
    else if (t < B(20)) vines(t - B(12));
    else if (t < B(24)) picture(2, t - B(20), B(4));
    else if (t < B(32)) canyonride(t - B(24));
    else if (t < B(36)) picture(3, t - B(32), B(4));
    else if (t < B(44)) mapped(t - B(36));
    else if (t < B(48)) eyeball(t - B(44));
    else if (t < B(52)) picture(4, t - B(48), B(4));
    else if (t < B(60)) lampshow(t - B(52));
    else if (t < B(64)) picture(5, t - B(60), B(4));
    else if (t < B(72)) cubeshow(t - B(64));
    else if (t < B(76)) rotozoom(t - B(72));
    else if (t < B(84)) solid(t - B(76));
    else if (t < B(92)) picture(6, t - B(84), B(8));
    else picture(7, t - B(92), B(11));
    pending = p;
}

void vbl_interrupt(void) {
    frame_count++;
    if (!running) return;
    u16 t = clock50, start = now();
    u16 *mq = q;                             // main() may be writing a list too
    CUST(DMACON) = 0x83e0;
    if (t >= END) { CUST(DMACON) = 15; return; }
    clock50 = t + 1;
    music(t);
    scene(t + 1);
    CUSTL(COP1LC) = (u32)pending;            // the Copper takes it at the next blank. Never strobe COPJMP1 here: a blit that
                                            // is still running would go on writing at the Copper's address
    u16 used = start - now(), s = 0;
    while (s < 15 && t + 1 >= dbgbar[s + 1] * BAR) s++;
    if (dbg[2 + s] < used) dbg[2 + s] = used;
    if (used > 14188) { dbg[34 + s]++; if (dbg[18] < 12) { dbg[56 + dbg[18] * 2] = t; dbg[57 + dbg[18] * 2] = used; } dbg[18]++; }
    q = mq;
    dbg[19] = t; dbg[104] = load_retries;
}

static void *alloc(u32 n, u32 type) {
    void *p = sys_alloc(n, type | MEMF_CLEAR);
    if (!p) for (;;) CUST(COLOR(0)) = type & MEMF_CHIP ? 0xf00 : 0xf0f;
    return p;
}
static void until(u16 t) { while (clock50 < t) { } }
static u8 mark;
static void done(void) { dbg[80 + mark++] = clock50; }      // when each job of main() was finished
static void get(u16 f, void *dst) { load_file(f, stage); lz_unpack(stage, load_size(f), dst); }
static void packed(u16 f) { load_file(f, pack); }
static void unpack(u16 f, u8 *dst) { lz_unpack(pack, load_size(f), dst); }

int main(void) {
    dbg[0] = 0x4442; dbg[1] = 0x4721;
    u32 c0 = sys_avail(MEMF_CHIP), s0 = sys_avail(MEMF_FAST);
    dbg[20] = c0 >> 4; dbg[21] = s0 >> 4;
    pcm = alloc(load_size(FILE_SND0) + load_size(FILE_SND1), MEMF_CHIP);
    arena = alloc(ARENA, MEMF_CHIP);
    pic = alloc(PICX, MEMF_CHIP);
    for (u16 i = 0; i < 2; i++) {
        hd[i] = alloc(512, MEMF_CHIP); piclist[i] = alloc(PICCOP, MEMF_CHIP); sprcap[i] = alloc(8 * (CAPH * 4 + 8), MEMF_CHIP);
    }
    cklist = alloc(3600, MEMF_CHIP); lamplist = cklist + 900;
    huetab = alloc(3 * 1280 * 2 + 256, MEMF_CHIP); nosprite = (u8 *)huetab + 3 * 1280 * 2;
    copy_longs(hue, huetab, 1920);
    flies = alloc(load_size(FILE_FLY), MEMF_CHIP);
    u8 *tb = alloc(LOAD_TRACKBUF, MEMF_CHIP);
    pool = alloc(POOL, 0);               // first: a texture may be read a little past its end, and past the end of
                                         // the memory the chip registers appear again
    pack = alloc(70000, 0); stage = alloc(36000, 0); code = alloc(33000, 0);
    dbg[22] = sys_avail(MEMF_CHIP) >> 4; dbg[23] = sys_avail(MEMF_FAST) >> 4;
    for (u16 i = 0; i < 4096; i++) {
        u16 g = i >> 4, r = i >> 8, b = i, w = 0;
        for (u16 p = 4; p; p--) { w = (w << 4) | (g & 8) | ((r & 8) >> 1) | ((b & 8) ? 3 : 0); g <<= 1; r <<= 1; b <<= 1; }
        swz[i] = w;
    }
    load_init(tb, 0);
    sys_take();
    lev3_install();
    *(volatile u8 *)0xbfe001 |= 2;              // the audio low-pass filter off
    LO = 255; HI = 255; CRA = 0x11;
    CUST(COLOR(0)) = 0; CUSTL(BLTAFWM) = 0xffffffff;
    CUST(DMACON) = 0x8240;
    load_file(FILE_SND0, pcm);
    aurora_prepare();
    clock50 = FROM;
    scene(FROM);
    wait_blit(); CUSTL(COP1LC) = (u32)pending; CUST(COPJMP1) = 0;
    running = 1;
#include "schedule.h"
    for (;;) { }
}
