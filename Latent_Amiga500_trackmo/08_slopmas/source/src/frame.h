// What every scene shares: Copper helpers, the window with the thoughts, the snowdrift between scenes, falling snow.
#define TOP 44                          // the show: 208 lines from here, then 48 lines of thoughts
#define SHOW 208
static inline void put(u16 r, u16 v) { *q++ = r; *q++ = v; }
static inline void ptr(u16 r, const void *v) { u32 a = (u32)v; put(r, a >> 16); put(r + 2, a); }
static inline void before(u16 y) { put(((TOP - 1 + y) << 8) | 0xdf, 0xfffe); }     // the end of the line above row y
static void mods(u16 m) { put(BPL1MOD, m); put(BPL2MOD, m); }
static void endlist(void) { put(0xffff, 0xfffe); }
static void jump(const void *list) { ptr(0x084, list); put(0x08a, 0); }             // COP2LC, COPJMP2
static void nosprites(void) { for (u16 i = 0; i < 8; i++) ptr(SPRPT(i), nosprite); }
static void head(u16 con0, u16 mod) {
    put(BPLCON0, con0); put(BPLCON1, 0); put(BPLCON2, 0x24);
    put(DIWSTRT, 0x2c81); put(DIWSTOP, 0x2cc1); put(DDFSTRT, 0x38); put(DDFSTOP, 0xd0); mods(mod);
}
static u16 mix(u16 a, u16 b, u16 k) {   // k 0..16
    u16 n = 16 - k;
    return (((mulu16(a & 0xf0f, n) + mulu16(b & 0xf0f, k)) >> 4) & 0xf0f) | (((mulu16(a & 0x0f0, n) + mulu16(b & 0x0f0, k)) >> 4) & 0x0f0);
}
static void bl_copy(const void *s, void *d, u16 smod, u16 dmod, u16 size) {
    wait_blit();
    CUSTL(BLTCON0) = 0x09f00000; CUSTL(BLTAFWM) = 0xffffffff; CUST(BLTAMOD) = smod; CUST(BLTDMOD) = dmod; CUSTL(BLTAPT) = (u32)s; CUSTL(BLTDPT) = (u32)d; CUST(BLTSIZE) = size;
}

