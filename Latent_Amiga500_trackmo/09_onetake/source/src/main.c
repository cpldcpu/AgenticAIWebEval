// ONE TAKE: a trackmo for the Amiga 500 that follows one light through five rooms. Music and the scene run in the vertical
// blank; main() loads, unpacks and works out the steps of the light behind the show. scene(t) builds field t + 1.
#include "hw.h"
#include "loader.h"
#include "files.h"
#include "tables.h"
#include "light.h"
#include "room.h"
#include "song.h"
typedef u32 __attribute__((may_alias)) l32;
void relight(u16 *cop, const u8 *p, const u8 *q, const u16 *ramp, u32 odd);
void relines(u16 *cop, u32 first);
const u8 *light_step(const u8 *src, u8 *state, u8 *mid, u8 *out, const s8 *huff);
const u8 *tiles_draw(const u8 *bits, u8 *screen, const u8 *tiles, u32 rows);
void copy_longs(const void *src, void *dst, u32 n);
void rgb_make(const u8 *line, u8 *out, const u32 *codes, u8 *map, const u8 *near, u32 odd);
void repair(u8 *screen, const u8 *rgb, const u8 *ends, const u32 *put, u32 x);
void ball_draw0(const u8 *even, const u8 *odd, u8 *planes, const u32 *bits), ball_draw1(const u8 *even, const u8 *odd, u8 *planes, const u32 *bits);
u8 *lz_unpack(const u8 *src, u32 bytes, u8 *dst);

volatile u16 frame_count;
static volatile u16 dbg[128];
static volatile u16 clock50, running;
static u8 *pcm, *nosprite, *poolA, *poolB, *roompic, *tiles, *ring, *levbuf, *rgb, *map[2];                // map: the painting in 16 colours, even lines and odd ones
static u16 *hd[2], *cop, *spr[2], *colours, *q;
static u8 kick;

static inline s32 divs16(s32 a, s16 b) { __asm__("divs.w %1,%0" : "+d"(a) : "dmi"(b)); return (s16)a; }
static inline void put(u16 r, u16 v) { *q++ = r; *q++ = v; }
static inline void ptr(u16 r, const void *v) { u32 a = (u32)v; put(r, a >> 16); put(r + 2, a); }
static void body(const void *list) { ptr(0x084, list); put(0x08a, 0); }     // COP2LC, COPJMP2
static void endlist(void) { put(0xffff, 0xfffe); }

#include "music.h"
#include "light_run.h"
#include "smoke_run.h"
#include "room_run.h"
#include "spark.h"

static void scene(u16 t, u16 b) {
    spark(t, b);
    if (t < T_SMOKE) lit_scene(&lit[0], t, running == 2 ? poolA : poolB, cam_wall, WALLH, ramps);
    else if (t < T_ROOM) smoke_scene(t - T_SMOKE);
    else if (t < T_CRED) room_scene(t - T_ROOM);
    else if (t < T_DESK) lit_scene(&lit[0], t - T_CRED, poolB, cam_cred, CREDH, ramps + 127);
    else {
        u16 k = divs16(mulu16(t - T_DESK, 48), 900); if (k > 48) k = 48;
        lit_scene(&lit[1], t - T_DESK, poolA, 0, 256, ramps + 254 + mulu16(k, 127));
    }
}
void vbl_interrupt(void) {
    frame_count++;
    if (!running) return;
    u16 t = clock50, start = now();
    CUST(DMACON) = 0x83e0;
    lit_scroll();
    if (running == 1) {                     // the disk is still busy with the first room: a spark in the dark
        q = hd[t & 1]; scene(0, t & 1); CUSTL(COP1LC) = (u32)hd[t & 1]; clock50 = t ^ 1; return;
    }
    if (t >= T_END) { CUST(DMACON) = 0x000f; CUST(DMACON) = 0x0120; CUST(COLOR(0)) = 0; return; }
    clock50 = t + 1;
    music(t);
    u16 *p = hd[t & 1];
    q = p;
    scene(t + 1, t & 1);
    CUSTL(COP1LC) = (u32)p;                 // the Copper takes it at the next blank. Never strobe COPJMP1 while a blit may run
    u16 used = start - now(), s = t < T_SMOKE ? 0 : t < T_ROOM ? 1 : t < T_CRED ? 2 : t < T_DESK ? 3 : 4;
    if (dbg[2 + s] < used) dbg[2 + s] = used;
    if (used > 14188) { dbg[34 + s]++; if (dbg[18] < 12) { dbg[56 + dbg[18] * 2] = t; dbg[57 + dbg[18] * 2] = used; } dbg[18]++; }
    dbg[19] = t; dbg[104] = load_retries;
}

