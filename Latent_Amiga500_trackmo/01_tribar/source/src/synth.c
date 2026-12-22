// Tribar synth (Latent's engine from the 40k intros, a new sound set). Integer only (68000).
// It renders one sound per synth_step() call, in the order of the song's render plan (song.h),
// so the main program can run it in the background while the demo plays.
//
// Two rates:
// - Paula instruments: R = 3546895 / 214 = 16574 Hz, signed bytes in chip RAM, played by the
//   replayer (hats on Paula 2, the lead on Paula 3). Behind each one ECHO_PAD bytes for the
//   mixer, which resamples the lead for its echo.
// - stream sounds: RS = 3546895 / 313 = 11332 Hz, unsigned bytes with an offset (audio.h), read
//   by the mixer: pads (one-beat stereo loops), bass notes, kick and snare.
//
// Tonal loops hold a whole number of cycles (pads: phase steps from song.mjs; the pluck: n/L
// below), so every loop is seamless.
#include "hw.h"
#include "audio.h"
#include "song.h"

u16 peak_abs(const s16 *src, u16 n);
void to_s8(s8 *dst, const s16 *src, u16 n, s16 scale);
void to_u8(u8 *dst, const s16 *src, u16 n, s16 scale, u16 off);
void clear16(s16 *dst, u16 n);
void osc_add(s16 *dst, u16 n, u32 phase, u32 inc, const s16 *table);
void mul_env(s16 *dst, const s16 *src, const s16 *env, u16 n);
s16 lp_shift(s16 *buf, u16 n, u16 shift, s16 state);
void copy16(s16 *dst, const s16 *src, u16 n);
u16 sine_amp(s16 *dst, u16 n, u16 phase, u16 inc, s16 amp, const s16 *sine);

static inline s16 mulq15(s16 a, s16 b) {
    s32 r = a;
    __asm__("muls.w %1,%0\n\tadd.l %0,%0\n\tswap %0" : "+d"(r) : "dmi"(b));
    return (s16)r;
}
static inline s16 clamp16(s32 v) { return (s16)(v > 32767 ? 32767 : v < -32767 ? -32767 : v); }

Inst inst[16];
u8 *pad_src[16][2], *bass_src[16], *drum_src[2];
s16 sine[1024];                         // Q15, shared with the visuals
static s16 saws[3][1024];               // band-limited saws: 24, 12 and 6 harmonics, amplitude 4096
static u16 rng = 0xace1;
static s16 *tmp;
static s8 *chip;
static u8 *spool;
static s8 *zero;
volatile u16 synth_done, synth_late;
volatile u16 synth_dbg[2 + 64] = { 0x5359, 0x4e21 };   // debug: 'SYN!', then the frame each step of the plan finished
extern volatile u16 frame_count;
extern volatile u16 song_frame;
extern volatile u8 running;

static s16 noise(void) { u16 x = rng; x ^= x << 7; x ^= x >> 9; x ^= x << 8; rng = x; return (s16)x; }

static void make_sine(void) {
    for (int i = 0; i < 512; i++) {
        s32 x = (s32)i * 64;
        s32 p = (x * (32768 - x)) >> 13;
        s32 q = (p * 7373 >> 15) * p >> 15;
        s32 v = p + q - (p * 7373 >> 15);
        if (v > 32767) v = 32767;
        sine[i] = (s16)v; sine[i + 512] = (s16)-v;
    }
}

static void make_saw(s16 *saw, int nh) {
    s32 peak = 1;
    s16 amp[25];                                 // 1/k, out of the loop: no division per sample
    for (int k = 1; k <= nh; k++) amp[k] = (s16)(32767 / k);
    for (u16 i = 0; i < 1024; i++) {
        s32 acc = 0; u16 idx = 0;
        for (int k = 1; k <= nh; k++) { idx = (idx + i) & 1023; acc += mulq15(sine[idx], amp[k]); }
        acc >>= 2; saw[i] = (s16)acc;
        if (acc < 0) acc = -acc;
        if (acc > peak) peak = acc;
    }
    u16 sc = (u16)((4096UL << 15) / (u32)peak);
    for (u16 i = 0; i < 1024; i++) saw[i] = mulq15(saw[i], (s16)sc);
}

