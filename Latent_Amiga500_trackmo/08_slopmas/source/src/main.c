// MERRY SLOPMAS: a machine makes a Christmas demo and thinks aloud. A trackmo for the Amiga 500. Music and scenes run in
// the vertical blank; main() loads and unpacks behind the show. scene(t) builds field t + 1.
#include "hw.h"
#include "loader.h"
#include "files.h"
#include "tables.h"

#define ARENA 139600L
#define BAR 96
#define B(n) ((n) * BAR)
#define END B(90)
#ifndef FROM
#define FROM 0
#endif
typedef u32 __attribute__((may_alias)) l32;
typedef u16 __attribute__((may_alias)) w16;
void edge_prepare(const s16 *xyxy, u16 *rec, u32 n);
void edge_run(u8 *plane, const u16 *rec, u32 n);
u16 *ground_rows(u16 *cop, u32 *x, const u8 *first, u32 wait, u32 n, u32 rows);
void bl_clear(void *dst, u32 mod, u32 size);
void bl_fill(void *last, u32 mod, u32 size);
u32 sand(u8 *plane, u8 *solid, u16 *grains, u32 n, const u16 *births, u32 random);
void fire_rows(u8 *cells, u8 *out, u32 rows, const u8 *cool, const u32 *c2p);
void cane_rows(u16 *cop, const s16 *sway, const u16 *turns, const u32 *place, u32 phase, u32 step, const s16 *sway2, const u16 *turns2, const u32 *place2, u32 phase2, u32 step2);
u8 *lz_unpack(const u8 *src, u32 bytes, u8 *dst);

volatile u16 frame_count;
static volatile u16 dbg[128];
static volatile u16 clock50, running;
static u8 *pcm, *stagebuf, *nosprite;
static u16 *hd[2], *pending, *q;
static u8 kick; static u16 began;

static inline s32 divs16(s32 a, s16 b) { __asm__("divs.w %1,%0" : "+d"(a) : "dmi"(b)); return (s16)a; }
static inline s16 sn(u16 a) { return sine[a & 1023]; }
static inline s16 cs(u16 a) { return sine[(a + 256) & 1023]; }
static inline s16 imin(s16 a, s16 b) { return a < b ? a : b; }
static inline s16 imax(s16 a, s16 b) { return a > b ? a : b; }
#include "music.h"
#include "frame.h"
#include "scenes.h"

void vbl_interrupt(void) {
    frame_count++;
    if (!running) return;
    u16 t = clock50, start = now(); began = start;
    CUST(DMACON) = 0x83e0;
    if (t == END) CUST(DMACON) = 15;        // the snow goes on
    if (t >= 65000) return;
    clock50 = t + 1;
    if (t < END) music(t);
    u16 *p = hd[t & 1];
    q = p;
    scene(t + 1);
    pending = p;
    CUSTL(COP1LC) = (u32)p;                 // the Copper takes it at the next blank. Never strobe COPJMP1 here: a blit that
                                            // is still running would go on writing at the Copper's address
    u16 used = start - now(), s = 0;
    while (s < 15 && t + 1 >= dbgbar[s + 1] * BAR) s++;
    if (dbg[2 + s] < used) { dbg[2 + s] = used; dbg[105 + s] = t; }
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
