// The scenes. Every one of them ends with q at the end of the list.
#define DOTS 42240L         // five buffers of 8K, behind the logo
#define PTAB (arena + 84000L)   // two tables of 64K

// ---- 0: a point. It falls on the beat, and lands where the first picture's speck lies.
static void opener(u16 t) {
    empty(0x001);
    nosprites();
    s16 beat = t % 24, h, x = SPECKX - 4, y = SPECKY - 5;
    u16 n = t / 24;                             // 16 beats: the bounces get lower
    s16 top = n < 12 ? 180 - n * 14 : 0;
    h = beat - 12;
    y -= (muls16(144 - muls16(h, h), top) * 57) >> 13;
    if (n < 12) x += (s16)(((288 - t) * 150L) / 288);
    u16 *d = (u16 *)dotspr;
    spritepos(d, x, y, 12, 0);
    ptr(SPRPT(0), d);
    u16 c = mix(0xfff, 0x9bf, imin(beat, 16));
    put(COLOR(17), c); put(COLOR(18), mix(c, 0x001, 9)); put(COLOR(19), c);
    if (n < 12) {                               // its floor: one line, lit on every landing
        at(44 + SPECKY + 6);
        put(COLOR(0), mix(0x48f, 0x001, imin(beat + 2, 16)));
        at(44 + SPECKY + 7);
        put(COLOR(0), mix(0x124, 0x001, imin(beat, 16)));
        at(44 + SPECKY + 15);
        put(COLOR(0), 0x001);
    }
}

// ---- pictures: swept out of one line of pixels, and swept back into one
static void picture(u16 n, u8 *base, u16 planes, u16 t, u16 len) {
    s16 r0 = 0, r1 = 256, i;
    const u16 *pal = picpal[n];
    u16 cols = 1 << planes, flash = 0;
    if (t < 72) { r1 = 1 + (ease(t, 72) * 255L >> 8); flash = t < 16 ? 16 - t : 0; }
    if (t >= len - 24) { r0 = t - (len - 24); r0 = muls16(r0, r0) * 255L / 529; }
    window(planes, 0);
    for (i = 0; i < cols; i++) put(COLOR(i), flash ? mix(pal[i], 0xfff, flash) : pal[i]);
    if (n == PIC_LOGO) sweeper((s16)(t * 2) - 64, 184, t); else nosprites();
    if (r0) { put(BPL1MOD, -40); put(BPL2MOD, -40); }
    for (i = 0; i < planes; i++) ptr(BPLPT(i), base + i * PLANE + r0 * 40);
    if (r0) { at(44 + r0); put(BPL1MOD, 0); put(BPL2MOD, 0); }
    // on every bar the broom goes over it once more: a fold of the picture, one line held for FOLD
    // rows, then a jump over the rows it hides
#define FOLD 14
    u16 u = t % 96;
    if (n != PIC_LOGO && t >= 96 && t < len - 24 && u < 56) {
        s16 y = 44 + (ease(u + 4, 64) * 236L >> 8);
        at(y); put(BPL1MOD, -40); put(BPL2MOD, -40);
        at(y + FOLD); put(BPL1MOD, FOLD * 40); put(BPL2MOD, FOLD * 40); put(COLOR(0), mix(pal[0], 0xfff, 8));
        at(y + FOLD + 1); put(BPL1MOD, 0); put(BPL2MOD, 0); put(COLOR(0), pal[0]);
    }
    if (r1 < 256) {
        at(44 + r1 - 1); put(BPL1MOD, -40); put(BPL2MOD, -40);
        // the edge of the broom: one bright line
        at(44 + r1); put(COLOR(0), 0xfff); at(45 + r1); put(COLOR(0), flash ? mix(pal[0], 0xfff, flash) : pal[0]);
    }
}

static void probe(u16 i, u16 from) { u16 d = from - now(); if (dbg[i] < d) dbg[i] = d; }

