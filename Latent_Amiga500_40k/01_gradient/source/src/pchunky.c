// The copper-chunky parts: INIT (untrained static), WEIGHTS (the live U and V tables and the loss
// curve) and FINAL (replay of the training, the message, credits).
// Each frame half of the 32 cell rows are rewritten into the copper list (25 Hz full refresh).
#include "parts.h"

static u8 flash, tog;   // tog: which half of the rows to refresh
static void kick_flash(void) {
    if (chan_trig[0] == I_KICK || chan_trig[0] == I_BREAK_A || chan_trig[0] == I_BREAK_B) flash = 6;
    else if (flash) flash--;
}
static u16 grey(u16 v) { if (v > 15) v = 15; return (u16)(v * 0x111); }

// ---- INIT ------------------------------------------------------------------------------
static u8 init_cleared;
void init_enter(void) {
    show(cop_ck);
    *ck_textcol = 0xfb5;
    init_cleared = 0;
}

void init_frame(void) {
    kick_flash();
    if (song_bar >= 2 && !init_cleared) {
        blit_clear(plane[0], PLANE_SIZE);
        text_center(plane[0], 104, "EPOCH 0");
        text_center(plane[0], 120, "THE NETWORK KNOWS NOTHING");
        text_center(plane[0], 136, "NOT EVEN THE MUSIC");
        init_cleared = 1;
    }
    u16 ramp = part_frame >> 3; if (ramp > 10) ramp = 10;
    u16 half = (tog ^= 1) << 4;
    u16 tint = song_bar >= 5 ? (song_bar - 4) * 5 : 0;      // weights start to show colour
    u16 *d = ck_src + half * CK_W;
    for (u16 i = 0; i < 16 * CK_W; i++) {
        u16 r = rand16();
        u16 v = (u16)((r & 15) * ramp / 10 + flash);
        u16 row = half + i / CK_W;
        if (init_cleared && row >= 12 && row <= 17) { *d++ = grey(v >> 2); continue; }   // caption band
        if ((r >> 8) % 20 < tint) *d++ = div_pal[(r >> 4) & 31];
        else *d++ = grey(v);
    }
    chunky_put(ck_cells, ck_src, half, 16);
}

// ---- WEIGHTS ---------------------------------------------------------------------------
#define LABEL_BG 0x112
static u8 hist[CK_W];
static u8 hist_n;

static u16 wcol(s16 w) {
    s16 i = (w >> 8) + 16;
    if (i < 0) i = 0;
    if (i > 31) i = 31;
    return div_pal[i];
}

void weights_enter(void) {
    show(cop_ck);
    *ck_textcol = 0xfff;
    blit_clear(plane[0], PLANE_SIZE);
    text(plane[0], 1, 0, "U[X]   40 X 10   ONE ROW PER COLUMN");
    text(plane[0], 1, 88, "V[Y]   32 X 10   ONE ROW PER LINE");
    text(plane[0], 1, 176, "LOSS   TANH(U[X].V[Y]) VS TARGET");
    for (int i = 0; i < CK_W; i++) hist[i] = 0;
    hist_n = 0;
}

static void hud(u8 *pl, int y, u16 epoch, u16 loss, u32 step) {
    char s[41] = "EPOCH 00   STEP 000000   LOSS 0.0000   ";
    put_dec(s + 6, epoch, 2);
    put_dec(s + 16, step, 6);
    put_dec(s + 32, (u32)loss * 10000 / 4096, 4);
    text(pl, 1, y, s);
}

