// SPDX-License-Identifier: MIT
// LatentCapZX: deterministic headless capture for Latent's Spectrum 128 productions, on the core of SpectREM (Mike Daley, MIT).
// LatentCapZX --tap demo.tap --out dir/name [--frames N] [--shots a,b,...] [--every N] [--sheet COLS]
//             [--dump a,b,...] [--watch HEXADDR:LEN] [--aylog] [--motion] [--trace a,b,...] [--profile a,b,...] [--state a,b,...]
//             [--keys FRAME:chars,FRAME:-,...]   hold these keys (a-z 0-9, _ space, ^ enter), - lets go
//             [--joy FRAME:udlrf,FRAME:0,...]    a Kempston joystick
// The machine starts with the ROM's menu; Tape Loader is chosen at frame 150. Blocks are put into memory without waiting for the tape.
// A frame has 311 lines of 228 cycles and begins with the interrupt; the picture area begins at line 63.
#include "machines/zx128k/zx_spectrum_128k.hpp"
#include "core/palette.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
using std::string; using Bytes = std::vector<uint8_t>; using namespace zxspec;

struct Speccy : zx128k::ZXSpectrum128 {
    static constexpr int W = TOTAL_WIDTH, H = TOTAL_HEIGHT;
    Bytes pic = Bytes(size_t(W) * H, 0); std::vector<float> sound;
    std::function<void(int line, int x, const char *what, uint16_t a, uint8_t v, uint16_t pc)> onWrite;
    std::map<uint16_t, uint32_t> profile; bool profiling = false, running = false;
    long bitmap = 0, attrs = 0, switches = 0, idle = 0, romCode = 0, romData = 0; uint16_t pc = 0;
    void power() { init(); tapeInstantLoad_ = true; }
    void insert(const Bytes &t) { loadTAP(t.data(), uint32_t(t.size())); if (tapeBlocks_.empty()) throw std::runtime_error("this is not a .tap file"); tapePlay(); tapeStop(); }
    bool loaded() const { return !tapeBlocks_.empty() && tapeBlockIndex_ >= tapeBlocks_.size(); }
    size_t block() const { return tapeBlockIndex_; } size_t blocks() const { return tapeBlocks_.size(); }
    uint32_t now() const { return z80_->getTStates(); }
    uint8_t coreMemoryRead(uint16_t a) override { if (running && a < 0x4000) romData++; return ZXSpectrum128::coreMemoryRead(a); }
    void coreMemoryWrite(uint16_t a, uint8_t v) override {
        wrote = true; int page = getPagingRegister(), bank = a < 0x4000 ? -1 : a < 0x8000 ? 5 : a < 0xC000 ? 2 : page & 7, o = a & 0x3FFF;
        ZXSpectrum128::coreMemoryWrite(a, v);
        if ((bank == 5 || bank == 7) && o < 6912) { (o < 6144 ? bitmap : attrs)++; if (onWrite && o >= 6144) note(bank == 5 ? "attr5" : "attr7", a, v); }
    }
    void coreIOWrite(uint16_t a, uint8_t v) override {
        wrote = true; int page = getPagingRegister(); ZXSpectrum128::coreIOWrite(a, v);
        if ((a & 0x8002) == 0) { if ((page ^ getPagingRegister()) & 8) switches++; if (onWrite) note("page", a, v); }
        else if ((a & 0xC002) == 0x8000 && onWrite) note("ay", a, v);
        if (!(a & 1) && onWrite) note("border", a, v);
    }
    void frame() {
        const uint32_t F = machineInfo_.tsPerFrame; bitmap = attrs = switches = idle = 0; bool have = false; State old{}; uint32_t oldAt = 0;
        while (now() < F) {
            pc = getPC(); const uint32_t t = now(); const bool halted = z80_->getHalted();
            if (running && pc < 0x4000) romCode++;
            z80_->execute(1, machineInfo_.intLength); const uint32_t d = now() - t;
            if (halted || z80_->getHalted()) idle += d;
            if (profiling) profile[pc] += d;
            // a short loop that comes back with the same registers and wrote nothing is waiting
            if (uint16_t n = getPC(); n < pc && pc - n <= 24 && !z80_->getHalted()) {
                State s = { n, getAF(), getBC(), getDE(), getHL(), getSP(), getIX(), getIY() };
                if (have && !wrote && s == old) idle += now() - oldAt;
                old = s; oldAt = now(); have = true; wrote = false;
            }
            audio_.update(int32_t(d)); ay_.update(int32_t(d));
        }
        z80_->resetTStates(F); z80_->signalInterrupt(); audio_.frameEnd(); ay_.frameEnd();
        display_.updateWithTs(int32_t(F - display_.getCurrentDisplayTs()), getScreenMemory(), borderColor_, frameCounter_); display_.frameReset(); frameCounter_++;
        const int n = std::min(audio_.getSampleCount(), ay_.getSampleCount()); const float *x = audio_.getBuffer(), *y = ay_.getBuffer();
        for (int i = 0; i < n; i++) { const float v = (x[i] + y[i]) * 0.7f; level += (v - level) * 0.0013f; sound.push_back(v - level); }     // the AY only pushes upwards; take out the constant part, below 10 Hz
        audio_.resetBuffer(); ay_.resetBuffer();
        const uint32_t *p = reinterpret_cast<const uint32_t *>(getFramebuffer()); uint32_t last = ~0u; uint8_t c = 0;
        for (size_t i = 0; i < pic.size(); i++) { if (p[i] != last) { last = p[i]; c = uint8_t(std::find(SPECTRUM_COLORS.begin(), SPECTRUM_COLORS.end(), last) - SPECTRUM_COLORS.begin()) & 15; } pic[i] = c; }
    }
    Bytes state() {                                     // for crosscheck.mjs: 20 words, then the eight banks
        uint16_t r[20] = { getAF(), getBC(), getDE(), getHL(), getAltAF(), getAltBC(), getAltDE(), getAltHL(), getIX(), getIY(), getSP(), uint16_t(getI() << 8 | getR()), getPC(),
            getIFF1(), getIFF2(), getIM(), z80_->getHalted(), getBorderColor(), getPagingRegister(), uint16_t(now()) };
        Bytes b(reinterpret_cast<uint8_t *>(r), reinterpret_cast<uint8_t *>(r) + 40); b.insert(b.end(), memoryRam_.begin(), memoryRam_.end()); return b;
    }
    const Bytes ram() const { return memoryRam_; }
private:
    using State = std::array<uint16_t, 8>; bool wrote = false; float level = 0;
    void note(const char *w, uint16_t a, uint8_t v) { onWrite(int(now() / machineInfo_.tsPerLine), int(now() % machineInfo_.tsPerLine), w, a, v, pc); }
};