// ---- 1: dots. Every dot is the sum of two points: one ADD sweeps a shape along another.
static void dotview(u16 abs, const u16 *ramp, u16 bg) {
    u8 *s = arena + DOTS, *n = s + mulu16(abs % 5, 8192);
    window(4, 0);
    // fat dots for nothing: the same plane three times, one pixel right, one line down; then an echo
    put(BPLCON1, 0x10);
    put(DDFSTRT, 0x48); put(DDFSTOP, 0xc0);
    ptr(BPLPT(0), n); ptr(BPLPT(1), n); ptr(BPLPT(2), n - 32); ptr(BPLPT(3), s + mulu16((abs + 2) % 5, 8192));
    put(COLOR(0), bg);
    captions(abs);
    for (u16 y = 0; y < 16; y++) {
        at(44 + y * 16);
        u32 c = *ramp++ | 0x01820000L, e = *ramp++ | 0x01900000L;
        l32 *d = (l32 *)q;
        *d++ = e; e = (e & 0xffff0000) | (u16)c;
        for (u16 i = 0; i < 7; i++) { *d++ = c; c += 0x20000; }
        for (u16 i = 0; i < 7; i++) { e += 0x20000; *d++ = e; }
        q = (u16 *)d;
    }
}
// every place (half pixels, -128..127.5) at every depth (64 levels of 4 pixels), 330 pixels away
static void persp_prepare(void) {
    u16 *y = (u16 *)PTAB, *x = y + 32768;
    for (s16 n = 0; n < 64; n++) {
        s16 z = n - 32;
        s32 f = divs16(330L * 1024, 330 - z * 4); // 1/1024
        s32 step = f << 5, p = (128L << 16) + 32768 - (step << 8);   // half a pixel, in 1/65536
        for (u16 i = 512; i; i--) {
            s16 v = p >> 16;
            if (v < 0) v = 0;
            if (v > 255) v = 255;
            *y++ = v << 5; *x++ = (v >> 3) << 8 | (~v & 7);
            p += step;
        }
    }
}
static void turn4(s16 *v, u16 i, u16 j, u16 a) {
    if (!(a & 1023)) return;
    s16 s = sn(a), c = cs(a);
    for (u16 k = 0; k < 4; k++, v += 4) {
        s16 x = v[i], y = v[j];
        v[i] = m14(x, c) - m14(y, s); v[j] = m14(x, s) + m14(y, c);
    }
}
// n x m points along g and h; a full sweep is 10 steps of the vector, in 1/64 pixels. Out: x, y as in turn_axis
static void grid(u16 *out, u16 n, const s16 *g, u16 m, const s16 *h) {
    s16 d[3], e[3], o[3];
    for (u16 i = 0; i < 3; i++) {
        d[i] = n > 1 ? divs16(muls16(g[i], 10), n - 1) : 0; e[i] = m > 1 ? divs16(muls16(h[i], 10), m - 1) : 0;
        o[i] = -5 * (n > 1 ? g[i] : 0) - 5 * (m > 1 ? h[i] : 0) + (i < 2 ? 16 : 128);
    }
    for (; n; n--) {
        s16 x = o[0], y = o[1], z = o[2];
        for (u16 j = m; j; j--) {
            u16 k = (z & 0xff00) << 2;
            *out++ = k + ((x >> 4) & ~1); *out++ = k + ((y >> 4) & ~1);
            x += e[0]; y += e[1]; z += e[2];
        }
        o[0] += d[0]; o[1] += d[1]; o[2] += d[2];
    }
}
static void lattice(u16 t, u16 age, u16 last) {
    static s16 v[16]; static u16 a[80], b[256];
    u16 abs = t + (last ? B(93) : B(10)), na, nb, i;
    u8 *s = arena + DOTS + mulu16(abs % 5, 8192);
    bl_clear(s, 0, 4);                          // 1024 rows of 4 words
    // half the sweep, in tenths: it shrinks as directions join, so every corner stays on the screen
    static const u16 len[5] = {1240, 1240, 1000, 810, 690};
    u16 st = age / 192; if (st > 3) st = 3;
    s16 e = ease(age - st * 192, 60), size = len[st] + (muls16((s16)len[st + 1] - (s16)len[st], e) >> 8);
    for (i = 0; i < 16; i++) v[i] = 0;
    for (i = 0; i < st; i++) v[i * 5] = size;
    v[st * 5] = muls16(size, e) >> 8;
    if (kick < 8 && age > 192) for (i = 0; i < 16; i += 5) v[i] += (v[i] >> 6) * (8 - kick) >> 1;
    turn4(v, 0, 3, age > 576 ? (age - 576) * 4 : 0);
    turn4(v, 2, 3, age > 600 ? (age - 600) * 3 : 0);
    turn4(v, 0, 1, age > 60 ? (age - 60) * 3 : 0);
    turn4(v, 1, 2, age > 230 ? (age - 230) * 4 : 0);
    turn4(v, 0, 2, age > 420 ? (age - 420) * 2 : 0);
    if (st == 0) { grid(a, 28, v, 1, v); for (i = 0; i < 8; i++) b[i] = 0; na = 28; nb = 4; }
    else if (st == 1) { grid(a, 28, v, 1, v); grid(b, 28, v + 4, 1, v); na = nb = 28; }
    else if (st == 2) { grid(a, 9, v, 1, v); grid(b, 9, v + 4, 9, v + 8); na = 9; nb = 84; for (i = 162; i < 168; i++) b[i] = b[i & 1]; }
    else { grid(a, 5, v, 5, v + 4); grid(b, 5, v + 8, 5, v + 12); na = 25; nb = 28; for (i = 50; i < 56; i++) b[i] = b[i & 1]; }
    plot_persp(a, na, b, nb, s, (u16 *)(PTAB + 32768 + 512));
    dotview(abs, dotramp[last ? 4 : 0], last ? 0x001 : 0x013);
}
// Solid things made of dots. A field turns the three axes of the object into three tables; a dot is
// one entry of each, added. Offline: the points, as offsets into the tables, 1.5 pixels a step.
static void surfaces(u16 t) {
    static s16 m[9]; static u32 ax[3][2 * AXMAX + 1];
    u16 part = t / B(2), u = t - part * B(2);
    const Cloud *o = &clouds[part];
    u8 *s = arena + DOTS + mulu16((t + B(18)) % 5, 8192);
    const u16 *tab = (u16 *)(PTAB + 32768 + 512);
    bl_clear(s, 0, 4);
    mat(m, t * o->ra, t * o->rb, t * o->rc);
    s16 z = ease(u, 24); if (u > B(2) - 12) z = (B(2) - u) * 21;
    if (kick < 8 && z == 256) z = 240 + kick * 2;
    if (z < 256) for (u16 i = 0; i < 9; i++) m[i] = muls16(m[i], z) >> 8;
    for (u16 i = 0; i < 3; i++) turn_axis(ax[i] + AXMAX, muls16(m[i], 12), muls16(m[3 + i], 12), muls16(m[6 + i], 1536), o->k[i]);
    (o->twin ? plot_cloud2 : plot_cloud)(o->p, o->n, s, tab, ax[0] + AXMAX, ax[1] + AXMAX, ax[2] + AXMAX);
    dotview(t + B(18), dotramp[part], dotbg[part]);
}

