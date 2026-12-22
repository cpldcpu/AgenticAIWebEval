#include "lz.h"
#include "loader.h"

static u8 *stg;
void lz_init(u8 *stage) { stg = stage; }
void lz_open(u16 file) { load_file(file, stg); }
static u32 rd32(const u8 *p) { return ((u32)p[0] << 24) | ((u32)p[1] << 16) | ((u32)p[2] << 8) | p[3]; }
u32 lz_part(u8 i, void *dest) {
    u16 n = (u16)((stg[0] << 8) | stg[1]);
    const u8 *s = stg + 2 + 8 * (u32)n;
    for (u8 k = 0; k < i; k++) s += rd32(stg + 2 + 8 * k);
    u32 pl = rd32(stg + 2 + 8 * i), rl = rd32(stg + 6 + 8 * i);
    lz_unpack(s, pl, dest);
    return rl;
}