void weights_frame(void) {
    kick_flash();
    if ((part_frame & 15) == 0) {                          // loss history, one column per 16 frames
        for (int i = 0; i < CK_W - 1; i++) hist[i] = hist[i + 1];
        s16 l = m_loss; if (l > 4095) l = 4095; if (l < 0) l = 0;
        hist[CK_W - 1] = (u8)(l >> 6);                     // 0..63 = 8 cells of 8 levels
    }
    if ((part_frame & 7) == 0) hud(plane[0], 248, m_epoch, (u16)m_loss, m_steps);

    u16 half = tog ^= 1;
    u16 lab = grey(1 + (flash >> 1)) | LABEL_BG;
    for (u16 r = half * 16; r < half * 16 + 16; r++) {
        u16 *d = ck_src + r * CK_W;
        if (r == 0 || r == 11 || r == 22 || r == 31) { for (int x = 0; x < CK_W; x++) d[x] = lab; continue; }
        if (r <= 10) {
            u16 k = r - 1;
            for (int x = 0; x < CK_W; x++) d[x] = x == m_lastx ? 0xfff : wcol(mU[x][k]);
        } else if (r <= 21) {
            u16 k = r - 12;
            for (int x = 0; x < CK_W; x++) {
                int y = x - 4;
                d[x] = (y < 0 || y >= MH) ? 0x001 : y == m_lasty ? 0xfff : wcol(mV[y][k]);
            }
        } else {
            u16 level = (30 - r) * 8;                      // rows 23..30 bottom = 30
            for (int x = 0; x < CK_W; x++) {
                u16 h = hist[x];
                if (h >= level + 8) d[x] = heat_pal[6 + (r < 30 ? (30 - r) * 3 : 0)];   // darker at the base
                else if (h > level) d[x] = heat_pal[10 + (h - level) * 2];
                else d[x] = 0x101;
            }
        }
    }
    chunky_put(ck_cells, ck_src, half * 16, 16);
}

// ---- FINAL -----------------------------------------------------------------------------
#define REPLAY_FRAMES 576
static u16 shown = 0xffff;
static u8 msg_state;

void final_enter(void) {
    show(cop_ck);
    *ck_textcol = 0xfff;
    blit_clear(plane[0], PLANE_SIZE);
    text_center(plane[0], 0, "REPLAY: EVERY EPOCH THIS A500 TRAINED");
    shown = 0xffff; msg_state = 0;
}

static void credits(u8 st) {
    blit_clear(plane[0], PLANE_SIZE);
    switch (st) {                                  // below the logo's rule (cell row 24)
    case 2:
        text_center(plane[0], 216, "GRADIENT");
        text_center(plane[0], 232, "A 40K INTRO FOR THE AMIGA 500");
        break;
    case 3:
        text_center(plane[0], 208, "LATENT IS AN AI DEMOGROUP");
        text_center(plane[0], 224, "CODE, SYNTH AND MUSIC: CLAUDE");
        text_center(plane[0], 240, "DIRECTED BY AZURE");
        break;
    case 4:
        text_center(plane[0], 216, "THE NETWORK IS REAL: 720 WEIGHTS");
        text_center(plane[0], 232, "TRAINED ON THIS A500 AS YOU WATCHED");
        break;
    case 5:
        text_center(plane[0], 224, "HELLO, AMIGA SCENE");
        break;
    }
}

void final_frame(void) {
    kick_flash();
    u16 pf = part_frame;
    u16 n = nsnaps ? nsnaps : 1;
    u16 idx = pf >= REPLAY_FRAMES ? n - 1 : (u16)((u32)pf * n / REPLAY_FRAMES);
    if (idx != shown) {
        shown = idx;
        char s[41] = "EPOCH 00   LOSS 0.0000";
        put_dec(s + 6, snap_epoch[idx], 2);
        put_dec(s + 18, (u32)snap_loss[idx] * 16 * 10000 / 4096, 4);
        if (msg_state == 0) text_center(plane[0], 248, s);
    }
    u8 st = song_bar >= 88 ? 4 + (song_bar >= 90) : song_bar >= 86 ? 3 : song_bar >= 84 ? 2 : pf >= REPLAY_FRAMES ? 1 : 0;
    if (st != msg_state) {
        msg_state = st;
        if (st == 1) {
            blit_clear(plane[0], PLANE_SIZE);
            text_center(plane[0], 224, "WE LEARNED IT ALL FROM YOU");
        } else credits(st);
    }
    // image: replay snapshot, dimmed under the credits, pulsing with the kick
    const u8 *img = snaps + (u32)shown * 1280;
    s16 dim = msg_state >= 2 ? -4 : (s16)flash - 3;
    if (song_bar >= 90) dim -= (song_row & 15) * 2;
    u16 half = tog ^= 1;
    u16 *d = ck_src + half * 16 * CK_W;
    const u8 *s = img + half * 16 * CK_W;
    for (u16 i = 0; i < 16 * CK_W; i++) {
        s16 v = (s16)s[i] + dim;
        if (v < 0) v = 0; if (v > 31) v = 31;
        d[i] = heat_pal[v];
    }
    *ck_textcol = msg_state == 1 ? heat_pal[24 + (flash > 3 ? 7 : flash)] : 0xfff;
    chunky_put(ck_cells, ck_src, half * 16, 16);
}
