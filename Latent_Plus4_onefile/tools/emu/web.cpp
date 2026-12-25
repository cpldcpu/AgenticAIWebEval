// SPDX-License-Identifier: GPL-2.0-or-later (links plus4emu)
// The website's Plus/4: the machine of machine.hpp behind a few C functions. site/plus4/play.js calls them.
#include "machine.hpp"
static Machine *m; static uint32_t rgba[Machine::W * Machine::H], pal[128]; static int rate; static std::vector<uint8_t> disk;
static void on(std::FILE *image) {              // a machine that has just been switched on, maybe with a disk in its 1541
    delete m; m = new Machine(rate); if (image) m->insert(image, {});
    m->power(); for (int i = 0; i < 10; i++) m->frame();
    m->sound.out.clear();
}
extern "C" {
void p4_new(int r) {                            // the machine without a drive, with sound at this rate
    rate = r; on(nullptr);
    for (int i = 0; i < 128; i++) { uint8_t c[3]; Machine::rgb(uint8_t(i), c); pal[i] = 0xFF000000u | uint32_t(c[2]) << 16 | uint32_t(c[1]) << 8 | c[0]; }
}
const char *p4_start(const uint8_t *f, int n) { // a program or a .d64; null, or what is wrong with the file
    if (n < 174848) return m->start(f, size_t(n));
    delete m; m = nullptr;                      // it reads from the old disk
    disk.assign(f, f + n); std::FILE *image = fmemopen(disk.data(), disk.size(), "rb"); if (!image) return "cannot read the disk";
    on(image); auto prg = Machine::firstFile(disk); return m->start(prg.data(), prg.size());
}
int p4_frame() {                                // one frame; returns the number of sound samples, or -1 when the CPU has stopped
    m->sound.out.clear(); m->frame();
    for (int i = 0; i < Machine::W * Machine::H; i++) rgba[i] = pal[m->pic[size_t(i)] & 127];
    return m->jam >= 0 ? -1 : int(m->sound.out.size());
}
const uint32_t *p4_pixels() { return rgba; }
const float *p4_audio() { return m->sound.out.data(); }
void p4_key(int key, int down) { m->setKeyState(key, down != 0); }
}
