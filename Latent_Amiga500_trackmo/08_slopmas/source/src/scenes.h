// The scenes. scene(t) runs in the vertical blank and leaves the list for the next field.
#define PLANE 8320
#define RAW 56160L                      // a HAM picture: six planes, then 15 colours for every row
#define T_LATENT B(4)
#define T_ROLL B(12)
#define T_SIX B(20)
#define T_MITTEN B(24)
#define T_DEER B(28)
#define T_TREE B(38)
#define T_LETTER B(46)
#define T_TRAIN (B(48) + 72)
#define T_TRAIN2 (B(51) + 48)
#define T_GIFT B(54)
#define T_CANES B(62)
#define T_FIRE B(70)
#define T_VILLAGE B(76)
static u8 *arena, *pic, *pool, *badges; static u16 *piclist, *arlist;

// ---- 0: the prompt. A sky of 26 colours, a wood in one plane
static void prompt(u16 t) {
    u16 in = t < 64 ? t >> 2 : 16;
    head(0x1200, 0); ptr(BPLPT(0), arena + ARENA - PLANE);
    put(COLOR(0), 0);
    if (t > 180) snow(t, t - 180); else nosprites();
    for (u16 y = 0; y < SHOW && y < split; y += 8) {
        before(y); put(COLOR(0), mix(0, night[y >> 3], in));
        s16 b = y < 144 ? 9 + (sn(t * 9 + y * 90) >> 11) : 0; if (b >= 0) put(COLOR(1), y < 144 ? mix(night[y >> 3], 0xcde, mulu16(imin(b, 16), in) >> 4) : mix(0, 0x012, in));
    }
    finish();
}

// ---- 1: the logo in the snow. Every grain falls, slides and settles by itself
#define GRAINS 380
static u16 grain[GRAINS][2], birth[GRAINS][2]; static u16 rnd = 0x1234;
static u16 random_(void) { static u8 k; rnd = mulu16(rnd, 25173) + 13849; if (++k == 251) { k = 0; rnd += 77; } return rnd >> 5 | rnd << 11; }
#define SAND (pic + 5 * PLANE + 80)
static void latent_prepare(void) { for (u16 i = 0; i < 80; i++) pic[5L * PLANE + i] = 0xff; for (u16 i = 0; i < GRAINS; i++) { u16 x = mulu16(random_() & 1023, 5) >> 4; birth[i][0] = x >> 3; birth[i][1] = ~x & 7; } }
static void latent(u16 t) {
    static u16 n;
    if (!t) { bl_clear(SAND, 0, (210 << 6) | 20); n = 0; }
    else if (t < B(5) + 20) {
        for (u16 k = 0; k < 2 && n < GRAINS; k++, n++) { grain[n][0] = birth[n][0]; grain[n][1] = birth[n][1]; }
        for (u16 k = 0; k < 14; k++) { u16 x = mulu16(random_() & 1023, 5) >> 4; birth[k][0] = x >> 3; birth[k][1] = ~x & 7; }
    } else if (t == B(5) + 20) for (u16 i = 0; i < GRAINS; i++) birth[i][0] = PLANE;      // no more
    if (n) sand(SAND, pic + 4 * PLANE, grain[0], n, birth[0], ((u32)random_() << 16) | random_());
    if (t > B(5) + 20) {         // the ones that have come to rest are dropped
        u16 k = 0; for (u16 i = 0; i < n; i++) if (grain[i][0] < PLANE) { *(l32 *)grain[k] = *(l32 *)grain[i]; k++; }
        n = k;
    }
    head(0x5200, 0); nosprites();
    if (t > B(5) + 90) {                        // but one: a big one, and in no hurry
        u16 u = t - B(5) - 90, y = TOP + (u >> 1), x = 128 + 157 + (sn(u * 9) >> 10); if (y > TOP + 43) { y = TOP + 43; x = 128 + 152; }
        l32 *d = (l32 *)snowspr[t & 1]; d[0] = ((u32)((y << 8) | (x >> 1)) << 16) | ((y + 7) << 8) | (x & 1); d[8] = 0;
        ptr(SPRPT(0), d);
    }
    for (u16 i = 0; i < 4; i++) ptr(BPLPT(i), pic + mulu16(i, PLANE));
    ptr(BPLPT(4), SAND);
    for (u16 i = 1; i < 16; i++) put(COLOR(i), latpal[i]);
    for (u16 i = 16; i < 32; i++) put(COLOR(i), 0xfff);
    for (u16 y = 0; y < SHOW && y < split; y += 8) { before(y); put(COLOR(0), night[y >> 3]); }
    finish();
}

