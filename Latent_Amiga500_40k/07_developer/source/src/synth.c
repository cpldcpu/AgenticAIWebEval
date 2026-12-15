// Developer synth (the Scanline engine, a new darkroom set): renders the instruments into chip RAM, one per call of synth_step(), so the
// main program can run it in the background while the demo plays. Integer only (68000).
// Sample rate R = 3546895 / 214 = 16574.28 Hz (Paula period 214).
//
// Tonal loops hold an exact number of cycles: the loop length L is chosen per instrument so that
// n cycles in L samples is within 0.2 cent of the pitch (see the n/L comments), and detuned
// voices use n+1 cycles in the same L, so every loop is seamless and in tune.
#include "hw.h"
#include "audio.h"

void add16(s16 *dst, const s16 *src, u16 n);
void scale_copy(s16 *dst, const s16 *src, u16 n, s16 vol);
void lowpass(s16 *buf, u16 n, s16 k);
u16 peak_abs(const s16 *src, u16 n);
void to_s8(s8 *dst, const s16 *src, u16 n, s16 scale);
void clear16(s16 *dst, u16 n);

static inline s16 mulq15(s16 a, s16 b) {
    s32 r = a;
    __asm__("muls.w %1,%0\n\tadd.l %0,%0\n\tswap %0" : "+d"(r) : "dmi"(b));
    return (s16)r;
}
static inline s16 clamp16(s32 v) { return (s16)(v > 32767 ? 32767 : v < -32767 ? -32767 : v); }

Inst inst[16];
s16 sine[1024];                         // Q15, shared with the visuals
static s16 saw[1024];                   // band-limited saw, 24 harmonics, amplitude 4096
static u16 rng = 0xace1;
static s16 *tmp;
static s8 *chip;
static s8 *zero;
volatile u16 synth_done;                // steps finished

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

static void make_saw(void) {
    s32 peak = 1;
    s16 amp[25];                                 // 1/k, out of the loop: no division per sample
    for (int k = 1; k <= 24; k++) amp[k] = (s16)(32767 / k);
    for (u16 i = 0; i < 1024; i++) {
        s32 acc = 0; u16 idx = 0;
        for (int k = 1; k <= 24; k++) { idx = (idx + i) & 1023; acc += mulq15(sine[idx], amp[k]); }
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
        // cos phase so that all harmonics line up into a pulse
        osc(o, L, cycles * k, sine, mulq15(a, vol), 256);
    }
}

static s8 *store(s16 *src, u16 len) {
    u32 sc = (127UL << 16) / (u32)peak_abs(src, len);
    if (sc > 32767) sc = 32767;
    s8 *dst = chip;
    to_s8(dst, src, len, (s16)sc);
    chip += (len + 1) & ~1;
    return dst;
}
static void set_oneshot(int n, s8 *d, u16 len) { inst[n].loop = zero; inst[n].looplenw = 2; inst[n].lenw = len >> 1; inst[n].data = d; }
static void set_loop(int n, s8 *d, u16 len, u16 loopoff) {
    inst[n].loop = d + loopoff; inst[n].looplenw = (len - loopoff) >> 1; inst[n].lenw = len >> 1; inst[n].data = d;
}

typedef u32 Env;
#define ENV1 0x7fffffffUL
static inline s16 lev(Env e) { return (s16)(e >> 16); }
static inline Env decay(Env e, u16 k) { return e - mulu16((u16)(e >> 16), k); }
static u16 inc_hz16(u32 hz16) { return (u16)((hz16 << 12) / 16574); }

// ---- drums ------------------------------------------------------------------------------------
// a soft, deep kick: 46 Hz with a short drop from 166 Hz, a long body, hardly any click
#define KICK_LEN 5200
static void kick(s16 *o) {
    u16 ph = 0; Env fe = ENV1, ae = ENV1;
    u16 base = inc_hz16(46 * 16), sweep = inc_hz16(120 * 16);
    for (u16 i = 0; i < KICK_LEN; i++) {
        ph += base + mulq15(sweep, lev(fe));
        s32 v = mulq15(sine[ph >> 6], lev(ae));
        if (i < 24) v += mulq15(noise() >> 3, (24 - i) * 600);
        v += v >> 1;
        o[i] = clamp16(v);
        fe = decay(fe, 65536 / 500);
        ae = decay(ae, i < 2000 ? 65536 / 5200 : 65536 / 1300);
    }
}

// the darkroom timer's tick: two short metallic partials and a breath of noise
#define TICK_LEN 700
static void tick(s16 *o) {
    u16 p1 = 0, p2 = 0, i1 = inc_hz16(2900UL * 16), i2 = inc_hz16(4650UL * 16); Env e = ENV1;
    for (u16 i = 0; i < TICK_LEN; i++) {
        p1 += i1; p2 += i2;
        s16 v = (s16)((sine[p1 >> 6] >> 1) + (sine[p2 >> 6] >> 2));
        if (i < 30) v = (s16)(v + (noise() >> 3));
        o[i] = mulq15(v, lev(e));
        e = decay(e, 65536 / 90);
    }
}

