// Shared resources and the parts of Gradient.
#pragma once
#include "hw.h"
#include "gfx.h"
#include "audio.h"
#include "model.h"

#define NPLANES 6
extern u8 *plane[NPLANES];          // 6 lowres planes, reused by the parts
extern u16 *cop_ck;                 // copper chunky list (header + 256 lines)
extern u16 *ck_cells;               // first colour word of its line 0
extern u16 *ck_textcol;             // COLOR01 value in the chunky header
extern u16 *cop_a, *cop_b;          // general double-buffered copper lists (4 KB each)
extern u16 ck_src[CK_H * CK_W];     // colours for chunky_put
extern u8 *snaps;                   // model output snapshots, 1280 bytes each (heat indices)
extern u16 nsnaps;
extern u8 snap_epoch[], snap_loss[];
extern u16 part_frame;              // frames since the part started

static inline u16 beat_frames(void) { return song_tick; }

void boot_enter(void);
void boot_vbl(void);                // runs in the interrupt while the synth renders
void boot_finish(void);
void land_prerender(void);          // at boot: render the loss landscape into its planes

void init_enter(void);  void init_frame(void);
void weights_enter(void); void weights_frame(void);
void land_enter(void);  void land_frame(void);
void embed_enter(void); void embed_frame(void);
void attn_enter(void);  void attn_frame(void);
void final_enter(void); void final_frame(void);

// fixed-point sine: angle 0..1023 = 0..2pi, result Q14
s16 fsin(u16 a);
static inline s16 fcos(u16 a) { return fsin(a + 256); }
u16 rand16(void);
