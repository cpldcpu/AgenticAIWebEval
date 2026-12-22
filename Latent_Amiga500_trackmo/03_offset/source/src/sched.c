// OFFSET load schedule: the pools of sched.h, and the executor that runs the SCH table in main() while the show plays in the VBL.
#include "hw.h"
#include "loader.h"
#include "files.h"
#include "arena.h"
#include "audio.h"
#include "lz.h"
#include "mech.h"
#include "plates.h"
#include "pool.h"
#include "sched.h"

volatile u16 ldbg[128] = { 0x4c44, 0x4721 };           // "LDG!"
u8 *spool_a, *spool_b;
extern volatile u16 dbg[128];
extern u8 *pool_base;
void sched_font_ready(const u8 *font);                  // main.c: the slug and the plate captions may use the text face

static u8 *sch_font, *sch_fbold, *sch_planes;
static u8 sch_plt_ok;
static u8 *fbuf[SONG_NFILES];
static u8 done_[SCHED_N];

typedef char chk_stage[(FILE_PK_HERO_SIZE <= LZ_STAGE && FILE_PK_FONT_TEXT_SIZE <= LZ_STAGE) ? 1 : -1];
typedef char chk_big[(FILE_MECH_RING_SIZE <= SB_BIG_SIZE && FILE_RB_P2_SIZE <= SB_BIG_SIZE) ? 1 : -1];

// offsets of the music files in slow pool A (0: chip file or embedded)
static const u32 sa_off[SONG_NFILES] = { 0, SA_PADS_A, SA_BASS_A, SA_PADS_B, SA_KEYS_A, SA_DRUMS_A, 0, SA_PERC_A, SA_PADS_DUCK, SA_KEYS_B,
                                         0, SA_SNARES_B, SA_CHORUS, 0, SA_BRIDGE, SA_OUTRO };

#define SCH(n, e, a, u, l, f, r) e,
static const u16 s_earliest[SCHED_N] = { SCHED_ROWS };
#undef SCH
#define SCH(n, e, a, u, l, f, r) S_##a,
static const u8 s_after[SCHED_N] = { SCHED_ROWS };
#undef SCH
#define SCH(n, e, a, u, l, f, r) u,
static const u16 s_use[SCHED_N] = { SCHED_ROWS };
#undef SCH

void sched_alloc(void) {
    spool_b = arena_slow_b(SB_TOTAL);                  // the big block first: B can only take things that fit
    spool_a = arena_slow(SA_TOTAL);
    if (spool_a) { lz_init(spool_a + SA_STAGE); sched_ptr(3, spool_a + SA_STAGE); }
    for (u8 f = 1; f < SONG_NFILES; f++) fbuf[f] = bank_chip(f) ? arena_chip(bank_size(f)) : (spool_a ? spool_a + sa_off[f] : 0);
    ldbg[2] = SCHED_N;
    ldbg[3] = (u16)(arena_slow_a_size() >> 8); ldbg[4] = (u16)(arena_slow_b_size() >> 8);
}

// after all allocations (main): free memory, in 256-byte units
void sched_ptr(u8 i, const void *p) { ldbg[96 + 2 * i] = (u16)((u32)p >> 16); ldbg[97 + 2 * i] = (u16)(u32)p; }   // addresses for the dump readers
void sched_report(void) {
    sched_ptr(0, spool_a); sched_ptr(1, spool_b); sched_ptr(2, plt_tab);
    ldbg[5] = (u16)(arena_slow_a_free() >> 8); ldbg[6] = (u16)(arena_slow_b_free() >> 8); ldbg[7] = (u16)(arena_chip_free() >> 8);
}
u8 sched_music_ok(void) { for (u8 f = 1; f < SONG_NFILES; f++) if (!fbuf[f]) return 0; return spool_a && spool_b; }

void sched_set(u8 *font, u8 *fbold, u8 *planes, u8 plt_ok) { sch_font = font; sch_fbold = fbold; sch_planes = planes; sch_plt_ok = plt_ok; }

static void bank_load(u8 fid, u16 file) {
    load_file(file, fbuf[fid]);
    bank_set(fid, fbuf[fid]);
}