// ---- the group's logo comes up out of the sea at sunset. Below the horizon the same rows are
// shown again, backwards and every second one, each line pushed sideways by a wave
#define SEA 168
static void crest(u16 t) {
    s16 r = t < 72 ? ease(t, 72) * (s32)LATENTH >> 8 : LATENTH, y, i, top;
    if (t > B(2) - 32) r = (256 - ease(t - (B(2) - 32), 32)) * (s32)LATENTH >> 8;
    const u16 *pal = picpal[PIC_LATENT], *sky = seasky;
    u16 flash = kick < 6 ? 6 - kick : 0;
    r &= ~1; top = SEA - r;
    window(4, 0); put(BPLCON0, 0x0200); put(BPLCON1, 0x44);
    nosprites();
    for (i = 1; i < 16; i++) put(COLOR(i), flash ? mix(pal[i], 0xfff, flash) : pal[i]);
    for (i = 0; i < 4; i++) ptr(BPLPT(i), arena + mulu16(i, LATENTH * 40));
    for (y = 0; y < SEA; y += 6) {
        at(44 + y); put(COLOR(0), *sky++);
        if (r && top >= y && top < y + 6) { at(44 + top); put(BPLCON0, 0x4200); }
    }
    at(44 + SEA - 1); put(BPL1MOD, -40); put(BPL2MOD, -40);
    at(44 + SEA); put(BPL1MOD, -120); put(BPL2MOD, -120); put(COLOR(0), 0xfc8);
    for (i = 1; i < 16; i++) put(COLOR(i), seapal[i]);
    for (i = 0; i < 88; i++) {
        at(45 + SEA + i);
        if (i == (r >> 1) - 1 || !r) put(BPLCON0, 0x0200);
        put(BPLCON1, (4 + (muls16(sn(i * 90 - t * 22) + (sn(i * 37 + t * 13) >> 1), 2 + (i >> 4)) >> 15)) * 17);
        if (!(i & 3)) put(COLOR(0), seawater[i >> 2]);
    }
}

// ---- the plane ring: one plane is drawn a field; four moments of it are shown together
static void ringview(u16 t, u16 n, u16 lag, const u16 *c, u16 bg) {
    window(4, 0);
    for (u16 i = 0; i < 4; i++) {
        u16 d = i * lag; if (d > t) d = t;
        ptr(BPLPT(i), arena + mulu16((t - d) % n, PLANE));
    }
    put(COLOR(0), bg);
    for (u16 i = 1; i < 16; i++) put(COLOR(i), c[i]);
}
static s16 segs[4 * 160], *sp;
static void line(s16 x0, s16 y0, s16 x1, s16 y1, u16 fill) {
    if ((u16)x0 < 320 && (u16)x1 < 320 && (u16)y0 < 256 && (u16)y1 < 256) goto put_it;
    if (y0 > y1) { s16 s = x0; x0 = x1; x1 = s; s = y0; y0 = y1; y1 = s; }
    if (y1 < 0 || y0 > 255) return;
    s16 dx = x1 - x0, dy = y1 - y0;
    if (y0 < 0) { x0 += divs16(muls16(dx, -y0), dy); y0 = 0; }
    if (y1 > 255) { x1 -= divs16(muls16(dx, y1 - 255), dy); y1 = 255; }
    if (x0 > x1) { s16 s = x0; x0 = x1; x1 = s; s = y0; y0 = y1; y1 = s; }
    if (x1 < 0) return;
    dx = x1 - x0; dy = y1 - y0;
    if (x0 > 319) { if (!fill) return; x0 = x1 = 319; goto put_it; }
    if (x0 < 0) { y0 += divs16(muls16(dy, -x0), dx); x0 = 0; }
    if (x1 > 319) {
        s16 yc = y1 - divs16(muls16(dy, x1 - 319), dx);
        if (fill) { *sp++ = 319; *sp++ = yc; *sp++ = 319; *sp++ = y1; }
        x1 = 319; y1 = yc;
    }
put_it:
    *sp++ = x0; *sp++ = y0; *sp++ = x1; *sp++ = y1;
}

