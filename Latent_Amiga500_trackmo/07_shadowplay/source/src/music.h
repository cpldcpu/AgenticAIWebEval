// Four-channel replayer: swung sixteenths of 7 and 5 fields (125 BPM). A song cell is instrument, volume, period.
#define LO (*(volatile u8 *)0xbfd400)
#define HI (*(volatile u8 *)0xbfd500)
#define CRA (*(volatile u8 *)0xbfde00)
static u16 now(void) { u16 h, l; do { h = HI; l = LO; } while (h != HI); return h * 256 + l; }
static void lines(u8 n) { u8 a = CUST(VHPOSR) >> 8; while ((u8)((CUST(VHPOSR) >> 8) - a) < n) { } }

static void music(u16 t) {
    static u8 tick, odd, vol[4], held; static u16 sung;    // the lead's period, and how long it has sounded
    static const Cell *p;
    if (!t) { p = song; tick = 0; odd = 0; }
    if (kick < 200) kick++;
    if (!tick) {
        u16 mask = 0, c;
        for (c = 0; c < 4; c++) if (p[c].ins) mask |= 1 << c;
        if (mask) { CUST(DMACON) = mask; lines(5); }
        for (c = 0; c < 4; c++, p++) {
            u8 v = p->vol;
            if (v < 254) vol[c] = v & 127;
            if (v & 128 && v != 255) kick = 0;              // a kick inside a groove
            if (p->per) CUST(AUDPER(c)) = p->per;
            if (!p->ins) continue;
            const Ins *n = &ins[p->ins - 1];
            CUSTL(AUDLC(c)) = (u32)(pcm + n->off);
            CUST(AUDLEN(c)) = n->len;
            if (c == 3) { sung = n->kick == 2 ? p->per : 0; held = 0; }
        }
        if (mask) {
            CUST(DMACON) = 0x8000 | mask;
            lines(3);
            for (c = 0; c < 4; c++) if (p[(s16)c - 4].ins) {
                const Ins *n = &ins[p[(s16)c - 4].ins - 1];
                CUSTL(AUDLC(c)) = (u32)(pcm + n->loop); CUST(AUDLEN(c)) = n->looplen;
            }
        }
        tick = odd ? 5 : 7; odd ^= 1;
    }
    tick--;
    if (sung && ++held > 14) {                  // a held lead note starts to swing: 12 fields a wave
        static const s8 wave[12] = {0, 1, 2, 2, 2, 1, 0, -1, -2, -2, -2, -1};
        if (held > 240) held -= 120;
        CUST(AUDPER(3)) = sung + wave[held % 12];
    }
    CUST(AUDVOL(0)) = vol[0];
    CUST(AUDVOL(1)) = vol[1];
    // the chords pump against the kick
    CUST(AUDVOL(2)) = kick < 12 ? mulu16(vol[2], 5 + kick) >> 4 : vol[2];
    CUST(AUDVOL(3)) = vol[3];
}