// add `cycles` periods of a 1024-entry table over L samples (exact: Bresenham on the phase)
static void osc(s16 *o, u16 L, u16 cycles, const s16 *t, s16 vol, u16 ph0) {
    u32 step = (u32)cycles << 10;               // phase in 1/L units of a table entry
    u16 whole = (u16)(step / L), frac = (u16)(step % L);
    u16 idx = ph0 & 1023, acc = 0;
    for (u16 i = 0; i < L; i++) {
        o[i] += mulq15(t[idx], vol);
        idx = (idx + whole) & 1023;
        acc += frac; if (acc >= L) { acc -= L; idx = (idx + 1) & 1023; }
    }
}

// band-limited pulse of duty 1/d with nh harmonics, `cycles` periods over L samples
static void pulse_osc(s16 *o, u16 L, u16 cycles, int nh, int d, s16 vol) {
    for (int k = 1; k <= nh; k++) {
        s16 a = mulq15(sine[(k * (1024 / d)) & 1023], (s16)(32767 / k));  // sin(pi k / d) / k
        osc(o, L, cycles * k, sine, mulq15(a, vol), 256);                 // cos phase: a pulse
    }
}

// ---- storing -------------------------------------------------------------------------------------
// Paula: signed bytes at full scale, then ECHO_PAD bytes: the loop again, or silence
static s8 *store_hw(int n, s16 *src, u16 len, s16 loopoff) {
    u32 sc = (127UL << 16) / (u32)peak_abs(src, len);
    if (sc > 32767) sc = 32767;
    s8 *dst = chip;
    to_s8(dst, src, len, (s16)sc);
    for (u16 i = 0; i < ECHO_PAD; i++) dst[len + i] = loopoff >= 0 ? dst[loopoff + i] : 0;
    chip += (len + ECHO_PAD + 1) & ~1;
    if (loopoff >= 0) { inst[n].loop = dst + loopoff; inst[n].looplenw = (len - loopoff) >> 1; }
    else { inst[n].loop = zero; inst[n].looplenw = 2; }
    inst[n].lenw = len >> 1;
    inst[n].data = dst;                          // last: the player and the mixer test it
    return dst;
}
// stream: the sound at most off - 1 either way, plus the offset off (+ extra: the left pad
// carries the echo's offset)
static u8 *store_st(s16 *src, u16 len, u16 off, u16 extra) {
    u32 sc = ((u32)(off - 1) << 16) / (u32)peak_abs(src, len);
    if (sc > 32767) sc = 32767;
    u8 *dst = spool;
    to_u8(dst, src, len, (s16)sc, off + extra);
    spool += len;
    return dst;
}

typedef u32 Env;
#define ENV1 0x7fffffffUL
static inline s16 lev(Env e) { return (s16)(e >> 16); }
static inline Env decay(Env e, u16 k) { return e - mulu16((u16)(e >> 16), k); }
static u16 inc_hz16(u32 hz16) { return (u16)((hz16 << 12) / 16574); }    // Paula rate
static u16 inc_st16(u32 hz16) { return (u16)((hz16 << 12) / 11332); }    // stream rate

// ---- Paula: hats, shaker, the snare's crack ------------------------------------------------------
#define HAT_LEN 900
#define OHAT_LEN 5000
#define SHK_LEN 1600
#define CRK_LEN 2400
// noise, high-passed twice (and for the shaker lowpassed once: a softer band); decays by k a sample
static void hiss(s16 *o, u16 len, u16 k, int lp) {
    Env e = ENV1; s16 p1 = 0, p2 = 0, l = 0;
    for (u16 i = 0; i < len; i++) {
        s16 w = noise() >> 1, h1 = (s16)((w >> 1) - (p1 >> 1)); p1 = w;
        s16 h2 = (s16)((h1 >> 1) - (p2 >> 1)); p2 = h1;
        if (lp) { l = (s16)(l + ((h2 - l) >> 1)); h2 = l; }
        o[i] = mulq15(h2, lev(e));
        if ((i & 7) == 7) e = decay(e, k << 3);
    }
}
static void shaker(s16 *o) {                     // a soft rise, then a short fall
    hiss(o, SHK_LEN, 65536 / 260, 1);
    for (u16 i = 0; i < 240; i++) o[i] = mulq15(o[i], (s16)(i * 136));
}