// ---- 2b: one line, turned and repeated: a tunnel of squares with three echoes
static void tunnel(u16 t) {
    u8 *s = arena + mulu16(t % 14, PLANE);
    bl_clear(s, 0, (256 << 6) | 20);
    sp = segs;
    u16 sides = t < B(2) ? 4 : t < B(4) ? 3 : 5;
    s16 px = 0, py = 0;
    for (u16 k = 0; k < 11; k++) {
        u16 z = ((k * 95 + 1045 * 7 - t * 7) % 1045) + 34;
        s16 r = divs16(12800, z), amp = 1080 - z;
        s16 cx = 160 + (muls16(sn(t * 5 + z), amp) >> 18) * 1, cy = 128 + (muls16(cs(t * 4 + z), amp) >> 19);
        cx += muls16(sn(t * 3 + z), z) >> 18;
        u16 a = z + t * 3;
        s16 fx_ = 0, fy = 0;
        for (u16 i = 0; i <= sides; i++) {
            s16 x, y;
            if (i < sides) { x = cx + (muls16(cs(a), r) >> 14); y = cy + (muls16(sn(a), r) >> 14); a += sidestep[sides]; }
            else { x = fx_; y = fy; }
            if (!i) { fx_ = x; fy = y; } else line(px, py, x, y, 0);
            px = x; py = y;
        }
    }
    bl_lines(s, segs, (sp - segs) >> 2, 0);
    ringview(t, 14, 4, tunpal[(t / B(2)) % 3], tunpal[(t / B(2)) % 3][0]);
    captions(t + B(37));
}

// ---- 2a: bars. The copper list is ready; only the pattern behind it moves.
#define KLINE arena
static KefX kefx[286];
#define KBACK (arena + 256)
#define KBARS (arena + 30000L)
#define KCOP (arena + 40000L)
static void kef_prepare(void) {
    wipe(arena, 40000);
    u8 *b = KBACK;                              // two planes of slanted bristles, 288 rows of 44 bytes
    for (u16 y = 0; y < 320; y++) for (u16 x = 0; x < 44; x += 2) {
        u16 w = bristle[(y + x * 4) & 63], v = bristle[(y * 2 + x * 8 + 20) & 63];
        *(u16 *)(b + mulu16(y, 44) + x) = w;
        *(u16 *)(b + 14080 + mulu16(y, 44) + x) = v & w;
    }
    u16 *d = (u16 *)KBARS;
    for (u16 i = 0; i < sizeof(kefbars) / 2; i++) d[i] = kefbars[i];
    for (u16 x = 0; x < 286; x++) {
        kefx[x].bar = KBARS + (x & 15) * 32; kefx[x].dst = KLINE + (x >> 4) * 2; kefx[x].beam = x >> 1;
    }
    for (u16 n = 0; n < 4; n++) {               // four palettes, each its own list
        q = (u16 *)(KCOP + n * 3200); crossed = 0;
        window(5, 0);
        put(BPLCON0, 0x5600); put(DDFSTRT, 0x38);
        put(BPL1MOD, -40); put(BPL2MOD, 4);
        ptr(BPLPT(0), KLINE); ptr(BPLPT(2), KLINE + 40); ptr(BPLPT(4), KLINE + 80);
        ptr(BPLPT(1), b); ptr(BPLPT(3), b + 14080);
        for (u16 i = 0; i < 8; i++) ptr(SPRPT(i), nosprite);
        put(COLOR(0), kefbg[n][0]); put(COLOR(9), kefbg[n][1]); put(COLOR(10), kefbg[n][1]); put(COLOR(11), kefbg[n][2]);
        for (u16 y = 0; y < 64; y++) {
            at(44 + y * 4);
            for (u16 i = 0; i < 7; i++) put(COLOR(1 + i), kefpal[n][(y & 63) * 7 + i]);
        }
        put(0xffff, 0xfffe);
    }
}
static u16 *kefrens(u16 t) {
    u16 *p = (u16 *)(KCOP + ((t / B(2)) & 3) * 3200);
    u32 a = (u32)KBACK + mulu16(t & 63, 44) ;
    // moves 9..: window() is 9, then 4, then 3 x 2 pointers
    p[13 * 2 + 12 + 1] = a >> 16; p[13 * 2 + 12 + 3] = a;
    a += 14080;
    p[13 * 2 + 16 + 1] = a >> 16; p[13 * 2 + 16 + 3] = a;
    return p;
}
static void kef_beam(u16 t) {
    u16 v = t / B(2);
    static const u8 fa[4] = {4, 8, 4, 12}, fb[4] = {3, 5, 7, 2};
    kef_run(kefx, kefsin[v & 3] + ((t * fa[v & 3]) & 511), kefsw[v & 3] + ((0u - t * fb[v & 3]) & 511),
            256);
}