// ---- 2: a roll of wrapping paper: two modulos a line lay the rows of a long picture on a cylinder
#define ROLLH 652
static u16 *rl[2], shpal[17][16];
#define FLAT0 (B(5) + 24)
#define FLATN 80
static void roll_prepare(void) {
    for (u16 k = 0; k < 17; k++) for (u16 i = 0; i < 16; i++) shpal[k][i] = mix(rollpal[i], 0x002, k);
    for (u16 b = 0; b < 2; b++) {
        q = rl[b] = (u16 *)(arena + ROLLH * 160L + b * 6000L);
        for (u16 y = 0; y < SHOW; y++) {
            u16 m = mulu16(y < 207 ? bend[y + 1] - bend[y] : 1, 160) - 40;
            before(y); put(BPL1MOD, m); put(BPL2MOD, m);
            for (u16 i = 0; i < 4; i++) { u16 c = (y & 3) * 4 + i; put(COLOR(c), shpal[shade[y]][c]); }
        }
        jump(thoughts);
    }
}
static void roll(u16 t) {
    static u16 top[2], last;
    u16 b = t & 1; u16 *l = rl[b];
    s16 k = ease((s16)t - FLAT0, FLATN), c = 131 + (s16)(mulu16(t < FLAT0 + FLATN ? t : FLAT0 + FLATN, 417) / 584);
    if (!t) { top[0] = top[1] = bend[0]; last = 0; }
    if (k && last < 24) {
        s16 g = 256 - k, y = 0, r0 = (muls16(bend[0] - 131, g) + muls16(-104, k)) >> 8, r = r0;
        u16 *p = l + 3;
        for (; y < 207; y++, p += 14) {
            s16 r1 = (muls16(bend[y + 1] - 131, g) + muls16(y + 1 - 104, k)) >> 8;
            u16 m = mulu16(r1 - r, 160) - 40; p[0] = m; p[2] = m; r = r1;
        }
        top[b] = r0 + 131;
        // the shading goes: 26 lines a field
        u16 y0 = mulu16(last & 7, 26); p = l + mulu16(y0, 14) + 7;
        for (y = y0; y < (s16)y0 + 26; y++, p += 14) { const u16 *s = shpal[muls16(shade[y], g) >> 8] + ((y & 3) << 2); p[0] = s[0]; p[2] = s[1]; p[4] = s[2]; p[6] = s[3]; }
        if (k == 256) last++; else if (b) last = (last + 1) & 7;
    }
    cut(l, 14);
    s16 row = c - 131 + top[b]; if (row < 0) row = 0;
    if (k == 256) row = ROLLH - SHOW;
    head(0x4200, -40); nosprites();
    u8 *s = arena + mulu16(row, 160);
    for (u16 i = 0; i < 4; i++) ptr(BPLPT(i), s + i * 40);
    put(COLOR(0), 0);
    jump(l);
}

// ---- pictures: 15 new base colours on every row
static void picture_prepare(const u8 *file, u16 *list) {
    const w16 *p = (const w16 *)(file + 6L * PLANE);
    q = list;
    for (u16 y = 0; y < SHOW; y++) { before(y); for (u16 i = 0; i < 15; i++) { u16 v = *p++; put(COLOR(v >> 12), v & 0xfff); } }
    jump(thoughts);
}
static void hammed(const u8 *file, u16 *list, u16 jolt) {     // the sprites are the caller's
    cut(list, 32);
    head(0x6a00, 0); put(COLOR(0), 0);
    if (jolt) put(BPLCON1, jolt * 17);
    for (u16 i = 0; i < 6; i++) ptr(BPLPT(i), file + mulu16(i, PLANE));
}
static void six(u16 t) {
    static const u8 bx[6] = {150, 160, 189, 223, 254, 255}, by[6] = {99, 25, 9, 0, 5, 24};
    hammed(pic, piclist, 0);
    for (u16 i = 0; i < 6; i++) {
        s16 a = t - (72 + i * 24);
        if (a < 0 || by[i] + 8 > split) { ptr(SPRPT(i), nosprite); continue; }
        u16 *d = (u16 *)(badges + mulu16((t & 1) * 6 + i, 80)); s16 h = a < 10 ? (10 - a) * (10 - a) >> 1 : a < 18 ? (a - 10) * (18 - a) >> 2 : 0;
        s16 y = TOP + by[i] + 2 - h, x = 128 + bx[i] + (i == 5 ? 37 : 0); if (y < 28) y = 28;
        d[0] = (y << 8) | (x >> 1); d[1] = ((y + 17) << 8) | (x & 1);
        ptr(SPRPT(i), d);
    }
    ptr(SPRPT(6), nosprite); ptr(SPRPT(7), nosprite);
    for (u16 i = 17; i < 28; i += 4) { put(COLOR(i), 0xfd6); put(COLOR(i + 1), 0xc12); put(COLOR(i + 2), 0xfff); }
    jump(piclist);
}
static void still(u16 t, const u8 *file, u16 *list, u16 jolt) { hammed(file, list, jolt); snow(t + 500, SHOW); jump(list); }

