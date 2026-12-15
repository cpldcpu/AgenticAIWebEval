// The network this intro trains while it runs: image(x, y) = tanh(U[x] . V[y]), a rank-10
// factorisation (two embedding tables and a dot product), learned by per-pixel SGD on the
// 40x32 LATENT logo. Fixed point Q12. The main loop calls model_train() with a fixed number of
// steps per frame, so every run trains identically.
#include "model.h"
#include "gfxdata.h"

s16 mU[MW][MR], mV[MH][MR];
static s16 target[MH * MW];
static s16 tanh_tab[257];                 // tanh(s) for s = -4..4 in steps of 1/32, Q12
u16 m_epoch, m_pix;                       // epochs done, pixels into the current epoch
u32 m_steps;
u8 m_lastx, m_lasty;
s16 m_loss = 4096;                        // running mean squared error, Q12
static u16 rng = 0x2a1f;
static u16 rnd(void) { u16 x = rng; x ^= x << 7; x ^= x >> 9; x ^= x << 8; return rng = x; }

static inline s16 mulq12(s16 a, s16 b) { return (s16)(muls16(a, b) >> 12); }

static s16 tanh_q12(s16 s) {
    s16 i = (s >> 7) + 128;                       // Q12 / 128 = steps of 1/32
    if (i < 0) return -4096;
    if (i > 255) return 4096;
    return tanh_tab[i];
}

void model_init(void) {
    // tanh table: tanh(x) = 1 - 2 / (e^(2x) + 1), e^y by repeated squaring of a Q12 series
    for (int i = 0; i <= 256; i++) {
        s32 x = (i - 128) * 128;                  // Q12, -4..4
        s32 ax = x < 0 ? -x : x;
        // e^(2|x|) via (1 + 2|x|/64)^64 in Q16
        u32 e = 65536 + ((u32)ax >> 1);           // 1 + 2|x|/64 in Q16
        for (int k = 0; k < 6; k++) { u32 hi = e >> 8; e = hi * hi; }   // square 6 times = ^64
        u32 t = 8192UL * 65536UL / (e + 65536);   // 2 / (e + 1) in Q12
        s16 th = (s16)(4096 - (s32)t);
        tanh_tab[i] = x < 0 ? -th : th;
    }
    for (int x = 0; x < MW; x++) for (int k = 0; k < MR; k++) mU[x][k] = (s16)((s16)(rnd() & 2047) - 1024);
    for (int y = 0; y < MH; y++) for (int k = 0; k < MR; k++) mV[y][k] = (s16)((s16)(rnd() & 2047) - 1024);
    for (int i = 0; i < MH * MW; i++) target[i] = (logo_bits[i >> 3] & (0x80 >> (i & 7))) ? 4096 : -4096;
    m_epoch = 0; m_pix = 0; m_steps = 0;
}

s16 model_eval(u16 x, u16 y) {
    s32 s = 0;
    for (int k = 0; k < MR; k++) s += muls16(mU[x][k], mV[y][k]);
    s >>= 12;
    if (s > 32767) s = 32767;
    if (s < -32767) s = -32767;
    return tanh_q12((s16)s);
}

#define LR 200                                     // learning rate 0.05 in Q12
void model_train(u16 n) {
    while (n--) {
        u16 p = rnd() % (MW * MH);
        u16 y = p / MW, x = p - y * MW;
        m_lastx = (u8)x; m_lasty = (u8)y;
        s16 o = model_eval(x, y);
        s16 e = o - target[p];
        s16 g = mulq12(e, 4096 - mulq12(o, o));    // d loss / d s
        s16 gl = mulq12(g, LR);
        s16 *u = mU[x], *v = mV[y];
        for (int k = 0; k < MR; k++) {
            s16 uk = u[k], vk = v[k];
            u[k] = uk - mulq12(gl, vk);
            v[k] = vk - mulq12(gl, uk);
        }
        m_loss += (mulq12(e, e) - m_loss) >> 8;
        m_steps++;
        if (++m_pix >= MW * MH) { m_pix = 0; m_epoch++; }
    }
}

// one image row as heat palette indices 0..31
void model_row(u16 y, u8 *dst) {
    for (u16 x = 0; x < MW; x++) {
        s16 o = model_eval(x, y);
        dst[x] = (u8)((o + 4096) >> 8 > 31 ? 31 : (o + 4096) >> 8);
    }
}
