// SPDX-License-Identifier: GPL-2.0-or-later (links plus4emu)
// LatentCapP4: deterministic headless capture for Latent's Commodore Plus/4 productions.
// LatentCapP4 --prg demo.prg --out dir/name [--frames N] [--shots a,b,...] [--every N] [--sheet COLS]
//             [--dump a,b,...] [--watch HEXADDR:LEN] [--tedlog] [--motion] [--trace a,b,...]
//             [--d64 disk.d64 [--dos F]]        a disk in drive 8; without --prg its first file is started; --dos: the drive's original ROM; --1551: that drive, needs --dos
//             [--joy FRAME:udlrf,FRAME:0,...]   joystick 1, 0 lets go
//             [--basic F --kernal F]            the original ROMs instead of our boot ROM
// A frame is 312 lines; its picture is complete when it ends, at line 256.
#include "machine.hpp"
#include <cstdio>
#include <fstream>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
using std::string; using Bytes = std::vector<uint8_t>;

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
// a PNG with the TED's 128 colour numbers as palette indices, stored without compression: tools can read the real colours
static void writePNG(const string &path, int w, int h, const Bytes &px) {
    std::ofstream f(path, std::ios::binary); if (!f) throw std::runtime_error("cannot write " + path);
    const uint8_t sig[8] = { 137, 80, 78, 71, 13, 10, 26, 10 }; f.write((const char *)sig, 8);
    Bytes ih; be32(ih, uint32_t(w)); be32(ih, uint32_t(h)); ih.insert(ih.end(), { 8, 3, 0, 0, 0 }); chunk(f, "IHDR", ih);
    Bytes pal(128 * 3); for (int i = 0; i < 128; i++) Machine::rgb(uint8_t(i), &pal[size_t(i) * 3]); chunk(f, "PLTE", pal);
    Bytes raw; raw.reserve(size_t(h) * (w + 1));
    for (int y = 0; y < h; y++) { raw.push_back(0); for (int x = 0; x < w; x++) raw.push_back(px[size_t(y) * w + x] & 0x7F); }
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
static std::set<long> numbers(const string &s) { std::set<long> r; for (size_t p = 0; p < s.size();) { size_t q = s.find(',', p); if (q == string::npos) q = s.size(); r.insert(std::stol(s.substr(p, q - p))); p = q + 1; } return r; }

int main(int argc, char **argv) {
    string prg, out, basic, kernal, d64, dos; long frames = 500, every = 0, cols = 0; int watchAddr = -1, watchLen = 0; bool is1551 = false, tedlog = false, motion = false;
    std::set<long> shots, dumps, traces; std::vector<std::pair<long, string>> joys;
    try {
        for (int i = 1; i < argc; i++) {
            string a = argv[i]; auto next = [&]() -> string { if (i + 1 >= argc) throw std::runtime_error("missing value for " + a); return argv[++i]; };
            if (a == "--prg") prg = next(); else if (a == "--out") out = next(); else if (a == "--basic") basic = next(); else if (a == "--kernal") kernal = next(); else if (a == "--d64") d64 = next(); else if (a == "--dos") dos = next(); else if (a == "--1551") is1551 = true;
            else if (a == "--frames") frames = std::stol(next()); else if (a == "--every") every = std::stol(next()); else if (a == "--sheet") cols = std::stol(next());
            else if (a == "--shots") shots = numbers(next()); else if (a == "--dump") dumps = numbers(next()); else if (a == "--trace") traces = numbers(next());
            else if (a == "--joy") { auto v = next() + ","; for (size_t q, z = 0; (q = v.find(',', z)) != string::npos; z = q + 1) { auto w = v.substr(z, q - z); auto e = w.find(':'); if (e != string::npos) joys.push_back({ std::stol(w.substr(0, e)), w.substr(e + 1) }); } }
            else if (a == "--watch") { auto v = next(); auto c = v.find(':'); watchAddr = std::stoi(v.substr(0, c), nullptr, 16); watchLen = std::stoi(v.substr(c + 1)); }
            else if (a == "--tedlog") tedlog = true; else if (a == "--motion") motion = true; else throw std::runtime_error("unknown argument " + a);
        }
        if ((prg.empty() && d64.empty()) || out.empty()) throw std::runtime_error("usage: LatentCapP4 --prg P --out PREFIX [options], see the top of LatentCapP4.cpp");
        Bytes file;
        if (!prg.empty()) file = readFile(prg);
        else file = Machine::firstFile(readFile(d64));
        static Machine m(48000);
        if (basic.empty() != kernal.empty()) throw std::runtime_error("--basic and --kernal go together");
        if (!basic.empty()) { auto b = readFile(basic), k = readFile(kernal); if (b.size() != 0x4000 || k.size() != 0x4000) throw std::runtime_error("a ROM file is not 16 KB"); m.roms(b, k); }
        if (!d64.empty()) { auto f = std::fopen(d64.c_str(), "rb"); if (!f) throw std::runtime_error("cannot read " + d64); m.insert(f, dos.empty() ? Bytes() : readFile(dos), is1551); }
        m.power();
        std::ofstream watch, ted, mot, trc; Bytes prev = m.pic; std::vector<Bytes> tiles; std::vector<long> tileFrames; long started = -1, written = 0;
        if (watchAddr >= 0) watch.open(out + "_watch.csv");
        if (tedlog) { ted.open(out + "_ted.csv"); ted << "frame,FF0E,FF0F,FF10,FF11,FF12\n"; }
        if (motion) { mot.open(out + "_motion.csv"); mot << "frame,changed,colours\n"; }
        char s[96];
        for (long f = 0; f < frames; f++) {
            for (auto &[at, what] : joys) if (at == f) {
                for (int k : { 80, 81, 82, 83, 86 }) m.setKeyState(k, false);
                for (char k : what) if (k != '0') m.setKeyState(k == 'u' ? 80 : k == 'd' ? 81 : k == 'l' ? 82 : k == 'r' ? 83 : 86, true);
            }
            if (!d64.empty() && !kernal.empty() && prg.empty()) {                     // everything original: load and run as a user would
                static const string typed = "LOAD\"*\",8,1\r"; static size_t at = 0; static long quiet = 0;
                if (started < 0 && f >= 100 && m.ram(0xEF) == 0) {
                    if (at < typed.size()) { m.poke(0x527, uint8_t(typed[at++])); m.poke(0xEF, 1); quiet = 0; }
                    else if ((quiet = m.lamp() ? 0 : quiet + 1) > 150) { const char *r = "RUN\r"; for (int i = 0; i < 4; i++) m.poke(uint16_t(0x527 + i), uint8_t(r[i])); m.poke(0xEF, 4); started = f; std::cout << "RUN at frame " << f << "\n"; }
                }
            }
            else if (started < 0 && f >= 10 && m.ready()) { if (auto e = m.start(file.data(), file.size())) throw std::runtime_error(e); started = f; std::cout << "RUN at frame " << f << "\n"; }
            bool tr = traces.count(f) > 0; m.trace(tr);
            if (tr) {
                snprintf(s, sizeof s, "_t%05ld.csv", f); trc.open(out + s); trc << "line,x,next_pc,register,value\n";
                m.onWrite = [&](int l, int x, uint16_t pc, uint16_t a, uint8_t v) { snprintf(s, sizeof s, "%d,%d,%04X,%04X,%02X\n", l, x, pc, a, v); trc << s; };
            }
            m.frame();
            if (tr) trc.close();
            if (m.jam >= 0) { snprintf(s, sizeof s, "the CPU stopped at an illegal opcode, frame %ld, address $%04lX", f, m.jam); throw std::runtime_error(s); }
            bool tile = cols > 0 && shots.count(f);
            if (tile) { tiles.push_back(m.pic); tileFrames.push_back(f); }
            if ((!cols && shots.count(f)) || (every && f % every == 0)) { snprintf(s, sizeof s, "_f%05ld.png", f); writePNG(out + s, Machine::W, Machine::H, m.pic); written++; }
            if (dumps.count(f)) {
                snprintf(s, sizeof s, "_d%05ld", f); std::ofstream d(out + s + "_ram.bin", std::ios::binary), t(out + s + "_ted.bin", std::ios::binary);
                for (int a = 0; a < 0x10000; a++) d.put(char(m.ram(uint16_t(a)))); for (int a = 0; a < 32; a++) t.put(char(m.ted(a)));
                if (!d64.empty()) { std::ofstream v(out + s + "_drive.bin", std::ios::binary); for (int a = 0; a < 0x800; a++) v.put(char(m.driveRam(uint16_t(a)))); std::cout << "drive at frame " << f << ": track " << m.track() << ", PC $" << std::hex << m.drivePC() << std::dec << "\n"; }
            }
            if (watchAddr >= 0) { watch << f; for (int k = 0; k < watchLen; k++) watch << ',' << int(m.ram(uint16_t(watchAddr + k))); watch << '\n'; }
            if (tedlog) { ted << f; for (int k = 0x0E; k <= 0x12; k++) ted << ',' << int(m.ted(k)); ted << '\n'; }
            if (motion) { long c = 0; std::set<uint8_t> k(m.pic.begin(), m.pic.end()); for (size_t i = 0; i < prev.size(); i++) c += prev[i] != m.pic[i]; mot << f << ',' << c << ',' << k.size() << '\n'; prev = m.pic; }
        }
        if (started < 0) throw std::runtime_error("BASIC never became ready");
        if (cols && !tiles.empty()) {
            const int g = 4, w = int(cols) * (Machine::W + g) + g, rows = int((long(tiles.size()) + cols - 1) / cols), h = rows * (Machine::H + g) + g; Bytes all(size_t(w) * h, 0);
            for (size_t i = 0; i < tiles.size(); i++) for (int y = 0; y < Machine::H; y++)
                std::copy_n(&tiles[i][size_t(y) * Machine::W], Machine::W, &all[size_t(g + int(i / size_t(cols)) * (Machine::H + g) + y) * w + g + (long(i) % cols) * (Machine::W + g)]);
            writePNG(out + "_sheet.png", w, h, all); std::cout << "sheet: frames"; for (long f : tileFrames) std::cout << ' ' << f; std::cout << "\n";
        }
        writeWAV(out + ".wav", 48000, m.sound.out);
        std::cout << frames << " frames, " << written << " pictures, " << m.sound.out.size() / 48000.0 << " s of sound\n";
    } catch (std::exception &e) { std::cerr << "LatentCapP4: " << e.what() << "\n"; return 1; }
}