// ---- vector movies: hidden faces are gone already, the blitter draws edges and fills
#define MBUF(b) (arena + mulu16(b, 3 * PLANE))
typedef struct { u16 y0, y1, w0, w1; } Box;
static Box mbox[2];
static void movie_reset(u16 b) { bl_clear(MBUF(b), 0, (624 << 6) | 20); mbox[b].y1 = 0; mbox[b].y0 = 1; }      // fields 0 and 1
static const u16 *medge; static u16 mplane, mleft, mcount[3];
#define EDGES(raw, frames) (((raw) - (frames) * 18L) * 2 + (frames) * 18L)      // bytes of a movie with its edges worked out
static void movie_prepare(const u8 *raw, u16 frames) {      // the raw movie may lie at the end of the pool
    const u16 *f = (const u16 *)raw + frames * 2; u16 *d = (u16 *)pool + frames * 2;
    for (u16 i = 0; i < frames; i++) {
        u16 n = f[4] + f[5] + f[6];
        ((l32 *)pool)[i] = (u32)d - (u32)pool;
        for (u16 k = 0; k < 7; k++) *d++ = *f++;
        edge_prepare((const s16 *)f, d, n); d += n * 8; f += n * 4;
    }
}
static void medges(u8 *d, u16 start, u16 limit) {           // edges until the time is up, whatever plane they are in
    while (mplane < 3 && (u16)(start - now()) < limit) {
        if (CUST(DMACONR) & 0x4000 && limit < 65535) continue;
        u16 k = mleft < 12 ? mleft : 12;
        if (k) edge_run(d + mulu16(mplane, PLANE), medge, k);
        medge += k * 8; mleft -= k;
        if (!mleft && ++mplane < 3) mleft = mcount[mplane];
    }
}
static void movie(u16 frame, u16 b, u16 step, u16 start, u16 limit) {       // limit 0: finish it
    u8 *d = MBUF(b); Box *o = &mbox[b]; u16 i;
    if (step == 0) {
        const w16 *f = (const w16 *)(pool + ((const l32 *)pool)[frame]);
        if (o->y1 >= o->y0) for (i = 0; i < 3; i++) {
            u16 w = o->w1 - o->w0 + 1; bl_clear(d + mulu16(i, PLANE) + mulu16(o->y0, 40) + o->w0 * 2, 40 - w * 2, ((o->y1 - o->y0 + 1) << 6) | w);
        }
        o->y0 = f[0]; o->y1 = f[1]; o->w0 = f[2]; o->w1 = f[3];
        medge = (const u16 *)(f + 7); mplane = 0; for (i = 0; i < 3; i++) mcount[i] = f[4 + i];
        mleft = mcount[0];
    }
    medges(d, start, limit ? limit : 65535);
    if (!limit) {
        u16 w = o->w1 - o->w0 + 1;
        for (i = 0; i < 3; i++) bl_fill(d + mulu16(i, PLANE) + mulu16(o->y1, 40) + o->w1 * 2, 40 - w * 2, ((o->y1 - o->y0 + 1) << 6) | w);
    }
}

