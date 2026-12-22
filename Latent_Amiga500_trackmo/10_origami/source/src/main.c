// ORIGAMI: a trackmo for the Amiga 500 about a sheet of paper that never stops folding.
// Three things run at once: music and the change of pictures in the vertical blank, drawing one level below it, the disk in main().
#include "hw.h"
#include "loader.h"
#include "files.h"
#include "song.h"
#include "show.h"
typedef u32 __attribute__((may_alias)) l32;
const u8 *vec_step(const u8 *s, u16 *pal);
void vec_reset(void), vec_lines(u8 *screen), vec_clear(void *dst, u32 modulo, u32 bltsize), vec_fill(void *last, u32 modulo, u32 bltsize), lev1(void);
void copy_longs(const void *src, void *dst, u32 n);
u8 *lz_unpack(const u8 *src, u32 bytes, u8 *dst);
#define SCREEN 24120                    // three interleaved planes, 200 lines and one for dots that fall off the bottom
#define TOP 0x44
volatile u16 frame_count;
static volatile u16 dbg[128];
static volatile u16 clock50, running;
static u8 *pcm, *check, *ring, kick;
#include "music.h"

// ---- the show: a stream of pictures from the disk
#define SRING (RINGT * 5632L)
#define RINGT 62
#define SPARE 2048                      // the ring's start again behind its end: a picture may cross it
static volatile u32 loaded, eaten;      // bytes since the start of the stream
static u32 sbase;
typedef struct { u8 *screen; u16 *list, *pal, *mirror, *lines; u16 scene, hold; u16 y0, y1, w0, w1; } Buf;
static Buf buf[3];
static volatile u16 drawn, onscreen, next, finished;     // pictures drawn; the one displayed now; the one the Copper is told
static u16 scene, hold, pal[16];
static u16 headcopy[8 + 800 + 16];

