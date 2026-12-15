// Gradient: a 40k intro for the Amiga 500 by Latent.
// The A500 renders its own instruments, then trains a small network on screen while the music,
// which starts out "untrained" too, converges with it.
#include "parts.h"

volatile u16 frame_count;
void (*volatile vbl_hook)(void);
static volatile u8 audio_on;

void vbl_interrupt(void) {
    frame_count++;
    if (audio_on) player_frame();
    if (vbl_hook) vbl_hook();
}

#define CIAA_PRA (*(volatile u8 *)0xbfe001)
static int mouse_left(void) { return !(CIAA_PRA & 0x40); }

u8 *plane[NPLANES];
u16 *cop_ck, *ck_cells, *ck_textcol, *cop_a, *cop_b;
u16 ck_src[CK_H * CK_W];
u8 *snaps;
u16 nsnaps;
u8 snap_epoch[64], snap_loss[64];
u16 part_frame;
extern volatile u8 boot_level;

static u16 rng = 0x7357;
u16 rand16(void) { u16 x = rng; x ^= x << 7; x ^= x >> 9; x ^= x << 8; return rng = x; }

extern s16 sine[1024];                // synth.c, Q15
s16 fsin(u16 a) { return sine[a & 1023] >> 1; }

// training: fixed steps per frame from WEIGHTS to FINAL; a snapshot of the output every 64 frames,
// computed one row per frame
#define SNAP_MAX 64
static u16 snap_row, snap_busy, train_frames;
static void train_tick(void) {
    model_train(4);
    train_frames++;
    if (!snap_busy && (train_frames & 63) == 0 && nsnaps < SNAP_MAX) { snap_busy = 1; snap_row = 0; }
    if (snap_busy) {
        model_row(snap_row, snaps + (u32)nsnaps * 1280 + snap_row * 40);
        if (++snap_row == 32) {
            snap_busy = 0;
            snap_epoch[nsnaps] = (u8)m_epoch;
            snap_loss[nsnaps] = (u8)(m_loss >> 4);
            nsnaps++;
        }
    }
}

typedef struct { u16 bar; void (*enter)(void); void (*frame)(void); u8 train; } Part;
static const Part parts[] = {
    { 0, init_enter, init_frame, 0 },
    { 8, weights_enter, weights_frame, 1 },
    { 24, land_enter, land_frame, 1 },
    { 40, embed_enter, embed_frame, 1 },
    { 56, attn_enter, attn_frame, 1 },
    { 68, final_enter, final_frame, 0 },
};
#define NPARTS (sizeof(parts) / sizeof(parts[0]))

int main(void) {
    u32 pool_size = synth_chip_size() + 6 * PLANE_SIZE + 260 * CK_STRIDE * 2 + 2 * 4096 + 4096;
    u32 scratch_size = synth_scratch_size();
    u32 snap_size = SNAP_MAX * 1280UL;
    u8 *chip_pool = sys_alloc(pool_size, MEMF_CHIP | MEMF_CLEAR);
    s16 *scratch = sys_alloc(scratch_size, 0);
    u8 *snapmem = sys_alloc(snap_size, MEMF_CLEAR);
    if (!chip_pool || !scratch || !snapmem) {
        if (chip_pool) sys_free(chip_pool, pool_size);
        if (scratch) sys_free(scratch, scratch_size);
        if (snapmem) sys_free(snapmem, snap_size);
        return 20;
    }
    snaps = snapmem;
    chip_pool_init(chip_pool, pool_size);
    for (int i = 0; i < NPLANES; i++) plane[i] = chip_alloc(PLANE_SIZE);
    cop_a = chip_alloc(4096); cop_b = chip_alloc(4096);
    cop_ck = chip_alloc(260 * CK_STRIDE * 2);
    s8 *samples = chip_alloc(synth_chip_size());

    // chunky list: text plane over copper colour cells
    u16 *p = cop_screen(cop_ck, 1, &plane[0], 0);
    CMOVE(p, COLOR(1), 0xfff); ck_textcol = p - 1;
    p = chunky_build(p, &ck_cells);
    CEND(p);

    sys_take();
    CUST(DMACON) = 0x8000 | 0x0200 | 0x0100 | 0x0080 | 0x0040 | 0x0020;   // DMA: planes, copper, blitter, sprites
    boot_enter();
    vbl_hook = boot_vbl;

    synth_render(samples, scratch);
    model_init();
    boot_level = 11;
    land_prerender();
    boot_level = 12;
    boot_finish();

    player_init();
    vbl_hook = 0;
    CUST(DMACON) = 0x8000 | 0x000f;
    audio_on = 1;

    int cur = -1;
    u16 last = frame_count;
    while (!song_end && !mouse_left()) {
        wait_vbl();
        int want = 0;
        for (int i = 0; i < (int)NPARTS; i++) if (song_bar >= parts[i].bar) want = i;
        if (want != cur) { cur = want; part_frame = 0; parts[cur].enter(); }
        parts[cur].frame();
        u16 now = frame_count, n = now - last; last = now;
        part_frame += n;
        if (parts[cur].train) { if (n > 4) n = 4; while (n--) train_tick(); }
    }

    audio_on = 0;
    sys_restore();
    sys_free(snapmem, snap_size);
    sys_free(scratch, scratch_size);
    sys_free(chip_pool, pool_size);
    return 0;
}
