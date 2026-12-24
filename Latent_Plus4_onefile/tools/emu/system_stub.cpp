// SPDX-License-Identifier: GPL-2.0-or-later
// The few functions of plus4emu's system.cpp and compression code that the TED core refers to. A fixed random seed: runs repeat exactly.
#include "plus4emu.hpp"
#include "system.hpp"
#include "decompm2.hpp"
namespace Plus4Emu {
uint32_t Timer::getRandomSeedFromTime() { return 1; }
int getRandomNumber(int &s) { s = int((int64_t(s) * 48271) % 0x7FFFFFFF); return s; }
void setRandomSeed(int &s, uint32_t v) { s = int(v % 0x7FFFFFFEu) + 1; }
std::string getPlus4EmuHomeDirectory() { return ""; }
#ifdef WIN32
std::FILE *fileOpen(const char *, const char *) { return nullptr; }
#endif
bool checkFileNameExtension(const char *, const char *) { return false; }
#ifdef WIN32
int fileRemove(const char *) { return -1; }
#endif
void compressData(std::vector<uint8_t> &, const uint8_t *, size_t) { throw Exception("not supported"); }
void decompressData(std::vector<uint8_t> &, const uint8_t *, size_t) { throw Exception("not supported"); }
}
