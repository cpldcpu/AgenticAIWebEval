// Mechanism (plan 3.4): bars 36-48 of the song. A ring of 26 one-bit frames of 320x176 (one beat of 26 frames), the four
// planes of a lowres display point at four different frames of the ring: phase, phase - lag, phase - 2 lag, phase - 3 lag.
// Lag 0 is black line art, a larger lag leaves coloured trails (BPL4 = key ink, BPL3 yellow, BPL2 pink, BPL1 teal; the 16
// colours are the overprint of the inks on the cream paper). Phase, lag, speed and the copper bands that show other
// phases or a mirrored lower half come from the song position: nothing is drawn, only pointers move.
//
// The copper list is rebuilt in full every frame into the buffer that is not being read (COP1LC flips each frame), so the
// frame shown is the one after the vertical blank that built it. The shutter (the press that closes at the full stop of bar
// 47) is the display window plus two colour changes; the picture rows follow the window.
#include "mech.h"
#include "arena.h"
#include "loader.h"
#include "files.h"
#include "slug.h"
#include "cop.h"
#include "audio.h"

#define N 26
#define FB 7040
#define PIC_TOP 68                              // first screen line of the 176-line picture (the main area is lines 44..267)
#define PIC_H 176
#define BAND 44                                 // lines of a copper band: 4 bands

u16 prof_now(void);
u8 *mech_copy(u8 *dst, const u8 *src, u16 chunks);      // chunks of 32 bytes; returns dst behind them
u8 *mech_unpack(const u8 *stream, const u8 *prev, u8 *dst);

volatile u8 mech_ready;
static u8 *ring;
static u16 *lst[2];
static u8 cur_list, started;
static u32 fbase[N];
static u16 pal[16];
static const u16 slugcol[4] = { 0xfed, 0xbaa, 0x657, 0x214 };
static SlugField fph, flag, fptr;

// debug block of the type and mechanism parts (found in dumps by its marker): see proto/mech_dbg.py
volatile u16 mdbg[64] = { 0x4d36, 0x3721 };      // "M67!"

static volatile u8 have;                        // frames 0..have-1 are decoded
static const u8 *stream;                        // data/mech_ring.bin as loaded

// The ring is 26 x 7,040 bytes of the chip show pool (pool.h: pool_base + POOL_MECH), free from bar 24 (Run has ended).
void mech_init(u8 *ringmem) {
    lst[0] = arena_chip(768); lst[1] = arena_chip(768);
    if (!ringmem || !lst[0] || !lst[1]) { mdbg[9] = 0xdead; return; }   // no room: the part stays off
    ring = ringmem;
    for (u8 i = 0; i < N; i++) fbase[i] = (u32)ring + (u32)i * FB;
    // palette: index bit 0 = BPL1 teal, bit 1 = BPL2 pink, bit 2 = BPL3 yellow, bit 3 = BPL4 key; the inks multiply on the cream paper
    // (inks 0x099 0xf48 0xfd2, per channel (a * b + 7) / 15; any key bit: the key ink)
    pal[0] = 0xfed; pal[1] = 0x088; pal[2] = 0xf47; pal[3] = 0x024; pal[4] = 0xfc2; pal[5] = 0x071; pal[6] = 0xf31; pal[7] = 0x021; for (u8 i = 8; i < 16; i++) pal[i] = 0x214;
    mdbg[2] = (u16)((u32)ring >> 16); mdbg[3] = (u16)(u32)ring;
}

u32 mech_frame_addr(u8 i) { return fbase[i]; }

void mech_load_stream(u8 *tmp) { load_file(FILE_MECH_RING, tmp); stream = tmp; }

// decode frames first..last in order (frame 0: in place over zeros); the data must still be in the stream buffer
void mech_decode(u8 first, u8 last) {
    if (!fbase[0]) return;
    u16 t0 = frame_count;
    const u8 *s = stream;
    if (!first) {
        u32 *z = (u32 *)fbase[0];
        for (u16 i = 0; i < FB / 4; i++) z[i] = 0;         // frame 0 is decoded in place over zeros
    }
    for (u8 i = first; i <= last; i++) {
        u32 off = ((u32)s[16 + 4 * i] << 24) | ((u32)s[17 + 4 * i] << 16) | ((u32)s[18 + 4 * i] << 8) | s[19 + 4 * i];
        mech_unpack(s + off, i ? (const u8 *)fbase[i - 1] : (const u8 *)fbase[0], (u8 *)fbase[i]);
        have = i + 1;
    }
    u16 d = frame_count - t0;
    if (!first) { mdbg[4] = d; mdbg[5] = 1; mech_ready = 1; } else mdbg[27] = d;
    mdbg[28] = have;
}

