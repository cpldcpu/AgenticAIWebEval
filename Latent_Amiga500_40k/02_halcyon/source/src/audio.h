// Audio & Paula replay interface for Halcyon.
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
    I_HARP,
    I_BELL,
    I_ARP,
    I_CHORD_DM,
    I_CHORD_BB,
    I_CHORD_F,
    I_CHORD_C,
    I_CHORD_AM,
    I_CHORD_DMAJ,
    I_COUNT
};

typedef struct {
    s8 *ptr;         // Chip RAM sample start
    u16 len_words;   // total words (for one-shot or initial attack)
    u16 loop_off;    // loop start in words
    u16 loop_words;  // loop length in words (0 = one-shot, loops to 1-word silence)
    u16 base_period; // Paula period for reference pitch C-2 (note index 24)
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
extern volatile u8  master_fade; // 0..64 volume multiplier (64 = full)

u8 synth_render(void);

void player_init(void);
void player_frame(void);
