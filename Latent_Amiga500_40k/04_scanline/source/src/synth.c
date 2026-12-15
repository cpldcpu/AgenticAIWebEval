// Scanline synth: renders the instruments into chip RAM, one per call of synth_step(), so the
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
#define KICK_LEN 3600
static void kick(s16 *o) {
    u16 ph = 0; Env fe = ENV1, ae = ENV1;
    u16 base = inc_hz16(55 * 16), sweep = inc_hz16(150 * 16);       // A1 + 150 Hz drop
    for (u16 i = 0; i < KICK_LEN; i++) {
        ph += base + mulq15(sweep, lev(fe));
        s32 v = mulq15(sine[ph >> 6], lev(ae));
        if (i < 48) v += mulq15(noise() >> 2, (48 - i) * 600);          // beater click
        v += v >> 1;
        o[i] = clamp16(v);
        fe = decay(fe, 65536 / 420);
        ae = decay(ae, i < 1200 ? 65536 / 3000 : 65536 / 900);
    }
}

// six square oscillators at inharmonic ratios, as in analogue drum machines, then highpassed
static const u16 metal_hz16[6] = { 3285, 4870, 5914, 8363, 8640, 12800 };
static void metal(s16 *o, u16 n, u16 dk, s16 noise_amt) {
    u16 ph[6] = { 0 }, inc[6];
    for (int k = 0; k < 6; k++) inc[k] = inc_hz16(metal_hz16[k] * 2);
    s16 p1 = 0, p2 = 0; Env e = ENV1;
    for (u16 i = 0; i < n; i++) {
        s16 s = 0;
        for (int k = 0; k < 6; k++) { ph[k] += inc[k]; s += (ph[k] & 0x8000) ? 1100 : -1100; }
        s += mulq15(noise(), noise_amt);
        s16 h = (s16)(((s32)s - p1 - p1 + p2) >> 1); p2 = p1; p1 = s;      // 2nd difference
        o[i] = mulq15(h, lev(e));
        e = decay(e, dk);
    }
}

#define SNARE_LEN 4200
static void snare(s16 *o) {
    u16 ph = 0, ph2 = 0; Env te = ENV1, ne = ENV1; s16 prev = 0;
    u16 i1 = inc_hz16(2349), i2 = inc_hz16(3520);                    // D3 body + overtone
    for (u16 i = 0; i < SNARE_LEN; i++) {
        ph += i1; ph2 += i2;
        s16 t = (s16)((mulq15(sine[ph >> 6], lev(te)) + (mulq15(sine[ph2 >> 6], lev(te)) >> 1)) >> 1);
        s16 w = noise(); s16 hp = (w >> 1) - (prev >> 2); prev = w;
        o[i] = clamp16((s32)t + mulq15(hp, lev(ne)));
        te = decay(te, 65536 / 600);
        ne = decay(ne, 65536 / 1500);
    }
}

#define TOM_LEN 5000
static void tom(s16 *o) {
    u16 ph = 0; Env fe = ENV1, ae = ENV1;
    u16 base = inc_hz16(1175), sweep = inc_hz16(1600);             // D2 + drop
    for (u16 i = 0; i < TOM_LEN; i++) {
        ph += base + mulq15(sweep, lev(fe));
        o[i] = mulq15(sine[ph >> 6], lev(ae));
        fe = decay(fe, 65536 / 900);
        ae = decay(ae, 65536 / 2200);
    }
}

#define HAT_LEN 1100
#define OHAT_LEN 5200
#define CYM_LEN 14000

// ---- tonal ------------------------------------------------------------------------------------
// bass: two saws 66 and 67 cycles in 7450 samples (D3, 2.2 Hz beating) + sub sine (33 cycles),
// through a lowpass whose cutoff falls over a 2400-sample attack; the loop is the settled tail.
#define BASS_L 7450
#define BASS_ATT 2400
static void bass(s16 *o) {
    s16 *cyc = o + BASS_ATT;                 // one loop period, then copied in front
    clear16(cyc, BASS_L);
    osc(cyc, BASS_L, 66, saw, 26000, 0);
    osc(cyc, BASS_L, 67, saw, 22000, 0);
    osc(cyc, BASS_L, 33, sine, 5200, 0);
    for (u16 i = 0; i < BASS_ATT; i++) o[i] = cyc[(u16)(BASS_L - BASS_ATT + i) % BASS_L];
    // two one-pole lowpasses, cutoff falling from bright to warm, then constant; run twice over the
    // loop so the tail is settled and periodic
    s32 a = 0, b = 0; Env fe = ENV1;
    for (int pass = 0; pass < 2; pass++) {
        for (u16 i = 0; i < BASS_ATT + BASS_L; i++) {
            u16 k = 3000 + (u16)mulq15(22000, lev(fe));
            s16 x = o[i];
            a += mulq15((s16)(x - (s16)a), (s16)k);
            b += mulq15((s16)((s16)a - (s16)b), (s16)k);
            if (pass) o[i] = clamp16(b + (b >> 1));
            if (i < BASS_ATT) fe = decay(fe, 65536 / 700); else fe = 0;
        }
        if (!pass) fe = ENV1;
    }
}