extern u8 *plt_tab;
static void step(u8 s) {
    switch (s) {
    case S_FONT: lz_open(FILE_PK_FONT_TEXT); lz_part(0, sch_font); sched_font_ready(sch_font); break;
    case S_LOGO: if (sch_plt_ok) { plates_load(PL_LOGO_A); plates_load(PL_LOGO_B); } break;
    case S_PADS_A: bank_load(1, FILE_PADS_A); break;
    case S_BASS_A: bank_load(2, FILE_BASS_A); break;
    case S_PADS_B: bank_load(3, FILE_PADS_B); break;
    case S_KEYS_A: bank_load(4, FILE_KEYS_A); break;
    case S_DRUMS_A: bank_load(5, FILE_DRUMS_A); break;
    case S_PAULA_A: bank_load(6, FILE_PAULA_A); break;
    case S_PERC_A: bank_load(7, FILE_PERC_A); break;
    case S_PADS_DUCK: bank_load(8, FILE_PADS_DUCK); break;
    case S_TAB: if (sch_plt_ok) plates_load(PL_TAB); break;
    case S_KEYS_B: bank_load(9, FILE_KEYS_B); break;
    case S_PAULA_B: bank_load(10, FILE_PAULA_B); break;
    case S_SNARES_B: bank_load(11, FILE_SNARES_B); break;
    case S_STRIP: if (sch_plt_ok) plates_load(PL_STRIP); break;
    case S_CHORUS: bank_load(12, FILE_CHORUS); break;
    case S_PAULA_C: bank_load(13, FILE_PAULA_C); break;
    case S_HERO: if (sch_plt_ok) plates_load(PL_HERO); break;
    case S_MECH_LOAD: mech_load_stream(spool_b); break;
    case S_MECH_DEC: mech_decode(0, 25); break;
    case S_BRIDGE: bank_load(14, FILE_BRIDGE); break;
    case S_P2: load_file(FILE_RB_P2, spool_b); mech_hold_copy(spool_b, sch_planes + 70400, 57600); break;
    case S_P1: load_file(FILE_RB_P1, sch_planes); break;
    case S_RB_PAL: load_file(FILE_RB_PAL, plt_tab); break;
    case S_FBOLD: load_file(FILE_FONT_TITLE, sch_fbold); break;
    case S_OUTRO: file_loaded[14] = 0; bank_load(15, FILE_PADS_OUTRO); break;   // over the bridge's memory (last used at bar 47)
    }
}

// run the table until every step up to and including `upto` is done (call with S_FBOLD, later with S_OUTRO)
void sched_run(u8 upto) {
    static u8 started;
    if (!started) { started = 1; for (u8 i = 0; i < SCHED_N; i++) done_[i] = 0; }
    for (;;) {
        u8 left = 0;
        for (u8 i = 0; i <= upto; i++) if (!done_[i]) left++;
        if (!left) break;
        u16 sf = song_on ? song_frame : 0;
        u8 pick = 0xff;
        for (u8 i = 0; i < SCHED_N; i++)
            if (!done_[i] && sf >= s_earliest[i] && (s_after[i] == 0xff || done_[s_after[i]])) { pick = i; break; }
        if (pick == 0xff) continue;
        u16 w = 8 + 4 * pick;
        ldbg[w] = sf;
        step(pick);
        ldbg[w + 1] = song_on ? song_frame : 0;
        ldbg[w + 2] = s_use[pick];
        ldbg[w + 3] = s_use[pick];
        done_[pick] = 1;
    }
}

// VBL (every few frames): the heard frame of the first sample of each music file (the mixer's first use), for the margins
static const u8 music_step[SONG_NFILES] = { 0, S_PADS_A, S_BASS_A, S_PADS_B, S_KEYS_A, S_DRUMS_A, S_PAULA_A, S_PERC_A, S_PADS_DUCK, S_KEYS_B,
                                            S_PAULA_B, S_SNARES_B, S_CHORUS, S_PAULA_C, S_BRIDGE, S_OUTRO };
void sched_note(void) {
    for (u8 f = 1; f < SONG_NFILES; f++) ldbg[8 + 4 * music_step[f] + 3] = file_use_frame[f];
}
