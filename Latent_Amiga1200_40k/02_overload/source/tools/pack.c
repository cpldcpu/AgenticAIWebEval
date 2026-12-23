// pack.exe out.bin name.raw width ref.raw|- ...: the pictures behind each other, as one stream
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint8_t u8; typedef int8_t s8; typedef uint16_t u16; typedef int16_t s16; typedef uint32_t u32; typedef int32_t s32;
static s32 muls16(s16 a, s16 b) { return (s32)a * b; } static u32 mulu16(u16 a, u16 b) { return (u32)a * b; }
#define PACK
#define FAST
#include "../src/cm.h"
static u8 out[200000]; static u32 op, range = 0xffffffff; static uint64_t low;
static void byte(void) { if (low >> 32) for (u32 i = op; i--;) if (++out[i]) break; low &= 0xffffffff; out[op++] = low >> 24; low = low << 8 & 0xffffffff; }
static void cm_put(int bit, u16 p) { u32 b = (range >> 16) * p; if (bit) range = b; else { low += b; range -= b; } while (range < 1 << 24) { byte(); range <<= 8; } }
int main(int c, char **v) {
    cm.t = malloc(6 << 15); cm.stretch = malloc(8200); cm.sq = malloc(8200); cm_tables(); static u8 a[2][200000]; FILE *f;
    for (int i = 2; i + 1 < c; i += 3) {
        memset(a, 0, sizeof a); int w = atoi(v[i + 1]); f = fopen(v[i], "rb"); int n = fread(a[0] + 1000, 1, 190000, f); fclose(f); const u8 *r = 0; if (v[i + 2][0] != '-') { f = fopen(v[i + 2], "rb"); fread(a[1] + 1000, 1, 190000, f); fclose(f); r = a[1] + 1000; }
        u32 o = op; ndec = 0; cm_code(a[0] + 1000, w, n, r); printf("%s %d px, decisions %d, %u bytes\n", v[i], n, ndec, op - o);
    }
    for (int i = 0; i < 4; i++) byte(); f = fopen(v[1], "wb"); fwrite(out, 1, op, f); fclose(f); printf("total %u\n", op);
}
