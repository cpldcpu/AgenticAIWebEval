// Integer-only boot-time Paula synthesizer for Halcyon (68000, no FPU).
#include "audio.h"
#include "gfx.h"

void dsp_clear16(s16 *dst, u16 n);
void dsp_add16(s16 *dst, const s16 *src, u16 n);
void dsp_scale_copy(s16 *dst, const s16 *src, u16 n, s16 vol);
void dsp_wave_add(s16 *dst, u16 n, u16 phase, u16 inc, const s16 *table);
void dsp_lowpass(s16 *buf, u16 n, s16 k);
u16  dsp_peak_abs(const s16 *src, u16 n);
void dsp_to_s8(s8 *dst, const s16 *src, u16 n, s16 scale);

Inst inst[I_COUNT];
s8 *silence_word;
volatile u16 synth_progress;
s16 sine[1024];

static s16 *tri_wave;
static s16 *saw_warm;
static s16 *saw_bright;
static u16 rng = 0x9e37;
static s16 *tmp_buf;

static s16 noise16(void) {
    u16 x = rng;
    x ^= x << 7;
    x ^= x >> 9;
    x ^= x << 8;
    rng = x;
    return (s16)x;
}

static void make_tables(void) {
    // Sine by Bhaskara/parabolic approximation (Q15: -32767..32767)
    for (int i = 0; i < 512; i++) {
        s32 x = (s32)i * 64; // 0..32767
        s32 p = (x * (32768 - x)) >> 13;
        s32 q = ((p * 7373) >> 15) * p >> 15;
        s32 v = p + q - ((p * 7373) >> 15);
        if (v > 32767) v = 32767;
        sine[i] = (s16)v;
        sine[i + 512] = (s16)-v;
    }
    // Triangle wave
    for (int i = 0; i < 1024; i++) {
        int q = i & 255;
        s32 v = (i < 256) ? (q * 127) : (i < 768) ? (32640 - (i - 256) * 127) : (-32640 + (i - 768) * 127);
        tri_wave[i] = (s16)v;
    }
    // Band-limited saws (precompute 32767/k once to avoid 34k software divides on 68000!)
    s16 inv_k[25];
    for (int k = 1; k <= 24; k++) inv_k[k] = (s16)(32767 / k);
    for (int mode = 0; mode < 2; mode++) {
        s16 *dst = mode ? saw_bright : saw_warm;
        int nh = mode ? 24 : 10;
        s32 peak = 1;
        for (int i = 0; i < 1024; i++) {
            s32 sum = 0;
            for (int k = 1; k <= nh; k++) {
                sum += muls16(sine[(i * k) & 1023], inv_k[k]) >> 15;
            }
            dst[i] = (s16)(sum >> 2);
            s32 a = sum < 0 ? -sum : sum;
            if (a > peak) peak = a;
        }
        s32 scale = (28000L << 14) / (peak >> 2);
        for (int i = 0; i < 1024; i++) {
            dst[i] = (s16)(((s32)dst[i] * scale) >> 14);
        }
    }
}

static void lowpass_circular(s16 *buf, u16 n, s16 k) {
    s32 y = 0;
    for (u16 i = (u16)(n - 64); i < n; i++) {
        s16 diff = (s16)(((s32)buf[i] - y) >> 1);
        y += muls16(diff, k) >> 14;
    }
    for (u16 i = 0; i < n; i++) {
        s16 diff = (s16)(((s32)buf[i] - y) >> 1);
        y += muls16(diff, k) >> 14;
        buf[i] = (s16)y;
    }
}

