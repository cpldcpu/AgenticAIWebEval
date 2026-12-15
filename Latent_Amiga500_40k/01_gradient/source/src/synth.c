// Latent synth: renders every instrument into chip RAM at startup.
// Integer only (68000, no FPU). Sample rate R = 3546895 / 214 = 16574 Hz (Paula period 214).
#include "hw.h"
#include "audio.h"

#define R 16574
#define PRE 256                 // filter pre-roll for loops, so the loop point is seamless

// asm kernels (dsp.asm)
void saw_add(s16 *dst, u16 n, u16 phase, u16 inc, u16 shift);
void wave_add(s16 *dst, u16 n, u16 phase, u16 inc, const s16 *table);
void add16(s16 *dst, const s16 *src, u16 n);
void scale_copy(s16 *dst, const s16 *src, u16 n, s16 vol);
void lowpass(s16 *buf, u16 n, s16 k);
u16 peak_abs(const s16 *src, u16 n);
void to_s8(s8 *dst, const s16 *src, u16 n, s16 scale);
void clear16(s16 *dst, u16 n);

// a * b >> 15 with muls.w + add.l + swap (no 32-bit shift on the 68000)
static inline s16 mulq15(s16 a, s16 b) {
    s32 r = a;
    __asm__("muls.w %1,%0\n\tadd.l %0,%0\n\tswap %0" : "+d"(r) : "dmi"(b));
    return (s16)r;
}
static inline s16 clamp16(s32 v) { return (s16)(v > 32767 ? 32767 : v < -32767 ? -32767 : v); }

Inst inst[16];
s16 sine[1024];                 // also used by the visuals (fsin)
static s16 saw_soft[1024];      // band-limited saws: 12 harmonics (pads, stabs) at amplitude 2048,
static s16 saw_bright[1024];    // 40 harmonics (reese) at amplitude 4096
static u16 rng = 0xace1;
static s16 *tmp;                // scratch (slow RAM)
static s8 *chip;                // chip pool cursor
volatile u16 synth_progress;    // 0..SYNTH_STEPS, for the loading display

static s16 noise(void) {        // xorshift16 (7, 9, 8), period 65535
    u16 x = rng; x ^= x << 7; x ^= x >> 9; x ^= x << 8; rng = x;
    return (s16)x;
}

// sine table by parabola + correction (error < 0.1%)
static void make_sine(void) {
    for (int i = 0; i < 512; i++) {
        s32 x = (s32)i * 64;                          // 0..32767 = 0..pi
        s32 p = (x * (32768 - x)) >> 13;              // 4x(1-x), Q15
        s32 q = (p * 7373 >> 15) * p >> 15;           // 0.225 p^2
        s32 v = p + q - (p * 7373 >> 15);             // p + 0.225 (p^2 - p)
        if (v > 32767) v = 32767;
        sine[i] = (s16)v;
        sine[i + 512] = (s16)-v;
    }
}

// single-cycle saw from nh harmonics (sum sin(k x) / k), peak normalised to amp; no aliasing
// as long as nh * f stays below R/2
static void make_saw(s16 *t, int nh, s16 amp) {
    s16 inv[40];
    for (int k = 1; k <= nh; k++) inv[k - 1] = (s16)(32767 / k);
    s32 peak = 1;
    for (u16 i = 0; i < 1024; i++) {
        s32 acc = 0; u16 idx = 0;
        for (int k = 0; k < nh; k++) { idx = (idx + i) & 1023; acc += mulq15(sine[idx], inv[k]); }
        t[i] = (s16)(acc >> 2);
        s32 a = acc < 0 ? -acc : acc; if (a > peak) peak = a;
    }
    u16 sc = (u16)(((u32)amp << 17) / (u32)peak);     // (acc >> 2) * sc >> 15 = acc * amp / peak
    for (u16 i = 0; i < 1024; i++) t[i] = mulq15(t[i], (s16)sc);
}

// u16 phase increment for a frequency in Hz*16 (fixed 12.4)
static u16 inc_hz16(u32 hz16) { return (u16)((hz16 << 12) / R); }

// envelope: Q31, the top word is the Q15 level; decays by (1 - k/65536) per sample, T = 65536/k
typedef u32 Env;
#define ENV1 0x7fffffffUL
static inline s16 lev(Env e) { return (s16)(e >> 16); }
static inline Env decay(Env e, u16 k) { return e - mulu16((u16)(e >> 16), k); }

