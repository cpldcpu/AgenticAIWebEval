// 4-channel Paula tracker replayer with 0xy arpeggio, legato portamento, and vibrato.
// Tempo: 150 BPM on 50 Hz PAL -> 5 frames/row, 16 rows/bar = 80 frames/bar (1.60 s/bar).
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
    u8  base_note;
    u8  target_vol;
    u8  fx;
    u8  param;
    u8  age;
    u16 vol_q8;
    u16 decay_q8;
    u16 base_per;
    u16 cur_per;
    u16 target_per;
    u16 phase;
    s8 *loop_ptr;
    u16 loop_words;
    u8  need_loop;
} ChanState;

static ChanState ch[4];
static u8 frame_div;
static u16 pat_pos;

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

static const u16 note_mul_q12[48] = {
    16384, 15464, 14596, 13777, 13004, 12274, 11585, 10935, 10321, 9742, 9195, 8679,
    8192,  7732,  7298,  6889,  6502,  6137,  5793,  5468,  5161,  4871, 4598, 4340,
    4096,  3866,  3649,  3444,  3251,  3069,  2896,  2734,  2580,  2435, 2299, 2170,
    2048,  1933,  1825,  1722,  1625,  1534,  1448,  1367,  1290,  1218, 1149, 1085
};

static u16 calc_period(u8 inst_id, u8 note) {
    u16 base = inst[inst_id].base_period;
    if (inst_id >= I_CHORD_FSM) return base;
    if (note >= 48) note = 47;
    u16 p = (u16)(((u32)base * note_mul_q12[note] + 2048) >> 12);
    if (p < 126) p = 126;
    if (p > 856) p = 856;
    return p;
}

static void trigger_chan(u8 c, SongEvent ev) {
    // Legato portamento glide if same melodic instrument already sounding
    if (ev.fx == FX_SLIDE && ch[c].inst_id == ev.inst && ch[c].vol_q8 > 0 && ch[c].cur_per) {
        ch[c].base_note = ev.note;
        ch[c].target_per = calc_period(ev.inst, ev.note);
        ch[c].target_vol = ev.vol;
        ch[c].vol_q8 = (u16)ev.vol << 8;
        ch[c].decay_q8 = (u16)ev.decay << 6;
        ch[c].fx = ev.fx;
        ch[c].param = ev.param;
        chan_trig[c] = ev.inst;
        return;
    }

    Inst *in = &inst[ev.inst];
    ch[c].inst_id = ev.inst;
    ch[c].base_note = ev.note;
    ch[c].target_vol = ev.vol;
    ch[c].decay_q8 = (u16)ev.decay << 6;
    ch[c].fx = ev.fx;
    ch[c].param = ev.param;
    ch[c].age = 0;
    ch[c].vol_q8 = (ev.inst >= I_CHORD_FSM) ? 0 : ((u16)ev.vol << 8);
    ch[c].base_per = calc_period(ev.inst, ev.note);
    ch[c].cur_per = ch[c].base_per;
    ch[c].target_per = ch[c].base_per;
    ch[c].phase = 0;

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
    chan_trig[c] = ev.inst;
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
    for (u8 c = 0; c < 4; c++) {
        if (ch[c].need_loop) {
            CUSTL(AUDLC(c)) = (u32)ch[c].loop_ptr;
            CUST(AUDLEN(c)) = ch[c].loop_words;
            ch[c].need_loop = 0;
        }
    }

    if (song_end) return;

    if (frame_div == 0) {
        for (u8 c = 0; c < 4; c++) chan_trig[c] = 0;
        u8 pat_idx = song_order[pat_pos];
        const SongEvent *row_ev = &song_patterns[pat_idx][song_row * 4];
        for (u8 c = 0; c < 4; c++) {
            SongEvent ev = row_ev[c];
            if (ev.inst == 0xff) {
                ch[c].decay_q8 = 6 << 8;
            } else if (ev.inst != 0) {
                trigger_chan(c, ev);
                if (ev.inst == I_KICK) beat_pulse = 16;
                else if (ev.inst == I_SNARE && beat_pulse < 12) beat_pulse = 12;
            }
        }
    }

    if (beat_pulse > 0) beat_pulse--;
    for (u8 c = 0; c < 4; c++) {
        if (ch[c].inst_id >= I_CHORD_FSM && ch[c].age < 4) {
            ch[c].vol_q8 = (u16)(((u16)ch[c].target_vol * (u16)(ch[c].age + 1)) << 6);
        } else {
            if (ch[c].vol_q8 > ch[c].decay_q8) ch[c].vol_q8 = (u16)(ch[c].vol_q8 - ch[c].decay_q8);
            else ch[c].vol_q8 = 0;
        }
        if (ch[c].age < 255) ch[c].age++;

        CUST(AUDVOL(c)) = (u16)(((u16)(ch[c].vol_q8 >> 8) * master_fade) >> 6);

        if (ch[c].inst_id && ch[c].inst_id < I_CHORD_FSM) {
            if (ch[c].fx == FX_ARP && ch[c].param) {
                u8 step = (u8)(ch[c].age % 3);
                u8 n = ch[c].base_note;
                if (step == 1) n = (u8)(n + (ch[c].param >> 4));
                else if (step == 2) n = (u8)(n + (ch[c].param & 15));
                CUST(AUDPER(c)) = calc_period(ch[c].inst_id, n);
            } else if (ch[c].fx == FX_SLIDE && ch[c].param) {
                u16 spd = ch[c].param;
                if (ch[c].cur_per < ch[c].target_per) {
                    u16 nxt = (u16)(ch[c].cur_per + spd);
                    ch[c].cur_per = (nxt > ch[c].target_per) ? ch[c].target_per : nxt;
                } else if (ch[c].cur_per > ch[c].target_per) {
                    u16 nxt = (ch[c].cur_per > spd) ? (u16)(ch[c].cur_per - spd) : ch[c].target_per;
                    ch[c].cur_per = (nxt < ch[c].target_per) ? ch[c].target_per : nxt;
                }
                CUST(AUDPER(c)) = ch[c].cur_per;
            } else if (ch[c].fx == FX_VIB && ch[c].param && ch[c].base_per && ch[c].age >= 8) {
                u16 ramp = (ch[c].age >= 15) ? 8 : (u16)(ch[c].age - 7);
                s32 max_d = (s32)(mulu16(ch[c].base_per, (u16)(ch[c].param * ramp)) + 4096) >> 13;
                ch[c].phase = (u16)(ch[c].phase + 38);
                s16 s = sine[ch[c].phase & 1023];
                s16 d = (s16)((muls16(s, (s16)max_d) + 16384) >> 15);
                u16 p = (u16)((s16)ch[c].base_per + d);
                if (p < 126) p = 126;
                if (p > 856) p = 856;
                CUST(AUDPER(c)) = p;
            }
        }
    }

    song_tick++;
    frame_div++;
    if (frame_div >= 5) {
        frame_div = 0;
        song_row++;
        if (song_row >= 16) {
            song_row = 0;
            song_bar++;
            pat_pos++;
            if (pat_pos >= SONG_LEN) song_end = 1;
        }
    }
}
