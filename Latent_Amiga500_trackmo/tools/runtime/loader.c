// Latent trackmo loader: our own MFM trackloader for DF0 (written for this section). See loader.h.
#include "loader.h"

#define CIAA_PRA (*(volatile u8 *)0xbfe001)    // bit 4 /TK0, bit 5 /RDY (active low)
#define CIAB_PRB (*(volatile u8 *)0xbfd100)    // bit 7 /MTR, 3 /SEL0, 2 /SIDE, 1 DIR, 0 /STEP
#define DSKPT   0x020
#define DSKLEN  0x024
#define DSKSYNC 0x07e
#define ADKCON  0x09e

#define TWORDS  (LOAD_TRACKBUF / 2)
#define SECWORDS 540                            // after the sync words: 270 raw longs
#define M 0x55555555UL

typedef struct { u32 off, packed, size; u16 flags, pad; } ltfile;
typedef struct { u32 magic; u16 count, pad; u32 staging; ltfile f[]; } lttable;

static inline const lttable *disk_table(void) { return (const lttable *)boot_table; }
static u16 *tbuf, *tnext;                       // the track being decoded; with load_ahead, the one being read
static u8 *staging;
static u8 prb = 0xff;
static s16 cyl = -1;                            // head position, -1 = unknown
static u8 motor;
static u32 bounce[128];                         // last, partial sector of a file

volatile u16 load_sectors, load_total, load_retries;

static void read_stop(void);
// at least n raster lines (64 us each); an interrupt in between only makes it longer
static void wait_lines(u16 n) {
    u8 last = (u8)(CUST(VHPOSR) >> 8);
    while (n) {
        u8 v = (u8)(CUST(VHPOSR) >> 8);
        if (v != last) { last = v; n--; }
    }
}

static void motor_on(void) {
    if (motor) return;
    CIAB_PRB = 0xff;
    CIAB_PRB = 0x7f;                            // /MTR low ...
    prb = 0x77;                                 // ... latched by selecting DF0
    CIAB_PRB = prb;
    for (u16 i = 0; i < 8000 && (CIAA_PRA & 0x20); i++) wait_lines(1);   // /RDY, at most 0.5 s
    motor = 1;
}

void load_motor_off(void) {
    if (!motor) return;
    read_stop();
    CIAB_PRB = prb | 0x88;                      // deselect, /MTR high ...
    CIAB_PRB = (prb | 0x80) & ~0x08;            // ... latched by selecting again
    CIAB_PRB = 0xff;
    prb = 0xff;
    motor = 0;
}

static void step(u8 out) {
    prb = out ? (prb | 2) : (prb & ~2);
    CIAB_PRB = prb;
    CIAB_PRB = prb & ~1;
    CIAB_PRB = prb;
    wait_lines(50);                             // 3 ms step rate
}

static void seek(s16 c) {
    if (cyl < 0) {                              // calibrate: step out until track 0
        for (u16 i = 0; i < 90 && (CIAA_PRA & 0x10); i++) step(1);
        cyl = 0;
    }
    if (c == cyl) return;
    while (cyl < c) { step(0); cyl++; }
    while (cyl > c) { step(1); cyl--; }
    wait_lines(300);                            // 18 ms head settle
}

static s16 have_track = -1, flying = -1;        // the track in tbuf; the one on its way into the other buffer
void (*load_idle)(void);

static void read_start(u16 t, u16 *to) {
    seek(t >> 1);
    u8 side = (t & 1) ? (prb & ~4) : (prb | 4);  // /SIDE low = upper head
    if (side != prb) { prb = side; CIAB_PRB = prb; wait_lines(2); }
    CUST(DSKLEN) = 0x4000;
    CUST(INTREQ) = 0x0002;
    CUSTL(DSKPT) = (u32)to;
    CUST(ADKCON) = 0x7f00;
    CUST(ADKCON) = 0x9500;                      // MFM precomp, word sync, fast (2 us)
    CUST(DSKSYNC) = 0x4489;
    CUST(DMACON) = 0x8210;
    CUST(DSKLEN) = 0x8000 | TWORDS;
    CUST(DSKLEN) = 0x8000 | TWORDS;
}
static u8 read_wait(void) {                     // 0 on timeout
    u16 n = 0;
    while (!(CUST(INTREQR) & 0x0002)) {         // a revolution is 200 ms; give up after 1 s
        if (load_idle) load_idle();
        wait_lines(1);
        if (++n > 16000) { CUST(DSKLEN) = 0x4000; return 0; }
    }
    CUST(DSKLEN) = 0x4000;
    CUST(INTREQ) = 0x0002;
    return 1;
}
static void read_stop(void) { if (flying >= 0) { CUST(DSKLEN) = 0x4000; CUST(INTREQ) = 0x0002; flying = -1; } }
// one raw read of track t into tbuf; 0 on timeout
static u8 read_raw(u16 t) {
    if (!tnext) { read_start(t, tbuf); return read_wait(); }
    if (have_track != (s16)t) {
        if (flying != (s16)t) { read_stop(); read_start(t, tnext); flying = t; }
        u8 ok = read_wait();
        flying = -1; have_track = -1;
        if (!ok) return 0;
        u16 *w = tbuf; tbuf = tnext; tnext = w; have_track = t;
    }
    if (flying < 0 && t < 159) { read_start(t + 1, tnext); flying = t + 1; }
    return 1;
}
void load_ahead(void *second_trackbuf_chip) { tnext = second_trackbuf_chip; have_track = flying = -1; }

