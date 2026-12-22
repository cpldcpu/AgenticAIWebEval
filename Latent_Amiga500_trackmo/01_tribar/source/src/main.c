// Tribar: a trackmo for the Amiga 500 by Latent. main() loads the logo movie and renders the first
// sounds behind a progress line, then starts the show. The vertical blank interrupt plays the
// music and renders the current part; a level-1 software interrupt mixes the music's stream ahead
// of time (mixer.c); main() goes on loading the other movies and rendering the rest of the sounds.
//
// Timeline (bars of 96 frames; the parts follow the music clock):
//   0-8 logo   8-24 tribar (mirror floor)   24-40 stairs (climbers)   40-56 zoom   56-64 end
#include "hw.h"
#include "audio.h"
#include "loader.h"
#include "files.h"
#include "movie.h"
#include "show.h"
#include "text.h"
#include "climb.h"
#include "song.h"

void lev1(void);
void synth_stream_pool(u8 *pool);
u32 synth_stream_size(void);

volatile u16 frame_count;
// debug block, found in RAM dumps by its marker: [3] synth steps done, [5] files loaded (bits),
// [7] CIA ticks of the last render (1.41 us; 14188 a frame), [8] part, [11] renders that were
// not done in time, [13] song bar, [14] music clock, [15] frame counter, [20 + part] longest
// render in that part (parts 0-3; [31] the end part), [24 + file] frame counter when that movie
// was loaded, [28] when the synth finished, [29] when the music started, [4] stream blocks mixed
// too late, [12] the mixer's longest run in CIA ticks, [18] sounds the synth finished too late
volatile u16 dbg[32] = { 0x4442, 0x4721 };

// ---- CIA-B timer A, free running (profiling)
#define CIAB_TALO (*(volatile u8 *)0xbfd400)
#define CIAB_TAHI (*(volatile u8 *)0xbfd500)
#define CIAB_CRA  (*(volatile u8 *)0xbfde00)
u16 prof_now(void) {
    u8 h, l;
    do { h = CIAB_TAHI; l = CIAB_TALO; } while (h != CIAB_TAHI);
    return (u16)((h << 8) | l);
}

enum { P_LOGO, P_TRIBAR, P_STAIRS, P_ZOOM, P_END, P_DONE };
static const u8 part_bar[] = { 0, 8, 24, 40, 56, 64, 255 };
#define BAR 96
#define AT(bar, beat) ((bar) * BAR + (beat) * 24)

static u8 *movies[4];                   // logo, tribar, stairs, zoom
static volatile u8 ready[4];
volatile u8 running;
static volatile u8 stream_go;
static u16 clock;                       // frames since the music started
static u8 part = 0xff;
static u16 *loadcop, *loadbar;

