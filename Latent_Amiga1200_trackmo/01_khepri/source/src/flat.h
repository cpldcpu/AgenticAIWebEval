// The second maze: floor and ceiling with 16 x 16 texels a cell, one hires pixel wide. The floor is the rotator lying flat; the ceiling is the
// same lines read upwards (the blitter copies that part of the Copper list) with its own 256 colours, loaded behind the walls in the middle.
// The walls are five sprites of 64 pixels side by side: two planes, three tones and a dither of 2 x 2. The Copper sets their pointers on
// every line, so the lower half shows the upper one again, and a line of all five lies in one row.
#define FIRST 12                                             // lines from the horizon that are not drawn: always behind a wall
#define FLOORS (HALF - FIRST)
#define ROW 80
#define ROWS_ HALF
#define WALLS ((ROWS_ + 3) * ROW)                            // a spare line before, two behind: for points on the horizon itself, which nobody sees
#define FLINE 36                                             // words
#define FBUFS 6
static struct { u16 *list, *ceil, *floor, *top; u8 *up; u16 *ember, *tone[2]; struct { u8 s, n; u16 from; } part[5]; u16 parts; u8 stone; u32 used[1 + 4 * FLOORS]; } fl[FBUFS];
static u16 tops[HMAX]; static u32 shades[2][HMAX];
void flat_tops(u8 *to, s32 h, s32 dh, u32 bit, u32 n, const u32 *shade, const u16 *tops, u32 bytes);
extern u32 rot_mirror; extern u16 rot_lines;
#define FLIST (24 + 40 + 1056 * 2 + 32 * 2 + FIRST * 26 + 280 + FLOORS * 2 * FLINE)   // words, more than enough
static void rows_of(u8 *up, u16 y) { u16 r = y < HALF ? y : y < LINES ? LINES - 1 - y : 0; if (r >= ROWS_) r = ROWS_ - 2 + (r & 1); u8 *p = up + mulu16(r, ROW); for (u16 i = 0; i < 5; i++) PUT(SPRPT(i) + 2, (u32)p + i * 16); }      // the walls on line y
static void lines(u16 from, u16 n, u8 *up) { for (u16 y = from; y < from + n; y++) { PUT(((TOP - 1 + y) & 255) << 8 | 0xd1, 0xfffe); PUT(NOP_REG, 0); PUT(NOP_REG, 0); for (u16 i = 0; i < 8; i++) PUT(BPLPT(i) + 2, 0); PUT(BPLCON1, 0); PUT(BPLCON4, 0x00ff); rows_of(up, y + 1); } }
static void colour_moves(const u16 *p, u16 a, u16 e) { if (a % 33 && a < 528) { u16 n = a / 33; PUT(BPLCON3, (n >> 1) << 13 | 0xc20 | (n & 1) << 9); } for (; a < e && a < 528; a++) { u16 n = a / 33, i = a % 33, b = n >> 1, l = n & 1; if (!i) PUT(BPLCON3, b << 13 | 0xc20 | l << 9); else if (b == 7 && i > 17 && i < 29) PUT(NOP_REG, 0); else PUT(COLOR(i - 1), p[(b * 32 + i - 1) * 2 + l]); } }
// two lines at the height of the eyes glow on every wall. There the lower half begins, and the dither would show a seam
static const u16 embers[6][3] = { { 0xa41, 0xfa4, 0xffb }, { 0x930, 0xf82, 0xfe8 }, { 0x820, 0xe71, 0xfc6 }, { 0x610, 0xc51, 0xea4 }, { 0x510, 0xa41, 0xd83 }, { 0x410, 0x830, 0xb62 } };      // with the kick, and fading
static void glow(u16 y, const u16 *c) { PUT((TOP + y) << 8 | 0xd9, 0xfffe); PUT(BPLCON3, 0xec20); for (u16 i = 0; i < 9; i++) PUT(COLOR(17 + i + i / 3), c[i % 3]); }
static const u16 stone[3][3] = { { 0x112, 0x346, 0x78a }, { 0x434, 0xa97, 0x101 }, { 0x533, 0xca7, 0x100 } };      // of the plain walls; of stones: in the shade, in the light, between them, and the same near the golden floor
static void make_flat(u8 *mem) {
        static const u8 cell[4] = { 0, 2, 3, 1 };                // even line: even, odd column; odd line
    for (u16 h = 0; h < HMAX; h++) {
        s16 y = HALF - h; tops[h] = (y < 0 ? 0 : y) * ROW;
        for (u16 s = 0; s < 2; s++) { s16 l = shade_of[s][h > 127 ? 127 : h]; u32 v = 0; for (u16 c = 0; c < 4; c++) { u16 t = (l >> 2) + ((l & 3) > cell[c]) + 1, m = c & 1 ? 0x55 : 0xaa, o = c & 2 ? 0 : 16; if (t & 1) v |= (u32)m << (o + 8); if (t & 2) v |= (u32)m << o; } shades[s][h] = v; }
    }
    u32 *head = (u32 *)mem; mem += 5 * 16; for (u16 i = 0; i < 5; i++) { u16 hx = 0x80 + i * 64, ve = TOP + LINES; head[i * 4] = (u32)(TOP << 8 | hx >> 1) << 16; head[i * 4 + 1] = 0; head[i * 4 + 2] = (u32)((u16)(ve << 8) | (ve > 255) << 1 | (hx & 1)) << 16; head[i * 4 + 3] = 0; }
    for (u16 k = 0; k < FBUFS; k++) {
        if (((u32)mem & 65535) + WALLS > 65536) mem = (u8 *)(((u32)mem | 65535) + 1); fl[k].up = mem + ROW; mem += WALLS; fl[k].list = q = (u16 *)mem; mem += FLIST * 2; fl[k].used[0] = 0;
        for (u16 i = 0; i < 5; i++) { u8 *z = (u8 *)head + i * 16; PUT(SPRPT(i), (u32)z >> 16); PUT(SPRPT(i) + 2, (u32)z); } for (u16 i = 5; i < 8; i++) { PUT(SPRPT(i), (u32)nothing >> 16); PUT(SPRPT(i) + 2, (u32)nothing); }
        head_(0x00ff, 15); for (u16 i = 0; i < 5; i++) PUT(SPRPT(i), (u32)fl[k].up >> 16); rows_of(fl[k].up, 0); colours(pal_roof); PUT(BPLCON3, 0xec20); fl[k].tone[0] = q; for (u16 i = 0; i < 9; i++) PUT(COLOR(17 + i + i / 3), stone[0][i % 3]); fl[k].top = q; pointers();
        fl[k].ceil = q; lines(0, FLOORS, fl[k].up);
        PUT((TOP - 1 + FLOORS) << 8 | 0xd1, 0xfffe); PUT(BPLCON0, 0x9201); PUT(BPLCON4, 0x00ff); PUT(BPLCON1, 0); PUT(BPLPT(0), (u32)(waves + ZERO) >> 16); PUT(BPLPT(0) + 2, (u32)(waves + ZERO)); PUT(BPL1MOD, -88);      // dark between ceiling and floor: one plane, for the sprites' sake, of the same zeros on every line
        for (u16 y = 0, n = 0; y < FIRST * 2; y++) { PUT((TOP + FLOORS + y) << 8 | 0x29, 0xfffe); rows_of(fl[k].up, FLOORS + y + 1); if (y == FIRST - 2) { glow(HALF - 2, embers[0]); fl[k].ember = q - 17; } else if (y == FIRST) { glow(HALF, stone[0]); fl[k].tone[1] = q - 18; } else if (y != FIRST - 1) { colour_moves(pal_ground, n, n + 36); n += 36; } }
        PUT(BPLCON3, 0xec20); PUT(BPL1MOD, 0); pointers(); PUT((TOP + HALF + FIRST - 1) << 8 | 0xc9, 0xfffe); PUT(BPLCON0, 0x8211); fl[k].floor = q; lines(HALF + FIRST, FLOORS, fl[k].up); PUT(0xffff, 0xfffe);
    }
}
void ground_centres(struct cen *to, const s16 *k, s32 su, s32 sv, u32 u, u32 v, u32 groups);
static s16 far_[FLOORS / 4 + 1];                              // of every fourth line: its distance. The eyes stay at one height, so it never changes
static void ground(u16 k, s16 cs, s16 sn, u16 first) {      // first: the first line from the horizon that shows, a multiple of 4                  // forward (cs, sn), to the right (-sn, cs)
    s16 c = -sn, s = cs; u16 *f = fl[k].floor + (first - FIRST) * FLINE, n = HALF - first, u0 = px << 4, v0 = -(py << 4);      // v runs the other way
    u16 ac = c < 0 ? -c : c, as = s < 0 ? -s : s; s16 cu = 355 - ilog(ac ? ac : 1), cv = 355 - ilog(as ? as : 1); if (cu > ABOVE - 600) cu = ABOVE - 600; if (cv > ABOVE - 600) cv = ABOVE - 600;
    u16 nu = c < 0, nv = s > 0; rot_lines = n; P(9) rot_clear(fl[k].used); P(0)
    if (!far_[0]) { rot_lines = FLOORS; rot_centres(cen, (s32)(FIRST * 256 + 128) << 16, -(s32)(1024L << 16), 2048L * 140 * 256, 0, 0, 0, 0, 0, logden); for (u16 i = 0; i <= FLOORS / 4; i++) far_[i] = 2048L * 140 * 256 / ((FIRST + i * 4) * 256 + 128); rot_lines = n; }
    struct cen *mid = cen + first - FIRST; ground_centres(mid, far_ + (first - FIRST) / 4, nu ? -s : s, nv ? -c : c, (u16)(nu ? -u0 : u0), (u16)(nv ? -v0 : v0), n >> 2); P(1)
    rot_mirror = (u32)fl[k].floor + (u32)(fl[k].ceil + FLOORS * FLINE) + 8; const struct par *par0 = par + BELOW;
    for (u16 i = 0; i < 2; i++) {
        s16 j = mid[0].ld + (i ? cv : cu); if (j >= FAR) j = FAR - 1; union { u32 l; u8 b[4]; } w; w.l = *(u32 *)par0[j].bank; u16 *h = fl[k].floor - 4 - 32; for (u16 m = 0; m < 4; m++) h[(m * 2 + i) * 4 + 1] = w.b[m];
        w.l = i ? rot_vf(f, mid, cv, nv ? 0xaa : 0, w.l, delay[1], par0) : rot_uf(f, mid, cu, nu ? 0x55 : 0, w.l, delay[0], par0); h = fl[k].top; for (u16 m = 0; m < 4; m++) h[(m * 2 + i) * 4 + 1] = w.b[m]; P(2 + i)
    }
    rot_mirror = 0; rot_lines = LINES;
    blit(0x09f0, 0, f + 6, 0, fl[k].ceil + (n - 1) * FLINE + 6, FLINE * 2 - 40, 0, -FLINE * 2 - 40, n, 20);
}
#define TOP_H ((s32)HALF << 16)                               // from here on nothing changes any more
static struct { u16 a, n; s32 h, dh; const u32 *sh; } fw[48]; static u16 fws;      // the walls in view
static s16 lowest, stop[5];                                  // stop: the first row with points in a strip
//                                           // half the lowest wall
static void ftops(u8 *up, u16 a, u16 n, s32 h, s32 dh, const u32 *sh) { if (n) flat_tops(up + (a >> 6) * 16 + (a >> 3 & 7), h, dh, 0x80808080u >> (a & 7), n, sh, tops, 8 - (a >> 3 & 7)); }
static s32 wall_k;                                           // half the height of a wall one cell away, 14 bits behind the point
static void fwall(u16 a, u16 b, u16 id) {
    s16 dist = ((id & 255) << 12) - (id >> 8 ? py : px), d0 = id >> 8 ? dy0 : dx0, de = id >> 8 ? ey : ex; u16 n = b - a; const u32 *sh = shades[id >> 8];
    if (dist < 0) { dist = -dist; d0 = -d0; de = -de; } if (dist < 64) dist = 64;
    s32 d = ((s32)d0 << 6) + muls16(de, a), hk = wall_k / dist, h = (d >> 6) * hk, dh = (de * hk) >> 6, last = h + dh * (n - 1);
    if (h < 0) h = 0; if (last < 0) dh = 0, last = h; if (h >> 16 < lowest) lowest = h >> 16; if (last >> 16 < lowest) lowest = last >> 16; { s16 y = HALF - (s16)((h > last ? h : last) >> 16); if (y < 0) y = 0; for (u16 s = a >> 6; s <= (b - 1) >> 6; s++) if (y < stop[s]) stop[s] = y; }
    if (fws < 48) { fw[fws].a = a; fw[fws].n = n; fw[fws].h = h; fw[fws].dh = dh; fw[fws++].sh = sh; }
}
static void fpoints(u16 i, u8 *up) {
    u16 a = fw[i].a, n = fw[i].n; s32 h = fw[i].h, dh = fw[i].dh, last = h + dh * (n - 1); const u32 *sh = fw[i].sh;
    if (h > TOP_H) { u16 m = last > TOP_H ? n : (h - TOP_H) / -dh + 1; ftops(up, a, m, TOP_H, 0, sh); ftops(up, a + m, n - m, h + dh * m, dh, sh); }
    else if (last > TOP_H) { u16 m = (TOP_H - h) / dh + 1; ftops(up, a, m, h, dh, sh); ftops(up, a + m, n - m, TOP_H, 0, sh); }
    else ftops(up, a, n, h, dh, sh);
}
static s16 cleared = -1; static u8 clearing[FBUFS];                  // the buffer of the next picture is emptied as early as possible
static void fclear(s16 n, u16 k) {                           // only what was drawn there
    if (cleared >= n && n) return; cleared = n; clearing[k] = bqin - 1; for (u16 i = 0; i < fl[k].parts; i++) { u16 s = fl[k].part[i].s, w = fl[k].part[i].n * 8, f = fl[k].part[i].from; clearing[k] = bqin; blit(0x0100, 0, 0, 0, fl[k].up + mulu16(f, ROW) + s * 16, 0, 0, ROW - w * 2, ROWS_ - f, w); }
}
static void fahead(u16 t) { if ((s16)(drawn + 2) <= (s16)clock50 + FBUFS - 1) fclear(t + 1, (t + 1) % FBUFS); }
#define T_FALL 1536                                          // from here the walls sink into the horizon
// The third maze: the same way, but the walls are built of stones. A wall is dark, and every course of stones turns over one plane where it begins and again where
// it ends: four slanting lines a wall, drawn in runs, up to 32 columns at once, through a mask that has holes where the joints are. The PC worked out heights, joints
// and which strips the blitter fills (wolf.py: stones), so all that is left for the CPU are the lines.
#define T_STONE 768
static const u16 *stone_data; static volatile u8 stone_there;
static u32 all_on[11], course[2][11]; static struct { u32 f; u32 *mask; u16 both, plane; } courses[4][5];
void stone_walls(u8 *up, const void *walls, const u16 *tops, const void *courses); void stone_joints(const u16 *list, u32 *courses);
static u16 *draw_stones(u16 t, u16 k) {
    static const u16 *w; static u16 at; if (!w) w = stone_data; u16 n = t - T_STONE; while (at < n) { w += *w >> 1; at++; }      // of picture t
    u8 *up = fl[k].up; fclear(t, k); fahead(t); s16 c, s; path = path2; look(t, &c, &s); const u8 *b = (const u8 *)(w + 1); P(7) ground(k, c, s, b[0]);
    u16 m = n < 32 ? (n + 1) * 12 : 384; static u16 had; if (had != m) for (u16 i = 0; i < 4; i++) {          // the stones move apart at first
        static const u16 at_[5] = { 32768, 32768, 10923, 10923, 0 }; static const s8 way[5] = { 0, -2, 1, -1, 0 };
        for (u16 j = 0; j < 5; j++) { u32 f = at_[j] + (i < 2 ? way[j] * (s16)m : 0); courses[i][j].f = !f ? 0 : f >= 32768 ? 0x7fffffff : f << 16; courses[i][j].mask = j ? course[j == 3] : all_on; courses[i][j].both = !j; courses[i][j].plane = (j && !(i & 1) ? 8 : 0) + (i > 1 && (j & 1) && m > 190 ? ROW : 0); } } had = m;
    for (u16 i = 0; i < 11; i++) all_on[i] = course[0][i] = course[1][i] = 0xffffffff;
    const u16 *walls = (const u16 *)(b + 2 + b[1] * 4), *j = walls; while (!(*j & 0x4000)) j += 6; stone_joints(j + 6, course[0]); P(4)
    while (!passed(clearing[k])) { } P(8) stone_walls(up, walls, tops, courses); P(6)
    fl[k].parts = b[1]; for (u16 i = 0; i < b[1]; i++) { *(u32 *)&fl[k].part[i] = *(const u32 *)(b + 2 + i * 4); u16 f = fl[k].part[i].from, w = fl[k].part[i].n * 8; u8 *p = up + mulu16(f, ROW) + fl[k].part[i].s * 16; if (f < ROWS_ - 1) blit(0x0d3c, 0, p, p + ROW, p + ROW, ROW - w * 2, ROW - w * 2, ROW - w * 2, ROWS_ - 1 - f, w); }
    if (!fl[k].stone) { fl[k].stone = 1; for (u16 i = 0; i < 18; i++) fl[k].tone[i / 9][(i % 9) * 2 + 1] = stone[1 + i / 9][i % 3]; }
    { static const u8 to[3] = { 1, 2, 0 }; u16 b = t % 24 >> 1; const u16 *e = embers[b > 5 ? 5 : b]; u16 *z = fl[k].ember; for (u16 i = 0; i < 9; i++, z += 2) *z = e[to[i % 3]]; }
    fahead(t); dbg.pics++; P(5) lid(fl[k].list, 18 * BAR - 1 - t); return fl[k].list;
}
static u16 *draw_maze2(u16 t, u16 k) {
    if (t >= T_STONE && stone_there) return draw_stones(t, k);
    path = path2; wall_k = t < T_FALL ? 140L * 16384 : t < T_FALL + 128 ? (140 - mulu16(t - T_FALL, t - T_FALL) * 127 / 16384) * 16384L : 13L * 16384;
    u8 *up = fl[k].up; fclear(t, k); fahead(t); fws = 0;
    s16 c, s; look(t, &c, &s); lowest = 32767; for (u16 i = 0; i < 5; i++) stop[i] = HALF - FIRST;
    for (const u16 *z = seen_at(seen2, t); ; z++) { u16 a = *z, x = a >> 5 & 511, last = a & 0x8000; fwall(x, last ? 320 : z[1] >> 5 & 511, (a & 15) | (a & 16) << 4); if (last) break; } P(4)
    P(7) ground(k, c, s, lowest < FIRST + 4 ? FIRST : (lowest < 100 ? lowest : 100) & ~3); while (!passed(clearing[k])) { } P(8) for (u16 i = 0; i < fws; i++) fpoints(i, up); P(6) u16 np = 0; for (u16 s = 0; s < 5; ) {                   // strips side by side with about the same height go together
        u16 e = s + 1, f = stop[s]; while (e < 5) { u16 g = stop[e]; if ((g > f ? g - f : f - g) > 12) break; if (g < f) f = g; e++; }
        u16 w = (e - s) * 8; u8 *p = up + mulu16(f, ROW) + s * 16; if (f < ROWS_ - 2) blit(0x0d3c, 0, p, p + ROW * 2, p + ROW * 2, ROW - w * 2, ROW - w * 2, ROW - w * 2, ROWS_ - 2 - f, w); fl[k].part[np].s = s; fl[k].part[np].n = e - s; fl[k].part[np++].from = f; s = e; }
    fl[k].parts = np;
    { u16 b = t % 24 >> 1; const u16 *e = embers[b > 5 ? 5 : b]; u16 *z = fl[k].ember; for (u16 i = 0; i < 9; i++, z += 2) *z = e[i % 3]; }
    fahead(t); dbg.pics++; P(5) return fl[k].list;
}
