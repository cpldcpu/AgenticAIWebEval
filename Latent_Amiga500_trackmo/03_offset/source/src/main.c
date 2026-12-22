// OFFSET, a trackmo for the Amiga 500 by Latent. M2: the music engine on top of the M0/M1 skeleton (takeover,
// paper, the slug strip, the debug block, the memory arena, the Rainbow copper chain on a synthetic picture).
//
// The song runs from the first frame after takeover on the three sounds embedded in main; the sample files load
// behind it (bank.c) in order of need. The show follows the song clock: paper, then the Rainbow picture from
// bar 48 to bar 60 (held 128 frames, then panned), then paper until the song has ended at bar 76.
#include "hw.h"
#include "loader.h"
#include "files.h"
#include "arena.h"
#include "rainbow.h"
#include "slug.h"
#include "mech.h"       // M6/M7: the Mechanism part, the type engine, the Colophon and the tail
#include "colophon.h"
#include "plates.h"       // M4/M5: Makeready, Run, Proof (bars 0-36)
#include "pool.h"         // the chip show pool (plan.md "Memory map")
#include "sched.h"        // the slow pools and the one load-schedule table (sched.c runs it)
#include "lz.h"
extern u8 *plt_tab;
u8 *pool_base;

#include "audio.h"

volatile u16 frame_count;
extern u16 rb_prof[4];
void lev1(void);
void lev4(void);

// Debug block, found in RAM dumps by its marker (the live copy is the last occurrence).
// [2] part  [3] frame counter  [4] ticks of the last frame's work  [5] late frames  [6] ticks of the effect alone, last frame
// [7..9] longest work per part  [10..12] longest effect per part (1.41 us CIA ticks; 14188 a frame)
// [13] picture top line  [14] animation phase  [15] clock (frames since loaded)  [16] latest VBL entry line  [17] raster line where the work ended
// [18..20] unused  [21] loaded files (bits)
// [22,23] largest free chip block (bytes, hi/lo) before sys_take  [24,25] largest free fast/slow block  [26] free chip KB  [27] free fast KB
// [28] largest block of any RAM, KB  [29] arena chip left, KB  [30] arena slow left, KB  [31] disk read retries
// [32..37] unused (M1: main-loop counts)  [38..40] effect split: un-patch + VP7, animation, header (ticks of the last frame)
// [42] cost of one prof_now() call  [43..45] work of the first frame of part 0..2 (set-up, not in the maxima above)
// M2, music:
// [48] mixer blocks that came too late  [49] longest mixer run (ticks)  [50..52] longest run in part 0..2  [53] samples the mixer needed before loaded
// [54] frames in which music_b had to wait for the DMA gap  [55] song frame  [56] song bar  [57] song row  [58] mixer frame (next to mix)
// [59,60] stream bytes mixed (hi/lo)  [61,62] ring address (hi/lo; the right ring is 16384 bytes after)  [63] least look-ahead (frames) when a run began
// [64] largest look-ahead  [65] samples the replayer needed before loaded  [66] song ended  [67] VBL frame counter when the music started
// [68] longest run with bass+echo  [69] none  [70] bass only  [71] echo only  [72..74] fewest idle-loop passes in a frame in part 0..2
// [75..77] idle passes of the last frame in part 0..2  [78] idle passes per frame after the song (paper, no music)  [79] mixer runs
// [80 + 3 * file] frame the file arrived (song frames), [81 + 3 * file] frame its first sample is heard, [82 + 3 * file] frame of the mixer's first use (file 0..9: 80..109)
// [110] longest music_a + music_b  [111] retriggers  [112] raster line where the longest mixer run ended  [113] mixer runs total
// [114] cue: bar  [115] cue: kick count  [116] cue: snare count  [117] cue: bass count  [118] cue: lead count  [119] cue: top count
// [121] longest mixer control part (rows, voices) [122] fused kernel [123] bass kernel [124] echo kernel (steady state, from song frame 64)
// [125] longest mixer run of the first 64 frames (catch-up) [126] its largest look-ahead [127] longest music_a/b then
// [120] frames at which the VBL work ended after line 40 in part 2 (the Rainbow header reads its variables there)
volatile u16 dbg[128] = { 0x4442, 0x4721 };