// normalise a rendered s16 buffer to full-scale s8 in chip RAM
static s8 *store(s16 *src, u16 len) {
    u32 sc = (127UL << 16) / peak_abs(src, len);
    if (sc > 32767) sc = 32767;
    s8 *dst = chip;
    to_s8(dst, src, len, (s16)sc);
    chip += (len + 1) & ~1;
    return dst;
}

static s8 *zero;    // 4 silent bytes for one-shot loops

static void set_oneshot(int n, s8 *d, u16 len) {
    inst[n].data = d; inst[n].lenw = len >> 1; inst[n].loop = zero; inst[n].looplenw = 2;
}
static void set_loop(int n, s8 *d, u16 len) {
    inst[n].data = d; inst[n].lenw = len >> 1; inst[n].loop = d; inst[n].looplenw = len >> 1;
}

// ---- drums ---------------------------------------------------------------
#define KICK_LEN 3300
static void kick(s16 *o, u16 n) {
    u16 ph = 0; Env fe = ENV1, ae = ENV1;
    u16 i41 = inc_hz16(659), i130 = inc_hz16(130 * 16);   // E1 41.2 Hz
    for (u16 i = 0; i < n; i++) {
        ph += i41 + mulq15(i130, lev(fe));                     // E1 + 130 Hz * pitch env
        s32 v = mulq15(sine[ph >> 6], lev(ae));
        if (i < 40) v += mulq15(noise() >> 3, (40 - i) * 819);  // click
        o[i] = clamp16(v + (v >> 2));                          // drive
        fe = decay(fe, 65536 / 500);
        ae = decay(ae, 65536 / 1900);
    }
}

#define SNARE_LEN 3000
static void snare(s16 *o, u16 n) {
    u16 ph = 0; Env te = ENV1, ne = ENV1; s16 prev = 0;
    u16 i220 = inc_hz16(196 * 16);          // body tuned to G3
    for (u16 i = 0; i < n; i++) {
        ph += i220;
        s16 t = mulq15(sine[ph >> 6], lev(te)) >> 1;
        s16 w = noise(); s16 hp = (w >> 1) - (prev >> 1); prev = w;   // brighter noise
        o[i] = clamp16((s32)t + mulq15(hp, lev(ne)));
        te = decay(te, 65536 / 700);
        ne = decay(ne, 65536 / 1300);
    }
}

#define HAT_LEN 900
static void hat(s16 *o, u16 n) {
    Env e = ENV1; s16 p1 = 0, p2 = 0;
    for (u16 i = 0; i < n; i++) {
        s16 w = noise() >> 1;
        s16 h = (s16)(((s32)w - p1 - p1 + p2) >> 2); p2 = p1; p1 = w;   // 2nd difference = highpass
        o[i] = mulq15(h, lev(e)) << 1;
        e = decay(e, 65536 / 260);
    }
}

// swung 16th grid: 5 and 4 frames at 49.92 Hz -> samples
#define S5 1660
#define S4 1328
#define BAR (8 * (S5 + S4))         // 23904 samples
u16 slot_offset(u16 slot) { return (slot >> 1) * (S5 + S4) + ((slot & 1) ? S5 : 0); }

// break patterns: per slot 0..15, two bars. K kick, k soft kick, S snare, s ghost snare; hats on all
static const char brk[2][17] = { "K.K.S..s.sK.S..s", "K.K.S..s.sKkS.ss" };
#define SCALED_LEN (2 * (KICK_LEN + SNARE_LEN + HAT_LEN))

static void put(s16 *o, u16 at, const s16 *src, u16 n) {
    u16 room = 2 * BAR - at;
    add16(o + at, src, n < room ? n : room);
}

static void render_break(s16 *o, s16 *k, s16 *sn, s16 *h, s16 *v) {
    // pre-scaled hits (0.4 x the mix level, so overlapping hits cannot overflow)
    s16 *kF = v, *kS = kF + KICK_LEN, *sF = kS + KICK_LEN, *sS = sF + SNARE_LEN;
    s16 *hF = sS + SNARE_LEN, *hS = hF + HAT_LEN;
    scale_copy(kF, k, KICK_LEN, 12000);  scale_copy(kS, k, KICK_LEN, 7600);
    scale_copy(sF, sn, SNARE_LEN, 10400); scale_copy(sS, sn, SNARE_LEN, 4400);
    scale_copy(hF, h, HAT_LEN, 5600);     scale_copy(hS, h, HAT_LEN, 2800);
    clear16(o, 2 * BAR);
    for (int b = 0; b < 2; b++) {
        for (u16 sl = 0; sl < 16; sl++) {
            u16 at = b * BAR + slot_offset(sl);
            char c = brk[b][sl];
            if (c == 'K') put(o, at, kF, KICK_LEN);
            if (c == 'k') put(o, at, kS, KICK_LEN);
            if (c == 'S') put(o, at, sF, SNARE_LEN);
            if (c == 's') put(o, at, sS, SNARE_LEN);
            put(o, at, (sl & 1) ? hS : hF, HAT_LEN);
        }
    }
}

