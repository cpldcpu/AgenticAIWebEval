// Scanline synth + replayer interface.
#pragma once
#include "hw.h"

typedef struct { s8 *data; u16 lenw; s8 *loop; u16 looplenw; } Inst;

enum {
    I_NONE, I_KICK, I_HAT, I_KH, I_BASS, I_SNARE, I_SH, I_SQUARE, I_OHAT, I_LEAD,
    I_CHORDM, I_CHORDMAJ, I_CRASH, I_TOM, I_NOISE, I_COUNT
};

extern Inst inst[16];                 // data == 0 until rendered; the player skips such notes
extern volatile u16 synth_done;
void synth_init(s8 *chip_pool, s16 *scratch);
int synth_step(void);                 // renders the next instrument; 0 when all are done
u32 synth_chip_size(void);
u32 synth_scratch_size(void);

// Pattern event, 3 bytes: note (0 none, 1..127 MIDI, 0xfe volume/fx only, 0xff cut),
// instrument << 4 | volume (0..15), effect << 4 | parameter
enum { FX_NONE, FX_ARP, FX_SLIDE_UP, FX_SLIDE_DN, FX_PORTA, FX_VIB, FX_RETRIG, FX_OFFSET, FX_VOLDN, FX_DROP };

#define ROW_FRAMES 6
#define BAR_FRAMES (16 * ROW_FRAMES)

void player_init(void);
void player_frame(void);              // once per vertical blank

extern volatile u16 song_row;         // rows since the start (16 per bar)
extern volatile u16 song_bar;
extern volatile u8 song_tick;         // frame within the row
extern volatile u8 song_end;
extern volatile u8 chan_trig[4];      // instrument triggered on each channel this frame
extern volatile u8 chan_vol[4];
extern volatile u8 chan_note[4];