// ---- Paula: the lead -----------------------------------------------------------------------------
// pluck: A5 = 314 cycles in 5914 samples. The loop is a pulse (duty 1/4, 8 harmonics) and a
// sine one cycle apart for a slow beat; in front of it the attack, the same tone plus partials
// 2, 3 and 5 that die before the loop begins. The player fades it (it is a loop: arps hold)
#define PL_L 5914
#define PL_ATT 1800
static s16 pulse_t[1024], sine_t[1024];
static void pluck(s16 *o) {
    s16 *cyc = o + PL_ATT;
    clear16(pulse_t, 1024);
    pulse_osc(pulse_t, 1024, 1, 8, 4, 12000);          // one cycle of the pulse, then a table oscillator
    for (u16 i = 0; i < 1024; i++) sine_t[i] = mulq15(sine[(i + 128) & 1023], 5000);
    clear16(cyc, PL_L);
    osc_add(cyc, PL_L, 0, (u32)((314ULL << 27) / PL_L), pulse_t);
    osc_add(cyc, PL_L, 0, (u32)((315ULL << 27) / PL_L), sine_t);
    for (u16 i = 0; i < PL_ATT; i++) o[i] = cyc[(u16)(PL_L - PL_ATT + i) % PL_L];
    static const u16 h[3] = { 2, 3, 5 }, amp[3] = { 8000, 6000, 3000 }, dk[3] = { 65536 / 500, 65536 / 300, 65536 / 160 };
    for (int k = 0; k < 3; k++) {
        u16 ph = 0, inc = inc_hz16(880UL * 16 * h[k]); Env e = ENV1;
        for (u16 i = 0; i < PL_ATT; i++) {
            ph += inc;
            o[i] = clamp16((s32)o[i] + mulq15(mulq15(sine[ph >> 6], (s16)amp[k]), lev(e)));
            e = decay(e, dk[k]);
        }
    }
}

// glass: E6 and its inharmonic partials, each fading at its own rate
#define BELL_LEN 11000
static void bell(s16 *o) {
    static const u16 hz[4] = { 1318, 2637, 3639, 5274 }, amp[4] = { 16000, 8000, 6000, 3500 },
                     dk[4] = { 65536 / 300, 65536 / 180, 65536 / 120, 65536 / 55 };   // per 16 samples
    clear16(o, BELL_LEN);
    for (int k = 0; k < 4; k++) {
        u16 ph = 0, inc = inc_hz16((u32)hz[k] * 16); Env e = ENV1;
        for (u16 i = 0; i < BELL_LEN; i += 16) {
            ph = sine_amp(o + i, BELL_LEN - i < 16 ? BELL_LEN - i : 16, ph, inc, mulq15((s16)amp[k], lev(e)), sine);
            e = decay(e, dk[k]);
        }
    }
    for (u16 i = 0; i < 40; i++) o[i] = clamp16((s32)o[i] + mulq15(noise() >> 2, (s16)((40 - i) * 500)));
}

#define NOISE_L 4096
static void noise_loop(s16 *o) { s16 p = 0; for (u16 i = 0; i < NOISE_L; i++) { s16 w = noise() >> 2; o[i] = w - (p >> 1); p = w; } }

// ---- stream: drums -------------------------------------------------------------------------------
// kick: a sine falling from 170 to 48 Hz, held, then a quick fall; a click on top; driven a little
static void kick(s16 *o) {
    u16 ph = 0; Env fe = ENV1, ae = ENV1;
    u16 base = inc_st16(48 * 16), sweep = inc_st16(122 * 16);
    for (u16 i = 0; i < KICK_LEN; i++) {
        ph += base + mulq15(sweep, lev(fe));
        s32 v = mulq15(sine[ph >> 6], lev(ae));
        if (i < 30) v += mulq15(noise() >> 1, (30 - i) * 700);
        v += v >> 1;
        o[i] = clamp16(v);
        fe = decay(fe, 65536 / 220);
        ae = decay(ae, i < 1400 ? 65536 / 5000 : 65536 / 500);
    }
}
// snare: two body tones, a noise tail and a clap (three bursts 8 ms apart) in front
static void snare(s16 *o) {
    u16 p1 = 0, p2 = 0, i1 = inc_st16(185 * 16), i2 = inc_st16(330 * 16);
    Env te = ENV1, ne = ENV1; s16 prev = 0, lp = 0;
    for (u16 i = 0; i < SNARE_LEN; i++) {
        p1 += i1; p2 += i2;
        s16 t = (s16)((mulq15(sine[p1 >> 6], lev(te)) >> 1) + (mulq15(sine[p2 >> 6], lev(te)) >> 2));
        s16 w = noise(), hp = (s16)((w >> 1) - (prev >> 1)); prev = w;
        lp = (s16)(lp + ((hp - lp) >> 1));
        s16 n = mulq15(lp, lev(ne));
        u16 c = i < 90 ? i : i < 180 ? i - 90 : i < 270 ? i - 180 : 999;     // clap bursts
        if (c < 90) n = (s16)(n + mulq15(hp, (s16)((90 - c) * 300)));
        o[i] = clamp16((s32)t + n + (n >> 1));
        te = decay(te, 65536 / 500);
        ne = decay(ne, i < 270 ? 0 : 65536 / 700);
    }
}