// ---- 3a: five chequered planes, each one bitplane and two rows of memory
static u16 *laybody[2];
// not at the start of the 64K page: the pointers step back below the row
static u8 *layrows(u16 bank) { return (u8 *)(((u32)arena + 65535) & 0xffff0000) + 256 + bank * 512; }
static void layers_prepare(void) {
    static const u8 ptl[5] = {0xe2, 0xe6, 0xea, 0xee, 0xf2};
    for (u16 b = 0; b < 2; b++) {
        q = cop2[b]; crossed = 0;
        window(5, -44);
        for (u16 k = 0; k < 5; k++) ptr(BPLPT(k), layrows(b) + k * 88);
        nosprites();
        for (u16 k = 0; k < 32; k++) put(COLOR(k), 0);  // moves 35..66
        laybody[b] = q;
        for (u16 y = 44; y < 300; y++) {
            if (y == 256) put(0x01fe, 0);       // the wait of line 255 has crossed over
            put((y << 8) | 0xdf, 0xfffe);
            for (u16 k = 0; k < 5; k++) put(ptl[k], 0);
        }
        put(0xffff, 0xfffe);
    }
}
static u16 *layers(u16 t) {
    u16 bank = t & 1, set = (t / B(2)) & 3, fogk, c[5];
    u8 *rows = layrows(bank);
    s16 cam = (t * 5) % 320, k;
    u16 g = (t * 5) / 320, bg = layerbg[set];
    for (k = 0; k < 5; k++) {                   // plane 4 is the farthest
        s16 z = (k + 1) * 320 - cam;
        fogk = imin(z >> 7, 14);
        if (k == 4 && cam < 64) fogk = 16 - (cam >> 5);
        c[k] = mix(layercol[set][(g + k) % 5], bg, fogk);
        if (kick < 6) c[k] = mix(c[k], 0xfff, 6 - kick);
    }
    u16 *w = laybody[bank] - 63;
    *w = bg; w += 2;
    for (k = 1; k < 32; k++, w += 2) *w = c[k & 1 ? 0 : k & 2 ? 1 : k & 4 ? 2 : k & 8 ? 3 : 4];
    u16 wx = sn(t * 3) * 3, wy = cs(t * 4) * 3;     // the camera drifts across the squares
    for (k = 0; k < 5; k++) {
        s16 z = (k + 1) * 320 - cam;
        u16 step = mulu16(z + 24, 200) >> 6;
        u8 *r = rows + k * 88;
        chk_row((u16 *)r, wx + ((g + k) & 1) * 0x4000 - mulu16(step, 160), step);
        chk_col(laybody[bank] + 3 + k * 2, wy - mulu16(step, 128), step, (u16)(u32)r);
    }
    return cop2[bank];
}