// a brushed snare: a low body and a swish of filtered noise that swells in and dies slowly
#define SNARE_LEN 6000
static void snare(s16 *o) {
    u16 ph = 0, i1 = inc_hz16(190 * 16); Env te = ENV1, ne = ENV1; s16 prev = 0, lp = 0;
    for (u16 i = 0; i < SNARE_LEN; i++) {
        ph += i1;
        s16 t = mulq15(sine[ph >> 6], lev(te)) >> 1;
        s16 w = noise(), hp = (s16)((w >> 1) - (prev >> 1)); prev = w;
        lp = (s16)(lp + ((hp - lp) >> 1));
        s16 sw = i < 160 ? (s16)(i * 200) : 32000;                  // the brush's swell
        o[i] = clamp16((s32)t + mulq15(mulq15(lp, lev(ne)), sw));
        te = decay(te, 65536 / 500);
        ne = decay(ne, 65536 / 1900);
    }
}

// ---- tonal ------------------------------------------------------------------------------------
// sub bass: A2 = 40 cycles in 6027 samples; two soft saws (40, 41: 2.7 Hz beating), the octave
// below as a sine; a lowpass falls quickly to warm over the attack, the loop is the settled tail
#define BASS_L 6027
#define BASS_ATT 1600
static void bass(s16 *o) {
    s16 *cyc = o + BASS_ATT;
    clear16(cyc, BASS_L);
    osc(cyc, BASS_L, 40, saw, 14000, 0);
    osc(cyc, BASS_L, 41, saw, 10000, 0);
    osc(cyc, BASS_L, 20, sine, 9000, 0);
    osc(cyc, BASS_L, 40, sine, 9000, 0);
    for (u16 i = 0; i < BASS_ATT; i++) o[i] = cyc[(u16)(BASS_L - BASS_ATT + i) % BASS_L];
    s32 a = 0, b = 0; Env fe = ENV1;
    for (int pass = 0; pass < 2; pass++) {
        for (u16 i = 0; i < BASS_ATT + BASS_L; i++) {
            u16 k = 2400 + (u16)mulq15(16000, lev(fe));
            s16 x = o[i];
            a += mulq15((s16)(x - (s16)a), (s16)k);
            b += mulq15((s16)((s16)a - (s16)b), (s16)k);
            if (pass) o[i] = clamp16(b + (b >> 1));
            if (i < BASS_ATT) fe = decay(fe, 65536 / 500); else fe = 0;
        }
        if (!pass) fe = ENV1;
    }
}

// electric piano: A5 = 314 cycles in 5914 samples. The loop is the settled tone (fundamental, a
// little octave, a voice one cycle apart for a slow beat); in front of it the attack, the same
// tone plus a struck tine: partials 2, 3 and 7 that die before the loop begins
#define EP_L 5914
#define EP_ATT 2600
static void ep(s16 *o) {
    s16 *cyc = o + EP_ATT;
    clear16(cyc, EP_L);
    osc(cyc, EP_L, 314, sine, 18000, 0);
    osc(cyc, EP_L, 315, sine, 3500, 128);
    osc(cyc, EP_L, 628, sine, 3000, 0);
    for (u16 i = 0; i < EP_ATT; i++) o[i] = cyc[(u16)(EP_L - EP_ATT + i) % EP_L];
    static const u16 h[3] = { 2, 3, 7 }, amp[3] = { 9000, 5500, 3000 }, dk[3] = { 65536 / 700, 65536 / 450, 65536 / 220 };
    for (int k = 0; k < 3; k++) {
        u16 ph = 0, inc = inc_hz16(880UL * 16 * h[k]); Env e = ENV1;
        for (u16 i = 0; i < EP_ATT; i++) {
            ph += inc;
            o[i] = clamp16((s32)o[i] + mulq15(mulq15(sine[ph >> 6], (s16)amp[k]), lev(e)));
            e = decay(e, dk[k]);
        }
    }
}

// pads: five voices (minor 9th A C E G B, major 9th A C# E G# B; root A3), each two saws one cycle
// apart for chorus, softly lowpassed. Cycle counts: 220 Hz x 2^(semitones/12) x L / R, rounded,
// with L chosen so that every voice is in tune
#define PADM_L 7989                     // within 1.5 cents
#define PADJ_L 6939                     // within 2 cents
static const u16 m9_cyc[5] = { 106, 126, 159, 189, 238 }, maj9_cyc[5] = { 92, 116, 138, 174, 207 };
static void pad(s16 *o, u16 L, const u16 *cyc) {
    clear16(o, L);
    for (int v = 0; v < 5; v++) {
        osc(o, L, cyc[v], saw, 6500, (u16)(v * 300));
        osc(o, L, cyc[v] + 1, saw, 6500, (u16)(v * 170));
    }
    lowpass(o, L, 6000);
    lowpass(o, L, 8000);
}

