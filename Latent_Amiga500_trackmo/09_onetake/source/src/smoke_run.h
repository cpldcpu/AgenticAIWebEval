// Smoke, simulated on another computer: 25 pictures a second straight from the disk. A picture is a list of new 8 x 8 tiles.
#define SRING (88L * 512)                       // eight tracks
#define SPARE 1024                              // the ring's start again behind its end: a picture may cross it
static volatile u32 loaded, eaten, sbase;       // bytes since the start of the stream; where it starts in the ring
static u8 *screen[2];
static u16 spos, sdone;

static void smoke_prepare(void) {
    screen[0] = poolB; screen[1] = poolB + 28672; colours = (u16 *)(poolB + 57344);
    for (l32 *d = (l32 *)poolB, *e = (l32 *)(poolB + 57344); d < e; ) *d++ = 0;
    u16 *c = colours; const u16 *l = light;
    *c++ = COLOR(0); *c++ = 0;
    for (u16 y = 0; y < 256; y++) {
        u16 v = 43 + y; *c++ = (v & 255) << 8 | 0xdf; *c++ = 0xfffe; l++;
        for (u16 i = 1; i < 16; i++) { *c++ = COLOR(i); *c++ = *l++; }
    }
    *c++ = 0xffff; *c++ = 0xfffe;
    spos = (u16)load_first(FILE_STREAM) % 88; sbase = mulu16(spos, 512); sdone = 0; loaded = eaten = 0;
}
static u16 smoke_load(u16 wait) {               // one more track into the ring; 0: all there, or full and not asked to wait
    u16 total = (FILE_STREAM_SIZE + 511) >> 9, n = 11 - spos % 11;
    if (sdone == total) return 0;
    if (n > total - sdone) n = total - sdone;
    while (loaded + mulu16(n, 512) - eaten > SRING) if (!wait) return 0;
    load_part(FILE_STREAM, sdone, n, ring + mulu16(spos, 512));
    if (!spos) copy_longs(ring, ring + SRING, SPARE / 4);
    spos += n; if (spos == 88) spos = 0;
    sdone += n; loaded += mulu16(n, 512);
    return 1;
}
static void smoke_scene(u16 f) {                // even fields: the first half of a picture, odd ones: the rest
    static const u8 *s, *s0; static u16 split, shown, k, skip;
    if (!f) { shown = 0; k = 0; }
    u8 *back = screen[k & 1];
    if (k < PICTURES) {
        if (!(f & 1)) {
            u32 left = loaded - eaten; skip = left < SPARE && loaded < FILE_STREAM_SIZE;
            if (skip) dbg[106]++;               // the disk was too slow
            else {
                if (loaded < FILE_STREAM_SIZE && left < dbg[107]) dbg[107] = left;
                u32 at = sbase + eaten; while (at >= SRING) at -= SRING;
                s0 = ring + at; split = *(const u16 *)s0;
                s = tiles_draw(s0 + 2, back, tiles, split);
            }
        } else if (!skip) { s = tiles_draw(s, back + mulu16(split, 896), tiles, 32 - split); eaten += s - s0; shown = k & 1; k++; }
    }
    const u8 *a = screen[shown];
    for (u16 i = 0; i < 4; i++, a += 28) ptr(BPLPT(i), a);
    put(DIWSTRT, 0x2cb1); put(DIWSTOP, 0x2c91); put(DDFSTRT, 0x50); put(DDFSTOP, 0xb8); put(BPL1MOD, 84); put(BPL2MOD, 84); put(BPLCON0, 0x4200);
    body(colours);
}
