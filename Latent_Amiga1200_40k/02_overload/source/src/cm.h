// The pictures' packer and unpacker share this model: a pixel is guessed from its neighbours (and from the first head) by three tables of chances,
// mixed by weights that learn. Only a mean of three or four yes-or-no questions per pixel: is it the mean of left and up? above or below? one further?
// Integers only, the same on the PC and on the 68020 (there unpack.asm makes the decisions).
#define SKIP 480
#define SETS 8
struct cm {                                                 // unpack.asm knows the order
    u16 h[3], flat, L, U; u32 range, x; const u8 *src; u16 *t; s16 *stretch; u16 *sq; u8 *d; const u8 *ref; s32 up; u16 k1[32], k2[32], k3[32], k4[32]; s32 weight[SETS][3];
} cm;
static void cm_tables(void) {                               // sq: -2048..2047 to chance * 65536; stretch: the other way, from 1/4096
    static const s16 squash_[33] = { 1, 2, 3, 6, 10, 16, 27, 45, 73, 120, 194, 310, 488, 747, 1101, 1546, 2047, 2549, 2994, 3348, 3607, 3785, 3901, 3975, 4022, 4050, 4068, 4079, 4085, 4089, 4092, 4093, 4094 };
    u16 pi = 0; for (s16 d = -2047; d < 2048; d++) { s16 w = d & 127, i = (d >> 7) + 16; s16 v = (muls16(squash_[i], 128 - w) + muls16(squash_[i + 1], w) + 64) >> 7; cm.sq[d + 2048] = v << 4; while (pi <= v) cm.stretch[pi++] = d; }
    while (pi < 4096) cm.stretch[pi++] = 2047;
    for (u16 i = 0; i < 32; i++) { cm.k1[i] = i * 0x3c6a; cm.k2[i] = i * 0xda96; cm.k3[i] = i * 0x6b4e; cm.k4[i] = i * 0x91a2; }
}
#ifdef PACK
static void cm_put(int bit, u16 p); static int ndec, nsym;
static int cm_bit(int bit, u16 node, u16 set) {
    static const u16 rate[12] = { 4096, 4600, 5200, 5800, 6600, 7600, 9000, 10500, 13000, 17000, 24000, 32000 };
    s32 s = 0, *w = cm.weight[set]; u16 *z[3]; s16 in[3]; ndec++;
    for (u16 m = 0; m < 3; m++) { z[m] = cm.t + 16384 + m * 32768 + (s16)(cm.h[m] + node * 0xd4ba) / 2; in[m] = cm.stretch[*z[m] >> 4]; s += muls16(in[m], w[m] >> 16); }
    s >>= 13; if (s > 2047) s = 2047; if (s < -2047) s = -2047; u16 p = cm.sq[s + 2048]; cm_put(bit, p);
    s16 e = (u16)(bit ? ~p : p) >> 2; if (e >= SKIP) for (u16 m = 0; m < 3; m++) w[m] += muls16(in[m], bit ? e : -e);
    for (u16 m = 0; m < 3; m++) { u16 q = *z[m], n = q & 15; if (bit) q = ~q; q &= 0xfff0; q -= (n ? mulu16(q, rate[n]) >> 16 : q >> 4) & 0xfff0; if (bit) q = ~q & 0xfff0; *z[m] = q | (n ? n - 1 : 0); }
    return bit;
}
static u16 cm_symbol(u16 s) {
    u16 L = cm.L, U = cm.U; nsym++; if (cm.flat && cm_bit(s == L, 1, 0)) return L;
    u16 r = cm_bit(s > 15, 3, 1), lo = r ? 17 : 0, hi = r ? 23 : 15, a = L > 15 == r, b = U > 15 == r, g = a && b ? (L + U + 1) >> 1 : a ? L : b ? U : r ? 20 : 8;
    u16 n = r ? 40 : 4, k = 3; if (cm_bit(s == g, n, 2)) return g;
    s16 up = g == lo ? 1 : g == hi ? 0 : cm_bit(s > g, n + 1, 7); n += up ? 2 : 18; up = up ? 1 : -1;
    for (;;) { g += up; if (g == lo || g == hi) return g; if (cm_bit(s == g, n, k)) return g; n++; if (k < 6) k++; }
}
#else
void cm_line(u32 w);
static void cm_row(u8 *row, u16 y);
#endif
#ifdef PACK
static void cm_line(u32 w) {
    for (; w; w--) {
        u8 *d = cm.d++, *u = d + cm.up; u16 L = d[-1], U = *u, UL = u[-1], UR = u[1], b = cm.k1[L] + cm.k2[U];
        cm.h[1] = b + cm.k3[UL] + cm.k4[UR]; u16 c = cm.k1[(L + U - UL) & 31]; if (cm.ref) { u16 r = *cm.ref++; b = cm.k1[r] + cm.k2[(L + U) >> 1]; c += cm.k2[r]; } else c += cm.k3[u[cm.up]];
        cm.h[0] = b; cm.h[2] = c; cm.L = L; cm.U = U; cm.flat = L == U && U == UL && U == UR; *d = cm_symbol(*d);
    }
}
#endif
// ---- one picture: w wide, n pixels; ref: the picture it resembles or 0. Beyond the edges the next row goes on: no special cases
static void cm_code(u8 *d, u16 w, u32 n, const u8 *ref) {
    u16 *z = cm.t; for (u32 i = 3 * 32768L; i; i--) *z++ = 0x800b;
    for (u16 i = 0; i < SETS; i++) for (u16 m = 0; m < 3; m++) cm.weight[i][m] = 0x1000L << 16;
    cm.d = d; cm.ref = ref; cm.up = -(s32)w;
    for (u16 y = 0; n; y++, n -= w) {
        cm_line(w);
#ifndef PACK
        poll(); if (quit) return; cm_row(cm.d - w, y);
#endif
    }
}
