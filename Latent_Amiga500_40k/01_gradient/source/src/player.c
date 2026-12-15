// Latent replayer: 4 channels, one-bar patterns of 16 swung rows (5 and 4 vertical blanks,
// 166 BPM at 49.92 Hz), tracker effects, and a per-bar "loss" that corrupts the performance:
// wrong notes, sloppy timing and unstable tuning, fading out as the song "converges".
#include "audio.h"
#include "song.h"

volatile u16 song_row, song_bar;
volatile u8 song_tick, song_end, song_loss;
volatile u8 chan_trig[4], chan_vol[4], chan_note[4];

// MIDI note each instrument sounds at Paula period 214; drums: 60 = native
static const u8 native[I_COUNT] = { 60, 60, 60, 60, 60, 60, 40, 40, 64, 52, 52, 60 };
#define PITCHED(i) ((i) >= I_REESE && (i) <= I_PAD)

static const u8 voltab[16] = { 0, 1, 2, 4, 6, 9, 12, 16, 20, 25, 30, 36, 42, 49, 56, 64 };
static const u8 arps[16][2] = {
    {3, 7}, {4, 7}, {1, 7}, {7, 12}, {5, 7}, {3, 10}, {12, 24}, {1, 5},
    {3, 8}, {7, 10}, {5, 10}, {12, 15}, {2, 7}, {1, 13}, {0, 12}, {6, 12},
};
static const s8 vsin[32] = { 0, 3, 6, 9, 11, 13, 15, 16, 16, 16, 15, 13, 11, 9, 6, 3,
                             0, -3, -6, -9, -11, -13, -15, -16, -16, -16, -15, -13, -11, -9, -6, -3 };

#define PMIN (-48)
#define PMAX 9
static u16 ptab[PMAX - PMIN + 1];      // period for semitone offset d from the native pitch

typedef struct {
    const Inst *in;
    u8 ins, note, vol, fx, par, vph, delay, pins, pnote, pslot;
    u16 per, target;
} Ch;
static Ch ch[4];
static u8 tick, rowlen = 1;
static u16 fcount, rng = 0x5eed;

static u16 rnd(void) { u16 x = rng; x ^= x << 7; x ^= x >> 9; x ^= x << 8; return rng = x; }

void player_init(void) {
    u32 p = 214 << 4;                                  // 12.4 fixed point
    for (int d = 0; d <= PMAX; d++) { ptab[d - PMIN] = (u16)((p + 8) >> 4); p = (p * 61858) >> 16; }
    p = 214 << 4;
    for (int d = -1; d >= PMIN; d--) { p = (p * 69433) >> 16; ptab[d - PMIN] = (u16)((p + 8) >> 4); }
    song_row = 0; song_bar = 0; song_end = 0; tick = 0; rowlen = 1;
    for (int c = 0; c < 4; c++) { ch[c].in = 0; ch[c].fx = 0; ch[c].delay = 0; }
    CUST(DMACON) = 0x000f;
    for (int c = 0; c < 4; c++) CUST(AUDVOL(c)) = 0;
}

static u16 period_of(u8 ins, s16 note) {
    s16 d = note - native[ins];
    if (d < PMIN) d = PMIN;
    if (d > PMAX) d = PMAX;
    return ptab[d - PMIN];
}

static u16 trig_mask;

