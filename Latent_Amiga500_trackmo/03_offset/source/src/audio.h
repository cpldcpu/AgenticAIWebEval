// OFFSET audio: the music engine's shared declarations (plan section 4).
//
// Paula 0 (left) and 1 (right) play a stereo stream from two 16 KB rings that the mixer fills ahead of
// time (mixer.c, kernels in stream.asm). Paula 3 (left) plays the lead and Paula 2 (right) the top
// line straight from the replayer (player.c). song/render.mjs is the bit-exact model of all of it.
// The song comes from song/pack.mjs: song_blob (tables and event lists, songdata.asm) and song_layout.h.
#pragma once
#include "hw.h"
#include "song_layout.h"

#define RING 16384                          // per side; the rings are contiguous: left, then right
#define ST_PERIOD 313                       // 227 samples a PAL frame
#define ST_FRAME 227
#define LOOK 14                             // frames the mixer keeps ahead of Paula
#define PREFILL 6                           // frames mixed before the music starts
#define PAD_LOOP 5902                       // one beat; the right side reads half a loop later
#define PAD_GAP 140                         // CIA ticks (about 3 raster lines) between DMA off and on

extern const u8 song_blob[];                // generated tables and events (songdata.asm)
extern const u8 emb_snd[];                  // thud, clank, hiss: embedded in main (file 0)

typedef struct { u32 off; u16 len, lstart, llen; u8 file, flags; } Smp;        // one bank sample, 12 bytes
typedef struct { u16 row; u8 a, b; } Ev4;                                      // slot / pad / keys event
typedef struct { u16 row; u8 note, ins; u16 per; u8 vol, fx, par, pad; } Ev10; // voice event
enum { K_SLOT, K_PAD, K_KEYS, K_BASS, K_PAULA };
#define FL_KIND 7
#define FL_RESAMP 8                         // read through a padded copy (bass, lead tones for the echo)
#define SMPS ((const Smp *)(song_blob + SONG_OFF_SMP))
#define SV ((const u8 *)(song_blob + SONG_OFF_SV))
#define SECTION ((const u8 *)(song_blob + SONG_OFF_SECTION))
#define EV4(o) ((const Ev4 *)(song_blob + (o)))
#define EV10(o) ((const Ev10 *)(song_blob + (o)))
#define BASSSTEP ((const u32 *)(song_blob + SONG_OFF_BASSSTEP))

// effects of the replayer (as render.mjs FX)
enum { FX_NONE = 0, FX_SLIDE_UP = 2, FX_SLIDE_DN = 3, FX_PORTA = 4, FX_VIB = 5, FX_VOLDN = 8, FX_VOLUP = 10 };
// one replayer voice: the replayer runs two on Paula (lead, top), the mixer two more (bass, and the lead again 3 rows
// later for the echo)
typedef struct { const Ev10 *ev; u16 shift, per, cur; u8 vol, fx, par, vph, ins, note, key; } Voice;
void voice_init(Voice *v, const Ev10 *ev, u16 shift);
void voice_step(Voice *v, u16 row, u8 tick);    // one frame; v->key set on a new note, v->cur is the period of this frame
static inline u8 row_frames(u16 row) { return (row & 1) ? 6 : 7; }

// ---- sample files (bank.c): loaded behind the running show
extern const u8 *file_base[SONG_NFILES];
extern volatile u8 file_loaded[SONG_NFILES];
extern volatile u16 file_loaded_frame[SONG_NFILES];   // song frame when the file arrived (0xffff: not yet)
extern volatile u16 file_use_frame[SONG_NFILES];      // song frame of the first use (mixer frame; 0xffff: not yet)
extern const u8 *res_src[SONG_NSMP];
extern u32 smp_off[SONG_NSMP];                       // offset of each sample in its file as laid out in memory (bank.c)                  // padded copies of the resampled sources
extern u16 file_need[SONG_NFILES];              // frame at which the file's first sample is heard
u32 bank_size(u8 fid);                                // bytes of the file
u8 bank_chip(u8 fid);                                 // 1: must go to chip RAM
void bank_init(void);                                 // file 0 (embedded) is there from the start
void bank_set(u8 fid, const u8 *base);                // after the file is loaded at base (main thread, arena memory)

// ---- mixer (mixer.c)
void mix_init(u8 *ring, u8 *slow, u32 slow_size);     // before sys_take; ring: 2 * RING chip bytes
void mix_prefill(void);                               // PREFILL frames, before the music starts
void mix_service(void);                               // level 1: one frame per call, re-requests itself while behind
void mix_stop(void);
void mix_reset_stats(void);                           // forget the run maxima (the startup catch-up is not the steady state)
extern volatile u16 mix_under, mix_unloaded, mix_frame_now, mix_la_min, mix_la_max;
extern volatile u16 mix_ticks, mix_ticks_part[4], mix_endline;
extern volatile u32 mix_w;
extern volatile u16 mix_over, mix_worst_frame, mix_hist[16];
u32 mix_slow_need(void);                              // slow RAM bytes mix_init takes
extern volatile u8 mix_part;                          // the show's part, for the per-part maxima
extern volatile u16 mix_k[8];
extern volatile u16 mix_runs, mix_bass_echo_max, mix_none_max, mix_bass_max, mix_echo_max;

// ---- replayer and song clock (player.c)
void music_init(void);
void music_go(void);                                  // the next VBL starts the song (frame 0)
void music_a(void);                                   // VBL, first: clock, events, DMA off for retriggers
void music_b(void);                                   // VBL, after the show's own work: Paula registers, DMA on
void music_end_irq(void);
extern volatile u16 song_frame, song_row, song_bar;
extern volatile u8 song_end, song_on;
extern volatile u16 music_gap_spins, music_retrigs, music_unloaded, music_ticks;

// ---- cue table for the visuals: updated in the vertical blank when the event is heard
typedef struct { volatile u16 n, frame; volatile u8 id, a; } CueEv;   // n counts events; id: sample index; a: note / side
extern volatile u16 cue_bar, cue_row, cue_section;                    // bar, row in bar (0-15), section (song_layout.h SONG_SECTION_BARS)
extern CueEv cue_kick, cue_snare, cue_aux, cue_pad, cue_keys, cue_bass, cue_lead, cue_top;

u16 prof_now(void);
const u8 *mix_ring(void);                    // the left ring; the right one follows at + RING
extern volatile u16 vbl_acc;
extern volatile u16 frame_count;
