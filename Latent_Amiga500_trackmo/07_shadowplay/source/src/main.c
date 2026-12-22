// SHADOWPLAY: a trackmo for the Amiga 500 about two worlds in one palette. Music and one scene run in the
// vertical blank; main() loads and unpacks behind the show. scene(t) builds field t + 1.
#include "hw.h"
#include "loader.h"
#include "files.h"
#include "tables.h"

#define BAR 96
#define B(n) ((n) * BAR)
#define END B(87)
#ifndef FROM
#define FROM 0
#endif
typedef u32 __attribute__((may_alias)) l32;
typedef u16 __attribute__((may_alias)) w16;
void bl_lines48(u8 *plane, const s16 *xyxy, u32 n, u32 xor);
void bl_clear(void *dst, u32 mod, u32 size);
void bl_fill(void *last, u32 mod, u32 size);
const u8 *shade(u8 *plane, const u8 *s, u32 contours);
void water_rows(u16 *line, const s8 *shake, u32 x, u32 n);
void rows_run(u16 *line0, const u8 *rows, const u16 *offset, const s8 *shake, u32 x);
void sprite_copy(const void *src, void *dst);
void copy_longs(const void *src, void *dst, u32 n);
u8 *lz_unpack(const u8 *src, u32 bytes, u8 *dst);

volatile u16 frame_count;
static volatile u16 dbg[128];
static volatile u16 clock50, running;
static u8 *pcm, *stagebuf, *nosprite;
static u16 *hd[2], *pending, *q;
static u8 kick;

static inline s32 divs16(s32 a, s16 b) { __asm__("divs.w %1,%0" : "+d"(a) : "dmi"(b)); return (s16)a; }
static inline s16 sn(u16 a) { return sine[a & 1023]; }
static inline s16 cs(u16 a) { return sine[(a + 256) & 1023]; }
static inline s16 imin(s16 a, s16 b) { return a < b ? a : b; }
static inline s16 imax(s16 a, s16 b) { return a > b ? a : b; }
static s16 ease(s16 t, s16 len) {           // 0..256, smooth
    if (t <= 0) return 0;
    if (t >= len) return 256;
    return (16384 - cs(divs16((s32)t << 9, len))) >> 7;
}
static inline void put(u16 r, u16 v) { *q++ = r; *q++ = v; }
static inline void ptr(u16 r, const void *v) { u32 a = (u32)v; put(r, a >> 16); put(r + 2, a); }
static void nosprites(void) { for (u16 i = 0; i < 8; i++) ptr(SPRPT(i), nosprite); }
static void body(const void *list) { ptr(0x084, list); put(0x08a, 0); }     // COP2LC, COPJMP2
static void endlist(void) { put(0xffff, 0xfffe); }
static void dark(void) { put(BPLCON0, 0x200); put(COLOR(0), 0); nosprites(); endlist(); }

#include "music.h"
#include "stage.h"
#include "scenes.h"

void vbl_interrupt(void) {
    frame_count++;
    if (!running) return;
    u16 t = clock50, start = now();
    CUST(DMACON) = 0x83e0;
    if (t >= END) { CUST(DMACON) = 15; return; }
    clock50 = t + 1;
    music(t);
    u16 *p = hd[t & 1];
    q = p;
    scene(t + 1);
    pending = p;
    CUSTL(COP1LC) = (u32)p;                 // the Copper takes it at the next blank. Never strobe COPJMP1 here: a blit that
                                            // is still running would go on writing at the Copper's address
    u16 used = start - now(), s = 0;
    while (s < 15 && t + 1 >= dbgbar[s + 1] * BAR) s++;
    if (dbg[2 + s] < used) dbg[2 + s] = used;
    if (used > 14188) { dbg[34 + s]++; if (dbg[18] < 12) { dbg[56 + dbg[18] * 2] = t; dbg[57 + dbg[18] * 2] = used; } dbg[18]++; }
    dbg[19] = t; dbg[104] = load_retries;
}

static void *alloc(u32 n, u32 type) {
    void *p = sys_alloc(n, type | MEMF_CLEAR);
    if (!p) for (;;) CUST(COLOR(0)) = type & MEMF_CHIP ? 0xf00 : 0xf0f;
    return p;
}
static void until(u16 t) { while (clock50 < t) { } }
static u8 mark;
static void done(void) { u16 k = 80 + mark++; dbg[k < 104 ? k : k + 1] = clock50; }      // when each job of main() was finished
static void get(u16 f, void *dst) { load_file(f, stagebuf); lz_unpack(stagebuf, load_size(f), dst); done(); }
#define CHIP(n) alloc(n, MEMF_CHIP)
#define SLOW(n) alloc(n, 0)
#include "schedule.h"