#define CIAB_TALO (*(volatile u8 *)0xbfd400)
#define CIAB_TAHI (*(volatile u8 *)0xbfd500)
#define CIAB_CRA  (*(volatile u8 *)0xbfde00)
volatile u16 vbl_acc;                                       // ticks spent in the vertical-blank handler so far (wraps)
u16 prof_now(void) {
    u8 h, l;
    do { h = CIAB_TAHI; l = CIAB_TALO; } while (h != CIAB_TAHI);
    return (u16)((h << 8) | l);
}

#define RB_FROM (48 * 104)                // the Rainbow part: bars 48-60 of the song
#define RB_HOLD 144
#define RB_TO (60 * 104)

static volatile u8 running, ready, font_ok;
static volatile u32 idleA;
static u32 idle_last;
static u16 prev_part = 0xffff, part_frames;
static u8 digs[7] = { 0xff, 0xff, 0xff, 0xff, 0xff, 0xff, 0xff };

#define FPOS 11                         // slug cells (32 hires pixels each): frame counter 11..14, top line 17..19
#define TPOS 17
static void digit(u8 i, u16 cell, u8 v) {
    if (digs[i] == v) return;
    digs[i] = v;
    slug_digit(cell, 5, v);
}

void vbl_interrupt(void) {
    u16 line = raster_line();
    frame_count++;
    dbg[3] = frame_count;
    dbg[16] = line;
    if (!running) return;
    u16 c0 = prof_now();
    dbg[42] = (u16)(c0 - prof_now());                      // cost of one prof_now() call
    if (line > 8) dbg[5]++;                                // the vertical blank was served late
    music_a();                                             // the clock and the events; DMA off for retriggers
    if (song_frame == 64 && song_on) {                      // the catch-up after the prefill is over: measure the steady state from here
        dbg[125] = mix_ticks; dbg[126] = mix_la_max; dbg[127] = music_ticks;
        mix_reset_stats();
    }
    CUST(INTREQ) = 0x8004;                                 // the mixer runs when this handler is done
    u16 sf = song_frame;
    u8 part = 0;
    u16 t = 0, ph = 0;
    if (ready && song_on && !song_end) {
        if (sf >= RB_FROM + RB_HOLD && sf < RB_TO) { part = 2; ph = sf - RB_FROM - RB_HOLD; t = rb_pan(ph); }
        else if (sf >= RB_FROM && sf < RB_TO) { part = 1; t = 88; }
    }
    mix_part = part;
    if (part != prev_part) { prev_part = part; part_frames = 0; }
    u8 first = part_frames == 0;
    if (part_frames < 0xffff) part_frames++;
    dbg[2] = part; dbg[13] = t; dbg[14] = ph; dbg[15] = sf;
    // idle passes of the main loop in the frame that just ended, per part (valid once the files are loaded)
    {
        u32 n = idleA;
        u16 per = (u16)(n - idle_last);
        idle_last = n;
        if (ready && !first && part_frames > 2) {
            u8 pi = song_end ? 3 : part;
            if (pi == 3) { if (part_frames > 40) dbg[78] = per; }
            else { dbg[75 + pi] = per; if (per < dbg[72 + pi]) dbg[72 + pi] = per; }
        }
    }
    u16 e0 = prof_now();
    // ---- M6/M7 block (mech.c, colophon.c): Mechanism bars 36-48, Colophon and tail from bar 60 (also after the song). When
    // one of them owns the screen, the Rainbow chain is not touched; when the screen comes back to it (bar 48), it is restarted.
    // ---- plates block (plates.c): Makeready, Run and Proof own the screen from the first frame to bar 36 and hand it back
    u8 mine = plates_frame(song_on ? sf : 0);
    // ---- end of the plates block
    mine |= mech_frame(song_on ? sf : 0);
    mine |= colophon_frame(song_on ? sf : 0);
    static u8 rb_away;
    // the first Rainbow frame does all the work at once (flags, colours, pointers) and would end after the header read at line 40: do it
    // while the press is shut (its own lists do not touch the Rainbow's memory), so the first shown frame finds everything in place
    if (mine && ready && song_on && sf == RB_FROM - 14) rb_frame(1, 88, 0);
    if (mine) { rb_away = 1; for (u8 i = 0; i < 7; i++) digs[i] = 0xff; }      // the debug digits are drawn again when the slug is theirs
    else {
        if (rb_away) { rb_away = 0; rb_start(); }
        rb_frame(part ? 1 : 0, t, ph);
    }
    // ---- end of the M6/M7 block
    u16 eff = (u16)(e0 - prof_now());
    u16 line_rb = raster_line();                           // where the show's own work ended (the Rainbow header reads its variables at line 40)
    if (part == 2 && line_rb > 40 && line_rb < 100) dbg[120]++;
    if (part == 2 && line_rb < 100 && line_rb > dbg[18]) { dbg[18] = line_rb; dbg[19] = ph; dbg[20] = eff; }
    music_b();                                             // Paula registers, DMA on
    dbg[38] = rb_prof[0]; dbg[39] = rb_prof[1]; dbg[40] = rb_prof[2];
    if (font_ok && !mine) {
        u16 f = frame_count;
        digit(0, FPOS, f >> 12); digit(1, FPOS + 1, (f >> 8) & 15); digit(2, FPOS + 2, (f >> 4) & 15); digit(3, FPOS + 3, f & 15);
        digit(4, TPOS, t >> 8); digit(5, TPOS + 1, (t >> 4) & 15); digit(6, TPOS + 2, t & 15);
    }
    u16 tot = (u16)(c0 - prof_now());
    plates_note_total(tot);
    dbg[4] = tot; dbg[6] = eff; dbg[17] = raster_line();
    if (!first) {
        if (tot > dbg[7 + part]) dbg[7 + part] = tot;
        if (eff > dbg[10 + part]) dbg[10 + part] = eff;
    } else dbg[43 + part] = tot;
    if (tot > 14000) dbg[5]++;
    // music numbers
    dbg[48] = mix_under; dbg[49] = mix_ticks; dbg[50] = mix_ticks_part[0]; dbg[51] = mix_ticks_part[1]; dbg[52] = mix_ticks_part[2];
    dbg[53] = mix_unloaded; dbg[54] = music_gap_spins; dbg[55] = sf; dbg[56] = song_bar; dbg[57] = song_row; dbg[58] = mix_frame_now;
    dbg[59] = (u16)(mix_w >> 16); dbg[60] = (u16)mix_w;
    dbg[63] = mix_la_min; dbg[64] = mix_la_max; dbg[65] = music_unloaded; dbg[66] = song_end;
    dbg[68] = mix_bass_echo_max; dbg[69] = mix_none_max; dbg[70] = mix_bass_max; dbg[71] = mix_echo_max; dbg[79] = mix_runs;
    dbg[32] = mix_k[4]; dbg[33] = mix_k[5]; dbg[34] = mix_k[6]; dbg[35] = mix_k[7];
    dbg[121] = mix_hist[5]; dbg[122] = mix_hist[6]; dbg[123] = mix_hist[7]; dbg[124] = mix_hist[8];   // runs of 2560-3071, 3072-3583, 3584-4095, 4096+ ticks
    dbg[36] = mix_over; dbg[37] = mix_worst_frame;
    dbg[110] = music_ticks; dbg[111] = music_retrigs; dbg[112] = mix_endline; dbg[113] = mix_runs;
    dbg[114] = cue_bar; dbg[115] = cue_kick.n; dbg[116] = cue_snare.n; dbg[117] = cue_bass.n; dbg[118] = cue_lead.n; dbg[119] = cue_top.n;
    if (!(frame_count & 3)) sched_note();                  // per-file load margins are in ldbg (sched.c); dbg[80..109] are free
    vbl_acc += (u16)(c0 - prof_now());                     // the mixer subtracts this from its run times
}