// ---- 3b: chequerboards in perspective, full resolution, with three echoes
static void board(s16 *m, s16 cx, s16 cy, s16 cz, u16 size) {
    static s16 pt[4][7][2];
    for (u16 e = 0; e < 4; e++) {               // two edges across u, two across v
        u16 a = e < 2 ? 0 : 1, b = 1 - a;       // column of the axis we walk, and of the other
        s16 ux = muls16(m[a], size) >> 14, uy = muls16(m[3 + a], size) >> 14, uz = muls16(m[6 + a], size) >> 14;
        s16 vx = muls16(m[b], size) >> 14, vy = muls16(m[3 + b], size) >> 14, vz = muls16(m[6 + b], size) >> 14;
        s16 sg = e & 1 ? 1 : -1;
        s16 x = cx * 8 - ux * 3 + sg * vx * 3, y = cy * 8 - uy * 3 + sg * vy * 3, z = cz * 8 - uz * 3 + sg * vz * 3;
        for (u16 i = 0; i < 7; i++) {
            s16 zz = imax(z >> 3, 40);
            pt[e][i][0] = 160 + divs16(muls16(x, 32), zz);
            pt[e][i][1] = 128 + divs16(muls16(y, 32), zz);
            x += ux; y += uy; z += uz;
        }
    }
    // the inner lines run right across; on the rim only the tiles' own edges are drawn
    for (u16 a = 0; a < 4; a += 2) for (u16 i = 0; i < 6; i++) {
        s16 *p = pt[a][i], *r = pt[a + 1][i];
        if (i) line(p[0], p[1], r[0], r[1], 1);
        if (i & 1) line(p[0], p[1], p[2], p[3], 1); else line(r[0], r[1], r[2], r[3], 1);
    }
}
static void boards(u16 t) {
    static s16 m[9], by0[14], by1[14];
    u16 n = t % 14, k = t / B(2);
    u8 *s = arena + mulu16(n, PLANE);
    if (t < 14) { by0[n] = 0; by1[n] = 255; }
    bl_clear(s + by0[n] * 40, 0, ((by1[n] - by0[n] + 1) << 6) | 20);
    sp = segs;
    mat(m, (sn(t * 3 + 128) >> 7) + 40, sn(t * 4) >> 7, t * 2 + (k & 1) * 128);
    s16 z = 330 + (sn(t * 3 + 500) >> 7) - (kick < 10 ? (10 - kick) * 2 : 0);
    if (t < 48) z += (48 - t) * (48 - t) >> 1;
    if (t >= B(7)) z = imax(z - (t - B(7)) * 3, 70);
    board(m, sn(t * 5) >> 9, cs(t * 4) >> 10, z, 520);
    s16 y0 = 255, y1 = 0;
    for (s16 *p = segs + 1; p < sp; p += 2) { if (*p < y0) y0 = *p; if (*p > y1) y1 = *p; }
    if (y1 < y0) y1 = y0 = 0;
    by0[n] = y0; by1[n] = y1;
    bl_lines(s, segs, (sp - segs) >> 2, 1);
    bl_fill(s + (y1 + 1) * 40 - 2, 0, ((y1 - y0 + 1) << 6) | 20);
    ringview(t, 14, 4, boardpal[k & 3], boardpal[k & 3][0]);
    captions(t + B(54));
}

// ---- 4: a glass solid of 32 faces, light through both sides
// The solid turns at 25 Hz: one field draws the edges, the next fills them and works out the next
// pose. The copper carries the picture across the screen at 50 Hz.
#define GLASS(b) (arena + 2048 + (u32)mulu16(b, 3 * PLANE))
static void glenz(u16 t) {
    static s16 m[9], v[30][2], r3[15][3]; static u8 front[32];
    static s16 bx[3][4]; static s16 cur[4]; static u16 cnt[3];
    u16 n = t >> 1, i, k;
    s16 x0, x1, y0, y1; u16 w, h;
    u8 *s; u16 now0 = now();
    if (!t) { cnt[0] = cnt[1] = cnt[2] = 0; for (i = 0; i < 3; i++) { bx[i][0] = bx[i][1] = 10; bx[i][2] = bx[i][3] = 128; } }
    if (!(t & 1)) {
        s = GLASS(n % 3);
        bl_lines(s, segs, cnt[0], 1);
        bl_lines(s + PLANE, segs + 240, cnt[1], 1);
        bl_lines(s + 2 * PLANE, segs + 400, cnt[2], 1);
        u16 b = (n + 1) % 3;                    // clear the buffer after this one: it was shown last field but one
        u8 *c = GLASS(b);
        w = bx[b][1] - bx[b][0] + 1; h = bx[b][3] - bx[b][2] + 1;
        for (i = 0; i < 3; i++) bl_clear(c + i * PLANE + bx[b][2] * 40 + bx[b][0] * 2, 40 - w * 2, (h << 6) | w);
        n = n ? n - 1 : 0;
        probe(45, now0);
    } else {
        u16 b = n % 3;
        s = GLASS(b);
        if (n) {
            w = cur[1] - cur[0] + 1; h = cur[3] - cur[2] + 1;
            for (i = 0; i < 3; i++) bl_fill(s + i * PLANE + cur[3] * 40 + cur[1] * 2, 40 - w * 2, (h << 6) | w);
            for (i = 0; i < 4; i++) bx[b][i] = cur[i];
        }
        // the next pose
        mat(m, t * 4, t * 3, t * 2);
        s16 dist = 440 + (sn(t * 7) >> 8);
        if (t < 64) dist += (64 - t) * 32;
        if (kick < 10) dist -= (10 - kick) * 5;
        if (t > B(10) - 32) dist += (t - (B(10) - 32)) * 40;
        rot3(gvert[0], m, r3[0], 15);
        x0 = 319; x1 = 0; y0 = 255; y1 = 0;
        for (i = 0; i < 15; i++) {              // vertex i + 15 is the opposite of vertex i
            s16 x = r3[i][0], y = r3[i][1], z = r3[i][2];
            s16 f = divs16(66000L, dist + z), g = divs16(66000L, dist - z);
            v[i][0] = 160 + (muls16(x, f) >> 8); v[i][1] = 128 + (muls16(y, f) >> 8);
            v[i + 15][0] = 160 - (muls16(x, g) >> 8); v[i + 15][1] = 128 - (muls16(y, g) >> 8);
        }
        for (i = 0; i < 30; i++) {
            s16 x = v[i][0], y = v[i][1];
            if (x < x0) x0 = x;
            if (x > x1) x1 = x;
            if (y < y0) y0 = y;
            if (y > y1) y1 = y;
        }
        for (i = 0; i < 32; i++) {
            const u8 *f = gface[i];
            s16 *a = v[f[0]], *c = v[f[1]], *d = v[f[2]];
            front[i] = muls16(c[0] - a[0], d[1] - a[1]) - muls16(c[1] - a[1], d[0] - a[0]) > 0;
        }
        s16 *l[3]; l[0] = segs; l[1] = segs + 240; l[2] = segs + 400;
        for (i = 0; i < 60; i++) {
            const u8 *e = gedge[i];
            u8 fa = front[e[2]], fb = front[e[3]];
            k = fa ? 0 : 2;
            s32 p0 = *(l32 *)v[e[0]], p1 = *(l32 *)v[e[1]];
            *(l32 *)l[k] = p0; ((l32 *)l[k])[1] = p1; l[k] += 4;
            if (fa != fb) { *(l32 *)l[1] = p0; ((l32 *)l[1])[1] = p1; l[1] += 4; }
        }
        cnt[0] = (l[0] - segs) >> 2; cnt[1] = (l[1] - segs - 240) >> 2; cnt[2] = (l[2] - segs - 400) >> 2;
        cur[0] = x0 >> 4; cur[1] = x1 >> 4; cur[2] = y0; cur[3] = y1;
        probe(46, now0);
    }
    u8 *show = GLASS(n % 3);
    s16 dx = sn(t * 6) >> 9, dy = (sn(t * 9 + 100) >> 11);
    window(3, -2); put(DDFSTRT, 0x30);
    put(BPLCON1, (dx & 15) * 17);
    show -= (dx >> 4) * 2 + 2 + dy * 40;
    for (i = 0; i < 3; i++) ptr(BPLPT(i), show + i * PLANE);
    captions(t + B(65));
    u16 flash = kick < 6 ? 6 - kick : 0, last = 0xffff;
    const u16 *g = glasspal[(t / B(2)) % 5];
    for (u16 y = 0; y < 32; y++, g += 5) {      // light falls from above
        at(44 + y * 8);
        if (g[0] != last) put(COLOR(0), last = g[0]);
        put(COLOR(2), g[1]); put(COLOR(3), g[2]); put(COLOR(6), g[3]);
        put(COLOR(7), flash ? mix(g[4], 0xfff, flash) : g[4]);
    }
}