static uint32_t crcOf(const uint8_t *b, size_t n) {
    static uint32_t t[256]; static bool init = false;
    if (!init) { for (uint32_t i = 0; i < 256; i++) { uint32_t c = i; for (int k = 0; k < 8; k++) c = (c & 1) ? 0xedb88320u ^ (c >> 1) : c >> 1; t[i] = c; } init = true; }
    uint32_t c = 0xffffffffu; for (size_t i = 0; i < n; i++) c = t[(c ^ b[i]) & 0xff] ^ (c >> 8);
    return c ^ 0xffffffffu;
}
static void be32(Bytes &v, uint32_t x) { for (int s = 24; s >= 0; s -= 8) v.push_back(uint8_t(x >> s)); }
static void chunk(std::ofstream &f, const char *type, const Bytes &d) {
    Bytes v; be32(v, uint32_t(d.size())); v.insert(v.end(), type, type + 4); v.insert(v.end(), d.begin(), d.end());
    be32(v, crcOf(v.data() + 4, v.size() - 4)); f.write((const char *)v.data(), std::streamsize(v.size()));
}
// a PNG whose palette index is the colour number, 8 = BRIGHT; stored without compression
static void writePNG(const string &path, int w, int h, const Bytes &px) {
    std::ofstream f(path, std::ios::binary); if (!f) throw std::runtime_error("cannot write " + path);
    const uint8_t sig[8] = { 137, 80, 78, 71, 13, 10, 26, 10 }; f.write((const char *)sig, 8);
    Bytes ih; be32(ih, uint32_t(w)); be32(ih, uint32_t(h)); ih.insert(ih.end(), { 8, 3, 0, 0, 0 }); chunk(f, "IHDR", ih);
    Bytes pal; for (uint32_t c : SPECTRUM_COLORS) pal.insert(pal.end(), { uint8_t(c), uint8_t(c >> 8), uint8_t(c >> 16) }); chunk(f, "PLTE", pal);
    Bytes raw; raw.reserve(size_t(h) * (w + 1));
    for (int y = 0; y < h; y++) { raw.push_back(0); raw.insert(raw.end(), px.begin() + long(y) * w, px.begin() + long(y + 1) * w); }
    Bytes z = { 0x78, 0x01 }; uint32_t a = 1, b = 0; for (uint8_t c : raw) { a = (a + c) % 65521; b = (b + a) % 65521; }
    for (size_t p = 0; p < raw.size(); p += 65535) {
        size_t n = std::min<size_t>(65535, raw.size() - p);
        z.push_back(p + n == raw.size()); z.push_back(n & 255); z.push_back(uint8_t(n >> 8)); z.push_back(~n & 255); z.push_back(uint8_t(~n >> 8));
        z.insert(z.end(), raw.begin() + long(p), raw.begin() + long(p + n));
    }
    be32(z, (b << 16) | a); chunk(f, "IDAT", z); chunk(f, "IEND", {});
}
static void writeWAV(const string &path, int rate, const std::vector<float> &m) {
    std::ofstream f(path, std::ios::binary);
    auto u32 = [&](uint32_t x) { f.write((const char *)&x, 4); }; auto u16 = [&](uint16_t x) { f.write((const char *)&x, 2); };
    uint32_t n = uint32_t(m.size()) * 2;
    f.write("RIFF", 4); u32(36 + n); f.write("WAVEfmt ", 8); u32(16); u16(1); u16(1); u32(uint32_t(rate)); u32(uint32_t(rate) * 2); u16(2); u16(16); f.write("data", 4); u32(n);
    for (float s : m) u16(uint16_t(int16_t(std::lround(std::clamp(s, -1.0f, 1.0f) * 32767))));
}
static Bytes readFile(const string &p) { std::ifstream f(p, std::ios::binary); if (!f) throw std::runtime_error("cannot read " + p); return { std::istreambuf_iterator<char>(f), {} }; }
static void writeFile(const string &p, const Bytes &b) { std::ofstream f(p, std::ios::binary); f.write((const char *)b.data(), std::streamsize(b.size())); }
static std::set<long> numbers(const string &s) { std::set<long> r; for (size_t p = 0; p < s.size();) { size_t q = s.find(',', p); if (q == string::npos) q = s.size(); r.insert(std::stol(s.substr(p, q - p))); p = q + 1; } return r; }
static std::vector<std::pair<long, string>> events(string v) { std::vector<std::pair<long, string>> r; v += ","; for (size_t q, z = 0; (q = v.find(',', z)) != string::npos; z = q + 1) { auto w = v.substr(z, q - z); auto e = w.find(':'); if (e != string::npos) r.push_back({ std::stol(w.substr(0, e)), w.substr(e + 1) }); } return r; }

