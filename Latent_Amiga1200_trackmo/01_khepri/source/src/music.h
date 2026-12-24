// Four channels, sixteenths of 6 fields (125 BPM), called in every vertical blank. A row says for each channel: go on, volume, note, or glide to a pitch.
// The chords give way to the kick, the reed trembles when it is held.
#include "song.h"
static u8 *pcm[2];                                           // samples there from the start; the others
static void music_lines(u8 n) { u8 a = CUST(VHPOSR) >> 8; while ((u8)((CUST(VHPOSR) >> 8) - a) < n) { } }
static void music(u16 t) {
    static const u8 *p; static u16 row; static u8 *bank[4], vol[4], age[4], vib[4], pump, tick; static u16 per[4], to[4], was[4];
    if (!p) { p = song; row = 0; tick = 0; while (row < t / 6) { u8 k = *p++; for (u16 c = 0; c < 4; c++, k >>= 2) p += (k & 3) == 2 ? 3 : k & 3 ? 1 : 0; row++; } if (t % 6) { tick = 6 - t % 6; row++; } }      // (tests begin somewhere)
    if (!tick) {
        if (row >= SONG_ROWS) return; row++; tick = 6; u8 kinds = *p++, k = kinds; u16 mask = 0; const Ins *n4[4] = { 0, 0, 0, 0 };
        for (u16 c = 0; c < 4; c++, k >>= 2) if ((k & 3) == 2) mask |= 1 << c;
        if (mask) {                                          // Paula first ends the word it is playing: up to one step of the old note, then a short one. Without the wait the new note would not start
            u16 slow = 0; for (u16 c = 0; c < 4; c++) if (mask & 1 << c) { if (was[c] > slow) slow = was[c]; CUST(AUDPER(c)) = 124; }
            CUST(DMACON) = mask; u8 n = 2; for (slow += 124; slow > 227; slow -= 227) n++; music_lines(n + 1);
        }
        k = kinds; for (u16 c = 0; c < 4; c++, k >>= 2) {
            u8 w = k & 3; if (w == 1) vol[c] = *p++; if (w == 3) to[c] = pers[*p++]; if (w != 2) continue;
            const Ins *n = n4[c] = &ins[*p++ - 1]; vol[c] = *p++; per[c] = to[c] = was[c] = pers[*p++]; age[c] = 0; vib[c] = n->flag & 2; if (!c) pump = n->flag & 1;
            CUST(AUDPER(c)) = per[c]; bank[c] = pcm[n->flag >> 2]; CUSTL(AUDLC(c)) = (u32)(bank[c] + n->off); CUST(AUDLEN(c)) = n->len;
        }
        if (mask) { CUST(DMACON) = 0x8000 | mask; music_lines(3); for (u16 c = 0; c < 4; c++) if (n4[c]) { CUSTL(AUDLC(c)) = (u32)(bank[c] + n4[c]->loop); CUST(AUDLEN(c)) = n4[c]->looplen; } }
    }
    tick--;
    for (u16 c = 0; c < 4; c++) {
        if (age[c] < 255) age[c]++; s16 d = to[c] - per[c]; if (d) per[c] += d > -3 && d < 3 ? d : divs16(d, 3);
        u16 v = vol[c], q = per[c]; if (vib[c] && age[c] > 14) q += muls16(q, SIN(t * 117)) / 1800000;
        if (q != was[c] && q) CUST(AUDPER(c)) = was[c] = q;
        if (c == 2 && pump) { u16 z = t % 24; if (z < 14) v = mulu16(v, 115 + z * 10) >> 8; } CUST(AUDVOL(c)) = v;
    }
}
