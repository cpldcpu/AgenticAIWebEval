// Amiga AGA hardware access for Latent intros.
#pragma once

typedef unsigned char  u8;
typedef signed char    s8;
typedef unsigned short u16;
typedef signed short   s16;
typedef unsigned long  u32;
typedef signed long    s32;

// everything is compiled small, but for the loops that are in a hurry
#define INLINE inline __attribute__((always_inline))
#define FAST __attribute__((optimize("O2")))

#define CUST(o) (*(volatile u16 *)(0xdff000 + (o)))
#define CUSTL(o) (*(volatile u32 *)(0xdff000 + (o)))

// read registers
#define DMACONR  0x002
#define VPOSR    0x004
#define VHPOSR   0x006
#define INTENAR  0x01c
#define INTREQR  0x01e
// write registers
#define COP1LC   0x080
#define COPJMP1  0x088
#define DIWSTRT  0x08e
#define DIWSTOP  0x090
#define DDFSTRT  0x092
#define DDFSTOP  0x094
#define DMACON   0x096
#define INTENA   0x09a
#define INTREQ   0x09c
#define AUDLC(c)  (0x0a0 + (c) * 16)
#define AUDLEN(c) (0x0a4 + (c) * 16)
#define AUDPER(c) (0x0a6 + (c) * 16)
#define AUDVOL(c) (0x0a8 + (c) * 16)
#define BPLPT(n)  (0x0e0 + (n) * 4)
#define BPLCON0  0x100
#define BPLCON1  0x102
#define BPLCON2  0x104
#define BPL1MOD  0x108
#define BPL2MOD  0x10a
#define SPRPT(n)  (0x120 + (n) * 4)
#define COLOR(n)  (0x180 + (n) * 2)
#define BLTCON0  0x040
#define BLTCON1  0x042
#define BLTAFWM  0x044
#define BLTALWM  0x046
#define BLTCPT   0x048
#define BLTBPT   0x04c
#define BLTAPT   0x050
#define BLTDPT   0x054
#define BLTSIZE  0x058
#define BLTCMOD  0x060
#define BLTBMOD  0x062
#define BLTAMOD  0x064
#define BLTDMOD  0x066
#define BLTCDAT  0x070
#define BLTBDAT  0x072
#define BLTADAT  0x074
#define BPLCON3  0x106
#define BPLCON4  0x10c
#define FMODE    0x1fc

// 16x16->32 multiplies; gcc 15 does not reliably emit muls.w/mulu.w from C casts and falls
// back to a ~200-cycle __mulsi3 call, so force the instruction.
static INLINE s32 muls16(s16 a, s16 b) { s32 r = a; __asm__("muls.w %1,%0" : "+d"(r) : "dmi"(b)); return r; }
static INLINE u32 mulu16(u16 a, u16 b) { u32 r = a; __asm__("mulu.w %1,%0" : "+d"(r) : "dmi"(b)); return r; }

// raster line (0..312)
static INLINE u16 raster_line(void) { return (u16)((CUSTL(VPOSR) >> 8) & 0x1ff); }

static INLINE void wait_blit(void) {
    (void)CUST(DMACONR);                     // A1000 Agnus quirk
    while (CUST(DMACONR) & (1 << 14)) { }
}

// system interface (sys.asm)
void sys_take(void);
void sys_restore(void);
void *sys_alloc(u32 size, u32 flags);       // exec AllocMem
void sys_free(void *p, u32 size);
#define MEMF_CHIP  2
#define MEMF_FAST  4
#define MEMF_CLEAR 0x10000

extern volatile u16 frame_count;            // incremented in the VBL handler
extern void (*volatile vbl_hook)(void);     // optional per-frame hook (called after the player)

// LatentCap's profiler (capture.mjs check): tags written to the no-op register; harmless on hardware
#define PROFILE(tag) (CUST(0x1fe) = (tag))
