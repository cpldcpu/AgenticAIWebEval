// SPDX-License-Identifier: GPL-2.0-or-later (links plus4emu)
// The website's Plus/4: the machine of machine.hpp behind a few C functions. site/plus4/play.js calls them.
#include "machine.hpp"
static Machine *m; static uint32_t rgba[Machine::W * Machine::H], pal[128];
extern "C" {
void p4_new(int rate) {                         // a machine that has just been switched on, with sound at this rate
    delete m; m = new Machine(rate); m->power();
    for (int i = 0; i < 128; i++) { uint8_t c[3]; Machine::rgb(uint8_t(i), c); pal[i] = 0xFF000000u | uint32_t(c[2]) << 16 | uint32_t(c[1]) << 8 | c[0]; }
    for (int i = 0; i < 10; i++) m->frame();
    m->sound.out.clear();
}
const char *p4_start(const uint8_t *f, int n) { return m->start(f, size_t(n)); }        // null, or what is wrong with the file
int p4_frame() {                                // one frame; returns the number of sound samples, or -1 when the CPU has stopped
    m->sound.out.clear(); m->frame();
    for (int i = 0; i < Machine::W * Machine::H; i++) rgba[i] = pal[m->pic[size_t(i)] & 127];
    return m->jam >= 0 ? -1 : int(m->sound.out.size());
}
const uint32_t *p4_pixels() { return rgba; }
const float *p4_audio() { return m->sound.out.data(); }
void p4_key(int key, int down) { m->setKeyState(key, down != 0); }
}
