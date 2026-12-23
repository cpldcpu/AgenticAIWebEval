// CREASE synth (the engine of Scanline and Developer, a new set): renders the instruments into chip RAM, one per call of synth_step(), so the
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
void osc_run(s16 *o, u16 n, u32 step, const s16 *t, s16 vol, u32 phase);
u16 peak_abs(const s16 *src, u16 n);
void to_s8(s8 *dst, const s16 *src, u16 n, s16 scale);
void clear16(s16 *dst, u16 n);
void pluck_run(s16 *dst, const s16 *src, u16 n, s16 a, s16 b);
void osc_add(s16 *o, u16 n, u32 step, const s16 *t, u32 phase);
void comb(s16 *wet, s16 *t, const s16 *x, u16 n, u16 d);

static inline s16 mulq15(s16 a, s16 b) {
    s32 r = a;
    __asm__("muls.w %1,%0\n\tadd.l %0,%0\n\tswap %0" : "+d"(r) : "dmi"(b));
    return (s16)r;
}
static inline s16 clamp16(s32 v) { return (s16)(v > 32767 ? 32767 : v < -32767 ? -32767 : v); }

Inst inst[16];
s16 sine[1024];                         // Q15, shared with the visuals
static s16 saw[2][1024];                // the pad's two waveforms: root with its octaves, fifth with its octave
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

// saws an octave apart as one waveform of 24 harmonics: nothing lies above half the sample rate and folds back
static void make_saw(void) {
    for (int w = 0; w < 2; w++) for (u16 k = 1; k <= 24; k++) {
        s16 a = 1200 / k;
        if (!(k & 1)) a += w ? a : a << 1;
        if (!w && !(k & 3)) a += 2400 / k;
        osc_run(saw[w], 1024, (u32)k << 22, sine, a, 0);
    }
}

// add `cycles` periods of a 1024-entry table over L samples: the phase has 32 bits, so the loop closes
static u32 cycle_step(u16 L, u16 cycles) { u32 a = (u32)cycles << 16, q = a / L; return (q << 16) + ((a - q * L) << 16) / L; }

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

// a small room around a dry sample: two echo paths of 30 and 41 ms
static s16 *wet;                             // two buffers of ROOM_MAX
#define ROOM_MAX 24000
FAST static void room(s16 *o, u16 len) {
    static const u16 d[2] = { 492, 681 };
    clear16(wet, len);
    for (int i = 0; i < 2; i++) comb(wet, wet + ROOM_MAX, o, len, d[i]);
    for (u16 i = 0; i < len; i++) o[i] = (o[i] >> 1) + wet[i];
}
static void fade(s16 *o, u16 len) { for (u16 i = 0; i < 4096; i++) o[len - 1 - i] = mulq15(o[len - 1 - i], (s16)(i << 3)); }

typedef u32 Env;
#define ENV1 0x7fffffffUL
static inline s16 lev(Env e) { return (s16)(e >> 16); }
static inline Env decay(Env e, u16 k) { return e - mulu16((u16)(e >> 16), k); }
static u16 inc_hz16(u32 hz16) { return (u16)((hz16 << 12) / 16574); }

