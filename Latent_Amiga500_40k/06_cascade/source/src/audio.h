// Audio & Paula 4-channel tracker interface for Cascade (150 BPM PAL).
#pragma once
#include "hw.h"

#define SYNTH_STEPS 16

enum {
    I_NONE = 0,
    I_KICK,
    I_SNARE,
    I_HATC,
    I_HATO,
    I_BASS,
    I_GLASS,
    I_LEAD,
    I_PLUCK,
    I_CHORD_FSM,
    I_CHORD_D,
    I_CHORD_A,
    I_CHORD_E,
    I_CHORD_BM,
    I_CHORD_CSM,
    I_COUNT
};

enum {
    FX_NONE  = 0,
    FX_ARP   = 1, // 50 Hz 0xy 3-note chord arpeggio (param = (x<<4)|y)
    FX_SLIDE = 2, // legato portamento glide toward note (param = speed in period/frame)
    FX_VIB   = 3  // delayed pitch-proportional vibrato (param = depth)
};

typedef struct {
    s8 *ptr;
    u16 len_words;
    u16 loop_off;
    u16 loop_words;
    u16 base_period;
} Inst;

extern Inst inst[I_COUNT];
extern s8 *silence_word;
extern volatile u16 synth_progress;

extern volatile u16 song_bar;
extern volatile u16 song_row;
extern volatile u16 song_tick;
extern volatile u8  song_end;
extern volatile u8  chan_trig[4];
extern volatile u8  beat_pulse;
extern volatile u8  master_fade;

u8 synth_render(void);
void player_init(void);
void player_frame(void);
