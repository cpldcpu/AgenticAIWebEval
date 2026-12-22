// Tribar audio: Latent's synth and replayer (from the 40k intros) with a mixed stereo stream.
//
// Paula 0 (left) and 1 (right) loop over two ring buffers that mixer.c fills ahead of time from
// a level-1 software interrupt: pads (stereo), bass, kick and snare (centre) and the lead's echo
// (right). Paula 2 (right) plays the hats and Paula 3 (left) the lead, straight from the
// replayer. ROW_FRAMES 6: 125 BPM, a bar is 96 frames.
#pragma once
#include "hw.h"

typedef struct { s8 *data; u16 lenw; s8 *loop; u16 looplenw; } Inst;

// Paula instruments (16574 Hz, chip RAM). Behind each sample the synth leaves ECHO_PAD bytes
// (the loop again, or silence), so the mixer can resample past the end before it wraps
enum { I_NONE, I_HAT, I_OHAT, I_SHK, I_CRK, I_PLUCK, I_BELL, I_NOISE, I_COUNT };
#define ECHO_PAD 1200

// the stream: period 313 gives exactly 227 samples a PAL frame (a frame is 227 x 313 colour clocks)
#define ST_PERIOD 313
#define ST_FRAME 227
#define ST_BLOCK (2 * ST_FRAME)            // the mixer's step: two frames, 454 samples
#define ST_ROW (6 * ST_FRAME)              // 1362
#define PAD_LEN (24 * ST_FRAME)            // one beat, 5448
#define BASS_LEN (36 * ST_FRAME)           // a beat and a half, 8172
#define KICK_LEN (9 * ST_BLOCK)            // 4086
#define SNARE_LEN (8 * ST_BLOCK)           // 3632
// stream samples are unsigned: the sound plus an offset. The offsets of the layers that sum on
// a side add up to 128, so four bytes add at once with no carries, and one eor makes it signed
#define O_PAD 26
#define O_BASS 34
#define O_DRUM 48
#define O_ECHO 20                          // right only; the left pad carries it instead

extern Inst inst[16];                      // data == 0 until rendered; the player skips such notes
extern u8 *pad_src[16][2];                 // stream sounds, 0 until rendered
extern u8 *bass_src[16];
extern u8 *drum_src[2];
extern volatile u16 synth_done;
void synth_init(s8 *chip_pool, s16 *scratch);
int synth_step(void);                      // renders the next sound of the plan; 0 when all are done
u32 synth_chip_size(void);
u32 synth_scratch_size(void);
extern volatile u16 synth_late;            // sounds that were not ready when the song needed them

// Pattern event, 3 bytes: note (0 none, 1..127 MIDI, 0xfe volume/fx only, 0xff cut),
// instrument << 4 | volume (0..15), effect << 4 | parameter. Stream channels: drums note 1 kick,
// 2 snare; bass note = bass index + 1; pad note = pad index + 1, its volume is the stream's
enum { FX_NONE, FX_ARP, FX_SLIDE_UP, FX_SLIDE_DN, FX_PORTA, FX_VIB, FX_RETRIG, FX_OFFSET, FX_VOLDN, FX_DROP };
enum { C_HATS, C_DRUMS, C_BASS, C_PAD, C_LEAD };

#define ROW_FRAMES 6
#define BAR_FRAMES (16 * ROW_FRAMES)

void player_init(void);
void player_frame(void);                   // once per vertical blank

// one replayer voice: the replayer runs two on Paula, the mixer a third (the lead again, three
// rows later, for its echo)
typedef struct { const Inst *in; const s8 *start; u16 lenw, per, target; u8 ins, note, vol, fx, par, vph, trig; } Voice;
void voice_reset(Voice *v);
void voice_row(Voice *v, const u8 *ev);          // the row's event (on its first frame)
u16 voice_frame(Voice *v, u8 tick, u16 fc);     // this frame's effects; the period; v->trig set on a new note
extern volatile u16 song_frame;            // frames since the music started

extern volatile u16 song_row;              // rows since the start (16 per bar)
extern volatile u16 song_bar;
extern volatile u8 song_end;

void mix_init(u8 *ring_l, u8 *ring_r, u8 *voltab);
void mix_service(void);                    // fills the rings ahead of Paula; any priority below the VBL
void mix_start(void);                      // in the vertical blank of the first note
void mix_stop(void);
extern volatile u16 mix_under, mix_last;   // blocks that came too late, and the frame of the last (debug)
extern volatile u16 mix_ticks;             // CIA ticks of the longest mix_service run (debug)
#define RING 16384                         // per side: 72 frames