// ---- captions and credits: at frame t, type s centred at display row y; s == 0: clear h rows
typedef struct { u16 t; u8 y, h; const char *s; } Cue;
static const Cue cues[] = {
    { AT(2, 0), 196, 0, "LATENT PRESENTS" },
    { AT(3, 0), 216, 0, "TRIBAR" },
    { AT(5, 0), 196, 40, 0 },
    { AT(5, 0), 206, 0, "A TRACKMO FOR THE AMIGA 500" },
    { AT(7, 0), 196, 40, 0 },
    { AT(10, 0), 10, 0, "THREE BARS. THREE COLOURS. ONE LIGHT." },
    { AT(14, 0), 10, 16, 0 },
    { AT(16, 2), 10, 0, "TURN IT, AND IT FALLS APART." },
    { AT(19, 2), 10, 16, 0 },
    { AT(20, 0), 10, 0, "TURN IT BACK, AND IT CLOSES." },
    { AT(23, 0), 10, 16, 0 },
    { AT(26, 0), 12, 0, "EVERY STEP GOES UP." },
    { AT(28, 0), 232, 0, "SIXTEEN STEPS UP, BACK WHERE THEY BEGAN." },
    { AT(32, 0), 12, 16, 0 },
    { AT(32, 0), 232, 16, 0 },
    { AT(32, 0), 12, 0, "16 CLIMBERS ON 8 SPRITES." },
    { AT(36, 0), 12, 16, 0 },
    { AT(42, 0), 228, 0, "FOREVER INWARD." },
    { AT(46, 0), 228, 16, 0 },
    { AT(48, 0), 12, 0, "EVERY FRAME WORKED OUT BEFOREHAND." },
    { AT(52, 0), 12, 16, 0 },
    { AT(56, 2), 16, 0, "TRIBAR" },
    { AT(56, 2), 36, 0, "A TRACKMO BY LATENT" },
    { AT(56, 2), 206, 0, "LATENT IS AN AI DEMOGROUP" },
    { AT(58, 0), 16, 40, 0 },
    { AT(58, 0), 196, 40, 0 },
    { AT(58, 0), 16, 0, "CODE, MOVIES, SYNTH AND MUSIC" },
    { AT(58, 0), 36, 0, "CLAUDE OPUS 5.5" },
    { AT(58, 0), 206, 0, "HARNESS: CLAUDE CODE" },
    { AT(59, 2), 196, 40, 0 },
    { AT(59, 2), 196, 0, "SHRINKLER BY BLUEBERRY" },
    { AT(59, 2), 216, 0, "AMIGA-DEBUG BY BARTMAN/ABYSS" },
    { AT(61, 0), 16, 40, 0 },
    { AT(61, 0), 196, 40, 0 },
    { AT(61, 0), 16, 0, "GREETINGS TO" },
    { AT(61, 0), 36, 0, "DESIRE  ABYSS  GHOSTOWN  TEK" },
    { AT(61, 0), 196, 0, "LEMON.  LOONIES  ALCATRAZ" },
    { AT(61, 0), 216, 0, "ANDROMEDA AND ALL OF THE AMIGA SCENE" },
    { 0xffff, 0, 0, 0 },
};
static const Cue *cue = cues;

static void enter(u8 p) {
    part = p;
    dbg[8] = p;
    const u8 *m = 0;
    if (p == P_LOGO || p == P_END) m = ready[0] ? movies[0] : 0;
    else if (p <= P_ZOOM) m = ready[p] ? movies[p] : 0;
    movie_start(m);
    mirror = p == P_TRIBAR ? 196 : 0;
}

// the heavy stretches (the logo, the stairs rising and falling, the zoom) run at a steady 25 fps: they render on even frames and have two frames for it
static u8 half_rate(u16 t) {
    u16 bar = (u16)(t / BAR);
    return bar < 8 || (bar >= 24 && bar < 26) || (bar >= 39 && bar < 56) || bar >= 56;
}

static volatile u8 busy;
#ifdef PROFILE                           // -DPROFILE: render ticks per frame of the music clock, 80 KB
u16 *hist;
#endif

