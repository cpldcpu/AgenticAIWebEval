// SWEEP: a trackmo for the Amiga 500. Music and one scene frame run in the vertical blank; main()
// loads and unpacks behind the show. scene(t) builds the picture shown at field t+1.
#include "hw.h"
#include "loader.h"
#include "files.h"
#include "tables.h"

#define BAR 96
#define B(n) ((n) * BAR)
#define END B(104)
#define ARENA 233472L
#define PLANE 10240L
#define COPSIZE 3072
#define PICSIZE 51200L

void turn_axis(u32 *mid, s32 dx, s32 dy, s32 dz, u32 n);
void plot_cloud(const s16 *pts, u32 n, u8 *screen, const u16 *tab, const u32 *tx, const u32 *ty, const u32 *tz);
void plot_cloud2(const s16 *pts, u32 n, u8 *screen, const u16 *tab, const u32 *tx, const u32 *ty, const u32 *tz);
void rot3(const s16 *xyz, const s16 *m9, s16 *out, u32 n);
void plot_persp(const u16 *a, u32 na, const u16 *b, u32 nb, u8 *screen, const u16 *tab);
void bl_lines(u8 *plane, const s16 *xyxy, u32 n, u32 xor);
void bl_lines48(u8 *plane, const s16 *xyxy, u32 n, u32 xor);
void bl_clear(void *dst, u32 mod, u32 size);
void bl_fill(void *last, u32 mod, u32 size);
typedef struct { const u8 *bar; u8 *dst; u16 beam, pad; } KefX;
void kef_run(const KefX *x, const s16 *s1, const s16 *s2, u32 lines);
void chk_row(u16 *row, u32 phase, u32 step);
void chk_col(u16 *cop, u32 phase, u32 step, u32 ptr);
void time_rows(u16 *cop, const u16 *lag, const u8 *frames, u32 lines, u32 rowbytes);
u8 *lz_unpack(const u8 *src, u32 bytes, u8 *dst);

typedef u32 __attribute__((may_alias)) l32;

volatile u16 frame_count;
static volatile u16 dbg[82];
static volatile u16 clock50, running;
static u8 *arena, *pic, *pcm, *pack[NPACK], *sprcap[2], *walker, *nosprite, *dotspr, *blank;
static u16 *fx[2], *cop2[2], *pending, *q;
static u8 crossed, kick;                    // kick: fields since the last kick drum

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

// ---- copper list
static inline void put(u16 r, u16 v) { *q++ = r; *q++ = v; }
static inline void ptr(u16 r, const void *v) { u32 a = (u32)v; put(r, a >> 16); put(r + 2, a); }
static void at(u16 y) {
    if (y >= 256 && !crossed) { put(0xffdf, 0xfffe); crossed = 1; }
    put((y << 8) | 7, 0xfffe);
}
static u16 mix(u16 a, u16 b, u16 k) {       // k 0..16
    u16 n = 16 - k;
    return (((mulu16(a & 0xf0f, n) + mulu16(b & 0xf0f, k)) >> 4) & 0xf0f)
         | (((mulu16(a & 0x0f0, n) + mulu16(b & 0x0f0, k)) >> 4) & 0x0f0);
}
static void window(u16 planes, u16 mod) {
    put(BPLCON0, 0x200 | (planes << 12)); put(BPLCON1, 0); put(BPLCON2, 0x24);
    put(DIWSTRT, 0x2c81); put(DIWSTOP, 0x2cc1); put(DDFSTRT, 0x38); put(DDFSTOP, 0xd0);
    put(BPL1MOD, mod); put(BPL2MOD, mod);
}

