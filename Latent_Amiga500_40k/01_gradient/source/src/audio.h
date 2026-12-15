// Latent synth + replayer interface.
#pragma once
#include "hw.h"

typedef struct { s8 *data; u16 lenw; s8 *loop; u16 looplenw; } Inst;

enum {
    I_NONE, I_BREAK_A, I_BREAK_B, I_KICK, I_SNARE, I_HAT, I_REESE,
    I_ACID, I_PULSE, I_STAB, I_PAD, I_NOISE, I_COUNT
};
#define SYNTH_STEPS 10

extern Inst inst[16];
extern volatile u16 synth_progress;
void synth_render(s8 *chip_pool, s16 *scratch);
u32 synth_chip_size(void);
u32 synth_scratch_size(void);
u16 slot_offset(u16 slot);

// Pattern event, 3 bytes:
//   note: 0 nothing, 1..127 MIDI note, 0x80+slot break slice at native pitch, 0xfe volume/fx only, 0xff cut
//   ins:  instrument << 4 | volume level (0..15)
//   fx:   effect << 4 | parameter
enum { FX_NONE, FX_ARP, FX_SLIDE_UP, FX_SLIDE_DN, FX_PORTA, FX_VIB, FX_RETRIG, FX_OFFSET, FX_VOLDN, FX_DROP };

void player_init(void);
void player_frame(void);            // call once per vertical blank

extern volatile u16 song_row;       // 16th notes since start of song
extern volatile u16 song_bar;
extern volatile u8 song_tick;       // frame within the current row
extern volatile u8 song_end;
extern volatile u8 song_loss;       // current corruption level 0..15 (the music's "training loss")
extern volatile u8 chan_trig[4];    // instrument triggered on each channel this frame (0 = none)
extern volatile u8 chan_vol[4];     // current Paula volume per channel
extern volatile u8 chan_note[4];    // last note byte per channel