static u8 norm_to_chip(u8 id, u16 samples, u16 loop_off, u16 loop_len, u16 base_per, s16 target_peak) {
    u16 pk = dsp_peak_abs(tmp_buf, samples);
    if (pk < 1) pk = 1;
    // scale in Q15 so max sample maps to target_peak (<=127)
    s32 sc = ((s32)target_peak * 32767L) / (s32)pk;
    if (sc > 32767) sc = 32767;
    s8 *dst = chip_alloc_perm(samples);
    if (!dst) return 0;
    dsp_to_s8(dst, tmp_buf, samples, (s16)sc);
    if (loop_off > 0 || loop_len == 0) {
        dst[0] = 0; dst[1] = 0; // clean zero-crossing start on attacked/one-shot samples
    }
    inst[id].ptr = dst;
    inst[id].len_words = (u16)(samples >> 1);
    inst[id].loop_off = (u16)(loop_off >> 1);
    inst[id].loop_words = (u16)(loop_len >> 1);
    inst[id].base_period = base_per;
    return 1;
}

static u8 render_kick(void) {
    const u16 N = 2048;
    u32 phase = 0;
    for (u16 i = 0; i < N; i++) {
        // Pitch sweep from ~190 Hz down to 48 Hz at 16574 Hz
        u16 freq_inc = (u16)(188 + (i < 420 ? (u32)(420 - i) * (420 - i) / 200 : 0));
        phase += freq_inc;
        s32 env = 32767L - ((s32)i * 32767L) / N;
        env = (env * env) >> 15;
        s16 s = sine[(phase >> 6) & 1023];
        if (i < 96) s = (s16)((s + (tri_wave[(phase >> 5) & 1023] >> 1)) >> 1); // click transient
        tmp_buf[i] = mulq15(s, (s16)env);
    }
    return norm_to_chip(I_KICK, N, 0, 0, 214, 122);
}

static u8 render_snare(void) {
    const u16 N = 2400;
    u32 phase = 0;
    s16 prev = 0;
    for (u16 i = 0; i < N; i++) {
        phase += 720; // ~180 Hz body
        s32 n_env = 32767L - ((s32)i * 32767L) / N;
        n_env = (n_env * n_env) >> 15;
        s32 b_env = (i < 900) ? (32767L - ((s32)i * 32767L) / 900) : 0;
        s16 nz = noise16();
        s16 hp = (s16)((nz >> 1) - (prev >> 2));
        prev = nz;
        s32 mix = ((s32)hp * n_env >> 15) + ((s32)sine[(phase >> 6) & 1023] * b_env >> 16);
        tmp_buf[i] = (s16)(mix >> 1);
    }
    dsp_lowpass(tmp_buf, N, 21000);
    return norm_to_chip(I_SNARE, N, 0, 0, 214, 118);
}

static u8 render_hat(u8 id, u16 N, s16 lp_k) {
    s16 prev = 0;
    for (u16 i = 0; i < N; i++) {
        s32 env = 32767L - ((s32)i * 32767L) / N;
        env = (env * env) >> 15;
        s16 nz = noise16();
        s16 hp = (s16)((nz >> 1) - (prev >> 1));
        prev = nz;
        tmp_buf[i] = mulq15(hp, (s16)env);
    }
    dsp_lowpass(tmp_buf, N, lp_k);
    return norm_to_chip(id, N, 0, 0, 214, 96);
}

// Melodic bass with 128-sample cycles (base_period = 212 = C-3, zero loop click)
static u8 render_bass(void) {
    const u16 CYC = 128, NC = 16, N = CYC * NC; // 2048
    const u16 FLAT = 1408; // flat sustain tail >= 128 samples before loop at 1536
    for (u16 i = 0; i < N; i++) {
        u16 ph = (u16)((i & 127) << 3);
        s16 e_br = (i < FLAT) ? (s16)(32767L - ((s32)i * 22767L) / FLAT) : 10000;
        s16 saw_part = mulq15(saw_warm[ph], e_br);
        s16 sub_part = sine[ph];
        s16 oct_part = (s16)(tri_wave[(ph * 2) & 1023] >> 2);
        tmp_buf[i] = (s16)(((s32)saw_part + (s32)sub_part + (s32)oct_part) >> 1);
    }
    dsp_lowpass(tmp_buf, N, 16000);
    return norm_to_chip(I_BASS, N, N - 4 * CYC, 4 * CYC, 212, 116);
}