// ---- paper percussion ------------------------------------------------------------------------------
// a hand on a big sheet: 55 Hz (A) with a drop from 170 Hz, and the slap of the paper
#define KICK_LEN 5000
static void kick(s16 *o) {
    u16 ph = 0; Env fe = ENV1, ae = ENV1, se = ENV1; s16 lp = 0;
    u16 base = inc_hz16(55 * 16), sweep = inc_hz16(115 * 16);
    for (u16 i = 0; i < KICK_LEN; i++) {
        ph += base + mulq15(sweep, lev(fe));
        s32 v = mulq15(sine[ph >> 6], lev(ae));
        lp = (s16)(lp + ((noise() - lp) >> 2));
        v += v >> 1; v += mulq15(lp, lev(se)) >> 1;
        o[i] = clamp16(v);
        fe = decay(fe, 65536 / 420); se = decay(se, 65536 / 260);
        ae = decay(ae, i < 1500 ? 65536 / 5200 : 65536 / 1100);
    }
}
// rustle: soft noise between 1 and 4 kHz in three quick grains
#define HAT_LEN 900
static void hat(s16 *o) {
    Env e = ENV1; s16 l1 = 0, l2 = 0, l3 = 0;
    for (u16 i = 0; i < HAT_LEN; i++) {
        if (i == 90 || i == 230) e = i == 90 ? ENV1 - (ENV1 >> 2) : ENV1 >> 1;
        l1 += ((noise() >> 1) - l1) >> 1; l2 += (l1 - l2) >> 1; l3 += (l2 - l3) >> 2;
        o[i] = mulq15((s16)(l2 - l3), i < 32 ? mulq15((s16)(i << 10), lev(e)) : lev(e));
        e = decay(e, 65536 / 130);
    }
}
// a sheet snapped tight: a crack, a short hollow ring on D and a tail of rustling
#define SNAP_LEN 4600
FAST static void snap(s16 *o) {
    u16 ph = 0, i1 = inc_hz16(4699); Env te = ENV1, ne = ENV1, le = ENV1 >> 3; s16 prev = 0, lp = 0;
    for (u16 i = 0; i < SNAP_LEN; i++) {
        ph += i1;
        s16 w = noise(), hp = (s16)((w >> 1) - (prev >> 1)); prev = w;
        lp = (s16)(lp + ((hp - lp) >> 1));
        if (i == 170) ne = ENV1 - (ENV1 >> 3);
        o[i] = clamp16((s32)mulq15(sine[ph >> 6], lev(te)) + (mulq15(lp, lev(ne)) >> 1) + (mulq15(hp, lev(le)) >> 1));
        te = decay(te, 65536 / 520); ne = decay(ne, 65536 / 240); le = decay(le, 65536 / 1500);
    }
}
// tearing: noise whose strength jumps at random, like fibres giving way
#define TEAR_LEN 12000
static void tear(s16 *o) {
    s16 prev = 0, a = 0, target = 0, run = 0;
    for (u16 i = 0; i < TEAR_LEN; i++) {
        if (!run--) { u16 r = (u16)noise(); run = (r & 63) + 8; target = (s16)(r >> 2); target = mulq15(target, target) + 1200; }
        a += (target - a) >> 3;
        s16 w = noise() >> 1, hp = (s16)(w - prev); prev = w;
        s16 env = i < 6000 ? (s16)(i * 5) : i > 10000 ? (s16)((TEAR_LEN - i) * 15) : 30000;
        o[i] = mulq15(mulq15(hp, (s16)(a << 1)), env);
    }
}

// ---- plucked strings (Karplus-Strong) -----------------------------------------------------------------
// The delay line holds several periods of the string, so many that they fill a whole number n of samples (within
// 0.2 cent): the string is in tune without a filter for the rest, which would also dull it. period: samples with
// 8 bits of fraction; g: what is left after n samples (Q15); h: how fast high harmonics fade; bright: a koto
FAST static void pluck(s16 *o, u16 len, u16 n, u16 period, u16 g, u16 h, u8 bright) {
    s16 b = mulq15((s16)g, (s16)h), a = (s16)(g - b);
    s16 lp = 0, l2 = 0; u16 width = period / 7, ph = 0; s32 mean = 0;
    // the pick lifts a seventh of the string, which leaves out the 7th harmonic, the first one off the scale. (Noise,
    // the usual start, may favour any harmonic: a loud 13th in the bass, off the scale, once rang in every note.)
    for (u16 i = 0; i < n + 2; i++) {
        u16 e = ph < width - ph ? ph : ph < width ? width - ph : 0; if (e > 256) e = 256;
        lp = (s16)(lp + (((s16)(e << 5) - lp) >> (bright ? 0 : 3))); l2 += (lp - l2) >> 1;
        o[i] = l2; mean += l2;
        ph += 256; if (ph >= period) ph -= period;
    }
    mean /= n + 2;                                                 // a constant part would go round for ever
    for (u16 i = 0; i < n + 2; i++) o[i] -= (s16)mean;
    // full level for the ringing string, not for its first instant, which may clip: a short trial tells the gain
    pluck_run(o + n + 1, o, n + 400, a, b);
    u16 g8 = (u16)((30000UL << 6) / peak_abs(o + n + 200, n));
    for (u16 i = 0; i < n + 2; i++) o[i] = clamp16(muls16(o[i], (s16)g8) >> 6);
    pluck_run(o + n + 1, o, len - n - 1, a, b);
    if (bright) {                                                  // the pick itself, on the strings and on the wood
        for (s16 i = 600; i; i--) { lp += (noise() - lp) >> 1; o[600 - i] = clamp16((s32)o[600 - i] + mulq15(lp, (s16)(muls16(i, i) >> 5))); }
        room(o, len);
    }
    for (u16 i = 0; i < 32; i++) o[i] = mulq15(o[i], (s16)(i << 10));
    fade(o, len);
}
#define BASS_LEN 15000
#define KLO_LEN 18000
#define KHI_LEN 16000

