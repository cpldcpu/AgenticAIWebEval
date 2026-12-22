// OFFSET replayer: the song clock (rows alternate 7 and 6 frames), Paula 2 (right: hats and percussion) and
// Paula 3 (left: the lead), the stream volume, and the cue table for the visuals.
//
// Retrigger without a busy-wait in the normal case: the vertical blank starts with music_a(), which decodes the
// frame's events and turns the DMA of the retriggered channels off; the show does its own work; music_b() writes
// pointers, period and volume and turns the DMA on (it spins only if the show was too quick to leave PAD_GAP ticks
// between off and on, counted in music_gap_spins). The loop pointers of a sample are set by the audio interrupt
// (stream.asm lev4) that the channel raises when it starts the sample.
#include "audio.h"

volatile u16 song_frame, song_row, song_bar;
volatile u8 song_end, song_on;
volatile u16 music_gap_spins, music_retrigs, music_unloaded, music_ticks;
volatile u16 cue_bar, cue_row, cue_section;
CueEv cue_kick, cue_snare, cue_aux, cue_pad, cue_keys, cue_bass, cue_lead, cue_top;
volatile u32 loop_lc[4];                         // read by the audio interrupt
volatile u16 loop_len[4];

static const s8 vsin[32] = { 0, 3, 6, 9, 11, 13, 15, 16, 16, 16, 15, 13, 11, 9, 6, 3, 0, -3, -6, -9, -11, -13, -15, -16, -16, -16, -15, -13, -11, -9, -6, -3 };

void voice_init(Voice *v, const Ev10 *ev, u16 shift) {
    v->ev = ev; v->shift = shift; v->per = v->cur = 0; v->vol = v->fx = v->par = v->vph = v->ins = v->note = v->key = 0;
}

// render.mjs runVoice, one frame: an event on a row's first frame, effects from the second frame on
void voice_step(Voice *v, u16 row, u8 tick) {
    const Ev10 *e = v->ev;
    v->key = 0;
    if (tick == 0) {
        if (e->row != 0xffff && (u16)(e->row + v->shift) == row) {
            v->ev = e + 1;
            if (e->note == 0xff) { v->vol = 0; v->fx = 0; }
            else {
                v->fx = e->fx; v->par = e->par;
                if (e->note) { v->ins = e->ins; v->per = e->per; v->vol = e->vol; v->vph = 0; v->note = e->note; v->key = 1; }
            }
        }
    } else {
        switch (v->fx) {
        case FX_SLIDE_UP: v->per = v->per - v->par < 124 ? 124 : v->per - v->par; break;
        case FX_SLIDE_DN: v->per = v->per + v->par > 1700 ? 1700 : v->per + v->par; break;
        case FX_VIB: v->vph += 2; break;
        case FX_VOLDN: v->vol = v->vol > v->par ? v->vol - v->par : 0; break;
        case FX_VOLUP: v->vol = v->vol + v->par > 64 ? 64 : v->vol + v->par; break;
        }
    }
    u16 p = v->per;
    if (v->fx == FX_VIB && p) {
        s32 m = muls16(vsin[v->vph & 31], (s16)(v->par * (p >> 6)));
        p += (s16)(m >> 6);
    }
    v->cur = p;
}

static Voice vl, vp;                              // lead (Paula 3), top (Paula 2)
static const Ev4 *c_kick, *c_snare, *c_aux, *c_pad, *c_keys;
static const Ev10 *c_bass;
static u16 row, tick;
static volatile u8 go, playing;
static u8 trig, trig_n;
static u16 gap_t;
static const u8 *tptr[4];
static u16 tlen[4];
static const Smp *tsmp[4];

static void cue_set(CueEv *c, u8 id, u8 a) { c->id = id; c->a = a; c->frame = song_frame; c->n++; }

void music_init(void) {
    voice_init(&vl, EV10(SONG_OFF_LEAD), 0);
    voice_init(&vp, EV10(SONG_OFF_TOP), 0);
    c_kick = EV4(SONG_OFF_KICK); c_snare = EV4(SONG_OFF_SNARE); c_aux = EV4(SONG_OFF_AUX); c_pad = EV4(SONG_OFF_PAD); c_keys = EV4(SONG_OFF_KEYS);
    c_bass = EV10(SONG_OFF_BASS);
    row = 0; tick = 0; song_frame = 0; song_end = 0; song_on = 0; go = 0; playing = 0;
    CUST(DMACON) = 0x000f;
    for (u8 c = 0; c < 4; c++) CUST(AUDVOL(c)) = 0;
}

void music_go(void) { go = 1; }

static void music_stop(void) {
    song_end = 1;
    mix_stop();
    CUST(DMACON) = 0x000f;
    for (u8 c = 0; c < 4; c++) CUST(AUDVOL(c)) = 0;
    CUST(INTENA) = 0x0600;
}