// ---- the poster copy of the closed hold
static const u8 *hold_src; static u8 *hold_dst; static u32 hold_len;
static u16 hold_chunks_done;
void mech_hold_copy(const u8 *src, u8 *dst, u32 len) { hold_src = src; hold_dst = dst; hold_len = len; hold_chunks_done = 0; }

// ---- the script: what the ring does on each beat. speeds: 0 normal, 1 double, 2 reverse, 3 stutter (the first 6 frames repeat), 4 hold
enum { SN, SD, SR, SS, SH };
typedef struct { u8 lag, bands; u8 sp[4]; } Bar;
// bands: bit 0 three phases at once (bands show +0, +8, +16, +8), bit 1 the lower half mirrors the upper
static const Bar script[12] = {
    { 0, 0, { SN, SN, SN, SN } },       // 36: impact, black line art
    { 1, 0, { SN, SN, SN, SN } },       // 37: the first trail
    { 1, 0, { SN, SN, SN, SD } },
    { 2, 1, { SN, SN, SN, SN } },       // 39: three phases at once
    { 2, 0, { SN, SN, SN, SN } },
    { 2, 2, { SN, SN, SD, SD } },       // 41: mirrored lower half, double speed
    { 3, 0, { SN, SN, SN, SN } },
    { 4, 3, { SN, SN, SR, SS } },       // 43: the fill: reverse, then the roll stutters
    { 4, 1, { SN, SN, SN, SN } },
    { 4, 0, { SN, SN, SD, SN } },
    { 4, 3, { SN, SN, SN, SN } },       // 46: everything at once
    { 4, 0, { SN, SN, SS, SH } },       // 47: beat repeat, then the full stop (frame 0 held)
};

typedef struct { u8 ph, lag, bands; } MState;

static void mstate(u16 f, MState *m) {
    u16 bar = f / 104;
    if (bar > 11) bar = 11, f = 1247;
    u16 rem = f - bar * 104;
    u16 beat = rem / 26, pos = rem - beat * 26;
    const Bar *b = &script[bar];
    u16 ph;
    switch (b->sp[beat]) {
    case SD: ph = pos * 2; if (ph >= N) ph -= N; break;
    case SR: ph = pos ? N - pos : 0; break;
    case SS: ph = pos % 6; break;
    case SH: ph = 0; break;
    default: ph = pos; break;
    }
    m->ph = (u8)ph; m->lag = b->lag; m->bands = b->bands;
}

static u16 wrapi(s16 v) { while (v < 0) v += N; while (v >= N) v -= N; if (v >= have) v = have - 1; return (u16)v; }   // a frame not decoded yet: the last one there

// the pointers and modulo of one band whose first displayed picture row is y0; returns the key plane pointer
static u32 band(Cop *c, u8 b, u16 y0, const MState *m) {
    static const s8 skew[4] = { 0, 8, 16, 8 };
    s16 off = (m->bands & 1) ? skew[b] : 0;
    u8 mir = (m->bands & 2) && b >= 2;
    u16 row = mir ? (u16)(PIC_H - 1 - y0) : y0;
    u32 rb = mulu16(row, 40), key = 0;
    for (u8 p = 0; p < 4; p++) {                        // BPL1 teal = phase - 3 lag ... BPL4 key = phase
        u32 a = fbase[wrapi((s16)m->ph + off - (s16)((3 - p) * m->lag))] + rb;
        cop_ptr(c, p, a);
        key = a;
    }
    s16 mod = mir ? -80 : 0;
    cop_move(c, BPL1MOD, (u16)mod); cop_move(c, BPL2MOD, (u16)mod);
    return key;
}