static void *alloc(u32 n, u32 type) {
    void *p = sys_alloc(n, type | MEMF_CLEAR);
    if (!p) for (;;) CUST(COLOR(0)) = type & MEMF_CHIP ? 0xf00 : 0xf0f;
    if (type & MEMF_CHIP && (u32)p >= 0x80000) for (;;) CUST(COLOR(0)) = 0x0f0;
    return p;
}
static void until(u16 t) { while (clock50 < t) feed(); }
static u8 mark;
static void done(void) { u16 k = 80 + mark++; if (k < 104) dbg[k] = clock50; }      // when each job of main() was finished
// a stored file, track by track, with the light kept going in between; "seen" is told how far it is
static void load(u16 f, u8 *dst, const u8 *volatile *seen) {
    u16 first = load_first(f), total = (load_size(f) + 511) >> 9, at = 0;
    while (at < total) {
        u16 n = 11 - (first + at) % 11; if (n > total - at) n = total - at;
        load_part(f, at, n, dst + ((u32)at << 9)); at += n;
        if (seen) *seen = at < total ? dst + ((u32)at << 9) : (const u8 *)0xffffffff;
        feed();
    }
}
// a packed file, read to the end of its own result and unpacked in place
static void get(u16 f, u8 *dst, u32 raw) { u32 n = load_size(f); u8 *s = dst + raw + 16 - n; load(f, s, 0); lz_unpack(s, n, dst); feed(); done(); }
#define CHIP(n) alloc(n, MEMF_CHIP)
#define SLOW(n) alloc(n, 0)
#define PAD 640
void main(void) {
    // The free slow memory is in two pieces, and Kickstart 1.3 and KickSlopStart cut it differently: this order fits both
    ring = SLOW(48700); for (u16 i = 0; i < 2; i++) map[i] = SLOW(MAPROWS * 320L);
    poolA = CHIP(WALLH * 240L + PAD); poolB = CHIP(CREDH * 240L + PAD); roompic = CHIP(61440 + PAD); pcm = CHIP(PCM + 512);
    void *track = CHIP(LOAD_TRACKBUF), *track2 = CHIP(LOAD_TRACKBUF);
    for (u16 b = 0; b < 2; b++) { spr[b] = CHIP(2 * 136); hd[b] = CHIP(480); }
    cop = CHIP(BANDS * 144 + 8); nosprite = CHIP(8); ballbuf[0] = CHIP(3072); ballbuf[1] = CHIP(3072); ballcut = CHIP(3072);
    lit[0].ring = SLOW(sizeof(Step) * RINGN); tiles = SLOW(FILE_CRED_L_SIZE + 512); levbuf = SLOW(FILE_WALL_L_SIZE + 512); rgb = levbuf;
    lit[1].ring = (Step *)levbuf;     // three uses, one after the other: the wall's light, the room's true colours, the desk's steps
    dbg[0] = 0x4442; dbg[1] = 0x4721; dbg[107] = dbg[108] = 0xffff;
    dbg[110] = sys_avail(MEMF_CHIP) >> 4; dbg[111] = sys_avail(MEMF_FAST) >> 4;
    sys_take(); load_init(track, 0); load_ahead(track2); load_idle = feed;
    CRA = 0; LO = 0xff; HI = 0xff; CRA = 0x11;
    CUST(COLOR(0)) = 0; CUSTL(BLTAFWM) = 0xffffffff; CUST(DMACON) = 0x8240;
    lit_lists(); room_init();
    for (u16 b = 0; b < 2; b++) { q = hd[b]; scene(0, b); }
    while (raster_line() != 0) { }
    CUSTL(COP1LC) = (u32)hd[0]; CUST(COPJMP1) = 0; running = 1;
    load(FILE_SND0, pcm, 0);
    get(FILE_WALL_P, poolA, 65280);
    u16 n = 22;                                                    // the first part of the light, then the show begins
    load_part(FILE_WALL_L, 0, n, levbuf); lit[0].seen = levbuf + ((u32)n << 9); lit_open(&lit[0], levbuf, 0); feed();
    while (raster_line() < 200) { }
    CUST(INTENA) = 0x20; clock50 = 0; running = 2; CUST(INTENA) = 0x8020;
    done();
    {   u16 first = load_first(FILE_WALL_L), total = (FILE_WALL_L_SIZE + 511) >> 9;
        while (n < total) { u16 k = 11 - (first + n) % 11; if (k > total - n) k = total - n; load_part(FILE_WALL_L, n, k, levbuf + ((u32)n << 9)); n += k; lit[0].seen = n < total ? levbuf + ((u32)n << 9) : (const u8 *)0xffffffff; feed(); } done(); }
    load(FILE_SND1, pcm + FILE_SND0_SIZE, 0); done();               // 576 (bar 6)
    get(FILE_WALL_Q, poolA + 65280, 76800);                        // 640: the light goes down
    get(FILE_TILES, tiles, 65536); get(FILE_ROOM, roompic, 61440); get(FILE_ROOMNEAR, ring, 8192);
    for (u16 y = 0; y < 256; y++) {                                // right behind the light that is used up
        u8 *to = rgb + mulu16(y, 320);
        while (lit[0].r < lit[0].steps && lit[0].src < to + 320) feed();
        rgb_make(roompic + mulu16(y, 240), to, (const u32 *)codes, map_line(y), ring, y & 1); feed();
    }
    smoke_prepare(); done();
    while (smoke_load(0)) feed();
    done(); until(T_SMOKE + 3);
    for (u16 y = 0; y < 256; y++) { const u8 *s = roompic + mulu16(y, 240); copy_longs(s, poolA + mulu16(y, 240), 56); copy_longs(s + 224, poolA + mulu16(y, 240) + 224, 8); }
    copy_longs(poolA, poolA + 61440, 15360); ball_part(ball_draw0, 0, 0); ball_part(ball_draw1, 0, 0); done();
    while (smoke_load(1)) { }
    done(); until(T_ROOM + 3);
    load(FILE_CRED_L, tiles, 0); done(); get(FILE_CRED_P, poolB, 122880);
    lit[0].seen = (const u8 *)0xffffffff; lit_open(&lit[0], tiles, T_CRED); lit_lists();
    until(T_CRED + 3);
    get(FILE_DESK_P, poolA, 61440); load(FILE_DESK_L, ring, 0); done();
    lit[1].seen = (const u8 *)0xffffffff; lit_open(&lit[1], ring, T_DESK);
    load_motor_off();
    for (;;) feed();
}
