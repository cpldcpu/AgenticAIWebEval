// SPDX-License-Identifier: GPL-2.0-or-later (links plus4emu)
// A stock PAL Commodore Plus/4 on the TED7360 core of plus4emu by Istvan Varga: CPU, 64 KB RAM, TED video and sound, keys.
// No drive, no tape. Used by the capture program (LatentCapP4.cpp) and by the website's player (web.cpp), so both show the same machine.
#pragma once
#include "plus4emu.hpp"
#include "cpu.hpp"
#include "ted.hpp"
#include "system.hpp"
#include "bootrom.h"
#include <algorithm>
#include <cmath>
#include <functional>
#include <vector>

// 221 kHz sound output -> the wanted rate, with a windowed sinc; then the DC part is removed, as the coupling capacitor does
class Resampler {
    static constexpr int TAPS = 96, PHASES = 64;
    std::vector<float> table, ring; double step, pos = TAPS; long count = 0; float x1 = 0, y1 = 0, r;
public:
    std::vector<float> out;
    Resampler(double from, double to) : table(TAPS * (PHASES + 1)), ring(TAPS * 2), step(from / to), r(float(1 - 2 * M_PI * 8 / to)) {
        double fc = std::min(20000.0, to * 0.42) / from;
        for (int p = 0; p <= PHASES; p++) {
            double sum = 0;
            for (int i = 0; i < TAPS; i++) {
                double t = i - TAPS / 2 + 1 - double(p) / PHASES, w = 2 * M_PI * (t + TAPS / 2) / TAPS;
                double s = std::abs(t) < 1e-9 ? 2 * fc : std::sin(2 * M_PI * fc * t) / (M_PI * t);
                double v = s * (0.42 - 0.5 * std::cos(w) + 0.08 * std::cos(2 * w));
                table[p * TAPS + i] = float(v); sum += v;
            }
            for (int i = 0; i < TAPS; i++) table[p * TAPS + i] /= float(sum);
        }
    }
    void put(int16_t v) {
        int k = int(count++ % TAPS); ring[k] = ring[k + TAPS] = v / 32768.0f;       // twice, so that the last TAPS values are always in one piece
        while (pos <= count) {
            double frac = 1 - (count - pos); int p = std::clamp(int(frac * PHASES + 0.5), 0, PHASES);
            const float *h = &table[p * TAPS], *x = &ring[count % TAPS]; float s = 0;
            for (int i = 0; i < TAPS; i++) s += h[i] * x[i];
            y1 = s - x1 + r * y1; x1 = s; out.push_back(y1); pos += step;
        }
    }
};

class Machine : public Plus4::TED7360 {
public:
    static constexpr int CLOCK = 17734475, LINE = 57 * 20, FRAME = LINE * 312;      // input clock, clocks per line and per frame
    static constexpr int W = 384, H = 288, SW = 456;                                // the visible picture; 456 pixels per line
    std::vector<uint8_t> pic = std::vector<uint8_t>(W * H);                         // TED colours: bits 0-3 hue, bits 4-6 luminance
    Resampler sound;
    long jam = -1;                                                                  // address of an opcode that stops the CPU
    std::function<void(int line, int x, uint16_t pc, uint16_t addr, uint8_t value)> onWrite;

