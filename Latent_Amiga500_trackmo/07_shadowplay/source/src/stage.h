// The two-world stage. Planes 1 and 3: the bright picture. Plane 5: the shadow's outline. Planes 2 and 4:
// the night, scrolled on its own. The palette shows one world or the other: nothing is ever copied.
#define DAYSIZE 26624L
#define ROW 144L                        // bytes in a row of the city
#define CITYH 134
#define FARH 78
#define SPARE 60                        // empty rows above the city, for the water
#define WATER 196
#define LINE 36                         // copper words a raster line
#define MASKROW 48
static const u8 *day;
static u8 *day0, *mask[2], *n0[2], *n1, *near0, *farp, *star, *sprman[2], *men, *pool[2];
static u16 *body2[2], *first[2];
static const u8 *shp;
static u8 box[2][8] __attribute__((aligned(4))), front, back, phase, phases; static u16 full[2];
static const u16 *more;                 // how many pieces each further field draws
static u16 wset;                        // which night: 0 the city, 1 the sea at noon, 2 the city before dawn
static u16 rowmul[194], drummul[280];
static s16 oldsplit[2] = {-1, -1};
static u8 manwas[2] = {255, 255};
static const u8 DAYREG[4] = {0, 1, 4, 5}, COPY[4] = {0, 2, 8, 10}, NCOPY[4] = {0, 1, 4, 5};

