// Shared state and part interfaces for Halcyon (Latent 02).
#pragma once
#include "hw.h"
#include "gfx.h"
#include "audio.h"

extern volatile u16 frame_count;
extern u16 *cop_a, *cop_b;
extern u8  cop_tog;
extern u32 *null_spr;
extern u32 *spr_buf[8];
extern u16 part_frame;
extern u8  is_dawn_part;

u16 rand16(void);

// Boot gauge
void boot_enter(void);
void boot_vbl(void);
void boot_finish(void);

// Part 1 & 6: Dusk Approach / First Light Credits (Lighthouse + Copper Sky + Water Mirror)
void lighthouse_enter(void);
void dawn_enter(void);
void lighthouse_frame(void);

// Part 2: Astrolabe (3D Blitter line + fill polyhedra + Copper sky)
void astrolabe_enter(void);
void astrolabe_frame(void);

// Part 3: Archipelago (Dual Playfield 3+3 Colonnade + Procedural Aegean Sea + Scroller)
void archipelago_enter(void);
void archipelago_frame(void);

// Part 4: Solar Corona (16-frame 50 fps time-shifted 4-plane ring tunnel)
void corona_enter(void);
void corona_frame(void);

// Part 5: Nocturne Observatory (6-bitplane 64-color EHB + shooting-star sprites)
void observatory_enter(void);
void observatory_frame(void);