static void cue_row_events(void) {
    cue_bar = row >> 4; cue_row = row & 15;
    u16 b = row >> 4, s = 0;
    static const u8 sec[SONG_NSECTIONS] = { SONG_SECTION_BARS };
    while (s + 1 < SONG_NSECTIONS && b >= sec[s + 1]) s++;
    cue_section = s;
    if (c_kick->row == row) { cue_set(&cue_kick, c_kick->a, 0); c_kick++; }
    if (c_snare->row == row) { cue_set(&cue_snare, c_snare->a, 0); c_snare++; }
    if (c_aux->row == row) { cue_set(&cue_aux, c_aux->a, 0); c_aux++; }
    if (c_pad->row == row) { cue_set(&cue_pad, c_pad->a, 0); c_pad++; }
    if (c_keys->row == row) { cue_set(&cue_keys, c_keys->a, c_keys->b); c_keys++; }
    if (c_bass->row == row) { if (c_bass->note && c_bass->note < 0xfe) cue_set(&cue_bass, c_bass->ins, c_bass->note); c_bass++; }
}

// the stream: Paula 0 (left) and 1 (right) play the two rings, 16384 bytes each, at period 313: one 227-byte tick per frame
static void stream_start(void) {
    const u8 *r = mix_ring();
    CUSTL(AUDLC(0)) = (u32)r; CUSTL(AUDLC(1)) = (u32)r + RING;
    CUST(AUDLEN(0)) = RING / 2; CUST(AUDLEN(1)) = RING / 2;
    CUST(AUDPER(0)) = ST_PERIOD; CUST(AUDPER(1)) = ST_PERIOD;
    CUST(AUDVOL(0)) = 0; CUST(AUDVOL(1)) = 0;                // music_b sets the row's volume right after
    CUST(DMACON) = 0x8003;
}

void music_a(void) {
    u16 t0 = prof_now();
    trig = 0;
    if (!playing) {
        if (!go) return;
        playing = 1; song_on = 1; song_frame = 0;
        stream_start();
    } else if (!song_end) song_frame++;
    if (song_end) return;
    if (tick == 0) {
        if (row >= SONG_ROWS) { music_stop(); return; }
        song_row = row; song_bar = row >> 4;
    }
    voice_step(&vl, row, tick);
    voice_step(&vp, row, tick);
    static Voice *const vs[2] = { &vp, &vl };       // by Paula channel 2, 3
    for (u8 k = 0; k < 2; k++) {
        Voice *v = vs[k]; u8 ch = 2 + k;
        if (!v->key) continue;
        const Smp *s = &SMPS[v->ins];
        if (!file_loaded[s->file]) { music_unloaded++; v->vol = 0; continue; }
        tsmp[ch] = s; tptr[ch] = file_base[s->file] + smp_off[v->ins]; tlen[ch] = s->len >> 1;
        trig |= 1 << ch;
        cue_set(k ? &cue_lead : &cue_top, v->ins, v->note);
    }
    if (trig) { CUST(DMACON) = trig; gap_t = prof_now(); music_retrigs++; }
    u16 d = t0 - prof_now();
    if (d > music_ticks) music_ticks = d;
}

void music_b(void) {
    if (!playing || song_end) return;
    u16 t0 = prof_now();
    if (tick == 0) { u8 v = SV[row]; CUST(AUDVOL(0)) = v; CUST(AUDVOL(1)) = v; }
    u8 first = tick == 0;
    static Voice *const vs[2] = { &vp, &vl };
    for (u8 k = 0; k < 2; k++) {
        Voice *v = vs[k]; u8 ch = 2 + k;
        if (v->cur) CUST(AUDPER(ch)) = v->cur;
        CUST(AUDVOL(ch)) = v->vol;
        if (trig & (1 << ch)) {
            const Smp *s = tsmp[ch];
            CUSTL(AUDLC(ch)) = (u32)tptr[ch];
            CUST(AUDLEN(ch)) = tlen[ch];
            loop_lc[ch] = (u32)tptr[ch] + s->lstart; loop_len[ch] = s->llen >> 1;
            CUST(INTREQ) = 0x80 << ch;               // a stale flag must not fire the loop set-up early
        }
    }
    if (trig) {
        if ((u16)(gap_t - prof_now()) < PAD_GAP) { music_gap_spins++; while ((u16)(gap_t - prof_now()) < PAD_GAP) { } }
        CUST(INTENA) = 0x8000 | (trig << 7);
        CUST(DMACON) = 0x8000 | trig;
    }
    if (first) cue_row_events();                    // after the show's work: the cue table follows the frame
    if (++tick >= row_frames(row)) { tick = 0; row++; }
    u16 d = t0 - prof_now();
    if (d > music_ticks) music_ticks = d;
}