// ---- 4: the reindeer: the movie before a landscape, and the moon behind both
#define LANDROW 366
#define LAND 51
#define DEER1 384                       // a cycle is 12 pictures of 4 fields: two beats
#define DEER2 624
static void deer_prepare(void) {
    for (u16 i = 0; i < 6; i++) {
        u16 *d = (u16 *)(pic + LANDROW * 157L + mulu16(i, 200)); u16 x = 128 + 214 + (i >> 1) * 16, y = TOP + 8;
        d[0] = (y << 8) | (x >> 1); d[1] = ((y + 48) << 8) | (i & 1 ? 0x80 : 0) | (x & 1);
    }
}
static void deer(u16 t) {
    if (t < 2) movie_reset(t);
    u16 u = t, f = u >> 2, h = u & 3, fr;
    if (u < DEER1) fr = (u16)divs16(u, 48) * 12, fr = f - fr;
    else if (u < DEER1 + 48) fr = 12 + f - DEER1 / 4;
    else if (u < DEER2) { u16 v = f - DEER1 / 4; while (v >= 12) v -= 12; fr = 24 + v; }
    else if (u < DEER2 + 48) fr = 36 + f - DEER2 / 4;
    else { u16 v = f - DEER2 / 4; while (v >= 12) v -= 12; fr = 48 + v; }
    u16 p0 = now(); if (f) movie(fr, f & 1, h, p0, h == 3 ? 0 : h ? 8000 : 5800);
    head(t < 8 ? 0x200 : 0x5600, -2); put(DDFSTRT, 0x30); put(BPLCON2, 0); put(BPL2MOD, -42);
    const u8 *s = MBUF((h == 3 ? f : ~f) & 1);      // a finished picture is shown from the next field on
    static const u16 dpal[8] = {0, 0x421, 0xa64, 0xeca, 0xfd9, 0xd12, 0xfc3, 0x210};
    for (u16 i = 0; i < 3; i++) { ptr(BPLPT(i * 2), s + mulu16(i, PLANE) - 2); ptr(BPLPT(i * 2 + 1), panel - 48); }
    for (u16 i = 0; i < 6; i++) ptr(SPRPT(i), pic + LANDROW * 157L + mulu16(i, 200));
    ptr(SPRPT(6), nosprite); ptr(SPRPT(7), nosprite);
    for (u16 i = 1; i < 8; i++) { put(COLOR(i), dpal[i]); put(COLOR(8 + i), mountpal[i]); }
    for (u16 i = 1; i < 16; i++) put(COLOR(16 + i), moonpal[i]);
    u16 y;
    for (y = 0; y < LAND - 1 && y < split; y += 3) { before(y); put(COLOR(0), night[8 + (y >> 2) + (y >> 4)]); }
    // the landscape goes by; near rows of the ground go faster, as if seen in perspective
    if (split > LAND) {
        u16 x = (t >> 1) % 640 + 1; const u8 *p = pic + ((x - 1) >> 4) * 2;
        before(LAND); put(BPLCON0, t < 8 ? 0x200 : 0x6600); put(BPLCON1, (15 - ((x - 1) & 15)) << 4); put(BPL2MOD, LANDROW - 42);
        for (u16 i = 0; i < 3; i++) ptr(BPLPT(i * 2 + 1), p + mulu16(i, 122));
    }
    static u32 gx[GROUND / 2];
    if (!t) for (u16 i = 0; i < GROUND / 2; i++) gx[i] = 0;
    q = ground_rows(q, gx, pic + LANDROW * (u32)MT, ((u32)(TOP - 1 + LAND + MT) << 24) | 0x00dffffe, GROUND / 2, imax(0, (split - LAND - MT + 1) >> 1));
    finish();
}