static void trigger(int c, u8 ins, u8 note) {
    Ch *h = &ch[c];
    const Inst *in = &inst[ins];
    const s8 *d = in->data; u16 lenw = in->lenw;
    if (note >= 0x80) { u16 off = slot_offset(note & 0x3f); d += off; lenw -= off >> 1; h->per = 214; }
    else h->per = period_of(ins, note);
    if (h->fx == FX_OFFSET) { u16 off = (u16)h->par << 8; if (off < (lenw << 1)) { d += off; lenw -= off >> 1; } }
    h->in = in; h->ins = ins; h->note = note; h->target = h->per;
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
    if (note == 0xff) { h->vol = 0; h->delay = 0; return; }
    h->vol = voltab[iv & 15];
    if (note == 0xfe) return;
    u8 ins = iv >> 4;
    if (h->fx == FX_PORTA && h->in) { h->target = period_of(ins, note); h->note = note; return; }
    u8 loss = song_loss;
    if (loss && PITCHED(ins) && note < 0x80) {         // wrong notes
        u16 r = rnd();
        if ((r & 15) < (loss >> 1)) note += (s8)((r >> 4) % 11) - 5;
    }
    if (loss >= 4 && (rnd() & 15) < loss / 3) {        // late by one or two frames
        h->delay = 1 + (rnd() & 1); h->pins = ins; h->pnote = note;
        return;
    }
    trigger(c, ins, note);
}

void player_frame(void) {
    for (int c = 0; c < 4; c++) chan_trig[c] = 0;
    if (song_end) return;
    fcount++;
    trig_mask = 0;
    if (tick == 0) {
        u16 bar = song_row >> 4, r = song_row & 15;
        if (bar >= SONG_BARS) {
            song_end = 1; CUST(DMACON) = 0x000f;
            for (int c = 0; c < 4; c++) CUST(AUDVOL(c)) = 0;
            return;
        }
        song_bar = bar; song_loss = song_lossv[bar];
        rowlen = (r & 1) ? 4 : 5;
        for (int c = 0; c < 4; c++) event(c, song_pat[song_order[c][bar]][r]);
        song_row++;
    }
    song_tick = tick;

    for (int c = 0; c < 4; c++) {
        Ch *h = &ch[c];
        if (h->delay && !--h->delay) trigger(c, h->pins, h->pnote);
        if (!h->in) continue;
        u16 per = h->per;
        switch (h->fx) {
        case FX_ARP: {
            u8 k = fcount % 3;
            s16 n = h->note + (k ? arps[h->par][k - 1] : 0);
            per = period_of(h->ins, n);
            break;
        }
        case FX_SLIDE_UP: per -= h->par << 1; if ((s16)per < 124) per = 124; h->per = per; break;
        case FX_SLIDE_DN: per += h->par << 1; if (per > 1700) per = 1700; h->per = per; break;
        case FX_PORTA:
            if (per < h->target) { per += h->par << 2; if (per > h->target) per = h->target; }
            else if (per > h->target) { per -= h->par << 2; if (per < h->target) per = h->target; }
            h->per = per;
            break;
        case FX_VIB: h->vph += 3; per += (vsin[h->vph & 31] * (s16)h->par) >> 3; break;
        case FX_RETRIG: if (h->par && tick && tick % h->par == 0) trigger(c, h->ins, h->note); break;
        case FX_VOLDN: h->vol = h->vol > h->par ? h->vol - h->par : 0; break;
        case FX_DROP: per += (per >> 5) * (h->par + 1); if (per > 1700) per = 1700; h->per = per; break;
        }
        if (song_loss && PITCHED(h->ins)) per += (s16)((rnd() & 15) - 8) * song_loss >> 3;   // unstable tuning
        CUST(AUDPER(c)) = per;
        CUST(AUDVOL(c)) = h->vol;
        chan_vol[c] = h->vol;
    }

    if (trig_mask) {
        u16 l = raster_line(), n = 3;
        CUST(DMACON) = trig_mask;               // stop: Paula reloads LC/LEN on the restart
        while (n) { u16 m = raster_line(); if (m != l) { l = m; n--; } }
        CUST(DMACON) = 0x8000 | trig_mask;
        n = 3;
        while (n) { u16 m = raster_line(); if (m != l) { l = m; n--; } }
        for (int c = 0; c < 4; c++) if (trig_mask & (1 << c)) {   // loop part, latched at sample end
            CUSTL(AUDLC(c)) = (u32)ch[c].in->loop;
            CUST(AUDLEN(c)) = ch[c].in->looplenw;
        }
    }
    if (++tick >= rowlen) tick = 0;
}