// ---- tonal ----------------------------------------------------------------
// Loops of L = 2^LB samples; a saw with n cycles per loop advances its phase by n << (16 - LB)
// per sample, so it wraps exactly at the loop end. Rendered with PRE samples of pre-roll so the
// filters have settled when the loop starts; the loop is o[PRE .. PRE + L).

// reese: two saws 81 and 82 cycles per 16384 samples (E2 82.4 Hz, 1 Hz beating) + octave
#define REESE_LB 14
#define REESE_L (1 << REESE_LB)
static void wave_pre(s16 *o, u16 n, u16 inc, const s16 *t) { wave_add(o, n, (u16)(0 - PRE * inc), inc, t); }

static void reese(s16 *o) {
    const u16 n = PRE + REESE_L;
    clear16(o, n);
    wave_pre(o, n, 81 << 2, saw_bright);
    wave_pre(o, n, 82 << 2, saw_bright);
    wave_pre(o, n, 163 << 2, saw_soft);
    lowpass(o, n, 9216);
    lowpass(o, n, 12288);
    for (u16 i = 0; i < n; i++) {                   // drive with a soft knee
        s16 y = o[i] + (o[i] >> 1);
        if (y > 7500) y = 7500 + ((y - 7500) >> 3);
        if (y < -7500) y = -7500 + ((y + 7500) >> 3);
        o[i] = y;
    }
}

// chord pad: voices as Hz*16; each voice = two saws n and n+1 cycles per loop (chorus)
#define PAD_LB 13
#define PAD_L (1 << PAD_LB)
static void pad(s16 *o, const u16 *hz16, int nv) {
    const u16 n = PRE + PAD_L;
    clear16(o, n);
    for (int v = 0; v < nv; v++) {
        u16 c = (u16)(((u32)hz16[v] * PAD_L / R) >> 4);   // c and c+1 cycles average to the pitch
        wave_pre(o, n, c << (16 - PAD_LB), saw_soft);
        wave_pre(o, n, (c + 1) << (16 - PAD_LB), saw_soft);
    }
    lowpass(o, n, 5120);
    lowpass(o, n, 7168);
}

// rave stab: detuned saws (minor 7 chord) through a resonant lowpass with a fast closing envelope
#define STAB_LEN 4400
static void stab(s16 *o, const u16 *hz16, int nv) {
    clear16(o, STAB_LEN);
    for (int v = 0; v < nv; v++) {
        wave_add(o, STAB_LEN, 0, inc_hz16(hz16[v]), saw_soft);
        wave_add(o, STAB_LEN, 0, inc_hz16(hz16[v] + hz16[v] / 120), saw_soft);
    }
    s16 low = 0, band = 0; Env fe = ENV1, ae = ENV1;
    for (u16 i = 0; i < STAB_LEN; i++) {           // Chamberlin SVF, f 0.08..0.87, damping 0.35
        s16 f = 2600 + mulq15(26000, lev(fe));
        s32 l = (s32)low + mulq15(f, band);
        low = (s16)(l > 30000 ? 30000 : l < -30000 ? -30000 : l);
        s32 hi = (s32)o[i] - low - mulq15(11500, band);
        s16 h = (s16)(hi > 32500 ? 32500 : hi < -32500 ? -32500 : hi);
        s32 bd = (s32)band + mulq15(f, h);
        band = (s16)(bd > 30000 ? 30000 : bd < -30000 ? -30000 : bd);
        o[i] = mulq15(low, lev(ae));
        fe = decay(fe, 65536 / 900);
        ae = decay(ae, 65536 / 1800);
    }
}

