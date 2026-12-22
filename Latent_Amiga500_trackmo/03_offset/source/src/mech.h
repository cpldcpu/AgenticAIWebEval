// The Mechanism part (plan 3.4, bars 36-48): a 26-frame ring of one-bit frames, four planes showing phase - k * lag.
#pragma once
#include "hw.h"

#define MECH_FROM (36 * 104)
#define MECH_CLOSE (47 * 104 + 78)              // the press closes on the full stop (bar 47, row 12)
#define MECH_TO (48 * 104)                      // the Rainbow takes the screen here
#define MECH_BYTES (26 * 7040)

// ringmem: 183,040 bytes of the chip show pool (pool_base + POOL_MECH), free from bar 24; 0: the part stays off.
// Allocates the copper lists from the arena.
void mech_init(u8 *ringmem);
u32 mech_frame_addr(u8 i);                      // where ring frame i is (7040 bytes of chip)
void mech_load_stream(u8 *tmp);                 // load data/mech_ring.bin into tmp (any RAM, >= FILE_MECH_RING_SIZE; keep it until mech_decode)
// decode frames first..last (main thread, in order, frame 0 first) once the ring memory is free (bar 24 + 2 frames)
void mech_decode(u8 first, u8 last);
extern volatile u8 mech_ready;
// the poster copy of the closed hold: copy len bytes from src to dst (chip) in slices over the 13 closed frames
void mech_hold_copy(const u8 *src, u8 *dst, u32 len);
// per frame, from the vertical blank, with the song frame; returns 1 when the part owns the screen this frame
u8 mech_frame(u16 sf);