// ---- sprites: captions (128 x 26, three colours) or the sweeper (64 x 64, attached, 15 colours)
static s16 capnow = -1; static u8 capbuf;
static void spritepos(u16 *s, u16 x, u16 y, u16 h, u16 att) {
    x += 128; y += 44; h += y;
    s[0] = (y << 8) | (x >> 1);
    s[1] = (h << 8) | att | ((y >> 8) << 2) | ((h >> 8) << 1) | (x & 1);
}
// sprites only show while a bitplane is fetched: one empty row, repeated
static void empty(u16 bg) { window(1, -40); ptr(BPLPT(0), blank); put(COLOR(0), bg); }
static void nosprites(void) { for (u16 i = 0; i < 8; i++) ptr(SPRPT(i), nosprite); }
static void captions(u16 t) {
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
    for (i = 17; i < 32; i += 4) { put(COLOR(i), cues[c].fg); put(COLOR(i + 1), cues[c].bg); }
}
static void sweeper(s16 x, u16 y, u16 t) {
    if (x < -63 || x > 319) { nosprites(); return; }
    u16 *f = (u16 *)(walker + mulu16(((t >> 3) % WALKN), WALKSIZE));
    for (u16 i = 0; i < 8; i++) {
        s16 sx = x + (i >> 1) * 16;
        if (sx < -15 || sx > 319) { ptr(SPRPT(i), nosprite); continue; }
        spritepos(f, sx, y, WALKH, i & 1 ? 0x80 : 0);
        ptr(SPRPT(i), f);
        f += WALKH * 2 + 4;
    }
    for (u16 i = 1; i < 16; i++) put(COLOR(16 + i), walkpal[i]);
}

#include "music.h"
static void wipe(u8 *p, u32 n);
#include "scenes.h"

// ---- the show
static void scene(u16 t) {
    u16 *p = fx[t & 1];
    q = p; crossed = 0;
    if (t < B(4)) opener(t);
    else if (t < B(8)) picture(0, pic, 5, t - B(4), B(4));
    else if (t < B(10)) picture(PIC_LOGO, arena, 4, t - B(8), B(2));
    else if (t < B(18)) lattice(t - B(10), t - B(10), 0);
    else if (t < B(24)) surfaces(t - B(18));
    else if (t < B(26)) crest(t - B(24));
    else if (t < B(29)) picture(1, pic, 5, t - B(26), B(3));
    else if (t < B(37)) { pending = kefrens(t - B(29)); return; }
    else if (t < B(43)) tunnel(t - B(37));
    else if (t < B(46)) picture(2, pic, 5, t - B(43), B(3));
    else if (t < B(54)) { pending = layers(t - B(46)); return; }
    else if (t < B(62)) boards(t - B(54));
    else if (t < B(65)) picture(3, pic, 5, t - B(62), B(3));
    else if (t < B(75)) glenz(t - B(65));
    else if (t < B(78)) picture(4, pic, 5, t - B(75), B(3));
    else if (t < B(90)) { pending = rubber(t - B(78)); return; }
    else if (t < B(93)) picture(5, pic, 5, t - B(90), B(3));
    else if (t < B(103)) lattice(t - B(93), B(103) - t, 1);
    else blackout(t - B(103));
    put(0xffff, 0xfffe);
    pending = p;
}

void vbl_interrupt(void) {
    frame_count++;
    if (!running) return;
    u16 t = clock50, start = now();
    u16 *mq = q; u8 mc = crossed;            // main() may be building a list too
    CUST(DMACON) = 0x83a0;
    if (t >= END) { CUST(DMACON) = 15; return; }
    clock50 = t + 1;
    music(t);
    if (t >= B(29) && t < B(37) - 1) {            // drawn live, behind the beam of this very field
        for (u16 i = 0; i < 30; i++) ((l32 *)arena)[i] = 0;
        kef_beam(t - B(29));
    }
    scene(t + 1);
    CUSTL(COP1LC) = (u32)pending;            // the Copper takes it at the next blank: strobing COPJMP1 could disturb a running blit
    u16 used = start - now(), s = 0;
    while (s < 15 && t + 1 >= dbgbar[s + 1] * BAR) s++;
    if (dbg[2 + s] < used) dbg[2 + s] = used;
    if (used > 14100) { dbg[18]++; dbg[34 + s]++; }
    if (used > 14188) { if (dbg[47] < 16) { dbg[50 + dbg[47] * 2] = t; dbg[51 + dbg[47] * 2] = used; } dbg[47]++; dbg[48] = t; }
    if (s == 4) { u16 k = 60 + (t + 1 - B(18)) / B(2); if (dbg[k] < used) dbg[k] = used; }
    q = mq; crossed = mc;
    dbg[19] = t;
}

