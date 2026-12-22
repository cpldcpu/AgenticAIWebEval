// pool.h: the chip "show pool", shared by the parts by lifetime (lead decision, see plan.md
// "Memory map"). main() allocates pool_base once, after the fixed set (slug, stream rings,
// Paula instruments, text font, Rainbow blocks, copper lists of fixed size).
//
//   bars  0- 8  A: logo plates + zero buffer           B: (Run data may load early)
//   bars  8-24  A: free / hero plates loading           B: Run (web ring, shade, sheet, lists)
//   bars 24-36  A: hero plates (Proof)                  MECH: ring decoded from bar 24
//   bars 36-48  A: Rainbow planes part 1 loads here     MECH: ring shown
//   hold (13 f) Rainbow planes part 2 copied from slow to POOL_RB + POOL_A_SIZE by the CPU
//   bars 48-60  RB: Rainbow planes (128,000)             COLO: colophon pages cleared by blitter
//   bars 60-76  RB: free                                 COLO: colophon pages
// The loads into this pool (and into the slow pools A and B) are one table, src/sched.h; proto/schedule.py checks it against these lifetimes.
#ifndef POOL_H
#define POOL_H
#include "hw.h"

#define POOL_A        0u
#define POOL_A_SIZE   70400u           // logo 352x128x4 + zero rows; hero 352x288x4 = 50,688
#define POOL_B        POOL_A_SIZE      // Run: web ring + shade + sheet + its copper lists
#define POOL_B_SIZE   122880u
#define POOL_MECH     POOL_A_SIZE      // 26 x 7,040 = 183,040, overlays B (Run ends at bar 24)
#define POOL_MECH_SIZE 183040u
#define POOL_RB       0u               // 640x400 hires 4 planes = 128,000, overlays A and MECH
#define POOL_RB_SIZE  128000u
#define POOL_COLO     POOL_RB_SIZE     // two hires 2-plane pages, after MECH is done
#define POOL_COLO_SIZE 84000u
#define POOL_SIZE     (POOL_MECH + POOL_MECH_SIZE)   // 253,440: the largest extent

extern u8 *pool_base;
#endif
