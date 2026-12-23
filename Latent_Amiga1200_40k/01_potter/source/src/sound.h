// Four voices of clay: every sample is a sum of three sines and some breath, made at the start.
struct sound { u16 len, loop; u16 inc[3]; u8 amp[3], fade[3]; u8 breath, bfade; };       // loop: samples from the end, 0: none
static const struct sound sounds[] = {
    { 3000, 0, { 1024, 2100, 5000 }, { 105, 16, 14 }, { 10, 8, 6 }, 24, 5 },             // udu
    { 1800, 0, { 2900, 4500, 7100 }, { 60, 36, 26 }, { 8, 7, 6 }, 64, 5 },               // tap
    { 1100, 0, { 0, 0, 0 }, { 0, 0, 0 }, { 1, 1, 1 }, 90, 8 },                           // shaker
    { 5600, 0, { 2048, 8192, 20480 }, { 78, 26, 14 }, { 10, 8, 7 }, 10, 5 },             // mallet
    { 4096, 4096, { 1024, 2048, 3072 }, { 66, 34, 16 }, { 0, 0, 0 }, 7, 0 },             // jug
    { 4096, 4096, { 2048, 4096, 6144 }, { 92, 9, 5 }, { 0, 0, 0 }, 9, 0 },               // ocarina
    { 2600, 0, { 5650, 11000, 15100 }, { 50, 34, 20 }, { 9, 8, 7 }, 8, 4 },              // clink
    { 12000, 0, { 2048, 4914, 8192 }, { 60, 34, 24 }, { 12, 11, 10 }, 6, 6 },            // bell
};
#define SAMPLES (3000 + 1800 + 1100 + 5600 + 4096 + 4096 + 2600 + 12000 + 2)
// volume, its fall per field (1/16), change of the period per field, fields of attack, vibrato
static const s8 play[8][5] = { { 64, 20, 10, 0, 0 }, { 44, 28, 0, 0, 0 }, { 44, 44, 0, 0, 0 }, { 50, 9, 0, 0, 0 }, { 60, 14, 0, 3, 0 }, { 50, 1, 0, 3, 1 }, { 28, 8, 0, 0, 0 }, { 60, 3, 0, 0, 0 } };
static s8 *sample[8]; static s8 sinus[256];
static struct { s16 vol, per, age; u8 ins, on; } voice[4];
FAST static void make_sounds(s8 *d) {
    u32 r = 0x1234567;
    for (u16 k = 0; k < 8; k++) {
        const struct sound *s = sounds + k; s32 env[3], b = (s32)s->breath << 16; u16 ph[3] = { 0, 0, 0 }; s16 low = 0; sample[k] = d;
        for (u16 i = 0; i < 3; i++) env[i] = (s32)s->amp[i] << 16;
        for (u16 i = 0; i < s->len; i++) {
            r = r << 1 | ((r >> 30 ^ r >> 27) & 1); r = r << 1 | ((r >> 30 ^ r >> 27) & 1); r = r << 1 | ((r >> 30 ^ r >> 27) & 1);
            s16 n = (s8)r; if (s->loop) { low += (n - low) >> 1; n = low; }
            s16 v = muls16(n, b >> 16) >> 7;
            for (u16 j = 0; j < 3; j++) { ph[j] += s->inc[j]; v += muls16(sinus[ph[j] >> 8], env[j] >> 16) >> 7; if (s->fade[j]) env[j] -= env[j] >> s->fade[j]; }
            if (s->bfade) b -= b >> (s->bfade + 1);
            if (i < 24 && k != 4 && k != 5) v = muls16(v, i * 10) >> 8;
            u16 left = s->len - i; if (!s->loop && left < 256) v = muls16(v, left) >> 8;
            d[i] = v > 127 ? 127 : v < -127 ? -127 : v;
        }
        d += s->len;
    }
    d[0] = d[1] = 0; sample[0] = sample[0];
}
static s8 *silence;
static void play_music(u16 t) {                            // t: field of the show
    u16 row = t / 6, tick = t % 6, on = 0;
    if (tick == 5) {                                      // stop the voices that start again in the next field
        u16 r = row + 1, off = 0; if (r < 68 * 16) for (u16 c = 0; c < 4; c++) if (pats[order[(r >> 4) * 4 + c] * 16 + (r & 15)]) off |= 1 << c;
        CUST(DMACON) = off;
    }
    for (u16 c = 0; c < 4; c++) {
        u16 n = 0; if (!tick && row < 68 * 16) { u16 p = order[(row >> 4) * 4 + c] * 16 + (row & 15); n = pats[p]; if (n) voice[c].ins = pati[p] - 1; }
        u8 k = voice[c].ins; const s8 *q = play[k];
        if (n == 99) { voice[c].on = 0; continue; }
        if (n) {
            n--; voice[c].per = periods[n % 12] >> (n / 12); voice[c].vol = q[0] * 16; voice[c].age = 0; voice[c].on = 1; on |= 1 << c;
            CUSTL(AUDLC(c)) = (u32)sample[k]; CUST(AUDLEN(c)) = sounds[k].len >> 1;
        } else if (tick == 1 && !voice[c].age && !sounds[k].loop) { CUSTL(AUDLC(c)) = (u32)silence; CUST(AUDLEN(c)) = 1; }
        if (!voice[c].on) { CUST(AUDVOL(c)) = 0; continue; }
        s16 a = voice[c].age, v = voice[c].vol >> 4; if (a < q[3]) v = v * (a + 1) >> 2; if (n || tick) { }
        s16 per = voice[c].per; if (q[4] && a > 12) per += muls16(sinus[(u8)(a * 12)], per) >> 14;
        CUST(AUDPER(c)) = per; CUST(AUDVOL(c)) = v;
        voice[c].vol -= q[1]; if (voice[c].vol < 0) voice[c].vol = 0; voice[c].per += q[2]; if (tick) voice[c].age++; else voice[c].age += n ? 0 : 1;
        if (!tick && on >> c & 1) voice[c].age = 0;
    }
    if (on) CUST(DMACON) = 0x8000 | on;
}
