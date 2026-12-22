// Packed flat data (proto/lzpack.py): the disk file is loaded raw into a slow-RAM staging buffer and expanded by the CPU (lzdec.asm).
// A disk file holds 1..n streams (a container, see lzpack.py); the staging buffer keeps the last opened file.
#pragma once
#include "hw.h"
void lz_init(u8 *stage);                // main(), before the first load
void lz_open(u16 file);                 // load the disk file into the staging buffer (blocks, like load_file)
u32 lz_part(u8 i, void *dest);          // expand stream i to dest; returns the raw size
u8 *lz_unpack(const u8 *src, u32 srclen, u8 *dst);   // lzdec.asm
