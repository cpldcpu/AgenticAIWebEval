// OFFSET load schedule and slow-RAM pool: the ONE table of everything the background loader (main) brings in, and where it goes.
// Read by sched.c (the executor) and by proto/schedule.py (the offline checker: it parses the SCH rows and the #defines below).
//
// SCH(step, earliest, after, use, last, "disk files", "regions")
//   earliest: song frame before which the load must not start (its destination's previous owner is done), 0 = any time
//   after:    a step that must have finished first (NONE or a step name)
//   use:      song frame of the first use (the checker demands loaded >= 75 frames before it)
//   last:     song frame of the last use (the destination may be reused after it); END_<step>: when that step has finished
//   regions:  where it lives, "space:offset:size" separated by ';'. spaces: A, B = slow pools, C = chip show pool (pool.h).
//             a leading '~' marks a region used only while the step runs (staging); a size '@name' is the size of that disk file
// The rows are in priority order (by use): main() runs the first row that is released and not done, so a row whose destination is not
// free yet never holds up the others. Rows of the same destination must not overlap in [load start, last] (checked offline).
#pragma once
#include "hw.h"
#include "song_layout.h"
#include "pool.h"

#define SA4(x) (((x) + 3) & ~3)

// ---- slow pool A: the largest fast block, less the fixed items main() takes first (mixer tables, copies, lz stage)
#define SA_PADS_A      0
#define SA_BASS_A      (SA_PADS_A + SA4(SONG_SIZE_PADS_A))
#define SA_PADS_B      (SA_BASS_A + SA4(SONG_SIZE_BASS_A))
#define SA_KEYS_A      (SA_PADS_B + SA4(SONG_SIZE_PADS_B))
#define SA_DRUMS_A     (SA_KEYS_A + SA4(SONG_SIZE_KEYS_A))
#define SA_PERC_A      (SA_DRUMS_A + SA4(SONG_SIZE_DRUMS_A))
#define SA_PADS_DUCK   (SA_PERC_A + SA4(SONG_SIZE_PERC_A))
#define SA_KEYS_B      (SA_PADS_DUCK + SA4(SONG_SIZE_PADS_DUCK))
#define SA_SNARES_B    (SA_KEYS_B + SA4(SONG_SIZE_KEYS_B))
#define SA_CHORUS      (SA_SNARES_B + SA4(SONG_SIZE_SNARES_B))
#define SA_BRIDGE      (SA_CHORUS + SA4(SONG_SIZE_CHORUS))
#define SA_STAGE       SA_BRIDGE                       // the lz staging buffer: packed files are read here and expanded (FONT..HERO), the bridge
                                                       // samples (loaded after HERO) take its place, then the outro pads (bridge last used at bar 47)
#define SA_OUTRO       SA_BRIDGE
#define LZ_STAGE       26624                           // the largest packed file (pk_hero) must fit
#define SA_TOTAL       (SA_STAGE + SA4(LZ_STAGE))
// ---- slow pool B: the second free block (what the loader's own blocks leave of the fast RAM)
#define SB_BIG         0                               // the mechanism stream, then the poster's second part
#define SZ_MECH_RING   68340
#define SZ_RB_P2       57600
#define SB_BIG_SIZE    68340
#define SB_TOTAL       SB_BIG_SIZE