// a water drop: a sine whose pitch jumps up as the bubble closes, gone in a tenth of a second
#define DRIP_LEN 2400
static void drip(s16 *o) {
    u16 ph = 0, base = inc_hz16(1046UL * 16), up = inc_hz16(1500UL * 16); Env fe = ENV1, e = ENV1;
    for (u16 i = 0; i < DRIP_LEN; i++) {
        ph += base + mulq15(up, (s16)(32767 - lev(fe)));
        s16 v = mulq15(sine[ph >> 6], lev(e));
        o[i] = i < 16 ? (s16)(mulq15(v, (s16)(i * 2000))) : v;
        fe = decay(fe, 65536 / 160);
        e = decay(e, 65536 / 520);
    }
}

// the timer bell: E6 and its inharmonic partials, each fading at its own rate (the player
// retriggers it for the ring)
#define BELL_LEN 14000
static void bell(s16 *o) {
    static const u16 hz[5] = { 1318, 2637, 3639, 5274, 7120 }, amp[5] = { 16000, 8000, 6000, 3500, 2000 },
                     dk[5] = { 65536 / 5000, 65536 / 3000, 65536 / 2000, 65536 / 900, 65536 / 500 };
    clear16(o, BELL_LEN);
    for (int k = 0; k < 5; k++) {
        u16 ph = 0, inc = inc_hz16((u32)hz[k] * 16); Env e = ENV1;
        for (u16 i = 0; i < BELL_LEN; i++) {
            ph += inc;
            o[i] = clamp16((s32)o[i] + mulq15(mulq15(sine[ph >> 6], (s16)amp[k]), lev(e)));
            e = decay(e, dk[k]);
        }
    }
    for (u16 i = 0; i < 40; i++) o[i] = clamp16((s32)o[i] + mulq15(noise() >> 2, (s16)((40 - i) * 500)));
}

#define NOISE_L 4096
static void noise_loop(s16 *o) { s16 p = 0; for (u16 i = 0; i < NOISE_L; i++) { s16 w = noise() >> 2; o[i] = w - (p >> 1); p = w; } }

// ---- steps ---------------------------------------------------------------------------------------
static s16 *bk, *bt, *bs;                    // kept for the premixed hits
#define WORK 28064                           // samples of work area after the three kept drums

void synth_init(s8 *chip_pool, s16 *scratch) {
    chip = chip_pool; tmp = scratch;
    zero = chip; chip[0] = chip[1] = chip[2] = chip[3] = 0; chip += 4;
    for (int i = 0; i < 16; i++) inst[i].data = 0;
    synth_done = 0;
}

// premix two drums at fixed gains into tmp scratch and store
static void premix(int n, const s16 *a, u16 la, s16 ga, const s16 *b, u16 lb, s16 gb, s16 *w) {
    u16 len = la > lb ? la : lb;
    clear16(w, len);
    scale_copy(w + len, a, la, ga); add16(w, w + len, la);
    scale_copy(w + len, b, lb, gb); add16(w, w + len, lb);
    set_oneshot(n, store(w, len), len);
}

// one instrument per call, in the order the song needs them; returns 0 when all are done
int synth_step(void) {
    s16 *w = tmp + 3 * 16384;                 // work area after the three kept drums
    switch (synth_done) {
    case 0: make_sine(); make_saw(); break;
    case 1: bk = tmp; kick(bk); set_oneshot(I_KICK, store(bk, KICK_LEN), KICK_LEN); break;
    case 2: bt = tmp + 16384; tick(bt); set_oneshot(I_TICK, store(bt, TICK_LEN), TICK_LEN); break;
    case 3: premix(I_KT, bk, KICK_LEN, 20000, bt, TICK_LEN, 9000, w); break;
    case 4: bass(w); set_loop(I_BASS, store(w, BASS_ATT + BASS_L), BASS_ATT + BASS_L, BASS_ATT); break;
    case 5: bs = tmp + 2 * 16384; snare(bs); set_oneshot(I_SNARE, store(bs, SNARE_LEN), SNARE_LEN); break;
    case 6: premix(I_ST, bs, SNARE_LEN, 20000, bt, TICK_LEN, 8000, w); break;
    case 7: drip(w); set_oneshot(I_DRIP, store(w, DRIP_LEN), DRIP_LEN); break;
    case 8: pad(w, PADM_L, m9_cyc); set_loop(I_PADM, store(w, PADM_L), PADM_L, 0); break;
    case 9: pad(w, PADJ_L, maj9_cyc); set_loop(I_PADMAJ, store(w, PADJ_L), PADJ_L, 0); break;
    case 10: ep(w); set_loop(I_EP, store(w, EP_ATT + EP_L), EP_ATT + EP_L, EP_ATT); break;
    case 11: bell(w); set_oneshot(I_BELL, store(w, BELL_LEN), BELL_LEN); break;
    case 12: noise_loop(w); set_loop(I_NOISE, store(w, NOISE_L), NOISE_L, 0); break;
    default: return 0;
    }
    synth_done++;
    return 1;
}

u32 synth_chip_size(void) {
    return 4 + KICK_LEN + TICK_LEN + KICK_LEN + BASS_ATT + BASS_L + SNARE_LEN + SNARE_LEN + DRIP_LEN + PADM_L
         + EP_ATT + EP_L + PADJ_L + BELL_LEN + NOISE_L + 64;
}
u32 synth_scratch_size(void) { return 2UL * (3 * 16384 + WORK); }