// ---- 5: the tree: 57 baubles and a star, sorted by depth, in perspective
#define BALLS (arena + 50000L)
#define TBUF(b) ((b) ? arena + 92000L : arena)
#define LIGHT0 100
static u16 scale[400]; static u8 sizeat[400];                     // by distance
static void tree_prepare(void) {
    for (u16 z = 150; z < 400; z++) {
        u16 r = divs16(4550, z);
        scale[z] = divs16(240L << 6, z); sizeat[z] = r < 15 ? 0 : r < 17 ? 1 : r < 19 ? 2 : r < 21 ? 3 : r < 23 ? 4 : r < 26 ? 5 : r < 29 ? 6 : 7;
    }
}
static void tree(u16 t) {
    static struct { s16 x, y; u8 size, i; } bs[58]; static u8 next[58], bucket[42], order[58]; static u16 at; static Box box[2];
    u16 f = divs16(t, 3), h = t - f * 3, b = f & 1, i;
    u8 *d = TBUF(b);
    if (t < 3) { if (t < 2) { bl_clear(TBUF(t), 0, (832 << 6) | 20); box[t].y1 = 0; } at = 58; }
    else if (!h) {
        Box *o = &box[b];
        if (o->y1) { u16 w = o->w1 - o->w0; bl_clear(d + mulu16(o->y0, 160) + o->w0 * 2, 40 - w * 2, ((o->y1 - o->y0) << 8) | w); }
        u16 a = t * 3; s16 c = cs(a), s = sn(a), dist = 276 + (sn(t * 2 + 700) >> 10) + ((256 - ease(t, 120)) >> 2);
        for (i = 0; i < 42; i++) bucket[i] = 255;
        s16 x0 = 320, x1 = 0, y0 = 208, y1 = 0;
        for (i = 0; i < 58; i++) {
            const s16 *p = treepts[i];
            s16 x = (muls16(p[0], c) - muls16(p[2], s)) >> 14, z = (muls16(p[0], s) + muls16(p[2], c)) >> 14;
            u16 zz = z + dist, k = scale[zz], si = sizeat[zz];
            if (i == 57) { si = 6; }
            u16 hh = ballh[si] >> 1;
            x = 160 + (muls16(x, k) >> 6) - hh; s16 y = 107 + (muls16(p[1], k) >> 6) - hh;
            bs[i].x = x; bs[i].y = y; bs[i].size = si;
            x0 = imin(x0, x); x1 = imax(x1, x + ballh[si]); y0 = imin(y0, y); y1 = imax(y1, y + ballh[si]);
            u16 bk = (z + 80) >> 2; next[i] = bucket[bk]; bucket[bk] = i;
        }
        o->w0 = x0 >> 4; o->w1 = (x1 + 15) >> 4; o->y0 = y0; o->y1 = y1;
        u16 n = 0;
        for (s16 k = 41; k >= 0; k--) for (u8 j = bucket[k]; j != 255; j = next[j]) order[n++] = j;
        at = 0;
        wait_blit(); CUSTL(BLTAFWM) = 0xffffffff;
    }
    head(t < 6 ? 0x200 : 0x4200, 120);
    const u8 *sh = TBUF(h == 2 ? b : b ^ 1);
    for (i = 0; i < 4; i++) ptr(BPLPT(i), sh + i * 40);
    for (i = 1; i < 16; i++) put(COLOR(i), ballpal[i]);
    snow(t + 300, SHOW);
    for (u16 y = 0; y < SHOW && y < split; y += 8) { before(y); put(COLOR(0), aurora_[y >> 3]); }
    finish();
    // how many are lit
    u16 lit = t < LIGHT0 ? 0 : (t - LIGHT0) / 6; if (lit > 42) { lit = 42 + (t - LIGHT0 - 252) / 9; }
    static u32 src[5]; if (!t) for (i = 0; i < 5; i++) src[i] = (u32)BALLS + mulu16(i, BALLSET);
    volatile u16 *cu = (volatile u16 *)0xdff000;
    while (at < 58 && (h == 2 || (u16)(began - now()) < 12400)) {
        u16 j = order[at++]; u16 si = bs[j].size, s = ballh[si], x = bs[j].x, sh = (x & 15) << 12, w = (x & 15) + s > 32 ? 3 : 2;
        u16 set = j == 57 ? 4 : 56 - j < lit ? treepts[j][3] : 3;
        u32 im = src[set] + balloff[si]; u32 dd = (u32)d + mulu16(bs[j].y, 160) + ((x >> 4) << 1); u16 m = 6 - w * 2, dm = 40 - w * 2, sz = (s << 8) | w, mk = mulu16(s, 24);
        wait_blit();
        cu[BLTCON0 / 2] = 0x0fca | sh; cu[BLTCON1 / 2] = sh; cu[BLTAMOD / 2] = m; cu[BLTBMOD / 2] = m; cu[BLTCMOD / 2] = dm; cu[BLTDMOD / 2] = dm;
        CUSTL(BLTAPT) = im + mk; CUSTL(BLTBPT) = im; CUSTL(BLTCPT) = dd; CUSTL(BLTDPT) = dd; cu[BLTSIZE / 2] = sz;
    }
    // the count, in the window
    if (t > LIGHT0 && t < B(4) + 20) {
        char bf[4]; u16 v = lit > 42 ? 42 : lit; bf[3] = 0; bf[2] = '0' + v % 10; bf[1] = v > 9 ? '0' + divs16(v, 10) : ' ';
        glyph(34, 32, bf[1], 0); glyph(35, 32, bf[2], 0);
    }
}