static inline u32 dec(u32 o, u32 e) { return ((o & M) << 1) | (e & M); }

// decode the sectors of track t that belong to the file [s0, s0+ns); returns their bit mask
static u16 decode(u16 t, u32 s0, u16 ns, u16 tail, u8 *dst, u16 got) {
    const u16 *w = tbuf, *end = tbuf + TWORDS - SECWORDS - 1;
    while (w < end) {
        if (*w != 0x4489) { w++; continue; }
        while (*w == 0x4489 && w < end) w++;
        const u32 *p = (const u32 *)w;
        u32 info = dec(p[0], p[1]);
        u32 hsum = 0;
        for (u16 k = 0; k < 10; k++) hsum ^= p[k];
        if ((hsum & M) != dec(p[2 + 8], p[3 + 8]) || (u8)(info >> 24) != 0xff
            || (u8)(info >> 16) != t) { w++; continue; }
        u16 sec = (u8)(info >> 8);
        u32 ls = mulu16(t, 11) + sec;
        w += SECWORDS;
        if (sec > 10 || ls < s0 || ls >= s0 + ns || (got & (1 << sec))) continue;     // a sector may come twice; a bad copy must not replace a good one
        u16 idx = (u16)(ls - s0);
        u8 last = (idx == ns - 1) && tail;
        u32 *o = last ? bounce : (u32 *)(dst + ((u32)idx << 9));
        u32 dsum = 0;
        const u32 *od = p + 14, *ev = p + 14 + 128;
        for (u16 k = 0; k < 128; k++) {
            u32 a = od[k], b = ev[k];
            dsum ^= a ^ b;
            o[k] = dec(a, b);
        }
        if ((dsum & M) != dec(p[12], p[13])) continue;
        if (last) {
            u8 *d = dst + ((u32)idx << 9), *s = (u8 *)bounce;
            for (u16 k = 0; k < tail; k++) d[k] = s[k];
        }
        got |= 1 << sec;
    }
    return got;
}

void shrinkler_decrunch(const void *src, void *dst);

void load_init(void *trackbuf_chip, void *staging_buf) {
    tbuf = trackbuf_chip;
    staging = staging_buf;
    cyl = -1;
}

u16 load_count(void) { return disk_table()->count; }
u32 load_size(u16 n) { return disk_table()->f[n].size; }
u32 load_staging_size(void) { return disk_table()->staging; }

// ns sectors from s0 on; the last one gives only tail bytes when tail is not 0
static void span(u32 s0, u16 ns, u16 tail, u8 *dst) {
    motor_on();
    u16 t = (u16)(s0 / 11), t1 = (u16)((s0 + ns - 1) / 11);
    for (; t <= t1; t++) {
        u16 first = (u16)mulu16(t, 11);
        u16 lo = s0 > first ? (u16)(s0 - first) : 0;
        u16 hi = s0 + ns < first + 11u ? (u16)(s0 + ns - first) : 11;
        u16 want = (u16)(((1 << hi) - 1) & ~((1 << lo) - 1));
        u16 have = 0;
        for (u16 tries = 0; have != want; tries++) {
            if (tries) { load_retries++; read_stop(); have_track = -1; if ((tries & 3) == 0) cyl = -1; }   // recalibrate now and then
            if (read_raw(t)) have |= decode(t, s0, ns, tail, dst, have) & want;
        }
        load_sectors += hi - lo;
    }
}

u32 load_first(u16 n) { return disk_table()->f[n].off >> 9; }
void load_part(u16 n, u16 sector, u16 count, void *dest) { span(load_first(n) + sector, count, 0, dest); }

void load_file(u16 n, void *dest) {
    const ltfile *f = &disk_table()->f[n];
    u8 packed = f->flags & 1;
    u16 ns = (u16)((f->packed + 511) >> 9);
    load_total = ns;
    load_sectors = 0;
    span(f->off >> 9, ns, (u16)(f->packed & 511), packed ? staging : dest);
    if (packed) shrinkler_decrunch(staging, dest);
}