static inline u16 nightcol(u16 y) { return y & 3 ? sky[wset][y] : farcol[wset][y]; }
// a line of both copper lists: wait for the end of the one before, border black, delay, four night colours (or two
// pointers), eight day colours, colour 0 back at the left edge, modulo
static void stage_day(const u8 *pic) {          // the bright picture's part
    const w16 *s = (const w16 *)(pic + 24576); u16 zero = s[0];
    for (u16 b = 0; b < 2; b++) {
        u16 *d = first[b];
        for (u16 i = 0; i < 4; i++) for (u16 k = 0; k < 4; k++) if (i + k) { *d++ = COLOR(DAYREG[k] + COPY[i]); *d++ = s[k]; }
    }
    s += 4;
    u16 *c = body2[0] + 14, off = body2[1] - body2[0];
    for (u16 y = 0; y < 256; y++, c += LINE) {
        u16 *d = c, *e = c + off;
        for (u16 j = 0; j < 2; j++) {
            if (!y) { for (u16 i = 0; i < 4; i++) { *d++ = 0x1fe; d++; *e++ = 0x1fe; e++; } continue; }
            u16 g = DAYREG[*s++], v = *s++;
            if (!g) zero = v;
            for (u16 i = 0; i < 4; i++) { u16 r = g + COPY[i] ? COLOR(g + COPY[i]) : 0x1fe; *d++ = r; *d++ = v; *e++ = r; *e++ = v; }
        }
        d[3] = zero; e[3] = zero;
    }
    day = pic;
}
static void stage_night(void) {                 // the rest; the stage must be dark
    for (u16 b = 0; b < 2; b++) {
        u16 *d = first[b] + 30;
        for (u16 i = 0; i < 4; i++) {
            *d++ = COLOR(24 + NCOPY[i]); *d++ = nightlight[wset][0]; *d++ = COLOR(26 + NCOPY[i]); *d++ = nightlight[wset][1];
            *d++ = COLOR(16 + NCOPY[i]); *d++ = sky[wset][0]; *d++ = COLOR(18 + NCOPY[i]); *d++ = farcol[wset][0];
        }
        *d++ = 0x1fe; *d++ = 0;
        u16 *c = body2[b];
        for (u16 y = 0; y < 256; y++, c += LINE) {
            d = c;
            *d++ = ((y + 43) << 8) | 0xdd; *d++ = 0xfffe; *d++ = COLOR(0); *d++ = 0; *d++ = 0x1fe; *d++ = 0;
            u16 v = nightcol(y), k = y & 3 ? 0 : 2;
            for (u16 i = 0; i < 4; i++) { *d++ = COLOR(16 + k + NCOPY[i]); *d++ = v; }
            c[30] = ((y + 44) << 8) | 0x3b; c[31] = 0xfffe; c[32] = COLOR(0); c[34] = 0x1fe;
        }
        c[0] = (43 << 8) | 0xdd; c[1] = 0xfffe; c[2] = COLOR(0); c[3] = 0; c[4] = 0xffff; c[5] = 0xfffe;
        oldsplit[b] = -1;
    }
}
static void sky_level(u16 *c, u16 k, u16 half) {          // 0 a plain shadow .. 16 the night
    u16 y = half ? 128 : 0; c += mulu16(y, LINE);
    for (u16 n = 128; n; n--, y++, c += LINE) if (y & 3) { u16 v = skyfade[y][k]; c[7] = v; c[9] = v; c[11] = v; c[13] = v; }
}
static void con(u16 *c, u16 delay, u16 mod) { c[4] = BPLCON1; c[5] = delay << 4; c[34] = BPL2MOD; c[35] = mod; }
static void planes(u16 *c, const u8 *a, const u8 *b) {
    u32 v = (u32)a; c[6] = BPLPT(1); c[7] = v >> 16; c[8] = BPLPT(1) + 2; c[9] = v;
    v = (u32)b; c[10] = BPLPT(3); c[11] = v >> 16; c[12] = BPLPT(3) + 2; c[13] = v;
}
static void unplanes(u16 *c, u16 y) {
    u16 v = nightcol(y), k = y & 3 ? 0 : 2;
    c[4] = 0x1fe; c[34] = 0x1fe;
    for (u16 i = 0; i < 4; i++) { c[6 + i * 2] = COLOR(16 + k + NCOPY[i]); c[7 + i * 2] = v; }
}
static void water_regs(u16 b, u16 on) { u16 *c = body2[b] + WATER * LINE; for (u16 y = WATER; y < 256; y++, c += LINE) { c[4] = on ? BPLCON1 : 0x1fe; c[34] = on ? BPL2MOD : 0x1fe; } }
static void city_off(u16 b) { if (oldsplit[b] < 0) return; unplanes(body2[b] + mulu16(oldsplit[b], LINE), oldsplit[b]); unplanes(body2[b] + WATER * LINE, WATER); water_regs(b, 0); oldsplit[b] = -1; }
static void rows_on(u16 b) { city_off(b); u16 *c = body2[b]; for (u16 y = 0; y < 128; y++, c += 2 * LINE) { c[4] = BPLCON1; c[34] = BPL2MOD; c[35] = ROW - 42; c[34 + LINE] = BPL2MOD; } }
static void rows_off(u16 b) { u16 *c = body2[b]; for (u16 y = 0; y < 128; y++, c += 2 * LINE) { c[4] = 0x1fe; c[34] = 0x1fe; c[34 + LINE] = 0x1fe; } }
// the far city moves at half the speed: one blit puts it behind the near one, windows and all
static void city_far(u8 *d0, u16 x, u16 fx) {
    u16 c0 = ((x - 1) & ~15) - 16;                   // first column written, a word early
    s16 s = (s16)(c0 - x) + fx;
    while (s < 0) s += FARW;
    while (s >= FARW) s -= FARW;
    u16 sh = -s & 15, a = (s + sh) >> 3, o = c0 >> 3;
    u32 dst = (SPARE + CITYH - FARH) * ROW + o;
    wait_blit();
    CUST(BLTCON0) = (sh << 12) | 0x0fb8; CUST(BLTCON1) = 0; CUSTL(BLTAFWM) = 0xffffffff;
    CUST(BLTAMOD) = FARB - 46; CUST(BLTBMOD) = ROW - 46; CUST(BLTCMOD) = ROW - 46; CUST(BLTDMOD) = ROW - 46;
    CUSTL(BLTAPT) = (u32)(farp + a); CUSTL(BLTBPT) = (u32)(n1 + dst); CUSTL(BLTCPT) = (u32)(near0 + o); CUSTL(BLTDPT) = (u32)(d0 + dst);
    CUST(BLTSIZE) = (FARH << 6) | 23;
}
// rise: how many rows of the city stand above the water
static void city_show(u16 b, u16 t, u16 x, u16 rise) {
    u16 *c = body2[b]; s16 split = WATER - rise, w = oldsplit[b];
    if (w >= 0 && w != split) unplanes(c + mulu16(w, LINE), w);
    if (w < 0) water_regs(b, 1);
    oldsplit[b] = split;
    u16 d = -x & 15; u32 p = (x - 16 + d) >> 3;
    const u8 *a0 = n0[b] + SPARE * ROW, *a1 = n1 + SPARE * ROW;
    u16 *l = c + mulu16(split, LINE);
    // the water reads the city upwards and shakes it
    const s8 *k = shake[t & 63]; u16 *z = c + WATER * LINE;
    water_rows(z, k, x, 60);
    s16 xx = x + k[0]; s16 o = (xx - 16 + (-xx & 15)) >> 3; u32 r = mulu16(rise - 1, ROW);
    planes(z, a0 + r + o, a1 + r + o);
    con(l, d, ROW - 42); planes(l, a0 + p, a1 + p);
}
// ---- the shadow. A record: fields to draw it in (0: nothing new) and pieces of outline, full rows, two boxes, the pieces of
// each further field, the pieces. The blitter clears, draws the edges and fills. -> the plane to show next
static u8 *shadow_clear(void) {
    if (phase) return mask[phase == phases - 1 ? back : front];
    u16 h = *(const w16 *)shp;
    if (!(phases = h >> 12)) return mask[front];
    back = front ^ 1;
    u16 solid = *(const w16 *)(shp + 2), was = full[back]; u8 *m = mask[back], *o = box[back];
    for (u16 i = 0; i < 2; i++, o += 4) if (o[1]) { u16 w = o[3] - o[2] + 1; bl_clear(m + mulu16(o[0], MASKROW) + o[2] * 2, MASKROW - w * 2, ((o[1] - o[0] + 1) << 6) | w); o[1] = 0; }
    if (solid < was) bl_clear(m + mulu16(solid, MASKROW), MASKROW - 44, ((was - solid) << 6) | 22);
    if (solid) {
        u16 from = solid > was ? was : solid - 1;
        wait_blit();
        CUST(BLTADAT) = 0xffff; CUST(BLTCON0) = 0x01f0; CUST(BLTCON1) = 0; CUST(BLTDMOD) = MASKROW - 44; CUSTL(BLTAFWM) = 0xffffffff;
        CUSTL(BLTDPT) = (u32)(m + mulu16(from, MASKROW)); CUST(BLTSIZE) = ((solid - from) << 6) | 22;
    }
    full[back] = solid;
    return mask[phases == 1 ? back : front];
}
static void shadow(void) {
    const u8 *s = shp; u16 n;
    if (!phases) { shp = s + 2; return; }
    u8 *m = mask[back], *o = box[back];
    if (!phase) {
        n = *(const w16 *)s & 0xfff;
        ((l32 *)o)[0] = *(const l32 *)(s + 4); ((l32 *)o)[1] = *(const l32 *)(s + 8);
        more = (const u16 *)(s + 12); s += 10 + phases * 2;
    } else n = *(const w16 *)more++;
    if (n) s = shade(m, s, n);
    shp = s;
    if (++phase < phases) return;
    phase = 0; front = back;
    for (u16 i = 0; i < 2; i++, o += 4) if (o[1]) { u16 w = o[3] - o[2] + 1; bl_fill(m + mulu16(o[1], MASKROW) + o[3] * 2, MASKROW - w * 2, ((o[1] - o[0] + 1) << 6) | w); }
}
// ---- the man, in the night's colours: he always belonged to it
#define MANB (MANH * 4 + 8)
static void sprite_man(u16 b, u8 f, s16 x, s16 y) {
    u8 *d = sprman[b];
    if (f != manwas[b]) {
        sprite_copy(men + (u32)f * (MANH * 24L), d);
        manwas[b] = f;
    }
    u16 yy = y + 44, ye = yy + MANH;
    for (u16 i = 0; i < 6; i++, d += MANB) {
        s16 sx = x + (i >> 1) * 16;
        if (sx < -15 || sx > 319) { ptr(SPRPT(i), nosprite); continue; }
        u16 h = sx + 128; w16 *z = (w16 *)d;
        z[0] = (yy << 8) | (h >> 1); z[1] = (ye << 8) | (i & 1 ? 0x80 : 0) | ((yy >> 8) << 2) | ((ye >> 8) << 1) | (h & 1);
        ptr(SPRPT(i), d);
    }
    ptr(SPRPT(6), nosprite); ptr(SPRPT(7), nosprite);
}
static void stage_head(const u8 *shade_, u16 sx) {
    u16 d = -sx & 15; u32 p = (sx - 16 + d) >> 3;
    put(BPLCON0, 0x5200); put(BPLCON1, d << 4); put(BPLCON2, 0x24);
    put(DIWSTRT, 0x2c80); put(DIWSTOP, 0x2cc1); put(DDFSTRT, 0x30); put(DDFSTOP, 0xd0);
    put(BPL1MOD, MASKROW - 42); put(BPL2MOD, 64 - 42);
    ptr(BPLPT(0), day); ptr(BPLPT(2), day + 12288); ptr(BPLPT(4), shade_);
    ptr(BPLPT(1), star + p); ptr(BPLPT(3), star + 16384 + p);
}
