// SPDX-License-Identifier: GPL-3.0-or-later (links the GPL-3 vAmiga core)
// LatentCap: deterministic headless capture for Latent's Amiga productions.
// Boots an ADF on a configured Amiga, steps frame by frame on this thread,
// writes chosen frames as PNG and all audio as a 16-bit stereo WAV.
//
// latentcap --rom KICK13.ROM --adf demo.adf --frames 1500 --out dir/name
//           [--shots 600,700,...] [--every N] [--set KEY=VALUE ...]

#include "vaconfig.h"
#include "Emulator.h"
#include "Amiga.h"
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <vector>

using namespace vamiga;

// ---- minimal PNG writer (stored deflate blocks, no compression) ----
static uint32_t crcTable[256];
static void crcInit() {
    for (uint32_t n = 0; n < 256; n++) {
        uint32_t c = n;
        for (int k = 0; k < 8; k++) c = (c & 1) ? 0xedb88320u ^ (c >> 1) : c >> 1;
        crcTable[n] = c;
    }
}
static uint32_t crc(const uint8_t *b, size_t n, uint32_t c = 0xffffffffu) {
    for (size_t i = 0; i < n; i++) c = crcTable[(c ^ b[i]) & 0xff] ^ (c >> 8);
    return c;
}
static void be32(std::vector<uint8_t> &v, uint32_t x) {
    v.push_back(x >> 24); v.push_back(x >> 16); v.push_back(x >> 8); v.push_back(x);
}
static void chunk(std::ofstream &f, const char *type, const std::vector<uint8_t> &data) {
    std::vector<uint8_t> v; be32(v, (uint32_t)data.size());
    v.insert(v.end(), type, type + 4);
    v.insert(v.end(), data.begin(), data.end());
    be32(v, crc(v.data() + 4, v.size() - 4) ^ 0xffffffffu);
    f.write((const char *)v.data(), v.size());
}
static void writePNG(const std::string &path, int w, int h, const std::vector<uint8_t> &rgb) {
    std::ofstream f(path, std::ios::binary);
    const uint8_t sig[8] = { 137, 80, 78, 71, 13, 10, 26, 10 };
    f.write((const char *)sig, 8);
    std::vector<uint8_t> ihdr; be32(ihdr, w); be32(ihdr, h);
    ihdr.insert(ihdr.end(), { 8, 2, 0, 0, 0 });
    chunk(f, "IHDR", ihdr);
    std::vector<uint8_t> raw;
    for (int y = 0; y < h; y++) {
        raw.push_back(0);
        raw.insert(raw.end(), rgb.begin() + y * w * 3, rgb.begin() + (y + 1) * w * 3);
    }
    std::vector<uint8_t> z = { 0x78, 0x01 };
    uint32_t a = 1, b = 0;
    for (uint8_t c : raw) { a = (a + c) % 65521; b = (b + a) % 65521; }
    for (size_t p = 0; p < raw.size(); p += 65535) {
        size_t n = std::min<size_t>(65535, raw.size() - p);
        z.push_back(p + n == raw.size() ? 1 : 0);
        z.push_back(n & 0xff); z.push_back(n >> 8);
        z.push_back(~n & 0xff); z.push_back((~n >> 8) & 0xff);
        z.insert(z.end(), raw.begin() + p, raw.begin() + p + n);
    }
    be32(z, (b << 16) | a);
    chunk(f, "IDAT", z);
    chunk(f, "IEND", {});
}

// ---- WAV writer ----
static void writeWAV(const std::string &path, int rate, const std::vector<int16_t> &lr) {
    std::ofstream f(path, std::ios::binary);
    auto u32 = [&](uint32_t x) { f.write((const char *)&x, 4); };
    auto u16 = [&](uint16_t x) { f.write((const char *)&x, 2); };
    uint32_t bytes = (uint32_t)lr.size() * 2;
    f.write("RIFF", 4); u32(36 + bytes); f.write("WAVEfmt ", 8);
    u32(16); u16(1); u16(2); u32(rate); u32(rate * 4); u16(4); u16(16);
    f.write("data", 4); u32(bytes);
    f.write((const char *)lr.data(), bytes);
}