// ---- stream: bass --------------------------------------------------------------------------------
// a bright saw and a soft one beating slowly; a lowpass closes quickly after the attack (a plucked bass);
// the note fades out over its last half beat
static s16 *bassenv;
#define BASS_REL 2724                   // half a beat
static void bass(s16 *o, int n) {
    s16 *t = o + BASS_LEN;
    clear16(t, BASS_LEN);
    osc_add(t, BASS_LEN, 0, bass_def[n][1], saws[2]);         // body: a soft saw, a hair sharp
    osc_add(t, BASS_LEN, 0, bass_def[n][0], saws[0]);
    static const u8 sh[8] = { 0, 1, 1, 2, 2, 2, 3, 3 };        // the lowpass closes in steps of 454
    s16 a = 0, b = 0;
    for (u16 i = 0; i < BASS_LEN; i += ST_BLOCK) {
        u16 s = i / ST_BLOCK < 8 ? sh[i / ST_BLOCK] : 3;
        if (s) { a = lp_shift(t + i, ST_BLOCK, s, a); b = lp_shift(t + i, ST_BLOCK, s, b); }
        else { a = t[i + ST_BLOCK - 1]; b = a; }
    }
    // the envelope only where it is not flat: the attack and the last half beat
    clear16(o, BASS_REL); clear16(o + BASS_LEN - BASS_REL, BASS_REL);
    mul_env(o, t, bassenv, BASS_REL);
    copy16(o + BASS_REL, t + BASS_REL, BASS_LEN - 2 * BASS_REL);
    mul_env(o + BASS_LEN - BASS_REL, t + BASS_LEN - BASS_REL, bassenv + BASS_LEN - BASS_REL, BASS_REL);
}

// ---- stream: pads --------------------------------------------------------------------------------
// One beat, five voices, one saw each (left n cycles, right n + 1: the sides beat against each
// other), lowpassed twice; the filters run over a copy of the loop's end first, so the loop
// closes. 'P' pads duck on every beat (the kick) and carry four 16th-note plucks, left and
// right in turn.
#define WARM 1024
#define PUMP_LEN 2048
static s16 *cache, *work, *outb, *pump, *pluckenv;
static u8 cached[4];

static void pad_base(s16 *dst, const PadDef *d, int side) {
    s16 *o = work + WARM;
    clear16(o, PAD_LEN);
    for (int v = 0; v < 5; v++)
        osc_add(o, PAD_LEN, (u32)(v * 5 + side * 11) << 24, d->inc[v][side], saws[d->tab[v]]);
    copy16(work, o + PAD_LEN - WARM, WARM);
    lp_shift(work, WARM + PAD_LEN, 1, 0);
    lp_shift(work, WARM + PAD_LEN, 1, 0);
    copy16(dst, o, PAD_LEN);
}

static void pad(int n) {
    const PadDef *d = &pad_def[n];
    s16 *b = d->slot != 255 ? cache + (u32)d->slot * 2 * PAD_LEN : outb + PAD_LEN; // base, both sides
    if (d->slot == 255 || !cached[d->slot]) {
        pad_base(b, d, 0); pad_base(b + PAD_LEN, d, 1);
        if (d->slot != 255) cached[d->slot] = 1;
    }
    for (int side = 0; side < 2; side++) {
        s16 *s = b + side * PAD_LEN;
        if (d->pumped) {
            clear16(outb, PUMP_LEN);                          // the duck is over after PUMP_LEN
            mul_env(outb, s, pump, PUMP_LEN);
            copy16(outb + PUMP_LEN, s + PUMP_LEN, PAD_LEN - PUMP_LEN);
            for (int k = side; k < 4; k += 2) {                 // 16ths 0 and 2 left, 1 and 3 right
                s16 *t = work;
                clear16(t, ST_ROW);
                osc_add(t, ST_ROW, 0, d->arp[k], saws[1]);
                osc_add(t, ST_ROW, 0x400000, d->arp[k], saws[1]);
                mul_env(outb + k * ST_ROW, t, pluckenv, ST_ROW);
            }
            s = outb;
        }
        pad_src[n][side] = store_st(s, PAD_LEN, O_PAD, side ? 0 : O_ECHO);
    }
}