// ---- 7: the present, and what is inside
static void gift(u16 t) {
    static const u16 gpal[8] = {0x113, 0xe33, 0xb12, 0x701, 0xfd6, 0xb82, 0x034, 0xeed};
    u16 f = t >> 1, fr;
    if (t < 2) movie_reset(t);
    fr = f < 90 ? f : f < 246 ? f - 90 : 156;
    if (f >= 180 && f < 246) fr = f - 90;
    if (f >= 246) { fr = f - 246; while (fr >= 24) fr -= 24; fr += 156; }
    if (t < 2) { } else if (t & 1) movie(fr, f & 1, 1, now(), 0); else movie(fr, f & 1, 0, now(), 7000);
    head(t < 6 ? 0x200 : 0x3200, 0);
    for (u16 i = 0; i < 3; i++) ptr(BPLPT(i), MBUF((t & 1 ? f : ~f) & 1) + mulu16(i, PLANE));
    for (u16 i = 1; i < 8; i++) put(COLOR(i), gpal[i]);
    snow(t + 900, SHOW);
    for (u16 y = 0; y < SHOW && y < split; y += 8) { before(y); put(COLOR(0), y < 160 ? night[y >> 3] : mix(0x357, 0xbde, (y - 160) >> 2)); }
    finish();
}

// ---- 8: candy canes: every line shows the same stick at another turn, somewhere else
static u8 *strips; static s16 sway[2][720]; static u16 *cl[2], turnlo[2][32]; static u32 place[2][400];
#define CROW 104
static void canes_prepare(const u8 *raw) {
    for (u16 i = 0; i < 720; i++) { sway[0][i] = 4 * ((sn(i * 4) >> 9) + (sn(i * 8 + 200) >> 11)); sway[1][i] = 4 * (sn(i * 4 + 300) >> 9); }
    for (u16 i = 0; i < 400; i++) { u32 d = i & 15; place[0][i] = d << 16 | (46 - (i >> 4) * 2); place[1][i] = d << 20 | (46 - (i >> 4) * 2); }
    strips = pic; if (((u32)pic ^ (u32)(pic + 19968)) & ~0xffffL) strips = (u8 *)(((u32)pic + 0xffff) & ~0xffffL);
    for (l32 *p = (l32 *)strips, *e = p + 4992; p < e; ) *p++ = 0;
    for (u16 s = 0; s < 2; s++) for (u16 k = 0; k < 32; k++) {
        u8 *d = strips + mulu16(s * 32 + k, 312); turnlo[s][k] = (u32)d;
        for (u16 p = 0; p < 3; p++, d += CROW, raw += 8)
            for (u16 c = s ? 6 : 4; c + 8 <= CROW; c += s ? 14 : 22) for (u16 i = 0; i < 8; i++) d[c + i] = raw[i];
    }
    for (u16 b = 0; b < 2; b++) {
        q = cl[b] = (u16 *)(pic + 42000L + b * 8000L);
        for (u16 y = 0; y < SHOW; y++) {
            before(y); put(BPLCON1, 0);
            for (u16 i = 0; i < 3; i++) put(BPLPT(i * 2) + 2, 0);
            for (u16 i = 0; i < 2; i++) put(BPLPT(i * 2 + 1) + 2, 0);
            put(COLOR(0), mix(0x146, 0x012, mulu16(y, 5) >> 6));
        }
        jump(thoughts);
    }
}
static void canes(u16 t) {
    static const u16 cp[8] = {0, 0x712, 0xc12, 0xf45, 0x99b, 0xdde, 0xfff, 0x201}, cb[4] = {0, 0x724, 0x456, 0x78a};
    u16 b = t & 1; u16 *l = cl[b];
    s16 wide = ease((s16)t - B(4), 200) >> 3;
    cane_rows(l, sway[0] + ((t * 2) & 255), turnlo[0], place[0] + 128 + (sn(t * 3) >> 8), (u32)(0u - t * 150) << 9, (u32)(40 + (sn(t * 5) >> 7) + wide) << 9,
        sway[1] + (t & 255), turnlo[1], place[1] + 128 + (sn(t * 2 + 300) >> 9), (u32)(t * 220) << 9, (u32)(s32)(60 + (sn(t * 4) >> 8)) << 9);
    cut(l, 16);
    head(0x5600, 0); put(DDFSTRT, 0x30);        // one word more, for the scroll
    for (u16 i = 0; i < 5; i++) ptr(BPLPT(i), strips);
    for (u16 i = 1; i < 8; i++) put(COLOR(i), cp[i]);
    for (u16 i = 1; i < 4; i++) put(COLOR(8 + i), cb[i]);
    snow(t, SHOW); ptr(SPRPT(6), nosprite); ptr(SPRPT(7), nosprite);
    jump(l);
}

