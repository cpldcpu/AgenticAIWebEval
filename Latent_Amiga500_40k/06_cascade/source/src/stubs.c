// Minimal libc memory routines required by gcc -ffreestanding -nostdlib.
#include "hw.h"

void *memset(void *dst, int c, unsigned long n) {
    u8 *d = (u8 *)dst;
    u8 v = (u8)c;
    while (n--) *d++ = v;
    return dst;
}

void *memcpy(void *dst, const void *src, unsigned long n) {
    u8 *d = (u8 *)dst;
    const u8 *s = (const u8 *)src;
    while (n--) *d++ = *s++;
    return dst;
}
