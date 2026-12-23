// The orchestra: saws, sines and noise through a resonant filter, made at the start. Drums play in the middle, on one channel of each side. The other two
// play what the CPU mixes, six voices: bass and lead in the middle, chords wide, arpeggio left, the lead's echo right; all of it ducks under the kick.
// A PAL field is 313 * 227 colour clocks: at period 227 it takes 313 samples, for ever. 314 and 312 in turn, for whole words.
struct sound { u16 len; u8 loop, kind; u16 inc; s16 f0, f1; u8 q, vol; };       // filter from f0 to f1 (1/256), q: damping
enum { KICK, SNARE, HAT, SAW, LEAD, MINOR, MAJOR };
#define NS 12
static const struct sound sounds[NS] = {
    { 5000, 0, KICK, 1500, 0, 0, 0, 104 }, { 4000, 0, SNARE, 760, 0, 0, 0, 120 }, { 1200, 0, HAT, 0, 0, 0, 0, 92 }, { 14000, 0, HAT, 0, 0, 0, 0, 112 },
    { 9000, 0, SAW, 256, 150, 12, 70, 42 }, { 8192, 1, LEAD, 2048, 120, 120, 150, 26 }, { 5000, 0, LEAD, 2048, 200, 14, 80, 32 },
    { 16384, 1, MINOR, 512, 30, 30, 120, 28 }, { 16384, 1, MAJOR, 512, 30, 30, 120, 28 }, { 5000, 0, MINOR, 512, 96, 9, 90, 30 }, { 5000, 0, MAJOR, 512, 96, 9, 90, 30 }, { 5000, 0, LEAD, 2048, 190, 14, 80, 22 },
};
#define OVER 900                                            // a field's worth behind every sample
#define SAMPLES (5000L + 4000 + 1200 + 14000 + 9000 + 8192 + 5000 * 4 + 16384 * 2 + NS * OVER + 2600)
static const u8 octave[NS] = { 1, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 3 };                    // of the period: a shift
static s8 *sample[NS], *out[2], *silence; static u32 mid[80], none[80]; static u16 since;            // fields since the last kick
static const u32 *mid_;
static struct voice { const s8 *d; u32 pos, step, len; u8 loop, on; } voice[6];
void add_voice(const s8 *sample, u32 *pos, u32 step, const u32 *from, u32 *to, u32 longs);
static INLINE s16 clip(s16 v) { return v > 127 ? 127 : v < -127 ? -127 : v; }
static void make_sounds(s8 *d) {
    u32 r = 0x1234567;
    for (u16 k = 0; k < NS; k++) {
        const struct sound *s = sounds + k; sample[k] = d; s16 low = 0, band = 0, hp = 0; u16 a = 0, b = 0, c = 0, e = 0, inc = s->inc, n = s->len; u16 env = 65535; s32 cut = (s32)s->f0 << 16;
        u16 i1 = inc, i2 = inc, i3 = inc, i4 = inc; if (s->kind == LEAD) i2 = inc + 8; if (s->kind == SAW) i2 = inc + 1; if (s->kind >= MINOR) { i2 = s->kind == MINOR ? 608 : 644; i3 = 768; i4 = 516; }
        for (u16 i = 0; i < n; i++) {
            s16 v; r = r << 1 | ((r >> 30 ^ r >> 27) & 1); r = r << 1 | ((r >> 30 ^ r >> 27) & 1); r = r << 1 | ((r >> 30 ^ r >> 27) & 1); s8 w = r;
            a += i1; b += i2; c += i3; e += i4; if (!(i & 15) && s->kind < SAW) env -= mulu16(env, s->kind == HAT && n > 5000 ? 90 : s->kind == HAT ? 900 : s->kind == KICK ? 260 : 300) >> 16 << 0;
            if (s->kind == KICK) { if (!(i & 7) && i1 > 170) i1 -= (i1 - 150) >> 5; v = sine[a >> 8] >> 6; v = v > 118 ? 118 : v < -118 ? -118 : v; if (i < 160) v += w >> 2; }
            else if (s->kind == SNARE) { v = (sine[a >> 8] >> 8) + (w >> 1) + (w >> 3); if (i > 600) v -= sine[a >> 8] >> 9; }
            else if (s->kind == HAT) { v = w - hp; hp = w; v = v * 3 >> 2; }
            else {
                v = s->kind == LEAD ? ((s16)a >> 9) + (b > 28000 ? 60 : -45) : s->kind == SAW ? ((s16)a >> 9) + ((s16)b >> 9) : ((s16)a >> 10) + ((s16)b >> 10) + ((s16)c >> 10) + ((s16)e >> 10);
                s16 f = cut >> 16; if (s->kind >= MINOR && s->loop) f = 34 + (sine[(i >> 6) & 255] >> 10); if (!(i & 63)) cut -= (cut - ((s32)s->f1 << 16)) >> 5;
                v <<= 5; low += muls16(band, f) >> 8; s16 hi = v - low - (muls16(band, s->q) >> 7); band += muls16(hi, f) >> 8; v = low >> 5; if (s->kind == LEAD) v += v >> 1; if (s->kind == SAW) v += v >> 2;
            }
            v = muls16(v, env >> 2) >> 14; u16 left = n - i; if (!s->loop && left < 512) v = muls16(v, left) >> 9; if (!s->loop && i < 8) v = v * i >> 3; d[i] = muls16(clip(v), s->vol) >> 7;
        }
        d += n; if (s->loop) for (u16 i = 0; i < OVER; i++) d[i] = d[i - n]; d += OVER;
    }
}
static __attribute__((noinline)) u16 get(u16 track, s16 row, u8 *ins) { if (row < 0 || row >= BARS * 16) return 0; u16 p = order[(row >> 4) * 5 + track] * 16 + (row & 15); *ins = pati[p]; return pats[p]; }
static void play_music(u16 t) {                            // t: field of the show
    u16 tick = t % 6; s16 row = t / 6; u8 k; volatile u16 *h = &CUST(AUDLC(0)); since++;
    if (tick == 5 && get(0, row + 1, &k)) CUST(DMACON) = 3;
    if (!tick) {
        u16 n = get(0, row, &k); if (n) {
            const struct sound *s = sounds + --k; for (u16 c = 0; c < 2; c++) { CUSTL(AUDLC(c)) = (u32)sample[k]; h[c * 8 + 2] = s->len >> 1; h[c * 8 + 3] = 215; h[c * 8 + 4] = 60; } CUST(DMACON) = 0x8003; if (!k) since = 0;
        }
        for (u16 v = 0; v < 6; v++) {                       // bass, lead, arpeggio, chord, chord, echo
            static const u8 track[6] = { 1, 2, 4, 3, 3, 2 }; n = get(track[v], v == 5 ? row - 3 : row, &k); if (!n) continue; struct voice *z = voice + v; z->on = n != 99; if (n == 99) continue;
            n--; k = v == 2 || v == 5 ? 11 : k - 1; u32 q = (227L << 16) / (periods[n % 12] >> (n / 12)); q = octave[k] == 3 ? q >> 1 : q << 1; if (v == 4) q += q >> 7;
            z->d = sample[k]; z->len = (u32)sounds[k].len << 16; z->loop = sounds[k].loop; z->pos = 0; z->step = q;
        }
    } else if (tick == 1) for (u16 c = 0; c < 2; c++) { CUSTL(AUDLC(c)) = (u32)silence; h[c * 8 + 2] = 1; }
    u16 half = t & 1, n = half ? 312 : 314; const u32 *from = none; u32 *l = (u32 *)(out[0] + half * 314), *r = (u32 *)(out[1] + half * 314);
    for (u16 v = 0; v < 6; v++) {
        static const u8 ord[6] = { 0, 1, 3, 2, 4, 5 }; struct voice *z = voice + ord[v]; if (v == 2) mid_ = from; if (v == 4) from = mid_; u32 *to = v < 2 ? mid : v < 4 ? l : r;
        if (z->on) { add_voice(z->d, &z->pos, z->step, from, to, 79 - half); from = to; z->pos += z->step * n; if (z->pos >= z->len) { if (z->loop) z->pos -= z->len; else z->on = 0; } }
        if (v & 1 && v > 1 && from != to) { for (u16 i = 0; i < 79 - half; i++) to[i] = from[i]; }
    }
    if (!t) { CUST(DMACON) = 12; for (u16 c = 2; c < 4; c++) { CUSTL(AUDLC(c)) = (u32)out[c == 2]; h[c * 8 + 2] = 313; h[c * 8 + 3] = 227; } CUST(DMACON) = 0x800c; }
    u16 vol = since < 14 ? 22 + since * 3 : 64, end = (BARS * 96 - t) >> 1; if (vol > end) vol = end; h[2 * 8 + 4] = h[3 * 8 + 4] = vol;
}
