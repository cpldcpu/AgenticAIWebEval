// SPDX-License-Identifier: GPL-3.0-or-later (links the VirtualC64 core with reSID)
// LatentCap64: deterministic headless capture for Latent's Commodore 64 productions.
// Boots a PAL C64, puts a PRG into memory, types RUN, steps frame by frame on this thread,
// writes chosen frames as PNG, all audio as a 16-bit WAV, and RAM/register dumps.
//
// LatentCap64 --prg demo.prg --out dir/name [--frames N] [--shots a,b,...] [--every N] [--sheet COLS]
//             [--dump a,b,...] [--watch HEXADDR:LEN] [--sidlog] [--motion] [--trace a,b,...] [--boot N] [--sid 6581|8580]
//             [--joy FRAME:udlrf,FRAME:0,...]   joystick in port 2, 0 lets go
//             [--basic F --kernal F --chargen F] [--set KEY=VALUE ...]
// LatentCap64 --d64 disk.d64 --dos F --basic F --kernal F --chargen F --out ...   the disk in drive 8, LOAD"*",8,1 and RUN; needs the original ROMs
// Without ROM files it uses the MEGA65 open ROMs that are built into VirtualC64.

#include "vcconfig.h"
#include "Emulator.h"
#include "C64.h"
#include <cstdio>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <vector>

using namespace vc64;

// the visible picture: 32 pixels of border left and right, lines 16 to 287
static const int X1 = 104, W = 384, Y1 = 16, H = 272;

static uint32_t crcOf(const uint8_t *b, size_t n) {
    static uint32_t t[256]; static bool init = false;
    if (!init) { for (uint32_t i = 0; i < 256; i++) { uint32_t c = i; for (int k = 0; k < 8; k++) c = (c & 1) ? 0xedb88320u ^ (c >> 1) : c >> 1; t[i] = c; } init = true; }
    uint32_t c = 0xffffffffu;
    for (size_t i = 0; i < n; i++) c = t[(c ^ b[i]) & 0xff] ^ (c >> 8);
    return c ^ 0xffffffffu;
}
static void be32(std::vector<uint8_t> &v, uint32_t x) { for (int s = 24; s >= 0; s -= 8) v.push_back(uint8_t(x >> s)); }
static void chunk(std::ofstream &f, const char *type, const std::vector<uint8_t> &d) {
    std::vector<uint8_t> v; be32(v, uint32_t(d.size())); v.insert(v.end(), type, type + 4); v.insert(v.end(), d.begin(), d.end());
    be32(v, crcOf(v.data() + 4, v.size() - 4)); f.write((const char *)v.data(), std::streamsize(v.size()));
}
// minimal PNG writer (stored blocks, no compression): no dependency on zlib
static void writePNG(const std::string &path, int w, int h, const std::vector<uint8_t> &rgb) {
    std::ofstream f(path, std::ios::binary);
    if (!f) throw std::runtime_error("cannot write " + path);
    const uint8_t sig[8] = { 137, 80, 78, 71, 13, 10, 26, 10 }; f.write((const char *)sig, 8);
    std::vector<uint8_t> ih; be32(ih, w); be32(ih, h); ih.insert(ih.end(), { 8, 2, 0, 0, 0 }); chunk(f, "IHDR", ih);
    std::vector<uint8_t> raw;
    for (int y = 0; y < h; y++) { raw.push_back(0); raw.insert(raw.end(), rgb.begin() + y * w * 3, rgb.begin() + (y + 1) * w * 3); }
    std::vector<uint8_t> z = { 0x78, 0x01 }; uint32_t a = 1, b = 0;
    for (uint8_t c : raw) { a = (a + c) % 65521; b = (b + a) % 65521; }
    for (size_t p = 0; p < raw.size(); p += 65535) {
        size_t n = std::min<size_t>(65535, raw.size() - p);
        z.push_back(p + n == raw.size()); z.push_back(n & 255); z.push_back(uint8_t(n >> 8)); z.push_back(~n & 255); z.push_back(uint8_t(~n >> 8));
        z.insert(z.end(), raw.begin() + p, raw.begin() + p + n);
    }
    be32(z, (b << 16) | a); chunk(f, "IDAT", z); chunk(f, "IEND", {});
}
static void writeWAV(const std::string &path, int rate, const std::vector<int16_t> &m) {
    std::ofstream f(path, std::ios::binary);
    auto u32 = [&](uint32_t x) { f.write((const char *)&x, 4); }; auto u16 = [&](uint16_t x) { f.write((const char *)&x, 2); };
    uint32_t n = uint32_t(m.size()) * 2;
    f.write("RIFF", 4); u32(36 + n); f.write("WAVEfmt ", 8); u32(16); u16(1); u16(2); u32(rate); u32(rate * 4); u16(4); u16(16); f.write("data", 4); u32(n);
    f.write((const char *)m.data(), n);
}
static std::vector<uint8_t> readFile(const std::string &p) {
    std::ifstream f(p, std::ios::binary); if (!f) throw std::runtime_error("cannot read " + p);
    return { std::istreambuf_iterator<char>(f), {} };
}
static std::set<long> numbers(const std::string &s) {
    std::set<long> r; for (size_t p = 0; p < s.size();) { size_t q = s.find(',', p); if (q == std::string::npos) q = s.size(); r.insert(std::stol(s.substr(p, q - p))); p = q + 1; } return r;
}