int main(int argc, char **argv) {
    string tap, out; long frames = 500, every = 0, cols = 0; int watchAddr = -1, watchLen = 0; bool aylog = false, motion = false;
    std::set<long> shots, dumps, traces, profiles, states; std::vector<std::pair<long, string>> joys, keys;
    try {
        for (int i = 1; i < argc; i++) {
            string a = argv[i]; auto next = [&]() -> string { if (i + 1 >= argc) throw std::runtime_error("missing value for " + a); return argv[++i]; };
            if (a == "--tap") tap = next(); else if (a == "--out") out = next(); else if (a == "--frames") frames = std::stol(next()); else if (a == "--every") every = std::stol(next());
            else if (a == "--sheet") cols = std::stol(next()); else if (a == "--shots") shots = numbers(next()); else if (a == "--dump") dumps = numbers(next());
            else if (a == "--trace") traces = numbers(next()); else if (a == "--profile") profiles = numbers(next()); else if (a == "--state") states = numbers(next());
            else if (a == "--joy") joys = events(next()); else if (a == "--keys") keys = events(next());
            else if (a == "--watch") { auto v = next(); auto c = v.find(':'); watchAddr = std::stoi(v.substr(0, c), nullptr, 16); watchLen = std::stoi(v.substr(c + 1)); }
            else if (a == "--aylog") aylog = true; else if (a == "--motion") motion = true; else throw std::runtime_error("unknown argument " + a);
        }
        if (tap.empty() || out.empty()) throw std::runtime_error("usage: LatentCapZX --tap T --out PREFIX [options], see the top of LatentCapZX.cpp");
        const auto file = readFile(tap); static Speccy m; m.power();
        std::ofstream watch, ay, mot, trc; Bytes prev = m.pic; std::vector<Bytes> tiles; std::vector<long> tileFrames; long started = -1, written = 0; char s[128];
        if (watchAddr >= 0) watch.open(out + "_watch.csv");
        if (aylog) { ay.open(out + "_ay.csv"); ay << "frame,R0,R1,R2,R3,R4,R5,R6,R7,R8,R9,R10,R11,R12,R13\n"; }
        if (motion) { mot.open(out + "_motion.csv"); mot << "frame,changed,colours,idle,bitmap_writes,attr_writes,screen_switches\n"; }
        static const char *rows[8] = { "?zxcv", "asdfg", "qwert", "12345", "09876", "poiuy", "^lkjh", "_?mnb" };
        for (long f = 0; f < frames; f++) {
            if (f == 150) { m.insert(file); m.keyDown(6, 0); } else if (f == 156) m.keyUp(6, 0);
            for (auto &[at, what] : joys) if (at == f) { int v = 0; for (char k : what) v |= k == 'r' ? 1 : k == 'l' ? 2 : k == 'd' ? 4 : k == 'u' ? 8 : k == 'f' ? 16 : 0; m.setKempstonJoystick(uint8_t(v)); }
            for (auto &[at, what] : keys) if (at == f) for (int r = 0; r < 8; r++) for (int b = 0; b < 5; b++) if (what.find(rows[r][b]) != string::npos) m.keyDown(r, b); else m.keyUp(r, b);
            if (states.count(f)) { snprintf(s, sizeof s, "_s%05ld.state", f); writeFile(out + s, m.state()); }
            const bool tr = traces.count(f) > 0; m.profiling = profiles.count(f) > 0; m.profile.clear(); m.onWrite = nullptr;
            if (tr) {
                snprintf(s, sizeof s, "_t%05ld.csv", f); trc.open(out + s); trc << "line,cycle,pc,what,address,value\n";
                m.onWrite = [&](int l, int x, const char *w, uint16_t a, uint8_t v, uint16_t pc) { char q[64]; snprintf(q, sizeof q, "%d,%d,%04X,%s,%04X,%02X\n", l, x, pc, w, a, v); trc << q; };
            }
            m.frame();
            if (tr) trc.close();
            if (m.profiling) {
                snprintf(s, sizeof s, "_p%05ld.csv", f); std::ofstream p(out + s); p << "address,cycles\n"; std::vector<std::pair<uint32_t, uint16_t>> v;
                for (auto &[a, t] : m.profile) v.push_back({ t, a }); std::sort(v.rbegin(), v.rend()); for (auto &[t, a] : v) { snprintf(s, sizeof s, "%04X,%u\n", a, t); p << s; }
            }
            if (started < 0 && m.loaded() && m.getPC() >= 0x6000) { started = f; m.running = true; m.romCode = m.romData = 0; std::cout << "RUN at frame " << f << "\n"; }
            if (started < 0 && f > 3000) throw std::runtime_error("the tape was not loaded: stopped at block " + std::to_string(m.block()) + " of " + std::to_string(m.blocks()));
            const bool tile = cols > 0 && shots.count(f);
            if (tile) { tiles.push_back(m.pic); tileFrames.push_back(f); }
            if ((!cols && shots.count(f)) || (every && f % every == 0)) { snprintf(s, sizeof s, "_f%05ld.png", f); writePNG(out + s, Speccy::W, Speccy::H, m.pic); written++; }
            if (dumps.count(f)) {
                snprintf(s, sizeof s, "_d%05ld", f); Bytes r(0x10000); for (int a = 0; a < 0x10000; a++) r[size_t(a)] = a < 0x4000 ? 0 : m.readMemory(uint16_t(a));
                writeFile(out + s + "_ram.bin", r); writeFile(out + s + "_banks.bin", m.ram());
            }
            if (watchAddr >= 0) { watch << f; for (int k = 0; k < watchLen; k++) watch << ',' << int(m.readMemory(uint16_t(watchAddr + k))); watch << '\n'; }
            if (aylog) { ay << f; for (int k = 0; k < 14; k++) ay << ',' << int(m.getAY().getRegister(k)); ay << '\n'; }
            if (motion) {
                long c = 0; bool k[16] = {}; for (size_t i = 0; i < prev.size(); i++) { c += prev[i] != m.pic[i]; k[m.pic[i]] = true; }
                mot << f << ',' << c << ',' << std::count(k, k + 16, true) << ',' << m.idle << ',' << m.bitmap << ',' << m.attrs << ',' << m.switches << '\n'; prev = m.pic;
            }
        }
        if (started < 0) throw std::runtime_error("the program did not start: block " + std::to_string(m.block()) + " of " + std::to_string(m.blocks()));
        if (m.romCode) std::cout << "WARNING: " << m.romCode << " instructions were executed in the ROM after the start\n";
        else if (m.romData) std::cout << "WARNING: " << m.romData << " bytes were read from the ROM after the start\n";
        if (cols && !tiles.empty()) {
            const int g = 4, w = int(cols) * (Speccy::W + g) + g, rows2 = int((long(tiles.size()) + cols - 1) / cols), h = rows2 * (Speccy::H + g) + g; Bytes all(size_t(w) * h, 0);
            for (size_t i = 0; i < tiles.size(); i++) for (int y = 0; y < Speccy::H; y++)
                std::copy_n(&tiles[i][size_t(y) * Speccy::W], Speccy::W, &all[size_t(g + int(i / size_t(cols)) * (Speccy::H + g) + y) * w + g + (long(i) % cols) * (Speccy::W + g)]);
            writePNG(out + "_sheet.png", w, h, all); std::cout << "sheet: frames"; for (long f : tileFrames) std::cout << ' ' << f; std::cout << "\n";
        }
        writeWAV(out + ".wav", 48000, m.sound);
        std::cout << frames << " frames, " << written << " pictures, " << double(m.sound.size()) / 48000.0 << " s of sound\n";
    } catch (std::exception &e) { std::cerr << "LatentCapZX: " << e.what() << "\n"; return 1; }
}