// chip square for arpeggios: 50% pulse, 36 cycles in 1016 samples (D5), odd harmonics to 13
#define SQ_L 1016
static void square(s16 *o) { clear16(o, SQ_L); pulse_osc(o, SQ_L, 36, 13, 2, 20000); }

// lead: two 25% pulses 326 and 327 cycles in 6140 samples (A5, 2.7 Hz chorus), 9 harmonics
#define LEAD_L 6140
static void lead(s16 *o) {
    clear16(o, LEAD_L);
    pulse_osc(o, LEAD_L, 326, 9, 4, 11000);
    pulse_osc(o, LEAD_L, 327, 9, 4, 9000);
    osc(o, LEAD_L, 163, sine, 3000, 0);                     // octave-down body
}

// chords: root D4, 264 cycles in 14900 samples; each voice two saws (n, n+1) for chorus
#define CH_L 14900
static void chord(s16 *o, const u16 *cyc, int nv) {
    clear16(o, CH_L);
    for (int v = 0; v < nv; v++) {
        osc(o, CH_L, cyc[v], saw, 9000, (u16)(v * 300));
        osc(o, CH_L, cyc[v] + 1, saw, 9000, (u16)(v * 170));
    }
    lowpass(o, CH_L, 9000);
    lowpass(o, CH_L, 14000);
}
// D4 F4 A4 D5 = 264 314 396 528 cycles; major: D4 F#4 A4 D5 = 264 333 396 528
static const u16 minor_cyc[4] = { 264, 314, 396, 528 };
static const u16 major_cyc[4] = { 264, 333, 396, 528 };

#define NOISE_L 4096
static void noise_loop(s16 *o) { s16 p = 0; for (u16 i = 0; i < NOISE_L; i++) { s16 w = noise() >> 2; o[i] = w - (p >> 1); p = w; } }

// ---- steps ---------------------------------------------------------------------------------------
static s16 *bk, *bh, *bs;                    // kept for the premixed hits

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

// one instrument per call; returns 0 when all are done
int synth_step(void) {
    s16 *w = tmp + 3 * 16384;                 // work area after the three kept drums
    switch (synth_done) {
    case 0: make_sine(); make_saw(); break;
    case 1: bk = tmp; kick(bk); set_oneshot(I_KICK, store(bk, KICK_LEN), KICK_LEN); break;
    case 2: bh = tmp + 16384; metal(bh, HAT_LEN, 65536 / 240, 2500); set_oneshot(I_HAT, store(bh, HAT_LEN), HAT_LEN); break;
    case 3: premix(I_KH, bk, KICK_LEN, 20000, bh, HAT_LEN, 14000, w); break;
    case 4: bass(w); set_loop(I_BASS, store(w, BASS_ATT + BASS_L), BASS_ATT + BASS_L, BASS_ATT); break;
    case 5: bs = tmp + 2 * 16384; snare(bs); set_oneshot(I_SNARE, store(bs, SNARE_LEN), SNARE_LEN); break;
    case 6: premix(I_SH, bs, SNARE_LEN, 20000, bh, HAT_LEN, 12000, w); break;
    case 7: square(w); set_loop(I_SQUARE, store(w, SQ_L), SQ_L, 0); break;
    case 8: metal(w, OHAT_LEN, 65536 / 1300, 3500); set_oneshot(I_OHAT, store(w, OHAT_LEN), OHAT_LEN); break;
    case 9: lead(w); set_loop(I_LEAD, store(w, LEAD_L), LEAD_L, 0); break;
    case 10: chord(w, minor_cyc, 4); set_loop(I_CHORDM, store(w, CH_L), CH_L, 0); break;
    case 11: chord(w, major_cyc, 4); set_loop(I_CHORDMAJ, store(w, CH_L), CH_L, 0); break;
    case 12: {                                // crash over a kick
        s16 *c = w + CYM_LEN;
        metal(c, CYM_LEN, 65536 / 3600, 9000);
        clear16(w, CYM_LEN);
        scale_copy(w + CYM_LEN, c, CYM_LEN, 16000); add16(w, w + CYM_LEN, CYM_LEN);
        scale_copy(c, bk, KICK_LEN, 16000); add16(w, c, KICK_LEN);
        set_oneshot(I_CRASH, store(w, CYM_LEN), CYM_LEN);
        break;
    }
    case 13: tom(w); set_oneshot(I_TOM, store(w, TOM_LEN), TOM_LEN); break;
    case 14: noise_loop(w); set_loop(I_NOISE, store(w, NOISE_L), NOISE_L, 0); break;
    default: return 0;
    }
    synth_done++;
    return 1;
}

u32 synth_chip_size(void) {
    return 4 + KICK_LEN + HAT_LEN + KICK_LEN + BASS_ATT + BASS_L + SNARE_LEN + SNARE_LEN + SQ_L + OHAT_LEN
         + LEAD_L + 2 * CH_L + CYM_LEN + TOM_LEN + NOISE_L + 64;
}
u32 synth_scratch_size(void) { return 2UL * (3 * 16384 + 2 * CYM_LEN + 64); }