#define SCHED_ROWS \
  SCH(LOGO,      0,    NONE,     208,  920, "pk_logo", "C:POOL_A:67200;~C:POOL_B:22528;~A:SA_STAGE:@pk_logo") \
  SCH(PADS_A,    0,    NONE,     208, 7228, "pads_a", "A:SA_PADS_A:12268") \
  SCH(FONT,      0,    NONE,     240, 7904, "pk_font_text", "~A:SA_STAGE:@pk_font_text") \
  SCH(BASS_A,    0,    NONE,     312, 6760, "bass_a", "A:SA_BASS_A:3566") \
  SCH(PADS_B,    0,    NONE,     416, 7124, "pads_b", "A:SA_PADS_B:12268") \
  SCH(KEYS_A,    0,    NONE,     455, 7163, "keys_a", "A:SA_KEYS_A:8640") \
  SCH(DRUMS_A,   0,    NONE,     520, 7124, "drums_a", "A:SA_DRUMS_A:8990") \
  SCH(PAULA_A,   0,    NONE,     520, 7508, "paula_a", "") \
  SCH(PERC_A,    0,    NONE,     683, 6734, "perc_a", "A:SA_PERC_A:21820") \
  SCH(PADS_DUCK, 0,    NONE,     832, 6708, "pads_duck", "A:SA_PADS_DUCK:24536") \
  SCH(TAB,       0,    NONE,     832, 2496, "pk_cyl_tab", "T:0:15912;~A:SA_STAGE:@pk_cyl_tab") \
  SCH(KEYS_B,    0,    NONE,     852, 6955, "keys_b", "A:SA_KEYS_B:8640") \
  SCH(PAULA_B,   0,    NONE,    1222, 7898, "paula_b", "") \
  SCH(SNARES_B,  0,    NONE,    1599, 6338, "snares_b", "A:SA_SNARES_B:14894") \
  SCH(STRIP,     0,    LOGO,    1664, 2496, "pk_strip", "C:POOL_B:61440;~A:SA_STAGE:@pk_strip") \
  SCH(CHORUS,    0,    NONE,    2392, 6331, "chorus", "A:SA_CHORUS:37496") \
  SCH(PAULA_C,   0,    NONE,    2392, 6312, "paula_c", "") \
  SCH(HERO,   1256,    LOGO,    2496, 3744, "pk_hero", "C:POOL_A:50688;~A:SA_STAGE:@pk_hero") \
  SCH(MECH_LOAD, 0,    NONE,    2498, END_MECH_DEC, "mech_ring", "B:SB_BIG:68340") \
  SCH(MECH_DEC, 2524,  MECH_LOAD, 3744, 3744, "", "C:POOL_MECH:183040") \
  SCH(BRIDGE,    0,    HERO,    3744, 5000, "bridge", "A:SA_BRIDGE:20908") \
  SCH(P2,        0,    MECH_DEC, 4979, 4992, "rb_p2", "B:SB_BIG:57600") \
  SCH(P1,     3748,    NONE,    4992, 6240, "rb_p1", "C:POOL_RB:70400") \
  SCH(RB_PAL, 3748,    NONE,    4992, 6240, "rb_pal", "T:0:12800") \
  SCH(FBOLD,     0,    NONE,    4992, 7904, "font_title", "") \
  SCH(OUTRO,  5010,    NONE,    7176, 7540, "pads_outro", "A:SA_OUTRO:12268")

// the steps, in table order
#define SCH(n, e, a, u, l, f, r) S_##n,
enum { SCHED_ROWS SCHED_N };
#undef SCH
#define S_NONE 0xff

extern volatile u16 ldbg[128];          // marker 'LDG!': per step (word 8 + 4 * step): start frame, loaded-at, use, first use heard
#define RAW_FONT_TEXT  14480            // unpacked sizes of the packed files (the disk holds pk_* containers)
#define RAW_CYL_TAB    15912
void sched_alloc(void);                 // main(), before sys_take: the pools and the music buffers
void sched_report(void);                // main(), once everything is allocated: free memory into ldbg
u8 sched_music_ok(void);
void sched_set(u8 *font, u8 *fbold, u8 *planes, u8 plt_ok);
void sched_run(u8 upto);                // main(), after music_go: runs the table up to and including step `upto` (blocks)
void sched_ptr(u8 i, const void *p);    // ldbg[96 + 2 i]: 0 pool A, 1 pool B, 2 plt_tab, 3 lz stage, 4 mixmem, 5 pool_base
void sched_note(void);                  // VBL: first-use frames of the music files into ldbg
extern u8 *spool_a, *spool_b;
