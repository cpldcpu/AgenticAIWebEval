// Boot: the precalc shown as a training log, typed by the vertical-blank interrupt while the
// main program renders the instruments.
#include "parts.h"

volatile u8 boot_level;               // synth steps done, then 11 model, 12 landscape, 13 ready
static u8 line, col, blink;

typedef struct { u8 req; const char *s; } Line;
static const Line log[] = {
    { 0, "LATENT / AMIGA 500 / GRADIENT" },
    { 0, "68000 AT 7.09 MHZ  512K CHIP  512K SLOW" },
    { 0, "" },
    { 0, "> SYNTHESISE INSTRUMENTS FROM NOTHING" },
    { 1, "  NOISE ...................... OK" },
    { 2, "  KICK, TUNED TO E ........... OK" },
    { 3, "  SNARE ...................... OK" },
    { 4, "  HATS ....................... OK" },
    { 5, "  BREAKBEAT .................. OK" },
    { 6, "  REESE ...................... OK" },
    { 7, "  ACID ....................... OK" },
    { 8, "  PULSE ...................... OK" },
    { 9, "  STAB ....................... OK" },
    { 10, "  PAD ........................ OK" },
    { 11, "> INIT WEIGHTS  U 40X10  V 32X10" },
    { 12, "> RENDER LOSS SURFACE ........ OK" },
    { 12, "> TARGET ..................... ?" },
    { 13, "> EPOCH 0     LOSS 1.0000" },
    { 13, "> TRAIN" },
};
#define NLOG (sizeof(log) / sizeof(log[0]))
#define LOG_Y(i) (24 + (i) * 11)

void boot_enter(void) {
    blit_clear(plane[0], PLANE_SIZE);
    u16 *p = cop_screen(cop_a, 1, &plane[0], 0);
    CMOVE(p, COLOR(0), 0x000); CMOVE(p, COLOR(1), 0xfb5);
    CEND(p);
    show(cop_a);
    line = 0; col = 0; boot_level = 0;
}

static u8 *cur;
void boot_vbl(void) {
    if (cur) for (int r = 0; r < 8; r++) cur[r * ROWB] = 0;
    cur = 0;
    u8 lvl = boot_level > synth_progress ? boot_level : synth_progress;
    for (int n = 0; n < 3 && line < NLOG; n++) {
        if (log[line].req > lvl) break;
        char c = log[line].s[col];
        if (!c) { line++; col = 0; continue; }
        char s[2] = { c, 0 };
        text(plane[0], 1 + col, LOG_Y(line), s);
        col++;
    }
    // block cursor after the text
    blink++;
    if (line < NLOG) {
        cur = plane[0] + LOG_Y(line) * ROWB + 1 + col;
        if (blink & 16) for (int r = 0; r < 8; r++) cur[r * ROWB] = 0x7e;
    }
}

void boot_finish(void) {
    boot_level = 13;
    while (line < NLOG) wait_vbl();
    for (int i = 0; i < 25; i++) wait_vbl();
}
