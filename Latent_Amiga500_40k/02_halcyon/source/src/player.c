// 4-channel Paula tracker/synth replayer for Halcyon.
// Tempo: 125 BPM exact on 50 Hz PAL -> 6 frames/row, 16 rows/bar = 96 frames/bar.
#include "audio.h"
#include "gfx.h"
#include "song.h"

volatile u16 song_bar;
volatile u16 song_row;
volatile u16 song_tick;
volatile u8  song_end;
volatile u8  chan_trig[4];
volatile u8  beat_pulse;
volatile u8  master_fade = 64;

typedef struct {
    u8  inst_id;
    u8  target_vol; // target volume 0..64 (for soft pad swell)
    u8  vib_depth;  // proportional vibrato depth
    u8  age;        // VBL frames since trigger
    u16 vol_q8;     // current volume in Q8 (0..16384)
    u16 decay_q8;   // per-frame decay in Q8 (decay * 64)
    u16 base_per;
    u16 phase;
    // Pending loop switch after DMA trigger
    s8 *loop_ptr;
    u16 loop_words;
    u8  need_loop;
} ChanState;

static ChanState ch[4];
static u8 frame_div;
static u16 pat_pos;

// Wait N raster lines cleanly via VHPOSR for Paula DMA retrigger safety
static void wait_rasters(u8 lines) {
    u8 last = (u8)(CUST(VHPOSR) >> 8);
    while (lines) {
        u8 cur = (u8)(CUST(VHPOSR) >> 8);
        if (cur != last) {
            last = cur;
            lines--;
        }
    }
}

// Note index 0..47: 4 octaves. For 32-sample instruments: 12=C3, 24=C4(261.6Hz), 36=C5, 45=A5(880Hz)
// For 64-sample bass: 12=C2(65.4Hz), 24=C3(130.8Hz).
// Period multipliers relative to index 24 (base_period), Q12 (4096 = 1.0)
static const u16 note_mul_q12[48] = {
    16384, 15464, 14596, 13777, 13004, 12274, 11585, 10935, 10321, 9742, 9195, 8679,
    8192,  7732,  7298,  6889,  6502,  6137,  5793,  5468,  5161,  4871, 4598, 4340,
    4096,  3866,  3649,  3444,  3251,  3069,  2896,  2734,  2580,  2435, 2299, 2170,
    2048,  1933,  1825,  1722,  1625,  1534,  1448,  1367,  1290,  1218, 1149, 1085
};

static u16 calc_period(u8 inst_id, u8 note) {
    u16 base = inst[inst_id].base_period;
    if (inst_id >= I_CHORD_DM) return base;
    if (note >= 48) note = 47;
    u16 p = (u16)(((u32)base * note_mul_q12[note] + 2048) >> 12);
    if (p < 126) p = 126; // safe OCS PAL floor
    if (p > 856) p = 856;
    return p;
}

static void trigger_chan(u8 c, u8 inst_id, u8 note, u8 vol, u8 decay, u8 vib) {
    Inst *in = &inst[inst_id];
    ch[c].inst_id = inst_id;
    ch[c].target_vol = vol;
    ch[c].decay_q8 = (u16)decay << 6;
    ch[c].vib_depth = vib;
    ch[c].age = 0;
    ch[c].vol_q8 = (inst_id >= I_CHORD_DM) ? 0 : ((u16)vol << 8);
    ch[c].base_per = calc_period(inst_id, note);
    ch[c].phase = 0;

    // Mute and disable this channel's DMA briefly so no DC pop occurs
    CUST(AUDVOL(c)) = 0;
    CUST(DMACON) = (u16)(1 << c);
    wait_rasters(3);

    CUSTL(AUDLC(c)) = (u32)in->ptr;
    CUST(AUDLEN(c)) = in->len_words;
    CUST(AUDPER(c)) = ch[c].base_per;
    CUST(AUDVOL(c)) = (u16)(((u16)(ch[c].vol_q8 >> 8) * master_fade) >> 6);

    if (in->loop_words > 0) {
        ch[c].loop_ptr = in->ptr + ((u32)in->loop_off << 1);
        ch[c].loop_words = in->loop_words;
    } else {
        ch[c].loop_ptr = silence_word;
        ch[c].loop_words = 1;
    }
    ch[c].need_loop = 1;

    CUST(DMACON) = (u16)(0x8000 | (1 << c));
    chan_trig[c] = inst_id;
}