// every write into the I/O area of a traced frame: raster line, cycle, address of the instruction, register, value
struct Tracer { C64 *c; std::ofstream f; };
static void traceWrite(void *ctx, u16 addr, u8 value) {
    auto &t = *static_cast<Tracer *>(ctx); char s[48];
    snprintf(s, sizeof s, "%d,%d,%04X,%04X,%02X\n", int(t.c->scanline), int(t.c->rasterCycle), t.c->cpu.getPC0(), addr, value); t.f << s;
}

int main(int argc, char *argv[]) {
    std::string prg, out, basic, kernal, chargen, d64, dos;
    long frames = 500, every = 0, cols = 0, boot = 0;
    int watchAddr = -1, watchLen = 0; bool sidlog = false, motion = false;
    std::set<long> shots, dumps, traces; std::vector<std::pair<long, std::string>> joys;
    std::vector<std::pair<std::string, std::string>> sets = {
        { "VICII.REVISION", "PAL_8565" }, { "SID.REV", "MOS_8580" }, { "SID.SAMPLING", "RESAMPLE" }, { "SID.POWER_SAVE", "false" },
        { "VICII.POWER_SAVE", "false" }, { "C64.RUN_AHEAD", "0" }, { "AUD.ASR", "false" } };
    try {
        for (int i = 1; i < argc; i++) {
            std::string a = argv[i];
            auto next = [&]() -> std::string { if (i + 1 >= argc) throw std::runtime_error("missing value for " + a); return argv[++i]; };
            if (a == "--prg") prg = next(); else if (a == "--d64") d64 = next(); else if (a == "--dos") dos = next(); else if (a == "--out") out = next();
            else if (a == "--basic") basic = next(); else if (a == "--kernal") kernal = next(); else if (a == "--chargen") chargen = next();
            else if (a == "--frames") frames = std::stol(next()); else if (a == "--every") every = std::stol(next());
            else if (a == "--sheet") cols = std::stol(next()); else if (a == "--boot") boot = std::stol(next());
            else if (a == "--shots") shots = numbers(next()); else if (a == "--dump") dumps = numbers(next()); else if (a == "--trace") traces = numbers(next());
            else if (a == "--joy") { auto v = next() + ","; for (size_t q, z = 0; (q = v.find(',', z)) != std::string::npos; z = q + 1) { auto w = v.substr(z, q - z); auto e = w.find(':'); if (e != std::string::npos) joys.push_back({ std::stol(w.substr(0, e)), w.substr(e + 1) }); } }
            else if (a == "--sidlog") sidlog = true; else if (a == "--motion") motion = true;
            else if (a == "--sid") sets.push_back({ "SID.REV", "MOS_" + next() });
            else if (a == "--watch") { auto v = next(); auto c = v.find(':'); watchAddr = std::stoi(v.substr(0, c), nullptr, 16); watchLen = std::stoi(v.substr(c + 1)); }
            else if (a == "--set") { auto v = next(); auto e = v.find('='); sets.push_back({ v.substr(0, e), v.substr(e + 1) }); }
            else throw std::runtime_error("unknown argument " + a);
        }
        if ((prg.empty() && d64.empty()) || out.empty()) throw std::runtime_error("usage: LatentCap64 --prg P --out PREFIX [options], see the top of LatentCap64.cpp");
        const bool disk = !d64.empty();
        if (disk && (dos.empty() || kernal.empty())) throw std::runtime_error("--d64 needs --dos and the original --basic, --kernal, --chargen");
        auto file = disk ? std::vector<uint8_t>{ 1, 8, 0 } : readFile(prg);
        if (file.size() < 3) throw std::runtime_error("empty PRG");
        size_t load = file[0] | file[1] << 8, len = file.size() - 2;
        if (load + len > 0x10000) throw std::runtime_error("PRG runs past $FFFF");

        static Emulator emu;
        emu.launch(nullptr, nullptr);
        C64 &c64 = emu.latentC64();
        c64.installOpenRoms();
        for (auto &r : { basic, kernal, chargen }) if (!r.empty()) c64.loadRom(fs::path(r));
        if (disk) { emu.set(Opt::DRV_AUTO_CONFIG, true, { 0 }); c64.loadRom(fs::path(dos)); }
        emu.set(Opt::DRV_CONNECT, disk, { 0 }); emu.set(Opt::DRV_CONNECT, false, { 1 });
        for (auto &kv : sets) emu.set(kv.first, kv.second);
        if (disk) for (auto o : { Opt::DRV_INSERT_DELAY, Opt::DRV_EJECT_DELAY, Opt::DRV_SWAP_DELAY }) emu.set(o, 0, { 0 });
        emu.powerOn();                 // stays PAUSED, so the emulator thread computes nothing
        c64.audioPort.setSampleRate(48000.0);
        emu.latentRunHooks();          // unmutes the audio port

        std::vector<int16_t> audio; std::vector<float> l(8192), r(8192);
        std::vector<uint8_t> rgb(W * H * 3); std::vector<std::vector<uint8_t>> tiles; std::vector<long> tileFrames;
        std::ofstream watch, sid, mot; std::vector<Texel> prevPic(size_t(W) * H, 0);
        if (watchAddr >= 0) watch.open(out + "_watch.csv");
        if (sidlog) sid.open(out + "_sid.csv");
        if (motion) { mot.open(out + "_motion.csv"); mot << "frame,changed,colours,border\n"; }
        long started = -1, written = 0, loading = -1; bool inserted = false;

        for (long f = 0; f < frames; f++) {
            for (auto &[at, what] : joys) if (at == f) {                 // joystick in port 2: u d l r f, or 0 to let go
                auto &stick = c64.port2.joystick; stick.trigger(GamePadAction::RELEASE_XY); stick.trigger(GamePadAction::RELEASE_FIRE);
                for (char k : what) if (k != '0') stick.trigger(k == 'u' ? GamePadAction::PULL_UP : k == 'd' ? GamePadAction::PULL_DOWN : k == 'l' ? GamePadAction::PULL_LEFT : k == 'r' ? GamePadAction::PULL_RIGHT : GamePadAction::PRESS_FIRE);
            }
            // BASIC is ready when the cursor blinks: $CC (cursor switch) is 0 and the editor waits for input
            bool ready = boot > 0 ? f == boot : (f > 60 && c64.mem.ram[0xCC] == 0 && c64.mem.ram[0x2B] == 1 && c64.mem.ram[0x2C] == 8);
            if (disk && !inserted && f == 5) { c64.drive8.insertDisk(fs::path(d64), true); inserted = true; }
            if (disk && started < 0) {                                   // LOAD, then RUN when BASIC waits for input again
                auto type = [&](std::initializer_list<uint8_t> k) { int n = 0; for (auto c : k) c64.mem.ram[0x277 + n++] = c; c64.mem.ram[0xC6] = uint8_t(n); };
                if (loading < 0) { if (f > 150 && c64.mem.ram[0xCC] == 0) { type({ 'L', 0xCF, '"', '*', '"', ',', '8', ',', '1', 13 }); loading = f; } }
                else if (f > loading + 60 && c64.mem.ram[0xCC] == 0 && c64.mem.ram[0xC6] == 0) { type({ 'R', 'U', 'N', 13 }); started = f; std::cout << "loaded in " << f - loading << " frames\n"; }
            }
            else if (started < 0 && ready) {
                std::copy(file.begin() + 2, file.end(), c64.mem.ram + load);
                size_t end = load + len;
                for (int z : { 0x2D, 0x2F, 0x31, 0xAE }) { c64.mem.ram[z] = end & 255; c64.mem.ram[z + 1] = uint8_t(end >> 8); }
                const uint8_t keys[] = { 'R', 'U', 'N', 13 };        // the KERNAL's keyboard buffer
                std::copy(keys, keys + 4, c64.mem.ram + 0x277); c64.mem.ram[0xC6] = 4;
                started = f;
            }
            static Tracer tracer; static std::vector<u32> pcs(131072); bool tracing = traces.count(f) > 0; char tn[32]; snprintf(tn, sizeof tn, "_t%05ld", f);
            if (tracing) {
                tracer.c = &c64; tracer.f.open(out + tn + "_io.csv"); tracer.f << "line,cycle,pc,reg,value\n"; std::fill(pcs.begin(), pcs.end(), 0);
                c64.mem.latentCtx = &tracer; c64.mem.latentIO = traceWrite; c64.latentPC = pcs.data();
            }
            try { emu.latentStep(); }
            catch (StateChangeException &) { std::cerr << "CPU stopped (JAM) in frame " << f << " at PC $" << std::hex << c64.cpu.getPC0() << std::dec << "\n"; for (auto *o : { &watch, &sid, &mot }) if (o->is_open()) o->close(); writeWAV(out + ".wav", 48000, audio); std::_Exit(3); }

            if (tracing) {          // cycles per instruction address; "held" = cycles in which the VIC keeps the CPU waiting
                c64.mem.latentIO = nullptr; c64.latentPC = nullptr; tracer.f.close();
                std::ofstream h(out + tn + "_pc.csv"); h << "pc,run,held\n"; char s[40];
                for (int i = 0; i < 65536; i++) if (pcs[i] | pcs[65536 + i]) { snprintf(s, sizeof s, "%04X,%u,%u\n", i, pcs[i], pcs[65536 + i]); h << s; }
            }

            { auto &st = c64.audioPort.stream; isize n = std::min<isize>(st.count(), 8192);
              st.copyStereo(l.data(), r.data(), n);
              auto cv = [](float x) { return int16_t((x < -1 ? -1 : x > 1 ? 1 : x) * 32767); };
              for (isize i = 0; i < n; i++) { audio.push_back(cv(l[i])); audio.push_back(cv(r[i])); } }

            if (watch.is_open()) { watch << f; for (int i = 0; i < watchLen; i++) watch << ',' << int(c64.mem.ram[(watchAddr + i) & 0xffff]); watch << '\n'; }
            if (sid.is_open()) { sid << f; for (int i = 0; i < 25; i++) sid << ',' << int(c64.mem.spypeekIO(uint16_t(0xD400 + i))); sid << '\n'; }
            if (mot.is_open()) {     // changed pixels against the previous frame, colours in the picture, colours in the border area
                const Texel *p = c64.videoPort.getTexture().pixels.ptr; long ch = 0; std::set<Texel> all, brd;
                for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
                    Texel t = p[(y + Y1) * Texture::width + x + X1], &q = prevPic[size_t(y) * W + x];
                    if (t != q) { ch++; q = t; }
                    if (!(x & 3)) { all.insert(t); if (x < 28 || x >= W - 28 || y < 32 || y >= 238) brd.insert(t); } }
                mot << f << ',' << ch << ',' << all.size() << ',' << brd.size() << '\n';
            }
            if (dumps.count(f)) {
                char n[32]; snprintf(n, sizeof n, "_d%05ld", f); std::string b = out + n;
                std::ofstream(b + "_ram.bin", std::ios::binary).write((const char *)c64.mem.ram, 65536);
                std::ofstream(b + "_color.bin", std::ios::binary).write((const char *)c64.mem.colorRam, 1024);
                std::ofstream t(b + "_regs.txt"); char s[64];
                snprintf(s, sizeof s, "frame %ld PC %04X\n", f, c64.cpu.getPC0()); t << s;
                for (int a : { 0xD000, 0xD010, 0xD020, 0xD400, 0xD410, 0xDC00, 0xDD00 }) { snprintf(s, sizeof s, "%04X:", a); t << s; for (int i = 0; i < 16; i++) { snprintf(s, sizeof s, " %02X", c64.mem.spypeekIO(uint16_t(a + i))); t << s; } t << '\n'; }
            }
            if (shots.count(f) || (every > 0 && f % every == 0)) {
                const Texel *p = c64.videoPort.getTexture().pixels.ptr;
                for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
                    Texel t = p[(y + Y1) * Texture::width + x + X1]; uint8_t *o = &rgb[(y * W + x) * 3];
                    o[0] = t & 255; o[1] = (t >> 8) & 255; o[2] = (t >> 16) & 255; }
                if (cols > 0) { tiles.push_back(rgb); tileFrames.push_back(f); }
                else { char n[32]; snprintf(n, sizeof n, "_f%05ld.png", f); writePNG(out + n, W, H, rgb); }
                written++;
            }
        }
        if (!tiles.empty()) {
            int c = int(std::min<size_t>(cols, tiles.size())), rows = int((tiles.size() + c - 1) / c), SW = c * (W + 4) - 4, SH = rows * (H + 4) - 4;
            std::vector<uint8_t> s(size_t(SW) * SH * 3, 0);
            for (size_t i = 0; i < tiles.size(); i++) for (int y = 0; y < H; y++)
                std::copy_n(&tiles[i][y * W * 3], W * 3, &s[(size_t((i / c) * (H + 4) + y) * SW + (i % c) * (W + 4)) * 3]);
            writePNG(out + "_sheet.png", SW, SH, s);
            std::cout << "sheet frames:"; for (long f : tileFrames) std::cout << ' ' << f; std::cout << '\n';
        }
        for (auto *o : { &watch, &sid, &mot }) if (o->is_open()) o->close();      // _Exit below does not flush them
        writeWAV(out + ".wav", 48000, audio);
        std::cout << "frames " << frames << ", RUN at frame " << started << ", shots " << written << ", audio " << audio.size() / 2 << " samples\n";
        if (started < 0) { std::cerr << "BASIC never became ready; use --boot N\n"; std::cout.flush(); std::_Exit(4); }
        std::cout.flush(); std::_Exit(0);          // skip the thread teardown of the core
    } catch (std::exception &e) { std::cerr << "error: " << e.what() << "\n"; std::_Exit(1); }
}
