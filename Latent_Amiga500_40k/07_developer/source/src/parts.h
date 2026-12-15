// Developer parts: each part has enter/frame functions run from the vertical-blank interrupt and
// a ready flag set by the background precalc (parts.c).
#pragma once
#include "dev.h"
#include "audio.h"

typedef struct { u16 bar; void (*enter)(void); void (*frame)(u16 t); volatile u8 *ready; } Part;
const Part *part_for(u16 bar, u8 playing);
void parts_alloc(void);
void precalc_all(void);
void pools_init(u8 *c, u32 cn, u8 *s, u32 sn);
u32 chip_used(void);

#define FIRST_INSTRUMENTS 4                 // tables, kick, the timer tick, both together
#define CHIP_POOL (300UL * 1024)
#define SLOW_POOL (150UL * 1024)

extern volatile u8 audio_on;
extern volatile u16 frame_count;
extern volatile u16 dbg[16];
extern s16 *synth_scratch;

// frames since the start of the song (0 before the music). The player counts song_row on as soon
// as it has played a row: the row sounding now is song_row - 1 (song_row & 15 alone would jump back
// a bar during each bar's last row, while song_bar still names the old bar)
static inline u16 song_pos(void) {
    u16 r = song_row;
    return (audio_on && r) ? (u16)(mulu16(r - 1, ROW_FRAMES) + song_tick) : 0;
}
static inline u16 bar_frame(void) { return (u16)(song_pos() - mulu16(song_bar, BAR_FRAMES)); }
// antialiased grey text in a canvas, blended with the greys underneath
u8 canvas_get(const Canvas *c, u16 x, u16 y);
void canvas_set(const Canvas *c, u16 x, u16 y, u8 g);
void canvas_text(const Canvas *c, u16 x, u16 y, const char *s, u8 big, u8 grey);
u16 canvas_text_c(const Canvas *c, u16 y, const char *s, u8 big, u8 grey);   // centred; returns x

// shared pictures (parts.c): canvas slots reused as the show goes on
extern Canvas cv[4];
// half-size prints (144x96, 3 planes of 18 x 96 bytes) of the three photos, for strip, sheet, line
extern u8 *thumb[3];
#define TW 144
#define TH 96
void photo_canvas(int i, const Canvas *c, u16 x, u16 y);   // photo i (crane, street, stairs) unpacked into c, x multiple of 8
void thumb_put(const Canvas *c, int i, u16 x, u16 y);     // x multiple of 8

u16 circle_sorted(u16 cx0, u16 cy0, u8 half, u16 **out);   // grease circle pixels in stroke order (p_strip.c)

// smoothstep 0..256 over 2^sh frames from frame f0
u16 ease(u16 t, u16 f0, u16 sh);

void title_precalc(void); void title_enter(void); void title_frame(u16 t);
extern volatile u8 title_ready;
void strip_precalc(void); void strip_enter(void); void strip_frame(u16 t);
extern volatile u8 strip_ready;
void tray_precalc(void); void tray_enter(void); void tray_frame(u16 t);
extern volatile u8 tray_ready;
void sheet_precalc(void); void sheet_enter(void); void sheet_frame(u16 t); void sheet_copy(int i);
extern volatile u8 sheet_ready;
void focus_precalc(void); void focus_enter(void); void focus_frame(u16 t);
extern volatile u8 focus_ready;
void line_precalc(void); void line_enter(void); void line_frame(u16 t);
extern volatile u8 line_ready;
