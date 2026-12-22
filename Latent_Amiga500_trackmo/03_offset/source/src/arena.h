// Memory arena: blocks grabbed from exec before sys_take (the largest chip block, and the two largest slow/fast blocks, each less a
// margin), handed out by bumping a pointer. The pools of sched.h / pool.h are carved from it once, by lifetime.
#pragma once
#include "hw.h"

void arena_init(void);                  // before sys_take, after the loader's own buffers
void *arena_chip(u32 size);             // 4-byte aligned, never freed individually
void *arena_slow(u32 size);             // slow RAM when there is any (first block A, then B), else chip
void *arena_slow_b(u32 size);           // slow block B first (the fragment the OS leaves behind the program), then A
u32 arena_chip_mark(void);
u32 arena_slow_mark(void);
void arena_chip_release(u32 mark);
void arena_slow_release(u32 mark);
u32 arena_chip_free(void);
u32 arena_slow_free(void);              // 0 without slow RAM: A + B
u32 arena_slow_a_free(void);
u32 arena_slow_b_free(void);
u32 arena_slow_a_size(void);
u32 arena_slow_b_size(void);
