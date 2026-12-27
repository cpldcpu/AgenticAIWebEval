// A crystal ball in front of a HAM painting, where a pixel is only a change of its left neighbour. The ball is drawn with the 16
// fixed colours; behind its right edge three pixels put red, green and blue back to what the painting has there.
static u8 *ballbuf[2], *ballcut;
static l32 bits[15][16], codes[64], puts[16][16];
static u16 mix(u16 r, u16 g, u16 b) { u16 c = 0; for (u16 i = 0; i < 4; i++) c |= ((b >> i & 1) << 2 | (r >> i & 1) << 1 | (g >> i & 1)) << (2 + 3 * i); return c; }
static u16 roomshown, was[2];            // the picture on show, and which ball each buffer still has

static void room_init(void) {
    static const u8 at[8] = {0, 1, 2, 3, 4, 5, 6, 7};
    for (u16 x = 0; x < 8; x++) for (u16 v = 0; v < 16; v++) { u32 r = 0; for (u16 p = 0; p < 4; p++) if (v >> p & 1) r |= 0x80000000UL >> (p * 8 + at[x]); bits[x][v] = r; }
    for (u16 x = 0; x < 7; x++) for (u16 v = 0; v < 16; v++) bits[8 + x][v] = bits[x][v] | bits[x + 1][v];      // two pixels in one go
    for (u16 v = 0; v < 16; v++) {
        u16 c = roomcol[v]; codes[v] = mix(c >> 8, c >> 4, c);
        codes[16 + v] = (u32)mix(15, 15, 0) << 16 | mix(0, 0, v); codes[32 + v] = (u32)mix(0, 15, 15) << 16 | mix(v, 0, 0); codes[48 + v] = (u32)mix(15, 0, 15) << 16 | mix(0, v, 0);
        for (u16 i = 0; i < 8; i++) puts[v][i] = (u32)i << 29 >> v;
        puts[v][8] = ~(7UL << 29 >> v);
    }
    for (u16 y = 0; y < 64; y++) for (u16 p = 0; p < 6; p++) for (u16 i = 0; i < 8; i++) ballcut[y * 48 + p * 8 + i] = ballmask[y * 8 + i];
}
static u16 word_of(u16 k) { u16 w = ballx[k] >> 4; return w > 14 ? 14 : w; }
static void copy_back(u8 *to, u16 y, u16 rows, u16 w, u16 n) {      // n words of some lines of the clean painting
    u16 at = mulu16(y, 240) + w * 2;
    wait_blit(); CUSTL(BLTCON0) = 0x09f00000; CUSTL(BLTAFWM) = 0xffffffff; CUST(BLTAMOD) = 40 - n * 2; CUST(BLTDMOD) = 40 - n * 2;
    CUSTL(BLTAPT) = (u32)(roompic + at); CUSTL(BLTDPT) = (u32)(to + at); CUST(BLTSIZE) = (rows * 6) << 6 | n;
}
// The ball, and around it the clean painting, in one go; then what the ball of two pictures ago left outside
static void move_ball(u8 *to, u16 k, const u8 *ball) {
    u16 x = ballx[k], y = bally[k], w = x >> 4, s = (x & 15) << 12, at = mulu16(y, 240) + w * 2;
    wait_blit(); CUST(BLTCON0) = 0x0fca | s; CUST(BLTCON1) = s; CUSTL(BLTAFWM) = 0xffff0000; CUST(BLTAMOD) = -2; CUST(BLTBMOD) = -2; CUST(BLTCMOD) = 30; CUST(BLTDMOD) = 30;
    CUSTL(BLTAPT) = (u32)ballcut; CUSTL(BLTBPT) = (u32)ball; CUSTL(BLTCPT) = (u32)(roompic + at); CUSTL(BLTDPT) = (u32)(to + at); CUST(BLTSIZE) = 384 << 6 | 5;
}
static void clean_up(u8 *to, u16 old, u16 k) {
    u16 y = bally[k], w = ballx[k] >> 4, y0 = bally[old], w0 = word_of(old);
    if (y0 < y) copy_back(to, y0, y - y0, w0, 6); else if (y0 > y) copy_back(to, y + 64, y0 - y, w0, 6);
    if (w0 < w) copy_back(to, y0, 64, w0, w - w0);
    if (w0 + 6 > w + 5) copy_back(to, y0, 64, w + 5, w0 + 6 - (w + 5));
}
// The glass shows what is right behind it: only the lines that the ball can reach are kept, the others go where nothing is needed yet
static u8 *map_line(u16 y) { return y < MAPTOP || y >= MAPTOP + MAPROWS * 2 ? ring + 8192 : map[y & 1] + mulu16((y - MAPTOP) >> 1, 320); }
typedef void Draw(const u8 *even, const u8 *odd, u8 *planes, const u32 *bits);
static void ball_part(Draw *draw, u16 k, u16 b) {
    u16 y = bally[k] + 32 - MAPTOP, x = ballx[k] + 32;                       // the lines an even way from y, and those an odd way
    draw(map[y & 1] + mulu16(y >> 1, 320) + x, map[~y & 1] + mulu16((y >> 1) + (y & 1), 320) + x, ballbuf[b], &bits[0][0]);
}
static void room_scene(u16 f) {                 // two fields a picture
    static const u16 lid[24] = {32, 34, 38, 44, 51, 59, 68, 76, 84, 91, 98, 104, 109, 113, 117, 120, 122, 124, 125, 126, 127, 127, 128, 128};
    u16 k = f >> 1, n = (T_CRED - T_ROOM) / 2; u8 *back = poolA + (k & 1 ? 61440 : 0);
    if (!f) { was[0] = was[1] = 0; roomshown = 1; }
    if (k >= n) k = n - 1;
    // The ball of the next picture is drawn during this one, in two parts
    u16 x = ballx[k], y = bally[k], c = now(), m = k + 1, show = k & 1;
    if (m >= n) m = n - 1;
    if (!(f & 1)) {
        move_ball(back, k, ballbuf[show]); ball_part(ball_draw0, m, show ^ 1);
        c -= now(); if (dbg[112] < c) dbg[112] = c;
    } else {
        clean_up(back, was[k & 1], k); was[k & 1] = k; wait_blit();
        repair(back + mulu16(y, 240), rgb + mulu16(y, 320), ballend, (const u32 *)puts, x); roomshown = k & 1;
        ball_part(ball_draw1, m, show ^ 1);
        c -= now(); if (dbg[113] < c) dbg[113] = c;
    }
    // the picture opens like an eye, around the ball, and closes again
    u16 h, end = T_CRED - T_ROOM;
    if (f < 8) h = 32; else if (f < 56) h = lid[(f - 8) >> 1]; else if (f >= end - 60 && f < end - 12) h = lid[(end - 13 - f) >> 1]; else h = 128;
    if (f >= end - 12) h = (end - f) * 32 / 12 + 1;
    const u8 *a = poolA + (roomshown ? 61440 : 0) + mulu16(128 - h, 240);
    for (u16 i = 0; i < 6; i++, a += 40) ptr(BPLPT(i), a);
    put(DIWSTRT, (172 - h) << 8 | 0x81); put(DIWSTOP, ((172 + h) & 255) << 8 | 0xc1); put(DDFSTRT, 0x38); put(DDFSTOP, 0xd0); put(BPL1MOD, 200); put(BPL2MOD, 200);
    for (u16 i = 0; i < 16; i++) put(COLOR(i), roomcol[i]);
    put(BPLCON0, 0x6a00); endlist();
}