static void fail(void) { for (;;) CUST(COLOR(0)) = 0xf00; }

// sched.c calls this when the text face is in memory
void sched_font_ready(const u8 *f) {
    slug_font_ready();
    plates_set_font(f);
    font_ok = 1;
    dbg[21] |= 1;
}

int main(void) {
    // free memory as the OS leaves it to us
    dbg[22] = (u16)(sys_avail(MEMF_CHIP | MEMF_LARGEST) >> 16);   dbg[23] = (u16)sys_avail(MEMF_CHIP | MEMF_LARGEST);
    dbg[24] = (u16)(sys_avail(MEMF_FAST | MEMF_LARGEST) >> 16);   dbg[25] = (u16)sys_avail(MEMF_FAST | MEMF_LARGEST);
    dbg[26] = (u16)(sys_avail(MEMF_CHIP) >> 10);
    dbg[27] = (u16)(sys_avail(MEMF_FAST) >> 10);
    dbg[28] = (u16)(sys_avail(MEMF_LARGEST) >> 10);

    void *tbuf = sys_alloc(LOAD_TRACKBUF, MEMF_CHIP);
    void *stage = sys_alloc(load_staging_size(), 0);
    if (!tbuf || !stage) fail();
    arena_init();
    rb_init();
    u8 *slug = arena_chip(SLUG_MEM);
    slug_place(slug);
    u8 *ring = arena_chip(2 * RING);
    u32 mneed = mix_slow_need();
    u8 *mixmem = arena_slow(mneed);
    u8 *font = arena_chip(RAW_FONT_TEXT);      // the text face: the glyph blitter reads it
    u8 *fbold = arena_chip(FILE_FONT_TITLE_SIZE);        // the bold face reduced to the title letters (proto/font_title.py)
    sched_alloc();                                       // the slow pools A and B, the lz stage, the music buffers (Paula's in chip)
    if (!slug || !ring || !mixmem || !font || !sched_music_ok()) fail();
    dbg[41] = spool_b ? 1 : 0;                            // M6/M7: the mech stream and the poster's second part share slow pool B (sched.h)
    pool_base = arena_chip(POOL_SIZE);                    // the show pool: regions A and B of the plate engine, then the Mechanism ring, Rainbow planes, colophon
    if (!pool_base) fail();
    u8 *planes = pool_base + POOL_RB;                      // the Rainbow poster: pool A + the start of the ring memory, from the closed-press hold
    mech_init(pool_base + POOL_MECH);                      // M6/M7: the ring (183,040 B at POOL_MECH, free from bar 24)
    colophon_init(pool_base + POOL_COLO);                  // the colophon page (35,840 B), memory of the ring, cleared after bar 48
    for (u8 i = 72; i < 75; i++) dbg[i] = 0xffff;
    bank_init();
    mix_init(ring, mixmem, mneed);
    music_init();
    u8 plt_ok = plates_alloc();   // M4/M5: lists, marks, shared slow tables (0: did not fit, the parts stay paper)
    dbg[61] = (u16)((u32)ring >> 16); dbg[62] = (u16)(u32)ring;
    dbg[29] = (u16)(arena_chip_free() >> 10);
    dbg[30] = (u16)(arena_slow_free() >> 10);
    sched_report();
    sched_ptr(4, mixmem); sched_ptr(5, pool_base);
    sched_set(font, fbold, planes, plt_ok);

    sys_take();
    load_init(tbuf, stage);
    CIAB_TALO = 0xff; CIAB_TAHI = 0xff; CIAB_CRA = 0x11;
    slug_init(slug, font);
    rb_set_slug(slug);
    rb_frame(0, 0, 0);
    rb_start();
    CUST(DMACON) = 0x8380;                      // master, bitplanes, copper
    *(void (**)(void))(sys_vbr + 0x64) = lev1;  // level 1: the mixer
    *(void (**)(void))(sys_vbr + 0x70) = lev4;  // level 4: sample loops of Paula 2 and 3
    CUST(INTENA) = 0x8004;
    mix_prefill();                              // the first frames of the stream, from the embedded sounds
    dbg[67] = frame_count;
    music_go();                                 // the next vertical blank is song frame 0
    running = 1;

    sched_run(S_FBOLD);                         // every load of the show up to the Rainbow, in the order and at the times of the table in sched.h
    // ---- end of the M6/M7 block
    dbg[21] |= 4;
    load_motor_off();
    dbg[31] = load_retries;
    dbg[21] |= 2;
    rb_set_picture(planes, (const u16 *)plt_tab);        // the Rainbow palettes (rb_pal) were loaded over the Proof's tables, free after bar 36
    idle_last = idleA;
    ready = 1;
    // ---- M6/M7: the colophon page is ring memory, free from bar 48; the blitter clears it
    while (song_frame < 48 * 104 + 20) idleA++;
    colophon_ready(font, fbold);
    // ---- end of the M6/M7 block
    sched_run(S_OUTRO);                          // the outro pads, over the bridge's memory
    load_motor_off();
    for (;;) idleA++;
}