// acid line: bright saw at E2 through a resonant lowpass whose cutoff falls over the note.
// FX_OFFSET starts it later, i.e. darker.
#define ACID_LEN 5200
static void acid(s16 *o) {
    clear16(o, ACID_LEN);
    u16 inc = inc_hz16(1319);                       // 82.41 Hz
    wave_add(o, ACID_LEN, 0, inc, saw_bright);
    wave_add(o, ACID_LEN, 0, inc, saw_bright);      // amplitude 8192
    s16 low = 0, band = 0; Env fe = ENV1, ae = ENV1;
    for (u16 i = 0; i < ACID_LEN; i++) {           // SVF, f 0.04..0.65, damping 0.12 (squelchy)
        s16 f = 1300 + mulq15(20000, lev(fe));
        s32 l = (s32)low + mulq15(f, band);
        low = (s16)(l > 30000 ? 30000 : l < -30000 ? -30000 : l);
        s32 hi = (s32)o[i] - low - mulq15(4000, band);
        s16 h = (s16)(hi > 32500 ? 32500 : hi < -32500 ? -32500 : hi);
        s32 bd = (s32)band + mulq15(f, h);
        band = (s16)(bd > 30000 ? 30000 : bd < -30000 ? -30000 : bd);
        o[i] = clamp16((s32)mulq15(low, lev(ae)) * 2);   // drive
        fe = decay(fe, 65536 / 1500);
        ae = decay(ae, 65536 / 4200);
    }
}

// band-limited 25% pulse: 6 cycles in 302 samples (E4, 329.3 Hz at period 214), 20 harmonics
#define PULSE_L 302
static void pulse(s16 *o) {
    s16 amp[20];
    for (int k = 1; k <= 20; k++) amp[k - 1] = mulq15(sine[(k * 128) & 1023], (s16)(20000 / k));
    for (u16 i = 0; i < PULSE_L; i++) {
        u16 ph = (u16)((u32)i * 393216UL / PULSE_L);   // 6 cycles over the loop
        s32 acc = 0; u16 p = 0;
        for (int k = 0; k < 20; k++) { p += ph; acc += mulq15(sine[((p >> 6) + 256) & 1023], amp[k]); }
        o[i] = clamp16(acc);
    }
}

#define NOISE_L 4096
static void noise_loop(s16 *o) {
    s16 p = 0;
    for (u16 i = 0; i < NOISE_L; i++) { s16 w = noise() >> 2; o[i] = w - p; p = w; }
}

// A minor world: Am9 | Fmaj7 | C(add9) | G6  (Hz*16)
// equal-tempered pitches, Hz * 16
#define E3 2637
#define G3 3136
#define B3 3951
#define D4 4699
#define G4 6272
static const u16 stab_chord[4] = { E3, G3, B3, D4 };   // Em7, root E3
static const u16 pad_chord[4] = { E3, B3, D4, G4 };    // Em7 open voicing

void synth_render(s8 *chip_pool, s16 *scratch) {
    chip = chip_pool; tmp = scratch;
    zero = chip; chip[0] = chip[1] = chip[2] = chip[3] = 0; chip += 4;
    make_sine();
    make_saw(saw_soft, 12, 2048);
    make_saw(saw_bright, 40, 4096);
    s16 *k = tmp, *sn = k + KICK_LEN, *h = sn + SNARE_LEN, *sc = h + HAT_LEN, *work = sc + SCALED_LEN;
    noise_loop(work);      set_loop(I_NOISE, store(work, NOISE_L), NOISE_L);        synth_progress++;
    kick(k, KICK_LEN);     set_oneshot(I_KICK, store(k, KICK_LEN), KICK_LEN);     synth_progress++;
    snare(sn, SNARE_LEN);  set_oneshot(I_SNARE, store(sn, SNARE_LEN), SNARE_LEN); synth_progress++;
    hat(h, HAT_LEN);       set_oneshot(I_HAT, store(h, HAT_LEN), HAT_LEN);        synth_progress++;
    render_break(work, k, sn, h, sc);
    s8 *b = store(work, 2 * BAR);
    set_oneshot(I_BREAK_A, b, BAR);
    set_oneshot(I_BREAK_B, b + BAR, BAR);                                          synth_progress++;
    reese(work);           set_loop(I_REESE, store(work + PRE, REESE_L), REESE_L); synth_progress++;
    acid(work);            set_oneshot(I_ACID, store(work, ACID_LEN), ACID_LEN);  synth_progress++;
    pulse(work);           set_loop(I_PULSE, store(work, PULSE_L), PULSE_L);      synth_progress++;
    stab(work, stab_chord, 4); set_oneshot(I_STAB, store(work, STAB_LEN), STAB_LEN); synth_progress++;
    pad(work, pad_chord, 4);   set_loop(I_PAD, store(work + PRE, PAD_L), PAD_L);    synth_progress++;
}

u32 synth_chip_size(void) {
    return 4 + KICK_LEN + SNARE_LEN + HAT_LEN + 2 * BAR + REESE_L + ACID_LEN + PULSE_L + STAB_LEN + PAD_L + NOISE_L + 64;
}
u32 synth_scratch_size(void) { return 2 * (KICK_LEN + SNARE_LEN + HAT_LEN + SCALED_LEN + 2 * BAR) + 64; }
