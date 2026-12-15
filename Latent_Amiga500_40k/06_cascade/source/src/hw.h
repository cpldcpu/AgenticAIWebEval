// Amiga OCS hardware definitions for Cascade (Latent 06).
// Stock PAL A500: 68000 @ 7.09 MHz, 512 KB Chip + 512 KB Slow, KS 1.3 & AROS.
#pragma once

typedef unsigned char  u8;
typedef signed char    s8;
typedef unsigned short u16;
typedef signed short   s16;
typedef unsigned long  u32;
typedef signed long    s32;

#define CUST(o)  (*(volatile u16 *)(0xdff000 + (o)))
#define CUSTL(o) (*(volatile u32 *)(0xdff000 + (o)))

// Read-only custom registers (never read write-only registers!)
#define DMACONR  0x002
#define VPOSR    0x004
#define VHPOSR   0x006
#define INTENAR  0x01c
#define INTREQR  0x01e

// Write-only custom registers
#define COPCON   0x02e
#define BLTCON0  0x040
#define BLTCON1  0x042
#define BLTAFWM  0x044
#define BLTALWM  0x046
#define BLTCPT   0x048
#define BLTBPT   0x04c
#define BLTAPT   0x050
#define BLTAPTL  0x052
#define BLTDPT   0x054
#define BLTSIZE  0x058
#define BLTCMOD  0x060
#define BLTBMOD  0x062
#define BLTAMOD  0x064
#define BLTDMOD  0x066
#define BLTCDAT  0x070
#define BLTBDAT  0x072
#define BLTADAT  0x074

#define COP1LC   0x080
#define COP2LC   0x084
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
#define SPRPOS(n) (0x140 + (n) * 8)
#define SPRCTL(n) (0x142 + (n) * 8)
#define COLOR(n)  (0x180 + (n) * 2)

// 16x16 -> 32 multiplies & Q15 helper (avoids gcc 15 falling back to __mulsi3)
static inline s32 muls16(s16 a, s16 b) {
    s32 r = a;
    __asm__("muls.w %1,%0" : "+d"(r) : "dmi"(b));
    return r;
}
static inline u32 mulu16(u16 a, u16 b) {
    u32 r = a;
    __asm__("mulu.w %1,%0" : "+d"(r) : "dmi"(b));
    return r;
}
static inline s16 mulq15(s16 a, s16 b) {
    s32 r = a;
    __asm__("muls.w %1,%0\n\tadd.l %0,%0\n\tswap %0" : "+d"(r) : "dmi"(b));
    return (s16)r;
}

static inline void wait_blit(void) {
    (void)CUST(DMACONR); // A1000 / early Agnus dummy read
    while (CUST(DMACONR) & (1 << 14)) {}
}

// System takeover/restore & Exec AllocMem/FreeMem (sys.asm)
void sys_take(void);
void sys_restore(void);
void sys_close_wb(void);
void sys_open_wb(void);
void *sys_alloc(u32 size, u32 flags);
void sys_free(void *p, u32 size);
void wait_vbl(void);

#define MEMF_CHIP  2
#define MEMF_FAST  4
#define MEMF_CLEAR 0x10000