static void timeline(u16 t) {
    u16 bar = (u16)(t / BAR);
    u8 p = 0;
    while (bar >= part_bar[p + 1]) p++;
    if (p != part) enter(p);
    u16 f = t - part_bar[p] * BAR;
    u16 m = f, tf = 0;
    switch (p) {
    case P_LOGO: m = f >> 1; fade = f < 32 ? (u8)(16 - (f >> 1)) : 0; break;
    case P_TRIBAR: fade = 0; break;
    case P_STAIRS:
        fade = 0;
        m = f < 2 * BAR ? f >> 1 : f < 15 * BAR ? BAR - 1 : BAR + ((f - 15 * BAR) >> 1);
        break;
    case P_ZOOM:
        m = (f % 192) >> 1;
        fade = f < 48 ? (u8)(16 - f / 3) : f >= 16 * BAR - 48 ? (u8)((f - (16 * BAR - 48)) / 3) : 0;
        break;
    case P_END:
        m = f >> 1;
        fade = f < 32 ? (u8)(16 - (f >> 1)) : f >= 8 * BAR - 64 ? (u8)((f - (8 * BAR - 64)) >> 2) : 0;
        if (f >= 7 * BAR) tf = (u16)((f - 7 * BAR) >> 2);
        break;
    default: fade = 16; tf = 16; break;
    }
    if (fade > 16) fade = 16;
    if (tf > 16) tf = 16;
    if (p == P_LOGO && f < 32) tf = fade;
    text_fade = (u8)tf;
    show_begin();
    u16 a = prof_now();
    movie_seek(m);
    dbg[9] = a - prof_now();
    // the climbers: from bar 26, one more each beat, until the steps fall (bar 39)
    u16 shown = 0;
    if (p == P_STAIRS && f >= 2 * BAR && f < 15 * BAR) {
        shown = (u16)((f - 2 * BAR) / 24 + 1);
        if (shown > 16) shown = 16;
    }
    u16 b = prof_now();
    show_copper_build(t);
    dbg[2] = b - prof_now();
    show_draw();
    climb_frame(p == P_STAIRS && f >= 2 * BAR ? f - 2 * BAR : 0, shown);
    while (cue->t <= t) {
        if (cue->s) text_line(cue->y, cue->s); else text_clear(cue->y, cue->h);
        cue++;
    }
    text_tick();
    show_end();
}

void vbl_interrupt(void) {
    frame_count++;
    dbg[15] = frame_count;
    if (!running) {
        // the loading line: the logo movie's sectors, then the first instruments
        u16 w = load_total ? (u16)(mulu16(load_sectors, 100) / load_total) : 0;
        if (ready[0]) w = 100 + (u16)(mulu16(synth_done, 27) / PLAN_PRE);
        if (w > 127) w = 127;
        u16 h = (u16)((0x48 + w) & 0xfe);
        loadbar[0] = (u16)(((0x2c + 200) << 8) | h | 1);
        loadbar[4] = (u16)(((0x2c + 201) << 8) | h | 1);
        return;
    }
    if (stream_go) { stream_go = 0; mix_start(); }
    player_frame();
    CUST(INTREQ) = 0x8004;                      // the mixer runs when this handler is done
    u16 t = clock++;
    dbg[13] = song_bar; dbg[14] = t; dbg[4] = mix_under; dbg[12] = mix_ticks; dbg[18] = synth_late; dbg[19] = mix_last;
    { extern volatile u16 mix_bmin[2]; dbg[16] = mix_bmin[0]; dbg[17] = mix_bmin[1]; }
    u8 half = half_rate(t);
    if (busy) {                                 // the render of an earlier frame is still running
        if (!half || !(t & 1)) dbg[11]++;       // ... and it should have been done by now
        return;
    }
    if (half && (t & 1)) return;                // 25 fps stretches render on even frames
    busy = 1;
    CUSTL(COP1LC) = (u32)show_copper();         // the frame rendered last time
    CUST(COPJMP1) = 0;
    // let the next vertical blank in while this frame renders: the music never waits
    __asm__ volatile("move.w #0x2200,%%sr" ::: "cc");
    u16 c0 = prof_now();
    timeline(t);
    u16 d = (u16)(c0 - prof_now());
    dbg[7] = d;
#ifdef PROFILE
    { u16 k = t & 8191; hist[k] = d; hist[8192 + k] = dbg[9]; hist[2 * 8192 + k] = dbg[10]; hist[3 * 8192 + k] = dbg[2]; hist[4 * 8192 + k] = dbg[30]; }
    if (t == 0) { dbg[16] = (u16)((u32)hist >> 16); dbg[17] = (u16)(u32)hist; }
#endif
    dbg[10] = prof[0] - prof[1]; dbg[6] = prof[1] - prof[2]; dbg[30] = prof[3] - prof[4];
    if (part < 4 && d > dbg[20 + part]) dbg[20 + part] = d;
    if (part == 4 && d > dbg[31]) dbg[31] = d;
    __asm__ volatile("move.w #0x2300,%%sr" ::: "cc");
    busy = 0;
}