// Melodic plucked harp (32-sample cycles, base_period = 424 = C-4, flat steady loop tail)
static u8 render_harp(void) {
    const u16 CYC = 32, NC = 112, N = CYC * NC; // 3584
    const u16 FLAT = N - 256; // 3328
    for (u16 i = 0; i < N; i++) {
        u16 p1 = (u16)((i & 31) << 5);
        u16 p2 = (u16)((p1 * 2) & 1023);
        u16 p3 = (u16)((p1 * 3) & 1023);
        u16 p4 = (u16)((p1 * 4) & 1023);
        s16 e_body = (i < FLAT) ? (s16)(32767L - ((s32)i * 22267L) / FLAT) : 10500;
        s32 e_br = (i < 1200) ? (32767L - ((s32)i * 32767L) / 1200) : 0;
        e_br = (e_br * e_br) >> 15;
        s32 v = ((s32)sine[p1] * 4 + (s32)sine[p2] * 2) >> 3;
        v += (muls16((s16)(sine[p3] + (sine[p4] >> 1)), (s16)e_br) >> 16);
        tmp_buf[i] = (s16)(muls16((s16)v, e_body) >> 15);
    }
    dsp_lowpass(tmp_buf, N, 20000);
    return norm_to_chip(I_HARP, N, N - 4 * CYC, 4 * CYC, 424, 114);
}

// Crystalline FM/additive bell (32-sample cycles, base_period = 424 = C-4)
static u8 render_bell(void) {
    const u16 CYC = 32, NC = 96, N = CYC * NC; // 3072
    const u16 FLAT = N - 256; // 2816
    for (u16 i = 0; i < N; i++) {
        u16 ph = (u16)((i & 31) << 5);
        s16 e1 = (i < FLAT) ? (s16)(32767L - ((s32)i * 23267L) / FLAT) : 9500;
        s32 e2 = (i < 1200) ? (32767L - ((s32)i * 32767L) / 1200) : 0;
        e2 = (e2 * e2) >> 15;
        s16 mod = mulq15(sine[(ph * 3) & 1023], (s16)(e2 >> 8)); // subtle FM index <= 0.78
        s16 car = sine[(ph + mod) & 1023];
        s16 sub = sine[(ph * 2) & 1023];
        s16 mix = (s16)(((s32)car * 3 + (s32)sub) >> 2);
        tmp_buf[i] = mulq15(mix, e1);
    }
    return norm_to_chip(I_BELL, N, N - 4 * CYC, 4 * CYC, 424, 112);
}

// Crisp Juno synth arp pluck (32-sample cycles, base_period = 424 = C-4)
static u8 render_arp(void) {
    const u16 CYC = 32, NC = 48, N = CYC * NC; // 1536
    const u16 FLAT = N - 256; // 1280
    for (u16 i = 0; i < N; i++) {
        u16 ph = (u16)((i & 31) << 5);
        s16 env = (i < FLAT) ? (s16)(32767L - ((s32)i * 21767L) / FLAT) : 11000;
        s16 br = (i < 1024) ? (s16)(32767L - ((s32)i * 32767L) / 1024) : 0;
        s16 s = (s16)((mulq15(saw_warm[ph], br) >> 1) + (tri_wave[ph] >> 1));
        tmp_buf[i] = mulq15(s, env);
    }
    dsp_lowpass(tmp_buf, N, 17500);
    return norm_to_chip(I_ARP, N, N - 4 * CYC, 4 * CYC, 424, 108);
}

