// CREASE parts: enter/frame functions run from the vertical-blank interrupt; precalc in the main program.
#pragma once
#include "gfx.h"
#include "audio.h"
#include "data.h"

typedef struct { u16 bar; void (*enter)(void); void (*frame)(u16 t); volatile u8 *ready; } Part;
extern const Part parts_table[];
void parts_alloc(void);
void precalc_all(void);
void pools_init(u8 *c, u32 cn, u8 *s, u32 sn);

extern volatile u8 audio_on;
extern volatile u16 dbg[16];
#define SHARED_STEP 12160                   // a plane with 48 spare rows
#define SHARED_SIZE 106400UL
extern u8 *shared[8];                       // memory that parts far apart in time use in turn

// type.c: letters folded out of strips of paper
typedef struct { const char *s; s16 x, y; u8 big, period; u16 t0; } Item;
typedef struct { u16 table0, table1, shade, front, back; } Papers;    // table gradient, shadow factor, strip sides
void type_enter(const Item *it, const Papers *pp, u8 *const *mem);
void type_frame(u16 t);
void type_colours(const Papers *pp, u16 fade, u16 to);
extern u16 *type_cop;                       // the list; the sheet cuts it at a line with type_cut()
void type_cut(s16 line);                    // from this display line on, jump to COP2LC (-1: do not)
void type_alloc(void);
typedef struct { const char *s; const u8 *g; s16 x, y; u8 left; } Writer;
void writer_start(Writer *w, const char *s, s16 x, s16 y);
u8 writer_step(Writer *w, u8 *const *planes, u8 np, u8 cf, u8 cb, u8 next);

void sheet_precalc(void); void sheet_enter(void); void sheet_frame(u16 t);
void sheet_draw(u16 t, s16 first);          // builds the sheet's list for display lines from `first`
extern u16 *sheet_setup;                    // jump here (COP2) to show it
void sea_precalc(void); void sea_enter(void); void sea_frame(u16 t);
void dragon_precalc(void); void dragon_enter(void); void dragon_frame(u16 t);
void ring_enter(void); void ring_frame(u16 t);
void title_prepare(void); void end_prepare(void); void dragon_lists(void); void ring_precalc(void);
void flight_precalc(void); void flight_enter(void); void flight_frame(u16 t);
void end_enter(void); void end_frame(u16 t);
void title_enter(void); void title_frame(u16 t);

#define BG_DRAGON 0x145
#define BG_RING 0xeb4
#define RING_ROWS 168
#define RING_PLANE (RING_ROWS * 40UL)
#define FIRST_INSTRUMENTS 3                 // sine, snap, low koto: all that the first two bars play
#define SYNTH_EARLY 10                      // up to the pad
#define CHIP_POOL (250UL * 1024)
#define SLOW_POOL (90UL * 1024)
