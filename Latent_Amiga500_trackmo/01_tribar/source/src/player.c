// Tribar replayer (Latent's Scanline replayer from the 40k intros, cut down to two Paula voices):
// one-bar patterns of 16 rows at 6 frames a row (125 BPM at 50 Hz), tracker effects. The song's
// hats channel plays on Paula 2 (right), the lead on Paula 3 (left); the drums, bass and pad
// channels are read by the mixer (mixer.c), ahead of time, into the stream on Paula 0 and 1.
// Here the pad channel only sets the stream's volume, at the moment it is heard. Notes for
// instruments the synth has not rendered yet are skipped.
#define SONG_DATA
#include "audio.h"
#include "song.h"

volatile u16 song_row, song_bar, song_frame;
volatile u8 song_end;

// MIDI note each instrument sounds at period 214 (drums: 60)
static const u8 native[I_COUNT] = { 60, 60, 60, 60, 60, 81, 88, 60 };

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

// two voices: the song channel each reads, its Paula channel, and its level against the stream
// (the stream's layers peak at about a third of a channel's range each)
static const u8 songch[2] = { C_HATS, C_LEAD }, paula[2] = { 2, 3 }, gain[2] = { 44, 40 };

static Voice ch[2];
static u8 tick;
static u16 fcount;

void voice_reset(Voice *v) { v->in = 0; v->fx = 0; v->vol = 0; v->trig = 0; }

void player_init(void) {
    u32 p = 214 << 4;
    for (int d = 0; d <= PMAX; d++) { ptab[d - PMIN] = (u16)((p + 8) >> 4); p = (p * 61858) >> 16; }
    p = 214 << 4;
    for (int d = -1; d >= PMIN; d--) { p = (p * 69433) >> 16; ptab[d - PMIN] = (u16)((p + 8) >> 4); }
    song_row = 0; song_bar = 0; song_end = 0; song_frame = 0; tick = 0; fcount = 0;
    voice_reset(&ch[0]); voice_reset(&ch[1]);
    CUST(DMACON) = 0x000f;
    for (int c = 0; c < 4; c++) CUST(AUDVOL(c)) = 0;
}

static u16 period_of(u8 ins, s16 note) {
    s16 d = note - native[ins];
    if (d < PMIN) d = PMIN;
    if (d > PMAX) d = PMAX;
    return ptab[d - PMIN];
}

static void trigger(Voice *h, u8 ins, u8 note) {
    const Inst *in = &inst[ins];
    if (!in->data) return;
    const s8 *d = in->data; u16 lenw = in->lenw;
    h->per = period_of(ins, note);
    if (h->fx == FX_OFFSET) { u16 off = (u16)h->par << 9; if (off < (lenw << 1)) { d += off; lenw -= off >> 1; } }
    h->in = in; h->start = d; h->lenw = lenw; h->ins = ins; h->note = note; h->target = h->per; h->vph = 0;
    h->trig = 1;
}

void voice_row(Voice *h, const u8 *ev) {
    u8 note = ev[0], iv = ev[1];
    h->fx = ev[2] >> 4; h->par = ev[2] & 15;
    if (!note) return;
    if (note == 0xff) { h->vol = 0; return; }
    h->vol = voltab[iv & 15];
    if (note == 0xfe) return;
    u8 ins = iv >> 4;
    if (h->fx == FX_PORTA && h->in) { h->target = period_of(ins, note); h->note = note; return; }
    trigger(h, ins, note);
}

u16 voice_frame(Voice *h, u8 tick, u16 fc) {
    u16 per = h->per;
    switch (h->fx) {
    case FX_ARP: {
        u8 k = fc % 3;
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
    case FX_VIB: h->vph += 2; per += (vsin[h->vph & 31] * (s16)h->par * (s16)(per >> 6)) >> 6; break;
    case FX_RETRIG: if (h->par && tick && tick % h->par == 0) trigger(h, h->ins, h->note); break;
    case FX_VOLDN: h->vol = h->vol > h->par ? h->vol - h->par : 0; break;
    case FX_DROP: per += (per >> 5) * (h->par + 1); if (per > 1700) per = 1700; h->per = per; break;
    }
    return per;
}

void player_frame(void) {
    if (song_end) return;
    fcount++;
    u16 trig_mask = 0;
    if (tick == 0) {
        u16 bar = song_row >> 4, r = song_row & 15;
        if (bar >= SONG_BARS) {
            song_end = 1; mix_stop();
            CUST(DMACON) = 0x000f;
            for (int c = 0; c < 4; c++) CUST(AUDVOL(c)) = 0;
            return;
        }
        song_bar = bar;
        for (int c = 0; c < 2; c++) { ch[c].trig = 0; voice_row(&ch[c], song_pat[song_order[songch[c]][bar]][r]); }
        const u8 *pe = song_pat[song_order[C_PAD][bar]][r];     // the stream's volume
        if (pe[0] && pe[0] != 0xff) { CUST(AUDVOL(0)) = voltab[pe[1] & 15]; CUST(AUDVOL(1)) = voltab[pe[1] & 15]; }
        song_row++;
    } else ch[0].trig = ch[1].trig = 0;

    for (int c = 0; c < 2; c++) {
        Voice *h = &ch[c];
        if (!h->in) continue;
        u16 per = voice_frame(h, tick, fcount);
        if (h->trig) {
            CUSTL(AUDLC(paula[c])) = (u32)h->start;
            CUST(AUDLEN(paula[c])) = h->lenw;
            trig_mask |= 1 << paula[c];
        }
        CUST(AUDPER(paula[c])) = per;
        CUST(AUDVOL(paula[c])) = (u16)(mulu16(h->vol, gain[c]) >> 6);
    }

    if (trig_mask) {
        u16 l = raster_line(), n = 3;
        CUST(DMACON) = trig_mask;
        while (n) { u16 m = raster_line(); if (m != l) { l = m; n--; } }
        CUST(DMACON) = 0x8000 | trig_mask;
        n = 3;
        while (n) { u16 m = raster_line(); if (m != l) { l = m; n--; } }
        for (int c = 0; c < 2; c++) if (trig_mask & (1 << paula[c])) {
            CUSTL(AUDLC(paula[c])) = (u32)ch[c].in->loop;
            CUST(AUDLEN(paula[c])) = ch[c].in->looplenw;
        }
    }
    song_frame++;
    if (++tick >= ROW_FRAMES) tick = 0;
}