// Pre-rendered 3-voice detuned Juno-style polyphonic chord pad (4096-sample exact cycle loop).
// c0/c1/c2 are exact integer cycles in 4096 samples -> phase inc = c * 16 (zero seam click/warble!).
static u8 render_chord(u8 id, u16 c0, u16 c1, u16 c2, u16 period) {
    const u16 N = 4096;
    dsp_clear16(tmp_buf, N);

    // 6 symmetric +/-1 cycle chorus sine voices (max 6*4095 = 24570 < s16 max), then *0.5
    dsp_wave_add(tmp_buf, N,     0, (u16)((c0 + 1) << 4), sine);
    dsp_wave_add(tmp_buf, N, 11000, (u16)((c0 - 1) << 4), sine);
    dsp_wave_add(tmp_buf, N, 22000, (u16)((c1 + 1) << 4), sine);
    dsp_wave_add(tmp_buf, N, 33000, (u16)((c1 - 1) << 4), sine);
    dsp_wave_add(tmp_buf, N, 44000, (u16)((c2 + 1) << 4), sine);
    dsp_wave_add(tmp_buf, N, 55000, (u16)((c2 - 1) << 4), sine);
    dsp_scale_copy(tmp_buf, tmp_buf, N, 4096);

    // 3 exact center-pitch warm saw + tri voices (max < 26000, overflow-proof!)
    dsp_wave_add(tmp_buf, N,     0, (u16)(c0 << 4), saw_warm);
    dsp_wave_add(tmp_buf, N, 21845, (u16)(c1 << 4), saw_warm);
    dsp_wave_add(tmp_buf, N, 43690, (u16)(c2 << 4), saw_warm);
    dsp_wave_add(tmp_buf, N,     0, (u16)(c0 << 4), tri_wave);
    dsp_wave_add(tmp_buf, N, 21845, (u16)(c1 << 4), tri_wave);
    dsp_wave_add(tmp_buf, N, 43690, (u16)(c2 << 4), tri_wave);

    lowpass_circular(tmp_buf, N, 9500);
    return norm_to_chip(id, N, 0, N, period, 102);
}

u8 synth_render(void) {
    // Temporary scratch (14 KB) freed right after synthesis!
    const u32 scratch_bytes = 7168 * sizeof(s16); // 3*1024 waves + 4096 tmp_buf = 14336 B
    s16 *scratch = sys_alloc(scratch_bytes, 0);
    if (!scratch) return 0;
    tri_wave   = scratch;
    saw_warm   = scratch + 1024;
    saw_bright = scratch + 2048;
    tmp_buf    = scratch + 3072;

    synth_progress = 0;
    make_tables();             synth_progress = 2;
    silence_word = chip_alloc_perm(4);
    if (!silence_word) { sys_free(scratch, scratch_bytes); return 0; }

    u8 ok = 1;
    ok &= render_kick();             synth_progress = 3;
    ok &= render_snare();            synth_progress = 4;
    ok &= render_hat(I_HATC, 800, 26000); synth_progress = 5;
    ok &= render_hat(I_HATO, 2048, 22000); synth_progress = 6;
    ok &= render_bass();             synth_progress = 7;
    ok &= render_harp();             synth_progress = 8;
    ok &= render_bell();             synth_progress = 9;
    ok &= render_arp();              synth_progress = 10;

    // Exact cycle counts in 4096 samples & Paula period (all notes within +/-4.8 cents!)
    ok &= render_chord(I_CHORD_DM,   84, 100, 126, 495); synth_progress = 11; // D3, F3, A3
    ok &= render_chord(I_CHORD_BB,   84, 100, 133, 495); synth_progress = 12; // D3, F3, Bb3
    ok &= render_chord(I_CHORD_F,    75, 100, 126, 496); synth_progress = 13; // C3, F3, A3
    ok &= render_chord(I_CHORD_C,    70,  88, 105, 463); synth_progress = 14; // C3, E3, G3
    ok &= render_chord(I_CHORD_AM,   73,  92, 123, 483); synth_progress = 15; // C3, E3, A3
    ok &= render_chord(I_CHORD_DMAJ, 78,  98, 117, 460); synth_progress = 16; // D3, F#3, A3

    sys_free(scratch, scratch_bytes);
    return ok;
}
