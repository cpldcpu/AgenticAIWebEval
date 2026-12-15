// Scanline parts: each part has enter/frame functions run from the vertical-blank interrupt and a
// ready flag set by its background precalc.
#pragma once
#include "gfx.h"
#include "audio.h"

typedef struct { u16 bar; void (*enter)(void); void (*frame)(u16 t); volatile u8 *ready; } Part;
const Part *part_for(u16 bar, u8 playing);
void parts_alloc(void);
void precalc_all(void);
void pools_init(u8 *c, u32 cn, u8 *s, u32 sn);

#define FIRST_INSTRUMENTS 2            // sine/saw tables and kick: bars 0-1 are kick only
#define CHIP_POOL (300UL * 1024)
#define SLOW_POOL (120UL * 1024)

extern volatile u8 audio_on;
extern volatile u16 frame_count;

// beat helpers from the replayer state
static inline u16 bar_frame(void) { return (u16)((song_row & 15) * ROW_FRAMES + song_tick); }   // 0..95

// part entry points
void intro_alloc(void); void intro_precalc(void); void intro_enter(void); void intro_frame(u16 t);
extern volatile u8 intro_ready;
void twister_alloc(void); void twister_precalc(void); void twister_enter(void); void twister_frame(u16 t);
extern volatile u8 twister_ready;
void kefrens_alloc(void); void kefrens_precalc(void); void kefrens_enter(void); void kefrens_frame(u16 t);
extern volatile u8 kefrens_ready;
void moire_alloc(void); void moire_precalc(void); void moire_enter(void); void moire_frame(u16 t);
extern volatile u8 moire_ready;
void bobs_precalc(void); void bobs_enter(void); void bobs_frame(u16 t);
extern volatile u8 bobs_ready;
void tunnel_precalc(void); void tunnel_enter(void); void tunnel_frame(u16 t);
extern volatile u8 tunnel_ready;
void finale_precalc(void); void finale_enter(void); void finale_frame(u16 t);
extern volatile u8 finale_ready;
u32 chip_used(void);