static void *alloc(u32 n, u32 type) {
    void *p = sys_alloc(n, type | MEMF_CLEAR);
    if (!p) for (;;) CUST(COLOR(0)) = type & MEMF_CHIP ? 0xf00 : 0xf0f;
    return p;
}
static void until(u16 t) { while (clock50 < t) { } }
static void unpack(u16 i, u8 *dst) { lz_unpack(pack[i], load_size(FILE_PIC0 + i), dst); }
static void wipe(u8 *p, u32 n) { for (u32 *d = (l32 *)p; n; n -= 4) *d++ = 0; }

int main(void) {
    dbg[0] = 0x4442; dbg[1] = 0x4721;
    arena = alloc(ARENA, MEMF_CHIP);
    pic = alloc(PICSIZE, MEMF_CHIP);
    pcm = alloc(load_size(FILE_SND0) + load_size(FILE_SND1), MEMF_CHIP);
    fx[0] = alloc(COPSIZE, MEMF_CHIP); fx[1] = alloc(COPSIZE, MEMF_CHIP);
    cop2[0] = alloc(6900, MEMF_CHIP); cop2[1] = alloc(6900, MEMF_CHIP);
    for (u16 i = 0; i < 2; i++) sprcap[i] = alloc(8 * (CAPH * 4 + 8), MEMF_CHIP);
    walker = alloc(WALKN * WALKSIZE, MEMF_CHIP);
    dotspr = alloc(128, MEMF_CHIP); nosprite = dotspr + 56; blank = dotspr + 64;
    for (u16 i = 0; i < NPACK; i++) pack[i] = alloc(load_size(FILE_PIC0 + i), 0);
    for (u16 i = 0; i < 12; i++) ((u16 *)dotspr)[2 + i * 2] = ball[i];
    load_init(arena + ARENA - LOAD_TRACKBUF, 0);   // the arena's tail is free until the dots start
    sys_take();
    *(volatile u8 *)0xbfe001 |= 2;              // the audio low-pass filter off (the power LED dims)
    LO = 255; HI = 255; CRA = 0x11;
    CUST(COLOR(0)) = 0;
    CUST(DMACON) = 0x8240;
    load_file(FILE_SND0, pcm);
    scene(0);
    wait_blit(); CUSTL(COP1LC) = (u32)pending; CUST(COPJMP1) = 0;
    dbg[20] = frame_count;
    running = 1;
    load_file(FILE_PIC0, pack[0]);
    unpack(0, pic); dbg[31] = clock50;
    load_file(FILE_SND1, pcm + load_size(FILE_SND0)); dbg[32] = clock50;
    load_file(FILE_WALKER, walker);
    load_file(FILE_LOGO, pack[PIC_LOGO]); unpack(PIC_LOGO, arena); dbg[33] = clock50;     // shown next: due at bar 8
    for (u16 i = 1; i < NPACK; i++) if (i != PIC_LOGO) load_file(FILE_PIC0 + i, pack[i]);
    load_motor_off();
    dbg[21] = clock50; dbg[22] = load_retries;
    wipe(arena + DOTS - 32, 5 * 8192L + 32);
    persp_prepare();
    until(B(8) + 2); unpack(1, pic); dbg[23] = clock50;
    until(B(10) + 4); unpack(PIC_LATENT, arena);
    until(B(26) + 4); kef_prepare(); dbg[24] = clock50;
    until(B(37) + 4); unpack(2, pic); dbg[25] = clock50;
    layers_prepare();
    until(B(46) + 4); unpack(3, pic); dbg[26] = clock50;
    until(B(62) + 4); wipe(arena, 9 * PLANE + 4096);
    until(B(65) + 4); unpack(4, pic); dbg[27] = clock50;
    rubber_prepare(); dbg[28] = clock50;
    until(B(78) + 4); unpack(5, pic); dbg[29] = clock50;
    until(B(90) + 4); wipe(arena + DOTS - 32, 5 * 8192L + 32);
    persp_prepare(); dbg[30] = clock50;
    for (;;) { }
}