// ---- 9: the fire: 40 x 38 cells, smooth between them, doubled by the blitter into the hearth
#define FROWS 38                        // the flames never reach the top
static u8 cells[(FROWS + 3) * 42 + 8]; static u8 cool[1024]; static u32 c2p4[256];
#define FOUT (arena + 5L * PLANE)
#define ROOM(b) ((b) ? arena + 46000L : arena)               // the picture twice: one is shown, one gets the next flames
static void fire_prepare(void) {
    for (u16 i = 0; i < 1024; i++) { s16 v = (i >> 2) - 3 - (i >> 9); cool[i] = v < 0 ? 0 : v; }
    for (u16 i = 0; i < 256; i++) {                         // a cell and its left neighbour: one nibble in each plane
        u32 r = 0; u16 b = i & 15, a = ((i >> 4) + b + 1) >> 1;
        for (u16 p = 0; p < 4; p++) r |= (u32)(((a >> p & 1) * 12) | ((b >> p & 1) * 3)) << (24 - p * 8);
        c2p4[i] = r;
    }
    for (u16 i = 0; i < sizeof cells; i++) cells[i] = 0;
    for (l32 *s = (l32 *)ROOM(0), *d = (l32 *)ROOM(1), *e = s + 10400; s < e; ) *d++ = *s++;
}
static void fire(u16 t) {
    u16 h = t & 3, i; u8 *hidden = ROOM(t >> 2 & 1);
    if (h == 0) {                                           // the embers
        u8 *p = cells + FROWS * 42;
        u16 hot = t < 60 ? t * 3 : 200;
        i = 0;
        for (u16 pl = 0; pl < 4; pl++) for (u16 k = 0; k < 2; k++) {        // the last picture goes into its hole, five embers during each blit
            wait_blit();
            CUST(BLTCON0) = 0x07ca; CUST(BLTCON1) = 0xc000; CUST(BLTAFWM) = 0x000f; CUST(BLTALWM) = 0xfff0; CUST(BLTADAT) = 0xffff;
            CUST(BLTBMOD) = 80 - 22; CUST(BLTCMOD) = CUST(BLTDMOD) = 80 - 22;
            u8 *d = hidden + mulu16(pl, PLANE) + mulu16(HY + 2 * (HH - FROWS) + k, 40) + 8;
            CUSTL(BLTBPT) = (u32)FOUT + pl * 20; CUSTL(BLTCPT) = (u32)d; CUSTL(BLTDPT) = (u32)d; CUST(BLTSIZE) = (FROWS << 6) | 11;
            for (u16 e = 0; e < 5; e++, i++) {
                u16 r = random_(); s16 w = 130 + ((sn(i * 74 + t * 5) + sn(i * 121 - t * 9)) >> 7);         // tongues that wander
                u8 v = (r & 255) < hot && (s16)(r & 255) < w ? 255 - (r >> 12) : (r >> 11);
                p[i] = v; p[42 + i] = v; p[84 + i] = v; }
        }
        wait_blit();
    }
    static const u8 from[5] = {0, 2, 14, 26, FROWS};
    fire_rows(cells + mulu16(from[h], 42), FOUT + mulu16(from[h], 80), from[h + 1] - from[h], cool, c2p4);
    head(0x5200, 0); nosprites();
    for (i = 0; i < 5; i++) ptr(BPLPT(i), hidden + mulu16(i, PLANE));      // it is ready before the next field
    for (i = 0; i < 16; i++) put(COLOR(i), hearthpal[i]);
    static s16 glow; static u16 lit[16];
    if (!h) { glow += (((random_() & 7) + (t < 80 ? t >> 4 : 5)) - glow) >> 1; u16 k = imin(16, 6 + glow); for (i = 0; i < 16; i++) lit[i] = mix(0x100, hearthpal[16 + i], k); }
    for (i = 0; i < 16; i++) put(COLOR(16 + i), lit[i]);
    finish();
    // and the window with the thoughts takes its light
    u16 k = imin(16, t >> 4), g = glow >> 1; if (t > B(6) - 40) k = 0;
    panelcol[1] = mix(0x012, 0x200 + g * 0x110, k); panelcol[3] = mix(0x458, 0xa52, k); panelcol[5] = mix(0xba7, 0xd84, k); panelcol[7] = mix(0xffe, 0xfd8, k);
}