// ---- sustained -------------------------------------------------------------------------------------------
// pad: root A3, fifth, octave, twelfth, two octaves: no third and no ninth, so nothing rubs against the melody.
// Two waveforms, each three times: the middle one in tune (within 1 cent over 14840 samples), the others one cycle
// in the whole loop away. The filter opens and closes once in the loop; it starts with the loop's end, to close it
#define PAD_L 14840
FAST static void pad(s16 *o) {
    clear16(o, PAD_L);
    for (int v = 0; v < 6; v++) osc_add(o, PAD_L, cycle_step(PAD_L, (v < 3 ? 196 : 294) + v % 3), saw[v >= 3], (u32)v << 29);
    s16 a = 0, b = 0, k = 0;
    for (s16 i = PAD_L - 2048 - PAD_L; i < PAD_L; i++) {
        if (!(i & 31)) k = 8500 + mulq15(sine[(u16)(muls16(i, 1130) >> 14) & 1023], 4800);
        s16 x = i < 0 ? o[i + PAD_L] : o[i];
        a += mulq15(x - a, k); b += mulq15(a - b, k);
        if (i >= 0) o[i] = b;
    }
}
// flute: A4, 216 cycles in 8136 samples, with breath; the attack swells in with more breath
#define FL_L 8136
#define FL_ATT 1100
static void flute(s16 *o) {
    s16 *c = o + FL_ATT;
    static const s16 vol[6] = { 15000, 4200, 2400, 900, 500, 250 };
    clear16(c, FL_L);
    for (u16 k = 0; k < 6; k++) osc_run(c, FL_L, cycle_step(FL_L, 216 * (k + 1)), sine, vol[k], (u32)k << 29);
    for (u16 i = 0; i < FL_ATT; i++) o[i] = c[FL_L - FL_ATT + i];
    s16 l1 = 0, l2 = 0;
    for (u16 i = 0; i < FL_ATT + FL_L; i++) {
        l1 += (noise() - l1) >> 1; l2 += (l1 - l2) >> 3;              // a band of breath around 2 kHz
        s16 br = (s16)((l1 - l2) >> 4);
        if (i < FL_ATT) o[i] = (s16)(mulq15(o[i], (s16)(i * 29)) + br);
        else o[i] = (s16)(o[i] + (br >> 2));
    }
}

// ---- steps ---------------------------------------------------------------------------------------
static s16 *bk, *bt;                         // kept for the premixed hit
#define WORK 26000

void synth_init(s8 *chip_pool, s16 *scratch) {
    chip = chip_pool; tmp = scratch; wet = scratch + KICK_LEN + HAT_LEN + WORK;
    zero = chip; chip[0] = chip[1] = chip[2] = chip[3] = 0; chip += 4;
    for (int i = 0; i < 16; i++) inst[i].data = 0;
    synth_done = 0;
}

// one instrument per call, in the order the song needs them; returns 0 when all are done
int synth_step(void) {
    s16 *w = tmp + KICK_LEN + HAT_LEN;
    switch (synth_done) {
    case 0: make_sine(); break;
    case 1: snap(w); room(w, SNAP_LEN); fade(w, SNAP_LEN); set_oneshot(I_SNAP, store(w, SNAP_LEN), SNAP_LEN); break;
    case 2: pluck(w, KLO_LEN, 537, 17182, 31600, 26000, 1); set_oneshot(I_KLO, store(w, KLO_LEN), KLO_LEN); break;
    case 3: pluck(w, KHI_LEN, 176, 6436, 32000, 6000, 1); set_oneshot(I_KHI, store(w, KHI_LEN), KHI_LEN); break;
    case 4: pluck(w, BASS_LEN, 903, 57792, 32496, 32000, 0); set_oneshot(I_BASS, store(w, BASS_LEN), BASS_LEN); break;
    case 5: bt = tmp + KICK_LEN; hat(bt); set_oneshot(I_HAT, store(bt, HAT_LEN), HAT_LEN); break;
    case 6: bk = tmp; kick(bk); set_oneshot(I_KICK, store(bk, KICK_LEN), KICK_LEN); break;
    case 7: scale_copy(w, bk, KICK_LEN, 23000); scale_copy(w + KICK_LEN, bt, HAT_LEN, 7000); add16(w, w + KICK_LEN, HAT_LEN);
            set_oneshot(I_KH, store(w, KICK_LEN), KICK_LEN); break;
    case 8: make_saw(); break;
    case 9: pad(w); set_loop(I_PAD, store(w, PAD_L), PAD_L & ~1, 0); break;
    case 10: tear(w); set_oneshot(I_TEAR, store(w, TEAR_LEN), TEAR_LEN); break;
    case 11: flute(w); set_loop(I_FLUTE, store(w, FL_ATT + FL_L), FL_ATT + FL_L, FL_ATT); break;
    default: return 0;
    }
    synth_done++;
    return 1;
}

u32 synth_chip_size(void) {
    return 4UL + KICK_LEN * 2 + HAT_LEN + SNAP_LEN + BASS_LEN + KLO_LEN + KHI_LEN + PAD_L + TEAR_LEN + FL_ATT + FL_L + 64;
}
u32 synth_scratch_size(void) { return 2UL * (KICK_LEN + HAT_LEN + WORK + 2 * ROOM_MAX); }