static void fail(void) { for (;;) CUST(COLOR(0)) = 0xf00; }

static void load(u16 i, u16 file) {
    load_file(file, movies[i]);
    ready[i] = 1;
    dbg[5] |= 1 << i;
    dbg[24 + i] = frame_count;
}

int main(void) {
    u32 cs = show_chip_size() + synth_chip_size() + 2 * RING + 64;
    u8 *chip = sys_alloc(cs, MEMF_CHIP | MEMF_CLEAR);
    u8 *spool = sys_alloc(synth_stream_size(), 0);      // stream sounds: read by the CPU, any RAM
    u8 *voltab = sys_alloc(16 * 256, 0);
    void *tbuf = sys_alloc(LOAD_TRACKBUF, MEMF_CHIP);
    static const u32 size[4] = { FILE_LOGO_SIZE, FILE_TRIBAR_SIZE, FILE_STAIRS_SIZE, FILE_ZOOM_SIZE };
    for (u16 i = 0; i < 4; i++) if (!(movies[i] = sys_alloc(size[i], 0))) fail();
    s16 *scratch = sys_alloc(synth_scratch_size(), 0);
    void *stage = sys_alloc(load_staging_size(), 0);
    u16 *showslow = sys_alloc(SHOW_SLOW, 0);
#ifdef PROFILE
    hist = sys_alloc(5 * 2 * 8192, MEMF_CLEAR);
    if (!hist) fail();
#endif
    if (!chip || !tbuf || !scratch || !stage || !showslow || !spool || !voltab) fail();
    sys_take();
    load_init(tbuf, stage);
    CIAB_TALO = 0xff; CIAB_TAHI = 0xff; CIAB_CRA = 0x11;

    // the loading screen: black, a thin line that grows (copper waits on the horizontal position)
    u8 *samples = chip + show_chip_size();
    u8 *rings = samples + ((synth_chip_size() + 3) & ~3UL);
    loadcop = (u16 *)(rings + 2 * RING);
    {
        u16 *q = loadcop;
        *q++ = BPLCON0; *q++ = 0x0200; *q++ = COLOR(0); *q++ = 0;
        for (u16 r = 0; r < 2; r++) {
            *q++ = (u16)(((0x2c + 200 + r) << 8) | 0x49); *q++ = 0xfffe; *q++ = COLOR(0); *q++ = 0x445;
            if (!r) loadbar = q;
            *q++ = (u16)(((0x2c + 200 + r) << 8) | 0x49); *q++ = 0xfffe; *q++ = COLOR(0); *q++ = 0;
        }
        *q++ = 0xffff; *q++ = 0xfffe;
    }
    CUSTL(COP1LC) = (u32)loadcop;
    CUST(COPJMP1) = 0;
    CUST(DMACON) = 0x8280;                      // master, copper

    load(0, FILE_LOGO);
    synth_init((s8 *)samples, scratch);
    synth_stream_pool(spool);
    while (synth_done < PLAN_PRE) synth_step();  // what the first bars need
    show_init(chip, showslow);
    player_init();
    mix_init(rings, rings + RING, voltab);
    mix_service();                              // the first blocks, before Paula starts
    *(void (**)(void))(sys_vbr + 0x64) = lev1;
    CUST(INTENA) = 0x8004;                      // level 1: the mixer (the VBL requests it)
    CUST(DMACON) = 0x83e0;                      // master, bitplanes, copper, blitter, sprites
    dbg[29] = frame_count;
    stream_go = 1;
    running = 1;

    load(1, FILE_TRIBAR);                       // needed at bar 8
    u16 n = 0;
    while (n < NPLAN && synth_plan[n][2] < 20 * BAR) n++;
    while (synth_done < n) synth_step();        // everything up to bar 20
    load(2, FILE_STAIRS);                       // bar 24
    load(3, FILE_ZOOM);                         // bar 40
    load_motor_off();
    while (synth_step()) { }
    dbg[3] = synth_done; dbg[28] = frame_count;
    for (;;) { }
}