    explicit Machine(double rate) : sound(CLOCK / 80.0, rate), raw(SW * 312) {
        setRAMSize(64, 0);
        loadROM(0, 0x4000, 0x4000, bootrom);
        loadROM(0, 0, 0x4000, std::vector<uint8_t>(0x4000, 0).data());
        setBreakOnInvalidOpcode(true);
    }
    void roms(const std::vector<uint8_t> &basic, const std::vector<uint8_t> &kernal) {   // the original ones, for comparisons
        loadROM(0, 0, 0x4000, basic.data()); loadROM(0, 0x4000, 0x4000, kernal.data()); original = true;
    }
    void power() {
        TED7360::reset(true);
        rest = run((256 - 224) * LINE);                                             // from here on, frames change at line 256, below the picture
    }
    uint8_t ram(uint16_t a) const { return readMemoryRaw(0x3F0000u | a); }
    void poke(uint16_t a, uint8_t v) { writeMemoryRaw(0x3F0000u | a, v); }
    uint8_t ted(int n) const { return n == 0x1E ? uint8_t(tedRegisters[n] << 1) : tedRegisters[n]; }
    uint16_t pc() const { return reg_PC; }
    bool ready() const { return original ? ram(0xEF) == 0 && ram(0x2B) == 1 && ram(0x2C) == 0x10 && ram(0x0C00 + 40 * 3) == 0x12 : true; }
    // put a PRG into memory and start it: with our ROM a jump to the SYS address, with the original ones RUN from the keyboard buffer
    const char *start(const uint8_t *f, size_t n) {
        if (n < 16) return "not a program";
        size_t at = f[0] | f[1] << 8, end = at + n - 2;
        if (at != 0x1001) return "the program does not load at $1001";
        if (end > 0xFD00) return "the program runs past $FCFF, into the I/O area";
        size_t p = 6; if (f[p] != 0x9E) return "no SYS line";
        int sys = 0; for (p++; p < n && (f[p] == ' ' || f[p] == '(' || (f[p] >= '0' && f[p] <= '9')); p++) if (f[p] >= '0') sys = sys * 10 + f[p] - '0';
        for (size_t i = 2; i < n; i++) poke(uint16_t(at + i - 2), f[i]);
        for (int z : { 0x2D, 0x2F, 0x31, 0x9D }) { poke(uint16_t(z), uint8_t(end)); poke(uint16_t(z + 1), uint8_t(end >> 8)); }
        if (original) { const uint8_t k[] = { 'R', 'U', 'N', 13 }; for (int i = 0; i < 4; i++) poke(uint16_t(0x527 + i), k[i]); poke(0xEF, 4); }
        else { poke(0x02FE, uint8_t(sys)); poke(0x02FF, uint8_t(sys >> 8)); poke(0x02FD, 0xA5); }
        return nullptr;
    }
    void frame() { rest = run(FRAME + rest); }
    void trace(bool on) {
        if (on == tracing) return;
        tracing = on;
        for (int a = 0xFD00; a < 0xFF40; a++) {
            if (on) { real[a - 0xFD00] = getMemoryWriteCallback(uint16_t(a)); setMemoryWriteCallback(uint16_t(a), &spy); }
            else setMemoryWriteCallback(uint16_t(a), real[a - 0xFD00]);
        }
    }
    static void rgb(uint8_t colour, uint8_t *to) {
        float y, u, v; convertPixelToYUV(colour, false, y, u, v);
        const float c[3] = { y + v / 0.877f, y - u * 0.114f / (0.492f * 0.587f) - v * 0.299f / (0.877f * 0.587f), y + u / 0.492f };
        for (int i = 0; i < 3; i++) to[i] = uint8_t(std::clamp(c[i], 0.0f, 1.0f) * 255 + 0.5f);
    }
protected:
    void playSample(int16_t v) override { sound.put(v); }
    // the beam: like a television, it follows the sync pulses and runs on by itself when one is missing
    void videoOutputCallback(const uint8_t *b, size_t n) override {
        for (size_t i = 0; i < n;) {
            uint8_t fl = b[i++], px[4];
            if (fl & 2) for (int k = 0; k < 4; k++) px[k] = b[i++]; else { px[0] = px[1] = px[2] = px[3] = b[i++]; }
            if ((fl & 0x40) && !(old & 0x40)) { deliver(); by = 0; }
            bool edge = (fl & 0x80) && !(old & 0x80) && !(fl & 0x40);
            if (bx >= SW || (edge && bx > SW - 32)) { bx = 0; by++; } else if (edge && bx < 32) bx = 0;
            old = fl;
            if (by >= 0 && by < 312 && bx < SW) for (int k = 0; k < 4; k++) raw[size_t(by * SW + bx + k)] = (fl & 0x30) ? 0 : px[k];
            bx += 4;
        }
    }
    int32_t breakPoint(uint16_t a) { if (jam < 0) jam = a; return 0; }
    void breakPointCallback(int, uint16_t a, uint8_t) override { breakPoint(a); }
private:
    std::vector<uint8_t> raw; int rest = 0, bx = 0, by = 0; uint8_t old = 0; bool original = false, tracing = false;
    Plus4::M7501MemoryWriteCallback real[0x240] = {};
    static constexpr int X0 = 64, Y0 = 18;                                          // from the sync pulses to the first visible pixel: line 272 of the TED
    void deliver() {
        for (int y = 0; y < H; y++) std::copy_n(&raw[size_t((y + Y0) * SW + X0)], W, &pic[size_t(y * W)]);
    }
    static void PLUS4EMU_REGPARM3 spy(void *u, uint16_t a, uint8_t v) {
        auto &m = static_cast<Machine &>(*reinterpret_cast<TED7360 *>(u));
        if (m.onWrite) m.onWrite(m.getVideoPositionY(), m.getVideoPositionX(), m.reg_PC, a, v);
        m.real[a - 0xFD00](u, a, v);
    }
};