static u32 build(u16 *list, const MState *m, u16 h) {
    Cop c; c.p = list; c.wrapped = 0;
    u16 T = CENTER - h, B = CENTER + h;
    if (h == 0) { T = CENTER - 1; B = CENTER + 1; }
    cop_move(&c, DIWSTRT, DIW_STRT(T)); cop_move(&c, DIWSTOP, DIW_STOP(B));
    cop_move(&c, DDFSTRT, 0x0038); cop_move(&c, DDFSTOP, 0x00d0);
    cop_move(&c, BPLCON0, 0x0200); cop_move(&c, BPLCON1, 0); cop_move(&c, BPLCON2, 0);
    cop_move(&c, COLOR(0), T > 44 ? 0x214 : 0xfed);
    for (u8 i = 1; i < 16; i++) cop_move(&c, COLOR(i), pal[i]);
    if (h == 0) {                                          // shut: no planes at all (the ring memory under the line is being overwritten by the poster)
        cop_wait(&c, B - 1, 0xdf); cop_move(&c, COLOR(0), 0x214);
        u16 sc0[4] = { slugcol[0], slugcol[1], slugcol[2], slugcol[3] };
        sc0[0] = 0x214;
        COP_SLUG(&c, slug_plane(0), slug_plane(1), sc0);
        cop_end(&c);
        return 0;
    }
    u16 lp = T > PIC_TOP ? T : PIC_TOP;                    // first picture line shown
    u16 b0 = (lp - PIC_TOP) / BAND;
    u32 key = band(&c, (u8)b0, lp - PIC_TOP, m);
    if (T > 44) { cop_wait(&c, T - 1, 0xdf); cop_move(&c, COLOR(0), 0xfed); }
    cop_wait(&c, lp - 1, 0xdf); cop_move(&c, BPLCON0, 0x4200);
    for (u8 b = b0 + 1; b < 4; b++) {
        u16 s = PIC_TOP + b * BAND;
        if (s >= B) break;
        cop_wait(&c, s - 1, 0xdf);
        band(&c, b, b * BAND, m);
    }
    if (B > PIC_TOP + PIC_H) { cop_wait(&c, PIC_TOP + PIC_H - 1, 0xdf); cop_move(&c, BPLCON0, 0x0200); }
    if (B < 300 && B - 1 < LINE_SLUG - 1) { cop_wait(&c, B - 1, 0xdf); cop_move(&c, COLOR(0), 0x214); }
    u16 sc[4] = { slugcol[0], slugcol[1], slugcol[2], slugcol[3] };
    if (B <= LINE_SLUG) sc[0] = 0x214;                   // the strip is outside the window: border colour
    COP_SLUG(&c, slug_plane(0), slug_plane(1), sc);
    if (B < 300 && B - 1 >= LINE_SLUG - 1) { cop_wait(&c, B - 1, 0xdf); cop_move(&c, COLOR(0), 0x214); }
    cop_end(&c);
    return key;
}

u8 mech_frame(u16 sf) {
    if (sf < MECH_FROM || sf >= MECH_TO || !mech_ready) return 0;
    u16 t0 = prof_now();
    u16 f = sf - MECH_FROM;
    u16 fd = started ? f + 1 : f;                       // the frame this list is shown in
    MState m; mstate(fd, &m);
    // the shutter: closes over 13 frames from the full stop, then stays shut until the Rainbow opens
    u16 h = 128;
    if (fd >= MECH_CLOSE - MECH_FROM) {
        u16 u = fd - (MECH_CLOSE - MECH_FROM);
        if (u >= 13) h = 0;
        else { u16 r = 13 - u; h = (u16)((mulu16(r, r) * 128) / 169); }      // quadratic ease-in
    }
    cur_list ^= 1;
    u32 key = build(lst[cur_list], &m, h);
    if (!started) {
        started = 1;
        slug_field_init(&fph, 9, 5, 2); slug_field_init(&flag, 14, 5, 1); slug_field_init(&fptr, 18, 5, 2);
        CUSTL(COP1LC) = (u32)lst[cur_list];
        CUST(COPJMP1) = 0;                              // this frame already shows the list
    } else {
        CUSTL(COP1LC) = (u32)lst[cur_list];
    }
    // one string a frame (a text frame stays far below a frame: 4,000 ticks a string)
    const u16 CL = MECH_CLOSE - MECH_FROM + 16;
    if (f == 0) { slug_clear(); slug_text(10, 5, "MECHANISM"); }
    else if (f == 1) slug_text(216, 5, "PH");
    else if (f == 2) slug_text(368, 5, "LAG");
    else if (f == 3) slug_text(484, 5, "BPL4");
    else if (f < CL) { slug_field(&fph, m.ph); slug_field(&flag, m.lag); slug_field(&fptr, (key >> 8) & 0xff); }
    else if (f == CL) slug_clear();                     // shut, nobody sees the strip: the Rainbow's caption goes in
    else if (f == CL + 1) slug_text(10, 5, "RAINBOW");
    else if (f == CL + 2) slug_text(232, 5, "FRAME");
    else if (f == CL + 3) slug_text(481, 5, "TOP");
    // the closed hold: the poster copy in slices
    if (hold_src && f >= MECH_CLOSE - MECH_FROM + 13) {   // the poster copy (the source may be slow RAM, which the blitter cannot read), 13 slices
        u16 total = (u16)(hold_len >> 5), per = (total + 12) / 13;
        if (hold_chunks_done < total) {
            u16 n = total - hold_chunks_done;
            if (n > per) n = per;
            mech_copy(hold_dst + ((u32)hold_chunks_done << 5), hold_src + ((u32)hold_chunks_done << 5), n);
            hold_chunks_done += n;
        }
    }
    u16 d = t0 - prof_now();
    mdbg[6]++; mdbg[16] = m.ph; mdbg[17] = m.lag; mdbg[18] = h;
    if (d > mdbg[7]) mdbg[7] = d;
    if (f >= MECH_CLOSE - MECH_FROM + 13 && d > mdbg[8]) mdbg[8] = d;      // the closed frames
    return 1;
}
