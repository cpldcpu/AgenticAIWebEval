// Scanline replayer: 4 channels, one-bar patterns of 16 rows at 6 frames per row (125 BPM at
// 50 Hz), tracker effects. Notes for instruments the synth has not rendered yet are skipped.
#include "audio.h"
#include "song.h"

volatile u16 song_row, song_bar;
volatile u8 song_tick, song_end;
volatile u16 notes_skipped;               // notes whose instrument was not ready: must stay 0
volatile u8 chan_trig[4], chan_vol[4], chan_note[4];

// MIDI note each instrument sounds at period 214 (drums: 60)
static const u8 native[I_COUNT] = { 60, 60, 60, 60, 60, 38, 59, 76, 57, 69, 60 };

static const u8 voltab[16] = { 0, 2, 4, 6, 9, 12, 15, 19, 23, 28, 33, 38, 44, 50, 57, 64 };
static const u8 arps[16][2] = {
    {3, 7}, {4, 7}, {7, 12}, {3, 10}, {4, 11}, {5, 9}, {12, 24}, {7, 15},
    {3, 8}, {4, 9}, {5, 10}, {12, 15}, {2, 7}, {0, 12}, {12, 19}, {6, 12},
};
static const s8 vsin[32] = { 0, 3, 6, 9, 11, 13, 15, 16, 16, 16, 15, 13, 11, 9, 6, 3,
                             0, -3, -6, -9, -11, -13, -15, -16, -16, -16, -15, -13, -11, -9, -6, -3 };

#define PMIN (-48)
#define PMAX 9
static u16 ptab[PMAX - PMIN + 1];

typedef struct { const Inst *in; u8 ins, note, vol, fx, par, vph; u16 per, target, was; } Ch;
static Ch ch[4];
static u8 tick;
static u16 fcount, trig_mask;

void player_init(void) {
    u32 p = 214 << 4;
    for (int d = 0; d <= PMAX; d++) { ptab[d - PMIN] = (u16)((p + 8) >> 4); p = (p * 61858) >> 16; }
    p = 214 << 4;
    for (int d = -1; d >= PMIN; d--) { p = (p * 69433) >> 16; ptab[d - PMIN] = (u16)((p + 8) >> 4); }
    song_row = 0; song_bar = 0; song_end = 0; tick = 0;
    for (int c = 0; c < 4; c++) { ch[c].in = 0; ch[c].fx = 0; ch[c].was = 0; }
    trig_mask = 0;
    CUST(DMACON) = 0x000f;
    for (int c = 0; c < 4; c++) CUST(AUDVOL(c)) = 0;
}

static u16 period_of(u8 ins, s16 note) {
    s16 d = note - native[ins];
    if (d < PMIN) d = PMIN;
    if (d > PMAX) d = PMAX;
    return ptab[d - PMIN];
}

static void trigger(int c, u8 ins, u8 note) {
    Ch *h = &ch[c];
    const Inst *in = &inst[ins];
    if (!in->data) { notes_skipped++; return; }
    const s8 *d = in->data; u16 lenw = in->lenw;
    h->per = period_of(ins, note);
    if (h->fx == FX_OFFSET) { u16 off = (u16)h->par << 9; if (off < (lenw << 1)) { d += off; lenw -= off >> 1; } }
    h->in = in; h->ins = ins; h->note = note; h->target = h->per; h->vph = 0;
    CUSTL(AUDLC(c)) = (u32)d;
    CUST(AUDLEN(c)) = lenw;
    trig_mask |= 1 << c;
    chan_trig[c] = ins; chan_note[c] = note;
}

static void event(int c, const u8 *ev) {
    Ch *h = &ch[c];
    u8 note = ev[0], iv = ev[1];
    h->fx = ev[2] >> 4; h->par = ev[2] & 15;
    if (!note) return;
    if (note == 0xff) { h->vol = 0; return; }
    h->vol = voltab[iv & 15];
    if (note == 0xfe) return;
    u8 ins = iv >> 4;
    if (h->fx == FX_PORTA && h->in) { h->target = period_of(ins, note); h->note = note; return; }
    trigger(c, ins, note);
}