static u16 *q;
#define PUT(r, v) (*q++ = (r), *q++ = (v))
#define LEFT 0x41                       // where colour 0 turns from the border's black to the background and back
#define RIGHT 0xdd
static void copper(Buf *b) {            // the list of a scene: worked out for one screen, copied for the others
    static Buf *model; static u16 made, size;
    if (made == scene) {
        copy_longs(model->list, b->list, size); q = b->list; const u8 *s = b->screen + 120;
        for (u16 i = 0; i < 3; i++, s += 40) { PUT(BPLPT(i), (u32)s >> 16); PUT(BPLPT(i) + 2, (u32)s); }
        b->pal = b->list + (model->pal - model->list); b->mirror = model->mirror ? b->list + (model->mirror - model->list) : 0; return;
    }
    made = scene; model = b;
    const u16 *h = headcopy + 2; u16 mode = headcopy[0] & 255, water = headcopy[1] >> 8;
    q = b->list; const u8 *s = b->screen + 120;
    for (u16 i = 0; i < 3; i++, s += 40) { PUT(BPLPT(i), (u32)s >> 16); PUT(BPLPT(i) + 2, (u32)s); }
    PUT(BPLPT(3), (u32)check >> 16); PUT(BPLPT(3) + 2, (u32)check);
    PUT(DIWSTRT, TOP << 8 | 0x84); PUT(DIWSTOP, ((TOP + 200) & 255) << 8 | 0xbc); PUT(DDFSTRT, 0x38); PUT(DDFSTOP, 0xd0); PUT(BPL1MOD, 80); PUT(BPL2MOD, 80);
    PUT(BPLCON0, 0x4200); PUT(BPLCON1, 0); PUT(BPLCON2, 0); PUT(COLOR(0), 0);
    b->pal = q; for (u16 i = 1; i < 16; i++) if (i != 8) PUT(COLOR(i), 0);
    PUT(COLOR(8), h[1]); if (mode & 1) { PUT(COLOR(1), h[2]); PUT(COLOR(9), h[3]); }
    b->mirror = 0;
    for (u16 y = 0; y < 200; y++) {
        u16 v = (u8)(y + TOP) << 8;
        *q++ = v | LEFT; *q++ = 0xfffe; PUT(COLOR(0), h[0]); h += 4;
        if (water && y + 1 == water) { PUT(BPL1MOD, -160); PUT(BPL2MOD, -160); }
        *q++ = v | RIGHT; *q++ = 0xfffe; PUT(COLOR(0), 0);
        if (water && y + 1 >= water) { if (!b->mirror) b->mirror = q + 1; PUT(BPLCON1, 0); }      // in the border: a shift inside a line shows
        PUT(COLOR(8), y < 199 ? h[1] : 0);
        if (mode & 1 && y < 199) { PUT(COLOR(1), h[2]); PUT(COLOR(9), h[3]); }
        if (water && y + 1 == water) { const u16 *m = headcopy + 802; for (u16 i = 1; i < 8; i++) { PUT(COLOR(i), m[i]); PUT(COLOR(i + 8), m[i + 8]); } }
    }
    PUT(BPLCON0, 0x200); *q++ = 0xffff; *q++ = 0xfffe; size = (((u16)(q - b->list) + 15) >> 4) * 8;
}
void draw_job(void) {
    static Buf *b; static u16 last; static u32 tot[16];
    if (!running) return;
    while ((s16)(drawn - onscreen) < 2 && !finished) {
        u16 t0 = now(); u32 have = loaded - eaten;
        if (have < 2) { if (loaded >= FILE_SHOW_SIZE) finished = 1; return; }
        u32 at = sbase + eaten; while (at >= SRING) at -= SRING;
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
        s += 4; b->y0 = s[0]; b->y1 = s[1]; b->w0 = s[2]; b->w1 = s[3]; w = b->w1 - b->w0 + 1;
        vec_step(s + 4, pal);
        if (b->scene != scene) { b->scene = scene; copper(b); }
        u16 *p = b->pal + 1; for (i = 1; i < 16; i++) if (i != 8) { *p = pal[i]; p += 2; }
        if (b->mirror) {                            // the water: rows slide a little, more so towards the front
            static const s8 wave[16] = {0, 1, 2, 2, 2, 2, 1, 0, 0, -1, -2, -2, -2, -2, -1, 0};
            u16 *m = b->mirror; u16 ph = drawn * 3, rows = 201 - (headcopy[1] >> 8), j = 0;
            for (i = 0; i < rows; i++) { s16 a = wave[((ph >> 2) + j) & 15]; a = i < 18 ? a >> 1 : a; a += 2; *m = a | a << 4; m += i ? 12 : 12 + 28 * 1; j += i < 24 ? 5 : i < 60 ? 3 : 2; }
        }
        vec_lines(b->screen);
        if (b->y1 >= b->y0) vec_fill(b->screen + mulu16(b->y1, 120) + 80 + b->w1 * 2, 40 - w * 2, (mulu16(b->y1 - b->y0 + 1, 3) << 6) | w);
        wait_blit(); b->hold = s[-1] ? s[-1] : hold; eaten += n; drawn++;
        u16 used = t0 - now(), k = 32 + scene * 4;
        if (k < 80) { if (dbg[k] < used) { dbg[k] = used; dbg[k + 1] = drawn; } dbg[k + 2]++; tot[scene] += used >> 4; dbg[k + 3] = tot[scene] / dbg[k + 2]; }
    }
}
// ---- the logo and the credits: still pictures under a moving light, two buffers in turn
#define T_STILL (SHOW_FIELDS + 4)
#define PAGES 4
#define STILLMAX 42000
#define PACKMAX 40000
static const u16 page_at[PAGES + 1] = {0, 576, 864, 1152, 1440};
#define T_END (T_STILL + 1440)
static u8 *still[2]; static u16 *slist[2]; static volatile u16 ready;     // pages unpacked so far
static void still_list(u16 b) {
    q = slist[b]; const u8 *s = still[b] + 2 + mulu16(*(u16 *)still[b], 32);
    for (u16 i = 0; i < 16; i++) PUT(COLOR(i), 0);
    for (u16 i = 0; i < 4; i++, s += 40) { PUT(BPLPT(i), (u32)s >> 16); PUT(BPLPT(i) + 2, (u32)s); }
    PUT(DIWSTRT, TOP << 8 | 0x84); PUT(DIWSTOP, ((TOP + 200) & 255) << 8 | 0xbc); PUT(DDFSTRT, 0x38); PUT(DDFSTOP, 0xd0); PUT(BPL1MOD, 120); PUT(BPL2MOD, 120);
    PUT(BPLCON1, 0); PUT(BPLCON2, 0); PUT(BPLCON0, 0x4200); *q++ = 0xffff; *q++ = 0xfffe;
}
static void stills(u16 t) {
    static u16 page, told = 0xffff;
    while (page < PAGES - 1 && t >= page_at[page + 1]) page++;
    if (ready <= page) { dbg[17]++; return; }
    u16 b = page & 1, k = (t - page_at[page]) >> 1; const u16 *p = (const u16 *)(still[b] + 2) + mulu16(k, 16); u16 *c = slist[b] + 1;
    if (k >= *(u16 *)still[b]) return;
    for (u16 i = 0; i < 16; i++, c += 2) *c = *p++;
    if (told != page) { told = page; CUSTL(COP1LC) = (u32)slist[b]; dbg[16] = page + 1; }
}
void vbl_interrupt(void) {
    static u16 due = 4, slot; static u32 left; frame_count++;
    if (!running) return;
    u16 t = clock50;
    if (t >= T_END) { CUST(DMACON) = 0x000f; CUST(COLOR(0)) = 0; return; }
    clock50 = t + 1; music(t); dbg[19] = t;
    if (t >= T_STILL) { stills(t - T_STILL); return; }
    onscreen = next;                                // the Copper has just taken it
    if (t >= due) {
        if (drawn > next) { CUSTL(COP1LC) = (u32)buf[slot].list; due += buf[slot].hold; if (++slot == 3) slot = 0; next++; }
        else if (!finished) { dbg[18]++; if (dbg[18] < 9) dbg[20 + dbg[18]] = t; }
    }
    CUST(INTREQ) = 0x8004;
    dbg[19] = t; dbg[2] = drawn; dbg[3] = load_retries; left = loaded - eaten; if (loaded < FILE_SHOW_SIZE && (left >> 4) < dbg[4]) { dbg[4] = left >> 4; dbg[5] = t; }
}
static void *alloc(u32 n, u32 type) { void *p = sys_alloc(n, type | MEMF_CLEAR); if (!p) for (;;) CUST(COLOR(0)) = type & MEMF_CHIP ? 0xf00 : 0xf0f; return p; }
static void load(u16 f, u8 *dst) { load_part(f, 0, (load_size(f) + 511) >> 9, dst); }
static u16 spos, sdone;
static u16 more(void) {                 // one more track into the ring; 0: nothing to do now
    u16 total = (FILE_SHOW_SIZE + 511) >> 9, n = 11 - spos % 11;
    if (sdone == total) return 0;
    if (n > total - sdone) n = total - sdone;
    if (loaded + mulu16(n, 512) - eaten > SRING) return 0;
    load_part(FILE_SHOW, sdone, n, ring + mulu16(spos, 512));
    if (!spos) copy_longs(ring, ring + SRING, SPARE / 4);
    spos += n; if (spos == RINGT * 11) spos = 0;
    sdone += n; loaded += mulu16(n, 512);
    return 1;
}
void main(void) {
    for (u16 b = 0; b < 3; b++) { buf[b].screen = alloc(SCREEN, MEMF_CHIP); buf[b].list = alloc(6400, MEMF_CHIP); buf[b].y0 = 1; }
    for (u16 b = 0; b < 2; b++) { still[b] = alloc(STILLMAX, MEMF_CHIP); slist[b] = alloc(200, MEMF_CHIP); }
    check = alloc(24000, MEMF_CHIP); pcm = alloc(PCM + 512, MEMF_CHIP);
    void *track = alloc(LOAD_TRACKBUF, MEMF_CHIP), *track2 = alloc(LOAD_TRACKBUF, MEMF_CHIP); ring = alloc(SRING + SPARE, 0); u8 *packed = alloc(PACKMAX, 0);
    dbg[0] = 0x4442; dbg[1] = 0x4721; dbg[4] = 0xffff; dbg[6] = sys_avail(MEMF_CHIP) >> 4; dbg[7] = sys_avail(MEMF_FAST) >> 4;
    for (u16 y = 0; y < 200; y++) for (u16 i = 0; i < 20; i++) ((u16 *)check)[mulu16(y, 60) + i] = y & 1 ? 0xaaaa : 0x5555;
    sys_take(); load_init(track, 0); load_ahead(track2); CRA = 0; LO = 0xff; HI = 0xff; CRA = 0x11;
    CUST(COLOR(0)) = 0; *(void (**)(void))(sys_vbr + 0x64) = lev1; CUST(INTENA) = 0xc024;
    static const u16 dark[6] = {BPLCON0, 0x200, COLOR(0), 0, 0xffff, 0xfffe};
    u16 *d = buf[0].list; for (u16 i = 0; i < 6; i++) d[i] = dark[i];
    CUSTL(COP1LC) = (u32)d; CUST(COPJMP1) = 0; CUST(DMACON) = 0x87c0;
    load(FILE_SND0, pcm);
    spos = (u16)load_first(FILE_SHOW) % 11; sbase = mulu16(spos, 512);
    while (sdone < 80 && more()) { }
    running = 1;                                    // the show begins; everything else is read behind it
    load(FILE_SND1, pcm + FILE_SND0_SIZE); dbg[8] = clock50;
    while (sdone < (FILE_SHOW_SIZE + 511) >> 9) more();
    dbg[9] = clock50;
    static const u16 files[PAGES] = {FILE_STILL0, FILE_STILL1, FILE_STILL2, FILE_STILL3};
    for (u16 i = 0; i < PAGES; i++) {
        load(files[i], packed);
        if (i > 1) while (clock50 < T_STILL + page_at[i - 1] + 2) { }      // until its buffer is no longer on the screen
        lz_unpack(packed, load_size(files[i]), still[i & 1]); still_list(i & 1); ready = i + 1; dbg[10 + i] = clock50;
    }
    load_motor_off();
    for (;;) { }
}
