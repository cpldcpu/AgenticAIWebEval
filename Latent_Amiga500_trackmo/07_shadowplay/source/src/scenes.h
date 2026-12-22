// ---- the scenes. Times count from each scene's first field; T is the show's clock and moves the night on
enum { T_LOGO = 0, T_TITLE = B(8), T_SQUARE = B(14), T_THEATRE = B(25), T_FAIR = B(37), T_ROOF = B(45), T_STREET = B(49), T_WALTZ = B(61), T_FINALE = B(65), T_END = B(75) };
static u8 *pic; static u16 *piclist;
static u16 starx(u16 T) { s16 a = ((T >> 3) & 255) - 128; return 32 + (a < 0 ? -a : a); }
// the two worlds: bright picture, outline, and a city with its water
static u8 busy;                         // a field with other work: the far city waits
static u8 heavy(void) { return phase ? phase == phases - 1 : *(const w16 *)shp >> 12 != 0; }     // a picture begins or ends
static void worlds(u16 T, u16 rise) {
    u16 b = T & 1, x = 24 + T % 784;
    if (rise && !busy) city_far(n0[b], x, (T >> 1) % FARW);
    stage_head(shadow_clear(), starx(T));
    if (rise) city_show(b, T, x, rise); else city_off(b);
}
static void stage_end(u16 T) { body(first[T & 1]); shadow(); }
static void plain(u16 t, u16 T, u8 *outline) {
    if (!t) shp = outline;
    busy = t < 2 || (t < 40 && heavy());
    if (t < 2 && oldsplit[T & 1] < 0) rows_off(T & 1);      // after the theatre
    worlds(T, CITYH); busy = 0; nosprites(); stage_end(T);
}
static void logo(u16 t, u16 T) {
    if (!t) shp = pool[0];
    worlds(T, t < 60 ? 0 : imin(t - 59, CITYH)); nosprites(); stage_end(T);
}
// The square at noon: his shadow gets up and leaves
#define STARS 150
#define CITY 296
static void square(u16 t, u16 T) {
    static u8 lev[4] = {16, 16, 16, 16};
    u16 b = T & 1, k = t < 56 ? 16 : t < 120 ? 0 : imin(imax((s16)(t - STARS) >> 2, 0), 16);
    if (!t) shp = pool[0];
    busy = t < 54 && manseq[t] != manwas[b];
    worlds(T, t < 54 ? CITYH : t < CITY ? 0 : imin(t - CITY + 1, CITYH)); busy = 0;
    u16 h = b | (t & 2);                        // half the rows of one list in a field
    if (lev[h] != k && t >= 56) { lev[h] = k; sky_level(body2[b], k, h & 2); }
    sprite_man(b, manseq[t], manx[t], MANY);
    stage_end(T);
}
// Animals on a canvas; the city inside them bends, rolls and shakes
static const s8 still[128];
static void theatre(u16 t, u16 T) {
    u16 b = T & 1, x = 40 + (T * 2) % 752, act = t < 220 ? 0 : t < 436 ? 1 : t < 652 ? 2 : t < 868 ? 3 : 4;
    if (!t) shp = pool[1];
    if (t == B(6)) shp = pool[0];
    if (t < 2) rows_on(b);
    if (act == 0 || act == 3) x = 40 + T % 752;
    if (t > 1 && !((t < 40 || t > B(11) + 40) && heavy())) city_far(n0[b], x, (T >> 1) % FARW);
    const u8 *m = shadow_clear();
    const u8 *r = act == 2 || act == 4 ? rowsdrum : act ? rowsfun[(t >> 1) & 31] : rowsflat;
    const s8 *k = act == 1 || act == 4 ? sway[(t >> 1) & 31] : still;
    const u16 *mul = act == 2 || act == 4 ? drummul + 139 - t % 140 : rowmul;
    stage_head(m, 32);
    // the head's pointers go to the first row shown
    s16 xx = x + k[0]; u16 d = -xx & 15; u32 o = mul[r[0]] + ((u16)(xx - 16 + d) >> 3);
    ptr(BPLPT(1), n0[b] + o); ptr(BPLPT(3), n1 + o); put(BPL2MOD, ROW - 42);
    rows_run(body2[b], r, mul, k, x);
    nosprites(); stage_end(T);
}
static void fair(u16 t, u16 T) {
    if (t >= B(2) && t < B(6) && t % B(2) == 0) shp = pool[1] + SH_FAIR0;
    if (t == B(6)) shp = pool[1] + SH_FAIR0 + SH_FAIR1;
    plain(t, T, pool[1]);
}
static void street(u16 t, u16 T) {
    if (t == B(6)) shp = pool[1];
    plain(t, T, pool[0]);
}
static void finale(u16 t, u16 T) {
    if (!t) { shp = pool[0]; }
    worlds(T, CITYH);
    sprite_man(T & 1, manseq2[t], manx2[t], MANY);
    stage_end(T);
}
// ---- paintings in hold-and-modify, fifteen new base colours on every line; they open like a door
static void picture_prepare(void) {
    const w16 *p = (const w16 *)(pic + 61440L);
    q = piclist;
    for (u16 y = 0; y < 256; y++) { put(((y + 43) << 8) | 0xdf, 0xfffe); for (u16 i = 1; i < 16; i++) { u16 v = *p++; put(COLOR(v >> 12), v & 0xfff); } }
    endlist();
}
static void captions(u16 T) {
    static s16 capnow = -1; static u8 capbuf;
    s16 c = -1; u16 i;
    for (i = 0; i < NCUE; i++) if (T >= cues[i].t0 && T < cues[i].t1) { c = i; break; }
    if (c < 0) { capnow = -1; nosprites(); return; }
    if (c != capnow) {
        capnow = c; capbuf ^= 1;
        const u16 *s = capdata + mulu16(cues[c].id, 16 * CAPH); u16 *d = (u16 *)sprman[capbuf];
        for (i = 0; i < 8; i++) {
            u16 h = cues[c].x + i * 16 + 128, y = cues[c].y + 44;
            *d++ = (y << 8) | (h >> 1); *d++ = ((y + CAPH) << 8) | (h & 1);
            for (u16 n = CAPH; n; n--) { *(l32 *)d = *(const l32 *)s; d += 2; s += 2; }
            *(l32 *)d = 0; d += 2;
        }
    }
    for (i = 0; i < 8; i++) ptr(SPRPT(i), sprman[capbuf] + i * (CAPH * 4 + 8));
    for (i = 17; i < 32; i += 4) { put(COLOR(i), 0xffe); put(COLOR(i + 1), 0x102); }
}
static void picture(u16 t, u16 T, u16 len) {
    s16 w = ease(t, 56) * 5 >> 3, z = (s16)(len - 1 - t);
    if (z < 36) w = ease(z, 36) * 5 >> 3;
    put(COLOR(0), 0);
    if (w < 2) { dark(); return; }
    put(BPLCON0, 0x6a00); put(BPLCON1, 0); put(BPLCON2, 0x24);
    put(DIWSTRT, w < 34 ? 0x2cff : 0x2d21 - w); put(DIWSTOP, 0x2c00 + (w < 34 ? w * 2 - 1 : 0x21 + w)); /* no window begins right of 255 */ put(DDFSTRT, 0x38); put(DDFSTOP, 0xd0); put(BPL1MOD, 0); put(BPL2MOD, 0);
    for (u16 i = 0; i < 6; i++) ptr(BPLPT(i), pic + mulu16(i, 10240));
    captions(T);
    body(piclist);
}
static void scene(u16 T) {
    if (T < T_TITLE) logo(T, T);
    else if (T < T_SQUARE) plain(T - T_TITLE, T, pool[1]);
    else if (T < T_THEATRE) square(T - T_SQUARE, T);
    else if (T < T_FAIR) theatre(T - T_THEATRE, T);
    else if (T < T_ROOF) fair(T - T_FAIR, T);
    else if (T < T_STREET) picture(T - T_ROOF, T, B(4));
    else if (T < T_WALTZ) street(T - T_STREET, T);
    else if (T < T_FINALE) picture(T - T_WALTZ, T, B(4));
    else if (T < T_END) finale(T - T_FINALE, T);
    else if (T < END) picture(T - T_END, T, B(12));
    else dark();
}
