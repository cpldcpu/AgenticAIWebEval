// A test disk for the AGA machines, not a production: a HAM8 picture with eight 64-pixel sprites, and the times of small loops,
// with the screen off and on, in chip and in fast RAM. tools/speed.py reads the results out of the emulator's memory.
#include "hw.h"
#include "loader.h"
#include "files.h"
typedef void Test(const void *, void *, u32);
extern Test t_empty, t_add, t_mulw, t_mull, t_divw, t_read, t_readc, t_write, t_copy, t_tex;
volatile u16 frame_count;
static volatile u32 *dbg; static u8 *spr; static u16 *list; static volatile u16 moving;
#define CIA(o) (*(volatile u8 *)(0xbfd000 + (o)))
void vbl_interrupt(void) {
    frame_count++; if (!moving) return;
    static const s8 wave[16] = {0, 3, 6, 8, 9, 8, 6, 3, 0, -3, -6, -8, -9, -8, -6, -3};
    for (u16 i = 0; i < 8; i++) { u16 *s = (u16 *)(spr + mulu16(i, 1056)), y = 0x2c + 20 + (i & 3) * 56 + wave[((frame_count >> 2) + i * 3) & 15], e = y + 64, x = 0x80 + 8 + i * 34; s[0] = y << 8 | x >> 1; s[4] = (u16)(e << 8) | (y > 255) << 2 | (e > 255) << 1 | (x & 1); }
}
static u32 timed(Test *t, const void *a, void *b, u32 n) {      // in ticks of 1.41 microseconds; both timers of CIA-B in a chain, no interrupts
    CUST(INTENA) = 0x4000; CIA(0xe00) = 0; CIA(0xf00) = 0; CIA(0x400) = 0xff; CIA(0x500) = 0xff; CIA(0x600) = 0xff; CIA(0x700) = 0xff; CIA(0xf00) = 0x51; CIA(0xe00) = 0x11;
    t(a, b, n); CIA(0xe00) = 0; u32 v = (u32)CIA(0x700) << 24 | (u32)CIA(0x600) << 16 | (u32)CIA(0x500) << 8 | CIA(0x400); CUST(INTENA) = 0xc000; return ~v;
}
static void fields(u16 n) { u16 f = frame_count; while ((u16)(frame_count - f) < n) { } }
void main(void) {
    u8 *pic = sys_alloc(FILE_PIC_SIZE + 8, MEMF_CHIP), *chip = sys_alloc(0x20010, MEMF_CHIP), *fast = sys_alloc(0x20010, MEMF_FAST | MEMF_CLEAR), *track = sys_alloc(LOAD_TRACKBUF, MEMF_CHIP); void *stage = sys_alloc(load_staging_size(), 0);
    spr = sys_alloc(FILE_SPR_SIZE + 8, MEMF_CHIP); list = sys_alloc(2048, MEMF_CHIP); dbg = sys_alloc(512, MEMF_CHIP | MEMF_CLEAR);
    dbg[2] = sys_avail(MEMF_CHIP); dbg[3] = sys_avail(MEMF_FAST); dbg[4] = (*(u32 **)4)[74] >> 16;      // exec's AttnFlags at 296
    dbg[5] = (u32)fast; dbg[6] = (u32)main;
    sys_take(); load_init(track, stage); u16 *p0 = (u16 *)((u32)(pic + 7) & ~7L); chip = (u8 *)((u32)(chip + 15) & ~15L); if (fast) fast = (u8 *)((u32)(fast + 15) & ~15L); spr = (u8 *)((u32)(spr + 7) & ~7L);
    static u16 pal[128];
    // the palette is the first 256 bytes of the file, the planes follow; 256 is a multiple of 8, so they stay aligned
    load_file(FILE_PIC, p0); load_file(FILE_SPR, spr); load_motor_off(); for (u16 i = 0; i < 128; i++) pal[i] = p0[i];
    u16 *q = list; u32 pl = (u32)p0 + 256;
#define PUT(r, v) (*q++ = (r), *q++ = (v))
    PUT(FMODE, 0x000f); PUT(DIWSTRT, 0x2c81); PUT(DIWSTOP, 0x2cc1); PUT(DDFSTRT, 0x38); PUT(DDFSTOP, 0xa0); PUT(BPLCON1, 0); PUT(BPLCON2, 0x24); PUT(BPL1MOD, 0); PUT(BPL2MOD, 0); PUT(BPLCON4, 0x0077);
    for (u16 low = 0; low < 2; low++) for (u16 b = 0; b < 2; b++) { PUT(BPLCON3, b << 13 | 0xc00 | low << 9); for (u16 i = 0; i < 32; i++) PUT(COLOR(i), pal[low * 64 + b * 32 + i]); }
    PUT(BPLCON3, 3 << 13 | 0xc00); for (u16 i = 0; i < 4; i++) { PUT(COLOR(17 + i * 4), 0xc84); PUT(COLOR(18 + i * 4), 0xffc); PUT(COLOR(19 + i * 4), 0x48f); } PUT(BPLCON3, 0xc00);
    for (u16 i = 0; i < 8; i++) { u32 a = pl + i * 10240L, s = (u32)spr + mulu16(i, 1056); PUT(BPLPT(i), a >> 16); PUT(BPLPT(i) + 2, a); PUT(SPRPT(i), s >> 16); PUT(SPRPT(i) + 2, s); }
    PUT(BPLCON0, 0x0a11); PUT(0xffff, 0xfffe);
    CUSTL(COP1LC) = (u32)list; CUST(COPJMP1) = 0;
    static Test *const tests[10] = {t_empty, t_add, t_mulw, t_mull, t_divw, t_read, t_readc, t_write, t_copy, t_tex}; volatile u32 *r = dbg + 16;
    for (u16 on = 0; on < 2; on++) {
        CUST(DMACON) = on ? 0x83a0 : 0x01a0; fields(3);
        for (u16 m = 0; m < 2; m++) { u8 *a = m ? fast : chip; for (u16 i = 0; i < 10; i++, r++) if (a) { u32 n = i == 0 ? 16384 : 1024; *r = timed(tests[i], i == 9 ? a + 0x8000 : a, a + 0x10000, n); } }
    }
    moving = 1; dbg[1] = 0x444f4e45; dbg[0] = 0x44424721;
    for (;;) { }
}
