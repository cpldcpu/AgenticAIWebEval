// Four-channel replayer: sixteenths of 6 fields (125 BPM). A song cell is instrument, volume, period. The pitch of everything can sink.
#define LO (*(volatile u8 *)0xbfd400)
#define HI (*(volatile u8 *)0xbfd500)
#define CRA (*(volatile u8 *)0xbfde00)
static u16 now(void) { u16 h, l; do { h = HI; l = LO; } while (h != HI); return h * 256 + l; }
static void lines(u8 n) { u8 a = CUST(VHPOSR) >> 8; while ((u8)((CUST(VHPOSR) >> 8) - a) < n) { } }
static u8 kick = 200;
static void music(u16 t) {
    static u8 tick, vol[4]; static u16 per[4], was; static const u8 *p;
    if (!t) { p = song; tick = 0; }
    u16 deep = t >= T_FLASH && t < T_GLASSEND ? sink[(t - T_FLASH) >> 2] : 256;
    if (kick < 200) kick++;
    if (!tick) {
        u16 mask = 0, c; u8 kinds = *p++, k = kinds; const Ins *now4[4] = {0, 0, 0, 0};
        for (c = 0; c < 4; c++, k >>= 2) if (k & 2) mask |= 1 << c;
        if (mask) {     // Paula first ends the word it is playing: up to one step of the old note, then a short one. A low note takes longer; without the wait the new note would not start
            u16 slow = 0; for (c = 0; c < 4; c++) if (mask & 1 << c) { u16 q = mulu16(per[c], was) >> 8; if (q > slow) slow = q; CUST(AUDPER(c)) = 124; }
            CUST(DMACON) = mask; u8 n = 2; for (slow += 124; slow > 227; slow -= 227) n++; lines(n + 1);
        }
        for (c = 0, k = kinds; c < 4; c++, k >>= 2) {
            if (k & 1) vol[c] = *p++;
            if (!(k & 2)) continue;
            const Ins *n = now4[c] = &ins[*p++ - 1]; vol[c] = *p++; per[c] = pers[*p++]; CUST(AUDPER(c)) = mulu16(per[c], deep) >> 8; CUSTL(AUDLC(c)) = (u32)(pcm + n->off); CUST(AUDLEN(c)) = n->len;
            if (n->kick) kick = 0;
        }
        if (mask) {
            CUST(DMACON) = 0x8000 | mask; lines(3);
            for (c = 0; c < 4; c++) if (now4[c]) { const Ins *n = now4[c]; CUSTL(AUDLC(c)) = (u32)(pcm + n->loop); CUST(AUDLEN(c)) = n->looplen; }
        }
        tick = 6;
    }
    tick--;
    if (deep != was) { was = deep; for (u16 c = 0; c < 4; c++) if (per[c]) CUST(AUDPER(c)) = mulu16(per[c], deep) >> 8; }
    CUST(AUDVOL(0)) = vol[0]; CUST(AUDVOL(1)) = vol[1]; CUST(AUDVOL(2)) = kick < 12 ? mulu16(vol[2], 5 + kick) >> 4 : vol[2]; CUST(AUDVOL(3)) = vol[3];     // the chords give way to the kick
}