int main(int argc, char *argv[]) {
    std::string rom, ext, adf, df1, out;
    long frames = 500, every = 0, sheetCols = 0;
    std::set<long> shots, dumps;
    struct Poke { long frame; uint32_t addr; std::vector<uint8_t> bytes; };
    std::vector<Poke> pokes;
    struct Swap { long frame; std::string path; };
    std::vector<Swap> swaps;
    std::vector<std::pair<std::string, std::string>> sets = {
        { "AMIGA.VIDEO_FORMAT", "PAL" },
        { "AMIGA.RUN_AHEAD", "0" },
        { "AGNUS.REVISION", "ECS_1MB" },
        { "DENISE.REVISION", "OCS" },
        { "MEM.CHIP_RAM", "512" },
        { "MEM.SLOW_RAM", "512" },
        { "MEM.FAST_RAM", "0" },
        { "HOST.SAMPLE_RATE", "48000" },
        { "AUD.ASR", "0" },
    };
    for (int i = 1; i < argc; i++) {
        std::string a = argv[i];
        auto next = [&]() -> std::string {
            if (i + 1 >= argc) { std::cerr << "missing value for " << a << "\n"; exit(2); }
            return argv[++i];
        };
        if (a == "--rom") rom = next();
        else if (a == "--ext") ext = next();
        else if (a == "--adf") adf = next();
        else if (a == "--df1") df1 = next();
        else if (a == "--swap") {
            // frame:path, e.g. 9000:disk2.adf: eject DF0 and insert another disk at that frame
            std::string v = next(); auto c = v.find(':');
            swaps.push_back({ std::stol(v.substr(0, c)), v.substr(c + 1) });
        }
        else if (a == "--out") out = next();
        else if (a == "--frames") frames = std::stol(next());
        else if (a == "--every") every = std::stol(next());
        else if (a == "--sheet") sheetCols = std::stol(next());
        else if (a == "--shots") {
            std::string s = next(); size_t p = 0;
            while (p < s.size()) {
                size_t q = s.find(',', p); if (q == std::string::npos) q = s.size();
                shots.insert(std::stol(s.substr(p, q - p))); p = q + 1;
            }
        } else if (a == "--dump") {
            std::string s = next(); size_t p = 0;
            while (p < s.size()) {
                size_t q = s.find(',', p); if (q == std::string::npos) q = s.size();
                dumps.insert(std::stol(s.substr(p, q - p))); p = q + 1;
            }
        } else if (a == "--poke") {
            // frame:address:hexbytes, e.g. 3000:C104AE:4E714E714E714E71 (study patches only)
            std::string v = next(); auto c1 = v.find(':'), c2 = v.find(':', c1 + 1);
            Poke pk { std::stol(v.substr(0, c1)), (uint32_t)std::stoul(v.substr(c1 + 1, c2 - c1 - 1), nullptr, 16), {} };
            std::string hx = v.substr(c2 + 1);
            for (size_t k = 0; k + 1 < hx.size(); k += 2) pk.bytes.push_back((uint8_t)std::stoul(hx.substr(k, 2), nullptr, 16));
            pokes.push_back(pk);
        } else if (a == "--set") {
            std::string kv = next(); auto e = kv.find('=');
            sets.push_back({ kv.substr(0, e), kv.substr(e + 1) });
        } else { std::cerr << "unknown argument " << a << "\n"; return 2; }
    }
    if (rom.empty() || adf.empty() || out.empty()) {
        std::cerr << "usage: latentcap --rom R --adf D [--df1 D2] [--swap frame:D] --out prefix [--frames N] [--shots a,b] [--every N] [--set K=V]\n";
        return 2;
    }
    crcInit();

    try {
        Emulator emu;
        emu.launch(nullptr, nullptr);
        for (auto &kv : sets) emu.set(kv.first, kv.second);
        Amiga &amiga = emu.latentAmiga();
        amiga.mem.loadRom(fs::path(rom));
        if (!ext.empty()) amiga.mem.loadExt(fs::path(ext));
        amiga.df[0]->swapDisk(fs::path(adf));
        if (!df1.empty()) {             // a second drive, for multi-disk demos that read disk 2 from DF1
            emu.set("DRIVE.CONNECT", "true", { 1 });
            amiga.df[1]->swapDisk(fs::path(df1));
        }
        emu.powerOn();          // thread state: PAUSED, so it never computes frames itself
        amiga.run();            // component run hooks (audio unmute) without running the thread
        amiga.audioPort.setSampleRate(48000.0);

        const int X1 = 4 * 0x31, X2 = HPIXELS, Y1 = 26, Y2 = VPIXELS - 2;
        const int W = X2 - X1, H = (Y2 - Y1) * 2;
        std::vector<uint8_t> rgb(W * H * 3);
        std::vector<int16_t> audio;
        std::vector<float> l(8192), r(8192);
        long written = 0;
        std::vector<std::vector<uint8_t>> tiles;
        std::vector<long> tileFrames;

        for (long f = 0; f < frames; f++) {
            for (auto &pk : pokes) {
                if (pk.frame != f) continue;
                auto &cfg = amiga.mem.getConfig();
                for (size_t k = 0; k < pk.bytes.size(); k++) {
                    uint32_t ad = pk.addr + (uint32_t)k;
                    if (ad < (uint32_t)cfg.chipSize) amiga.mem.chip[ad] = pk.bytes[k];
                    else if (ad >= 0xC00000 && ad < 0xC00000u + cfg.slowSize) amiga.mem.slow[ad - 0xC00000] = pk.bytes[k];
                    else std::cerr << "poke outside chip/slow RAM\n";
                }
            }
            for (auto &sw : swaps) if (sw.frame == f) amiga.df[0]->swapDisk(fs::path(sw.path));
            emu.latentStep();

            // drain audio produced during this frame
            {
                auto &st = amiga.audioPort.stream;
                utl::AutoMutex lk(st.mutex);
                isize n = st.count();
                if (n > 8192) n = 8192;
                st.copyStereo(l.data(), r.data(), n);
                for (isize i = 0; i < n; i++) {
                    auto cv = [](float x) { x = x < -1 ? -1 : x > 1 ? 1 : x; return (int16_t)(x * 32767); };
                    audio.push_back(cv(l[i])); audio.push_back(cv(r[i]));
                }
            }

            if (dumps.count(f)) {
                char name[64]; snprintf(name, sizeof(name), "_d%05ld", f);
                std::string base = out + name;
                auto &cfg = amiga.mem.getConfig();
                std::ofstream(base + "_chip.bin", std::ios::binary).write((const char *)amiga.mem.chip, cfg.chipSize);
                if (cfg.slowSize) std::ofstream(base + "_slow.bin", std::ios::binary).write((const char *)amiga.mem.slow, cfg.slowSize);
                std::ofstream r(base + "_regs.txt");
                auto &cpu = amiga.cpu;
                char line[256];
                snprintf(line, sizeof(line), "frame %ld\nPC %06X SR %04X USP %08X VBR %08X\n", f, cpu.getPC0(), cpu.getSR(), cpu.getUSP(), cpu.getVBR()); r << line;
                for (int i = 0; i < 8; i++) { snprintf(line, sizeof(line), "D%d %08X  A%d %08X\n", i, cpu.getD(i), i, cpu.getA(i)); r << line; }
                snprintf(line, sizeof(line), "COP1LC %06X COP2LC %06X DMACON %04X\n", amiga.agnus.copper.cacheInfo().cop1lc, amiga.agnus.copper.cacheInfo().cop2lc, amiga.agnus.dmacon); r << line;
                for (int i = 0; i < 6; i++) { snprintf(line, sizeof(line), "BPL%dPT %06X\n", i + 1, amiga.agnus.bplpt[i]); r << line; }
                snprintf(line, sizeof(line), "chip %ld bytes at $000000, slow %ld bytes at $C00000\n", (long)cfg.chipSize, (long)cfg.slowSize); r << line;
            }

            bool want = shots.count(f) || (every > 0 && f % every == 0);
            if (want) {
                Texel *ptr = amiga.denise.pixelEngine.stablePtr() - 4 * HBLANK_MIN;
                for (int y = Y1; y < Y2; y++) {
                    for (int x = X1; x < X2; x++) {
                        const uint8_t *c = (const uint8_t *)(ptr + y * HPIXELS + x);
                        for (int d = 0; d < 2; d++) {
                            uint8_t *o = &rgb[(((y - Y1) * 2 + d) * W + (x - X1)) * 3];
                            o[0] = c[0]; o[1] = c[1]; o[2] = c[2];
                        }
                    }
                }
                if (sheetCols > 0) {
                    // half-size tile: average 2x2 (lores pixel, doubled line)
                    std::vector<uint8_t> t((W / 2) * (H / 2) * 3);
                    for (int y = 0; y < H / 2; y++)
                        for (int x = 0; x < W / 2; x++)
                            for (int c = 0; c < 3; c++)
                                t[(y * (W / 2) + x) * 3 + c] = (rgb[((2 * y) * W + 2 * x) * 3 + c] + rgb[((2 * y) * W + 2 * x + 1) * 3 + c] + 1) / 2;
                    tiles.push_back(t); tileFrames.push_back(f);
                } else {
                    char name[64]; snprintf(name, sizeof(name), "_f%05ld.png", f);
                    writePNG(out + name, W, H, rgb);
                }
                written++;
            }
        }
        if (sheetCols > 0 && !tiles.empty()) {
            const int tw = W / 2, th = H / 2, gap = 2;
            int cols = (int)std::min<size_t>(sheetCols, tiles.size());
            int rows = (int)((tiles.size() + cols - 1) / cols);
            int SW = cols * tw + (cols - 1) * gap, SH = rows * th + (rows - 1) * gap;
            std::vector<uint8_t> sheet(SW * SH * 3, 0);
            for (size_t i = 0; i < tiles.size(); i++) {
                int ox = (int)(i % cols) * (tw + gap), oy = (int)(i / cols) * (th + gap);
                for (int y = 0; y < th; y++)
                    memcpy(&sheet[((oy + y) * SW + ox) * 3], &tiles[i][y * tw * 3], tw * 3);
            }
            writePNG(out + "_sheet.png", SW, SH, sheet);
            std::cout << "sheet frames:";
            for (long f : tileFrames) std::cout << " " << f;
            std::cout << "\n";
        }
        writeWAV(out + ".wav", 48000, audio);
        std::cout << "frames " << frames << ", shots " << written
                  << ", audio samples " << audio.size() / 2
                  << " (" << (double)audio.size() / 2 / frames << " per frame)\n";
        std::cout.flush();
        std::_Exit(0);   // skip thread teardown of the core
    } catch (std::exception &e) {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
