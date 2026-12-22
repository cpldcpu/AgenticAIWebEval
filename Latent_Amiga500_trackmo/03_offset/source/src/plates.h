// The plate engine (plan 3.1-3.3): Makeready (bars 0-8), Run (8-24) and Proof (24-36). Every picture is a stack of one-bit
// plates; the parts only change plane pointers, modulos, scroll, palette and the copper list that carries them.
//
// plates.c: shared copper-list and memory plumbing, the sprite registration marks, the slug captions and Makeready.
// run.c (+ cyl.asm): the title sheet and the web over cylinders.  proof.c (+ proof.asm): the four hero plates.
//
// Chip memory: region A holds the logo plates (bars 0-8), then, loaded in bars 9-20, the hero plates (Proof, bars 24-36);
// region B holds the web ring, the shade patterns and the title sheet (loaded before bar 8, used until bar 24).
// plates_pool() hands both regions to whoever follows bar 36.
#pragma once
#include "hw.h"

#define BARF 104
#define MK_FROM 0
#define RUN_FROM (8 * BARF)
#define RUN_PRESS (12 * BARF)
#define PRF_FROM (24 * BARF)
#define PLT_END (36 * BARF)

// main(), before sys_take: allocate everything (arena). Returns 0 when something did not fit.
u8 plates_alloc(void);
// main(), once the text face is in memory: the captions are typed into the slug strip from the vertical blank
void plates_set_font(const u8 *font);
// main(), the loads (these block): see PL_*; plates_load(PL_HERO) waits for the song to leave Makeready
enum { PL_LOGO_A, PL_LOGO_B, PL_TAB, PL_STRIP, PL_HERO, PL_STEPS };
void plates_load(u8 step);
// VBL: builds the copper list of the frame after this one. Returns 1 while the plate engine owns the display.
u8 plates_frame(u16 sf);
// VBL, at the end of the frame's work: ticks the whole handler took (for the per-part maxima)
void plates_note_total(u16 ticks);
// the chip regions for the next part after bar 36 (valid once plates_frame has returned 0)
void *plates_pool(u32 *size_a, void **region_b, u32 *size_b);

// ---- shared with run.c / proof.c
typedef struct { u16 *p; u16 *base; u8 wrapped; } PCop;
void pc_begin(PCop *c);
static inline void pc_move(PCop *c, u16 reg, u16 v) { *c->p++ = reg; *c->p++ = v; }
void pc_wait(PCop *c, u16 line, u8 h);          // absolute beam line, h = horizontal position (CCK)
void pc_ptr(PCop *c, u8 plane, u32 a);
void pc_header(PCop *c, u16 bplcon0, u16 ddfstrt, u16 ddfstop, u16 bplcon1, u16 bplcon2, u16 mod1, u16 mod2);
void pc_colors(PCop *c, u16 first, const u16 *pal, u16 n);
void pc_tail(PCop *c);                          // slug strip at the end of line 267, then the end of the list
void pc_install(PCop *c);                       // point COP1LC at the list for the next frame
#define PLC_LIST 8192                           // bytes of one copper list
extern u8 plt_first;                            // 1 until the first list is installed (the copper is jumped to it)

extern volatile u16 pdbg[256];                  // debug block of the plate engine: marker 'PLT!'
#define PD_REC 32                               // 4 records of 32 words from word 32: the parameters of the last four frames built
u16 *pd_record(u16 t);                          // the record for display frame t (word 0 = t)

s16 plt_eo(u16 t, u16 d);                       // 0..256 after t of d frames: ease out, ease in, smoothstep
s16 plt_ei(u16 t, u16 d);
s16 plt_es(u16 t, u16 d);

extern const u16 pal_logo[16], pal_web[16], pal_hero[16];
extern u8 *plt_a, *plt_b;                       // the chip regions
extern u8 *plt_tab;                             // cyl_tab.bin (slow RAM)
extern u8 *plt_rwork;                           // 1 KB of slow RAM for the Run row table
extern u8 plt_cur, plt_marks;
u16 *plt_list(u8 i);
u32 plt_spr_addr(u8 n, u8 marks);
void run_prepare(void);                         // main thread, after the table is loaded: draws the make-ready web, shade rows, sheet
extern u16 plt_kick_age(u16 t);                 // frames since the last kick was heard (0xffff when none yet)

// ---- parts
u8 mk_frame(u16 t);
u32 run_chip_need(void);                        // bytes of region B
void run_set_region(u8 *b);
void run_strip_done(void);                      // after the four strip planes are loaded: ring rows 384.., ones row
u8 *run_plane(u8 i);                            // chip address of strip plane i (ring layout)
u8 run_frame(u16 t);
void run_pre(u16 t);                            // the frames before Run: prepares the first lists
u16 *run_onscreen(void);
u32 proof_slow_need(void);
void proof_set_slow(u8 *p);
void proof_prepare(void);                       // wave tables, main thread
u8 proof_ready(void);
u8 proof_frame(u16 t);
u8 proof_init(void);
void proof_prepare_step(u16 t);                 // VBL, from the first Proof frame: the wave tables, an amplitude a frame (into plt_tab, which held cyl_tab)                            // the Proof lists (chip), once in plates_alloc
s16 proof_gap_v(u8 q, u16 t);                  // plate q's row offset while the guillotine opens (t >= PRF_FROM)
u32 proof_gap_ptr(u8 q, s16 line, u16 t);       // chip address of plate q for screen line `line` in the gap (picture column 16 at the left edge)
u16 run_gui(u16 t);                             // the guillotine's frames with Run's halves on screen: 1 = built, 0 = the gap covers the screen (proof_frame)
#define GUI_LEN 26
u32 proof_a_need(void);
u8 *proof_plane(u8 i);                          // chip address of the first (padding) row of hero plane i in region A