// ---- 5: time. 24 moments of a solid in memory; every raster line shows another one
#define TFRAMES 24
#define TDIST 260
#define TBYTES 9216
#define TX 64
#define TY 60
static u16 *timebody[2], *timecol[2];
static void rubber_prepare(void) {
    for (u16 b = 0; b < 2; b++) {
        q = cop2[b]; crossed = 0;
        window(1, -24); ptr(BPLPT(0), blank);
        put(DDFSTRT, 0x58); put(DDFSTOP, 0xb0);
        put(DIWSTRT, 0x2cc1); put(DIWSTOP, 0x2c81);
        timecol[b] = q;
        for (u16 i = 0; i < 26; i++) put(COLOR(0), 0);  // sprites and colours, filled in every field
        put(((TY - 1) << 8) | 0xd1, 0xfffe); put(BPLCON0, 0x2200);
        timebody[b] = q;
        for (u16 y = 0; y < 192; y++) {
            put(((TY - 1 + y) << 8) | 0xd3, 0xfffe);
            for (u16 i = 0; i < 2; i++) { put(BPLPT(i), 0); put(BPLPT(i) + 2, 0); }
            for (u16 i = 1; i < 4; i++) put(COLOR(i), 0);
        }
        at(TY + 192); put(BPLCON0, 0x1200); ptr(BPLPT(0), blank);
        put(0xffff, 0xfffe);
    }
}
static u16 *rubber(u16 t) {
    static u8 rec[2 * TFRAMES * 16]; static s16 m[9], c[3][3], v[8][2];
    static u16 head; static s16 bb[TFRAMES][2];
    u16 b = t & 1, i, slot;
    if (!t) { head = TFRAMES; for (i = 0; i < TFRAMES; i++) { bb[i][0] = 0; bb[i][1] = 191; } }
    head = head ? head - 1 : TFRAMES - 1;
    slot = head;
    u8 *s = arena + (u32)mulu16(slot, TBYTES);
    s16 h = bb[slot][1] - bb[slot][0] + 1;
    bl_clear(s + mulu16(bb[slot][0], 48), 0, ((h * 2) << 6) | 12);
    // the solid: its size changes with the bars, its turning with the beat
    u16 part = t / B(2), u = t - part * B(2);
    const s16 *d0 = tdim[part], *d1 = tdim[part + 1];
    s16 e = ease(u - (B(2) - 48), 48), d[3];
    for (i = 0; i < 3; i++) d[i] = d0[i] + (muls16(d1[i] - d0[i], e) >> 8);
    static u16 ra, rb, rc;
    if (!t) { ra = rb = rc = 0; }
    ra += tspin[part][0]; rb += tspin[part][1]; rc += tspin[part][2];
    mat(m, ra, rb, rc);
    for (i = 0; i < 3; i++) { c[i][0] = muls16(m[i], d[i]) >> 14; c[i][1] = muls16(m[3 + i], d[i]) >> 14; c[i][2] = muls16(m[6 + i], d[i]) >> 14; }
    s16 y0 = 191, y1 = 0;
    for (i = 0; i < 8; i++) {
        s16 x = 0, y = 0, z = TDIST;            // near is +z
        for (u16 k = 0; k < 3; k++) if (i >> k & 1) { x += c[k][0]; y += c[k][1]; z -= c[k][2]; } else { x -= c[k][0]; y -= c[k][1]; z += c[k][2]; }
        x = 96 + divs16(muls16(x, TDIST), z); y = 96 + divs16(muls16(y, TDIST), z);
        v[i][0] = imax(0, imin(191, x)); v[i][1] = imax(0, imin(191, y));
        if (v[i][1] < y0) y0 = v[i][1];
        if (v[i][1] > y1) y1 = v[i][1];
    }
    // a face on axis k is seen when the eye is in front of its plane; its colour is k + 1. Close to
    // edge-on neither side is: 2
    u8 pos[3];
    for (i = 0; i < 3; i++) {
        s32 eye = muls16(m[6 + i], TDIST), face = (s32)d[i] << 14;
        pos[i] = eye > face ? 1 : -eye > face ? 0 : 2;
    }
    s16 *l0 = segs, *l1 = segs + 160;
    for (i = 0; i < 12; i++) {
        const u8 *g = tedge[i];                 // two corners; axis and side of the two faces
        u8 col = 0;
        if (pos[g[2]] == g[3]) col ^= g[2] + 1;
        if (pos[g[4]] == g[5]) col ^= g[4] + 1;
        s32 p0 = *(l32 *)v[g[0]], p1 = *(l32 *)v[g[1]];
        if (col & 1) { *(l32 *)l0 = p0; ((l32 *)l0)[1] = p1; l0 += 4; }
        if (col & 2) { *(l32 *)l1 = p0; ((l32 *)l1)[1] = p1; l1 += 4; }
    }
    bl_lines48(s, segs, (l0 - segs) >> 2, 1);
    bl_lines48(s + 24, segs + 160, (l1 - segs - 160) >> 2, 1);
    bl_fill(s + mulu16(y1, 48) + 46, 0, (((y1 - y0 + 1) * 2) << 6) | 12);
    bb[slot][0] = y0; bb[slot][1] = y1;
    const u16 *tp = timepal[part % 6];
    for (u16 k = 0; k < 2; k++) {
        u16 *r = (u16 *)(rec + (slot + k * TFRAMES) * 16);
        *(l32 *)r = (u32)s;
        for (i = 0; i < 3; i++) {
            s16 z = m[6 + i]; if (z < 0) z = -z;
            r[2 + i] = mix(tp[1 + i * 2], tp[2 + i * 2], z >> 10);
        }
    }
    // how far back in time each line looks
    u16 amt = part == 0 ? 0 : part == 1 ? (u * 22) / B(2) : 22;
    if (part == 5) amt = 22 - (u * 22) / B(2);
    if (amt > t) amt = t;
    const u16 *lag = lagtab[0] + mulu16((part >= 3 && part < 5 ? part - 2 : 0) * 24 + amt, 192);
    time_rows(timebody[b], lag, rec + head * 16, 192, 24);
    q = timecol[b];
    captions(t + B(78));                        // 16 or 24 moves
    u16 *stop = timecol[b] + 52;
    put(COLOR(0), tp[0]);
    while (q < stop) put(0x1fe, 0);
    return cop2[b];
}

static void blackout(u16 t) {
    empty(0x001); nosprites();
    if (t < 72) {
        u16 *d = (u16 *)dotspr;
        spritepos(d, 122, 122, 12, 0);
        ptr(SPRPT(0), d);
        u16 c = mix(0xfff, 0x001, t < 40 ? 0 : (t - 40) >> 1);
        put(COLOR(17), c); put(COLOR(18), mix(c, 0x001, 9)); put(COLOR(19), c);
    }
}
