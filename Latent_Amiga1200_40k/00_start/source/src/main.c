// Start of an Amiga 1200 40k intro, to be copied; not a production. 256 colours of 24 bits, eight planes, wide fetches, a tone, and
// back to the system with the left mouse button.
#include "hw.h"
#define PLANE 10240L
volatile u16 frame_count;
static u16 *list, *colours; static u8 *mem;
#define SIZE (PLANE * 8 + 8 + 4096)
static u8 wave(u8 i) { u8 t = i < 128 ? i : 255 - i; return mulu16(t, 255 - t) >> 6; }         // 0..254 and back
static void palette(u8 shift) {          // upper four bits of every colour, then the lower ones
    u16 *q = colours;
    for (u16 low = 0; low < 2; low++) for (u16 b = 0; b < 8; b++) {
        *q++ = BPLCON3; *q++ = b << 13 | 0xc00 | low << 9;
        for (u16 i = 0; i < 32; i++) {
            u8 k = b * 32 + i + shift, r = wave(k), g = wave(k + 40), v = wave(k + 90); *q++ = COLOR(i);
            *q++ = low ? (r & 15) << 8 | (g & 15) << 4 | (v & 15) : (r >> 4) << 8 | (g & 0xf0) | v >> 4;
        }
    }
}
// the Copper passes the 528 moves in 9 lines, faster than this loop writes them: the new colours show one field later, all together
void vbl_interrupt(void) { frame_count++; palette(frame_count); CUST(AUDVOL(0)) = frame_count & 32 ? 0 : 24; }
int main(void) {
    mem = sys_alloc(SIZE, MEMF_CHIP | MEMF_CLEAR); if (!mem) return 20;
    u8 *planes = (u8 *)((u32)(mem + 7) & ~7L); s8 *tone = (s8 *)planes + PLANE * 8; list = (u16 *)(tone + 32); for (u16 i = 0; i < 32; i++) tone[i] = i < 16 ? 100 : -100;
    u16 *q = list;
#define PUT(r, v) (*q++ = (r), *q++ = (v))
    PUT(FMODE, 3); PUT(DIWSTRT, 0x2c81); PUT(DIWSTOP, 0x2cc1); PUT(DDFSTRT, 0x38); PUT(DDFSTOP, 0xa0); PUT(BPLCON1, 0); PUT(BPLCON2, 0); PUT(BPL1MOD, 0); PUT(BPL2MOD, 0);
    for (u16 i = 0; i < 8; i++) { u32 a = (u32)planes + i * PLANE; PUT(BPLPT(i), a >> 16); PUT(BPLPT(i) + 2, a); }
    PUT(BPLCON0, 0x0211); colours = q; palette(0); q += 16 * 66; PUT(0xffff, 0xfffe);
    sys_take(); CUSTL(COP1LC) = (u32)list; CUST(COPJMP1) = 0;
    CUSTL(AUDLC(0)) = (u32)tone; CUST(AUDLEN(0)) = 16; CUST(AUDPER(0)) = 252; CUST(DMACON) = 0x8381;
    u8 *p = planes;                      // rings around two centres, eight pixels at a time
    for (s16 y = -128; y < 128; y++) for (s16 x = -160; x < 160; x += 8, p++) {
        u8 bits[8] = {0};
        for (u16 k = 0; k < 8; k++) { s16 a = x + k - 60, b = x + k + 60; u8 c = (muls16(a, a) + muls16(y, y)) >> 6 ^ (muls16(b, b) + muls16(y, y)) >> 7; for (u16 i = 0; i < 8; i++, c >>= 1) bits[i] = bits[i] << 1 | (c & 1); }
        for (u16 i = 0; i < 8; i++) p[i * PLANE] = bits[i];
    }
#ifdef EXITAFTER                         // for tests: leave by itself
    while (frame_count < EXITAFTER) { }
#else
    while (*(volatile u8 *)0xbfe001 & 0x40) { }
#endif
    sys_restore(); sys_free(mem, SIZE); return 0;
}
