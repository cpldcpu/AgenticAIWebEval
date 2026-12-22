#include "arena.h"

#define MARGIN 8192                     // left to exec
static u8 *chip_base, *a_base, *b_base;
static u32 chip_size, a_size, b_size, chip_used, a_used, b_used;

void arena_init(void) {
    u32 c = sys_avail(MEMF_CHIP | MEMF_LARGEST);
    if (c > MARGIN) { chip_base = sys_alloc(c - MARGIN, MEMF_CHIP); if (chip_base) chip_size = c - MARGIN; }
    u32 f = sys_avail(MEMF_FAST | MEMF_LARGEST);
    if (f > MARGIN) { a_base = sys_alloc(f - MARGIN, MEMF_FAST); if (a_base) a_size = f - MARGIN; }
    f = sys_avail(MEMF_FAST | MEMF_LARGEST);                    // what is left of the fast RAM: the fragment behind or before the program
    if (a_size && f > 16384) { b_base = sys_alloc(f - 4096, MEMF_FAST); if (b_base) b_size = f - 4096; }
}
void *arena_chip(u32 n) {
    n = (n + 3) & ~3UL;
    if (chip_used + n > chip_size) return 0;
    void *p = chip_base + chip_used; chip_used += n; return p;
}
static void *take_a(u32 n) { if (a_used + n > a_size) return 0; void *p = a_base + a_used; a_used += n; return p; }
static void *take_b(u32 n) { if (b_used + n > b_size) return 0; void *p = b_base + b_used; b_used += n; return p; }
void *arena_slow(u32 n) {
    n = (n + 3) & ~3UL;
    if (!a_size) return arena_chip(n);
    void *p = take_a(n);
    return p ? p : take_b(n);
}
void *arena_slow_b(u32 n) {
    n = (n + 3) & ~3UL;
    if (!a_size) return arena_chip(n);
    void *p = take_b(n);
    return p ? p : take_a(n);
}
u32 arena_chip_mark(void) { return chip_used; }
u32 arena_slow_mark(void) { return a_used; }
void arena_chip_release(u32 m) { chip_used = m; }
void arena_slow_release(u32 m) { a_used = m; }
u32 arena_chip_free(void) { return chip_size - chip_used; }
u32 arena_slow_free(void) { return (a_size - a_used) + (b_size - b_used); }
u32 arena_slow_a_free(void) { return a_size - a_used; }
u32 arena_slow_b_free(void) { return b_size - b_used; }
u32 arena_slow_a_size(void) { return a_size; }
u32 arena_slow_b_size(void) { return b_size; }