// ---- 10: the village, and somebody who is late
#define SLEIGHH (sizeof sleigh[0] / 4)
static u8 *sleighs;
static void sleigh_prepare(void) {
    for (u16 k = 0; k < 12; k++) for (u16 i = 0; i < 2 * SLEIGHH; i++) ((w16 *)(sleighs + mulu16(k, 4 * SLEIGHH + 8)))[2 + i] = sleigh[k < 6 ? k : k - 6][i >> 1][i & 1];
}
#define FLY B(6)
#define FLEW (FLY + 420)
static void village(u16 t) {
    hammed(pic, piclist, 0);
    if (t < FLY) snowfrom = imax(0, ((s16)t - (FLY - 104)) * 2); else if (t < FLEW) { snowfrom = 0; snowto = -40; } else snowto = imin(SHOW, (t - FLEW) * 2);
    snow(t + 500, SHOW);
    if (t >= FLY && t < FLEW) {
        s16 u = t - FLY, y = TOP + 30 + (sn(u * 5) >> 11) - (u >> 5);
        for (u16 i = 0; i < 6; i++) {
            w16 *d = (w16 *)(sleighs + mulu16(i + (t & 1) * 6, 4 * SLEIGHH + 8)); u16 x = 128 - 98 + u + i * 16;
            d[0] = (y << 8) | (x >> 1); d[1] = ((y + SLEIGHH) << 8) | (x & 1);
            ptr(SPRPT(i + 2), d);
        }
        for (u16 i = 21; i < 32; i += 4) { put(COLOR(i), 0x851); put(COLOR(i + 1), 0xd12); put(COLOR(i + 2), 0xfd9); }
    }
    jump(piclist);
}

static void scene(u16 t) {
    cutnow = t & 1; mend(cutnow); split = SHOW;
    static const struct { u16 t0, t1; } sc[] = {{0, T_LATENT}, {T_LATENT, T_ROLL}, {T_ROLL, T_SIX}, {T_SIX, T_MITTEN}, {T_MITTEN, T_DEER}, {T_DEER, T_TREE}, {T_TREE, T_LETTER}, {T_LETTER, T_TRAIN},
        {T_TRAIN, T_TRAIN2}, {T_TRAIN2, T_GIFT}, {T_GIFT, T_CANES}, {T_CANES, T_FIRE}, {T_FIRE, T_VILLAGE}, {T_VILLAGE, 65535}};
    static u8 s; while (t >= sc[s].t1) s++;
    u16 u = t - sc[s].t0;
    drifting(s ? u : 30, s == 13 ? 60000 : s ? sc[s].t1 - sc[s].t0 : (u16)(sc[0].t1 - t + 30));
    think(t);
    switch (s) {
    case 0: prompt(u); break;
    case 1: latent(u); break;
    case 2: roll(u); break;
    case 3: six(u); break;
    case 4: still(u, arena, arlist, 0); break;
    case 5: deer(u); break;
    case 6: tree(u); break;
    case 7: still(u, pic, piclist, 0); break;
    case 8: still(u, arena, arlist, kick < 8 ? (9 - kick) >> 1 : 0); break;
    case 9: still(u, arena + 69600L, arlist + 34800, 0); break;
    case 10: gift(u); break;
    case 11: canes(u); break;
    case 12: fire(u); break;
    default: village(u);
    }
}