// A channel is started again in three steps. Its DMA goes off at the very start of the frame. Paula then
// still finishes the word it is playing, and a word it has already asked for: up to four samples at the old
// period. If the DMA comes back before that, the channel goes on as if nothing had happened, and the new note is
// lost. So the other work of the frame is done first, then the rest of that time is waited for, and only then
// come the new registers and the DMA. The loop is set one frame later (every sample is longer than a frame).
FAST void player_frame(void) {
    for (int c = 0; c < 4; c++) {
        chan_trig[c] = 0;
        if (trig_mask & (1 << c)) { CUSTL(AUDLC(c)) = (u32)ch[c].in->loop; CUST(AUDLEN(c)) = ch[c].in->looplenw; }
    }
    trig_mask = 0;
    if (song_end) return;
    fcount++;
    u16 off_at = 0, lines = 0;
    if (tick == 0) {
        u16 bar = song_row >> 4, r = song_row & 15;
        if (bar >= SONG_BARS) {
            song_end = 1; CUST(DMACON) = 0x000f;
            for (int c = 0; c < 4; c++) CUST(AUDVOL(c)) = 0;
            return;
        }
        u16 off = 0;
        for (int c = 0; c < 4; c++) {
            const u8 *ev = song_pat[song_order[c][bar]][r];
            if (!ev[0] || ev[0] >= 0xfe || !inst[ev[1] >> 4].data) continue;
            if ((ev[2] >> 4) == FX_PORTA && ch[c].in) continue;
            off |= 1 << c;
            u16 n = 3 + (u16)(mulu16(ch[c].was, 9) >> 9);        // four samples of was / 227 lines each, rounded up, and one line
            if (n > lines) lines = n;
        }
        CUST(DMACON) = off; off_at = raster_line();
        song_bar = bar;
        for (int c = 0; c < 4; c++) event(c, song_pat[song_order[c][bar]][r]);
        song_row++;
    }
    song_tick = tick;

    u16 pers[4];
    for (int c = 0; c < 4; c++) {
        Ch *h = &ch[c];
        if (!h->in) continue;
        u16 per = h->per;
        switch (h->fx) {
        case FX_ARP: {
            u8 k = fcount % 3;
            per = period_of(h->ins, h->note + (k ? arps[h->par][k - 1] : 0));
            break;
        }
        case FX_SLIDE_UP: per -= h->par; if ((s16)per < 124) per = 124; h->per = per; break;
        case FX_SLIDE_DN: per += h->par; if (per > 1700) per = 1700; h->per = per; break;
        case FX_PORTA:
            if (per < h->target) { per += h->par << 1; if (per > h->target) per = h->target; }
            else if (per > h->target) { per -= h->par << 1; if (per < h->target) per = h->target; }
            h->per = per;
            break;
        case FX_VIB: h->vph += 2; per += (vsin[h->vph & 31] * (s16)h->par * (s16)(per >> 6) + 32) >> 6; break;
        case FX_VOLDN: h->vol = h->vol > h->par ? h->vol - h->par : 0; break;
        case FX_DROP: per += (per >> 5) * (h->par + 1); if (per > 1700) per = 1700; h->per = per; break;
        }
        pers[c] = per;
    }
    if (trig_mask) for (;;) {
        s16 gone = (s16)(raster_line() - off_at);
        if (gone < 0) gone += 313;
        if (gone >= (s16)lines) break;
    }
    for (int c = 0; c < 4; c++) {
        Ch *h = &ch[c];
        if (!h->in) continue;
        CUST(AUDPER(c)) = h->was = pers[c];
        chan_vol[c] = h->vol;
#ifdef SOLO                                 // test builds: one channel alone (build.mjs --define SOLO=3)
        if (c != SOLO) { CUST(AUDVOL(c)) = 0; continue; }
#endif
        CUST(AUDVOL(c)) = h->vol;
    }
    if (trig_mask) CUST(DMACON) = 0x8000 | trig_mask;
    if (++tick >= ROW_FRAMES) tick = 0;
}