void player_init(void) {
    song_bar = 0;
    song_row = 0;
    song_tick = 0;
    song_end = 0;
    beat_pulse = 0;
    master_fade = 64;
    frame_div = 0;
    pat_pos = 0;
    for (u8 c = 0; c < 4; c++) {
        ch[c].inst_id = 0;
        ch[c].vol_q8 = 0;
        ch[c].age = 0;
        ch[c].need_loop = 0;
        chan_trig[c] = 0;
        CUST(AUDVOL(c)) = 0;
        CUSTL(AUDLC(c)) = (u32)silence_word;
        CUST(AUDLEN(c)) = 1;
    }
}

void player_frame(void) {
    // Finish any pending Paula loop pointer writes after 1 VBL (~20 ms)
    for (u8 c = 0; c < 4; c++) {
        if (ch[c].need_loop) {
            CUSTL(AUDLC(c)) = (u32)ch[c].loop_ptr;
            CUST(AUDLEN(c)) = ch[c].loop_words;
            ch[c].need_loop = 0;
        }
    }

    if (song_end) return;

    // Trigger row events on frame_div == 0
    if (frame_div == 0) {
        for (u8 c = 0; c < 4; c++) chan_trig[c] = 0;
        u8 pat_idx = song_order[pat_pos];
        const SongEvent *row_ev = &song_patterns[pat_idx][song_row * 4];
        for (u8 c = 0; c < 4; c++) {
            SongEvent ev = row_ev[c];
            if (ev.inst == 0xff) {
                // Note off / fade
                ch[c].decay_q8 = 6 << 8;
            } else if (ev.inst != 0) {
                trigger_chan(c, ev.inst, ev.note, ev.vol, ev.decay, ev.vib);
                if (ev.inst == I_KICK) beat_pulse = 16;
                else if (ev.inst == I_SNARE && beat_pulse < 12) beat_pulse = 12;
            }
        }
    }

    // Per-frame software envelopes, delayed subtle vibrato, and master fade
    if (beat_pulse > 0) beat_pulse--;
    for (u8 c = 0; c < 4; c++) {
        if (ch[c].inst_id >= I_CHORD_DM && ch[c].age < 4) {
            ch[c].vol_q8 = (u16)(((u16)ch[c].target_vol * (u16)(ch[c].age + 1)) << 6);
        } else {
            if (ch[c].vol_q8 > ch[c].decay_q8) ch[c].vol_q8 = (u16)(ch[c].vol_q8 - ch[c].decay_q8);
            else ch[c].vol_q8 = 0;
        }
        if (ch[c].age < 255) ch[c].age++;

        u16 v = (u16)(((u16)(ch[c].vol_q8 >> 8) * master_fade) >> 6);
        CUST(AUDVOL(c)) = v;

        if (ch[c].vib_depth && ch[c].base_per && ch[c].age >= 10) {
            u16 ramp = (ch[c].age >= 17) ? 8 : (u16)(ch[c].age - 9);
            s32 max_d = (s32)(mulu16(ch[c].base_per, (u16)(ch[c].vib_depth * ramp)) + 4096) >> 13;
            ch[c].phase = (u16)(ch[c].phase + 36);
            s16 s = sine[ch[c].phase & 1023]; // Q15
            s16 d = (s16)((muls16(s, (s16)max_d) + 16384) >> 15);
            u16 p = (u16)((s16)ch[c].base_per + d);
            if (p < 126) p = 126;
            if (p > 856) p = 856;
            CUST(AUDPER(c)) = p;
        }
    }

    // Advance timing (6 frames/row, 16 rows/bar = 96 frames/bar)
    song_tick++;
    frame_div++;
    if (frame_div >= 6) {
        frame_div = 0;
        song_row++;
        if (song_row >= 16) {
            song_row = 0;
            song_bar++;
            pat_pos++;
            if (pat_pos >= SONG_LEN) {
                song_end = 1;
            }
        }
    }
}