// ---- steps ---------------------------------------------------------------------------------------
#define CACHE (4UL * 2 * PAD_LEN)
#define WORK (2 * BASS_LEN)             // the bass: its oscillators, then the note
#define OUTB (3 * PAD_LEN)            // the output, then an uncached base (both sides)

void synth_init(s8 *chip_pool, s16 *scratch) {
    chip = chip_pool; tmp = scratch;
    zero = chip; chip[0] = chip[1] = chip[2] = chip[3] = 0; chip += 4;
    cache = tmp; work = cache + CACHE; outb = work + WORK; pump = outb + OUTB; pluckenv = pump + PUMP_LEN;
    bassenv = pluckenv + ST_ROW;
    cached[0] = cached[1] = cached[2] = cached[3] = 0;
    for (int i = 0; i < 16; i++) { inst[i].data = 0; bass_src[i] = 0; pad_src[i][0] = pad_src[i][1] = 0; }
    drum_src[0] = drum_src[1] = 0;
    synth_done = synth_late = 0;
}
void synth_stream_pool(u8 *pool) { spool = pool; }

static void tables(void) {
    make_sine();
    make_saw(saws[0], 24); make_saw(saws[1], 12); make_saw(saws[2], 6);
    // the duck: down to a quarter on the beat, back up over the first sixteenth
    Env e = ENV1;
    for (u16 i = 0; i < PUMP_LEN; i++) { pump[i] = (s16)(32767 - mulq15(24000, lev(e))); e = decay(e, 65536 / 520); }
    e = ENV1;
    for (u16 i = 0; i < ST_ROW; i++) { pluckenv[i] = mulq15(lev(e), i < 16 ? (s16)(i * 1300) : 20000); e = decay(e, 65536 / 260); }
    // the bass note: a quick rise, a slow fall, out over the last half beat
    e = ENV1;
    for (u16 i = 0; i < BASS_LEN; i++) {
        bassenv[i] = i < 24 ? (s16)(i * 1365) : lev(e);
        if (i >= BASS_LEN - BASS_REL) e = decay(e, 65536 / 500);
    }
}

static void hw(int n) {
    s16 *w = work;
    switch (n) {
    case I_HAT: hiss(w, HAT_LEN, 65536 / 160, 0); store_hw(n, w, HAT_LEN, -1); break;
    case I_OHAT: hiss(w, OHAT_LEN, 65536 / 1200, 0); store_hw(n, w, OHAT_LEN, -1); break;
    case I_SHK: shaker(w); store_hw(n, w, SHK_LEN, -1); break;
    case I_CRK: hiss(w, CRK_LEN, 65536 / 420, 0); store_hw(n, w, CRK_LEN, -1); break;
    case I_PLUCK: pluck(w); store_hw(n, w, PL_ATT + PL_L, PL_ATT); break;
    case I_BELL: bell(w); store_hw(n, w, BELL_LEN, -1); break;
    case I_NOISE: noise_loop(w); store_hw(n, w, NOISE_L, 0); break;
    }
}

// one sound per call, in the order of the plan; returns 0 when all are done
int synth_step(void) {
    if (synth_done >= NPLAN) return 0;
    const u16 *p = synth_plan[synth_done];
    switch (p[0]) {
    case 0: tables(); break;
    case 1: hw(p[1]); break;
    case 2: pad(p[1]); break;
    case 3: bass(work, p[1]); bass_src[p[1]] = store_st(work, BASS_LEN, O_BASS, 0); break;
    case 4:
        if (p[1]) snare(work); else kick(work);
        drum_src[p[1]] = store_st(work, p[1] ? SNARE_LEN : KICK_LEN, O_DRUM, 0);
        break;
    }
    if (running && song_frame > p[2]) synth_late++;
    synth_dbg[2 + synth_done] = frame_count;
    synth_done++;
    return 1;
}

u32 synth_chip_size(void) {
    return 4 + HAT_LEN + OHAT_LEN + SHK_LEN + CRK_LEN + PL_ATT + PL_L + BELL_LEN + NOISE_L + 7 * (ECHO_PAD + 2);
}
u32 synth_stream_size(void) { return (u32)NPAD * 2 * PAD_LEN + (u32)NBASS * BASS_LEN + KICK_LEN + SNARE_LEN; }
u32 synth_scratch_size(void) { return 2UL * (CACHE + WORK + OUTB + PUMP_LEN + ST_ROW + BASS_LEN); }