// ---- the end of every list: the thoughts; or first a snowdrift, from any row on
#define PROW 80                         // two planes, row by row
static u16 *drift, *thoughts, *panelcol;
static u8 *panel, *drifts; static s16 split;            // the row where the drift begins; SHOW: none
static void frame_prepare(void) {
    for (u16 i = 0; i < 26 * 40; i++) drifts[i] = ((const u8 *)dune)[i];
    for (u16 i = 26 * 40; i < 208 * 40; i++) drifts[i] = 0xff;
    // a little snow on the window's edge
    for (u16 x = 0; x < 320; x++) {
        s16 h = 3 + ((sn(x * 19) + sn(x * 47 + 300) + sn(x * 7)) >> 14);
        for (s16 y = 0; y < 6; y++) if (y < 1 || y < h) { u8 *p = panel + y * PROW + (x >> 3); p[0] |= 128 >> (x & 7); p[40] |= 128 >> (x & 7); }
    }
    q = drift;
    put(BPLCON0, 0x1200); put(BPLCON1, 0); put(DDFSTRT, 0x38); put(DDFSTOP, 0xd0); mods(0); ptr(BPLPT(0), drifts); put(COLOR(1), 0xfff);
    thoughts = q;
    before(SHOW);
    put(BPLCON0, 0x2200); put(BPLCON1, 0); put(DDFSTRT, 0x38); put(DDFSTOP, 0xd0); mods(40); ptr(BPLPT(0), panel); ptr(BPLPT(1), panel + 40);
    panelcol = q; put(COLOR(0), 0x012); put(COLOR(1), 0x458); put(COLOR(2), 0xba7); put(COLOR(3), 0xffe);
    endlist();
}
// every inline list ends here; `row` is the first row it does not describe
static void finish(void) { if (split < SHOW) { before(split); jump(drift); } else jump(thoughts); }
// a list that is not built anew is cut for the drift: three of its moves become the jump
// It is mended two fields later, when it is no longer shown, or at once if the same list is cut again.
static struct { l32 *at; u32 was[3]; } cuts[2]; static u16 cutnow;
static void mend(u16 k) {
    l32 *p = cuts[k].at;
    if (p) { p[2] = cuts[k].was[2]; p[1] = cuts[k].was[1]; p[0] = cuts[k].was[0]; cuts[k].at = 0; }
}
static void cut(u16 *row0, u16 words) {
    l32 *o = cuts[cutnow ^ 1].at;
    if (o >= (l32 *)row0 && o < (l32 *)(row0 + mulu16(SHOW, words))) mend(cutnow ^ 1);
    if (split >= SHOW) return;
    l32 *p = (l32 *)(row0 + mulu16(split, words) + 2); u32 a = (u32)drift;
    for (u16 i = 0; i < 3; i++) cuts[cutnow].was[i] = p[i];
    cuts[cutnow].at = p; p[0] = 0x00840000 | (a >> 16); p[1] = 0x00860000 | (u16)a; p[2] = 0x008a0000;
}
static s16 ease(s16 t, s16 len) {       // 0..256, smooth
    if (t <= 0) return 0;
    if (t >= len) return 256;
    return (16384 - cs(divs16((s32)t << 9, len))) >> 7;
}
#define DRIFT 26
static void drifting(u16 t, u16 len) {  // fields since the scene began, and its length
    split = SHOW;
    if (t < DRIFT) split = (s16)(ease(t, DRIFT) * 208L >> 8);
    else if (t >= len - DRIFT) split = (s16)(ease(len - t, DRIFT) * 208L >> 8);
}

// ---- the window: a status line and two lines of 38 characters, typed
static void glyph(u16 x, u16 y, u8 c, u16 dim) {
    const u8 *s = font[c - 32]; u8 *d = panel + mulu16(y, PROW) + x;
    for (u16 i = 0; i < 16; i++, d += PROW, s += 2) { if (dim) { d[0] = 0; d[40] = s[1]; } else { d[0] = s[0]; d[40] = s[1]; } }
}
static void tiny(u16 x, const char *s) {
    for (; *s; s++, x++) { u8 *d = panel + 6 * PROW + x; const u8 *g = small[*s - 32]; for (u16 i = 0; i < 10; i++, d += PROW) d[40] = g[i]; }
}
static char *number(char *p, u16 v) {   // from the end
    u16 k = 0;
    do { if (k == 3) *--p = ','; u32 r = v; __asm__("divu.w #10,%0" : "+d"(r)); *--p = '0' + (r >> 16); v = r; k++; } while (v);
    return p;
}
static void think(u16 t) {
    static s16 now_ = -1; static u16 at; static const char *a; static u8 line, x, blank, wait_;
    if (now_ + 1 < NCUE && t >= cues[now_ + 1].t0) { now_++; at = t; a = cues[now_].a; line = x = 0; blank = 1; }
    if (now_ < 0) return;
    u16 age = t - at;
    if (blank) { blank = 0; bl_clear(panel + 6 * PROW, 0, (42 << 6) | 40); return; }
    u16 y = line ? 32 : 17;
    if (*a == ' ' && a[1] >= '1' && a[1] <= '6' && x && a[-1] == ',' && wait_ < 21) { wait_++; return; }
    wait_ = 0;
    if (*a) { glyph(1 + x, y, *a++, 0); x++; if (*a) glyph(1 + x, y, 127, 0); }
    else if (!line && *cues[now_].b) { line = 1; x = 0; a = cues[now_].b; if (t < 400) glyph(39, 17, ' ', 0); }
    else if (!(t & 15)) glyph(1 + x, y, t & 16 ? 127 : ' ', 0);
    if (age > 1 && cues[now_].verb[0] && !(t & 7)) {        // "* Counting... (14s . 2,048 tokens)"
        static char buf[48]; char *p = buf + 47, *e; *p = 0;
        const char *s = " tokens)"; e = p - 8; for (u16 i = 0; i < 8; i++) e[i] = s[i];
        e = number(e, t * 3 + (t >> 2)); *--e = ' '; *--e = '`'; *--e = ' '; *--e = 's'; { u32 v = t; __asm__("divu.w #50,%0" : "+d"(v)); e = number(e, v); }
        *--e = '('; *--e = ' '; *--e = '~';
        const char *v = cues[now_].verb; u16 n = 0; while (v[n]) n++;
        e -= n; for (u16 i = 0; i < n; i++) e[i] = v[i];
        *--e = ' '; *--e = t & 32 ? '^' : ' ';
        tiny(1, e);
    }
}

