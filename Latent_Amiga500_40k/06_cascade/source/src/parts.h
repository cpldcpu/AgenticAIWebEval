// Scene part interfaces for Cascade (Latent 06).
#pragma once
#include "hw.h"
#include "gfx.h"
#include "audio.h"

extern u32 *null_spr;
extern volatile u16 frame_count;

void boot_enter(void);
void boot_vbl(void);

u8   cataract_enter(void);
void cataract_frame(u16 t);

u8   conduit_enter(void);
void conduit_frame(u16 t);

u8   swarm_enter(void);
void swarm_frame(u16 t);

u8   kefrens_enter(void);
void kefrens_frame(u16 t);

u8   sluice_enter(void);
void sluice_frame(u16 t);