// ---- snow: each of the eight sprites is used again and again down the screen
#define FLAKES 8
static u8 *snowspr[2]; static u32 snowctl[8][16];
static void snow_prepare(void) {
    static const u16 shp[3][8] = {{0x1000, 0x5400, 0x3800, 0xfe00, 0x3800, 0x5400, 0x1000, 0}, {0, 0x3000, 0x7800, 0x7800, 0x3000, 0, 0, 0}, {0, 0, 0x6000, 0x6000, 0, 0, 0, 0}};
    u16 r = 0x1d7;
    for (u16 i = 0; i < 128; i++) { r = r * 25173 + 13849; snowctl[i >> 4][i & 15] = (u32)(60 + (r >> 9) + ((i & 1) << 5)) << 16; }
    for (u16 b = 0; b < 2; b++) for (u16 c = 0; c < 8; c++) for (u16 f = 0; f < FLAKES; f++) {
        u16 *d = (u16 *)(snowspr[b] + mulu16(c, FLAKES * 32 + 4) + f * 32); const u16 *s = shp[c < 2 ? 0 : c < 5 ? 1 : 2];
        for (u16 y = 0; y < 7; y++) { d[2 + y * 2] = c < 5 ? s[y] : 0; d[3 + y * 2] = c > 2 ? s[y] : 0; }
    }
}
static s16 snowfrom, snowto = SHOW;         // the rows where the last six sprites may have flakes
static void snow(u16 t, s16 limit) {        // limit: how far down it has come
    static const u8 speed[8] = {26, 23, 17, 15, 14, 10, 9, 7};
    for (u16 c = 0; c < 8; c++) {
        u8 *base = snowspr[t & 1] + mulu16(c, FLAKES * 32 + 4); l32 *d = (l32 *)base;
        u32 v = (mulu16(t, speed[c]) + (c * 111)) >> 4; __asm__("divu.w #30,%0" : "+d"(v));    // steps of 30 rows, and the rest
        u16 id = 0u - (u16)v; s16 y = (s16)(v >> 16) - 18, x = 8 + (sn(t * (3 + (c & 3)) + c * 200) >> (c < 3 ? 11 : 12)), yy = y + TOP;
        if (limit > SHOW - 4) limit = SHOW - 4;
        // all flakes of a sprite move alike: one sum gives both control words
        u32 add = ((u32)(((u16)yy << 8) | (x >> 1)) << 16) | (u16)((yy + 7) << 8) | (x & 1); const u32 *k = snowctl[c];
        for (u16 f = 0; f < FLAKES && y <= limit; f++, y += 30, id++, add += 0x1e001e00) {
            if (c < 2) { *d = k[id & 15] + add; d += 8; } else if (y >= snowfrom && y <= snowto) { *d = k[id & 15] + add; d += 8; }
        }
        d[0] = 0;
        ptr(SPRPT(c), base);
    }
    for (u16 i = 17; i < 32; i += 4) { put(COLOR(i), 0xfff); put(COLOR(i + 1), 0x9be); put(COLOR(i + 2), 0xdef); }
}
