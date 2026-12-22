// The scenes. scene(t) leaves q at the end of the head; everything big was built by main() before.

// ==== held buffers: 5 planes of 40 bytes a row. Control plane all ones = "keep what the pixel to the
// left has". Every other pixel is free: the video chip fills the shapes.
#define HROW 200
#define AR 85                            // rows of three lines
static u8 *hb(u16 i, u16 rows) { return arena + mulu16(i, mulu16(rows, HROW)); }
// Four buffers go round: one is shown, one is ready, one is drawn, one is cleared. The zero plane never changes
static void hclear(u8 *b) { bl_set(b, 80, (AR << 6) | 60, 0); }
static void hkeep(u8 *b) { bl_set(b + 160, 160, (AR << 6) | 20, 0xffff); }
// which component the kept pixels "modify" (to zero): 0 blue, 1 red, 2 green. The zero plane is plane 3
static void hview(u8 *b, u16 world) {
    for (u16 i = 0; i < 4; i++) ptr(BPLPT(i), b + i * 40);
    ptr(BPLPT(4), b + (world == 1 ? 120 : 160)); ptr(BPLPT(5), b + (world == 0 ? 120 : 160));
}
// a body: rows of n lines, colours of the row first, each row fetched n times
static u16 *hrow(u16 y, u16 n, u16 next, const u16 *col, u16 c0, u16 cn) {
    before(y);
    for (u16 i = 0; i < cn; i++) put(COLOR(c0 + i), col ? col[i] : 0);
    mods(-40); before(y + n - 1); mods(next);
    return q;
}

// ---- 0: curtains of light. The whole picture is ten pixels a row
static s16 swing[3][512];
static u16 *aucop;
#define HLISTS (arena + 68000L)           // behind the four buffers
static void aurora_prepare(void) {
    for (u16 i = 0; i < 4; i++) hkeep(hb(i, AR));
    for (u16 i = 0; i < 512; i++) {
        swing[0][i] = sn(i * 4) >> 8; swing[1][i] = sn(i * 8) >> 9; swing[2][i] = (sn(i * 4 + 300) >> 10) + (sn(i * 12) >> 11);
    }
    aucop = q = (u16 *)HLISTS;
    for (u16 r = 0; r < AR; r++) {
        u16 c[5]; for (u16 k = 0; k < 5; k++) c[k] = auramp[k][r];
        hrow(44 + r * 3, 3, 160, c, 1, 5);
    }
    endlist();
}
static void aurora(u16 t) {
    u8 *b = hb(t & 3, AR), *show = hb((t + 3) & 3, AR), *next = hb((t + 1) & 3, AR);
    static const u8 col[8] = {1, 2, 3, 4, 5, 2, 3, 5};      // two edges on one pixel: 2 | 3 and 3 | 4 (see colour 7) stay bright
    static const s8 gap[8] = {0, 28, 42, 52, 72, 0, 16, 34};
    s16 k = kick < 10 ? 10 - kick : 0;
    hclear(next);                           // the blitter clears while the processor draws
    for (u16 e = 0; e < 8; e++) {
        u16 two = e >= 5, ph = (two ? t * 2 : t) + 40;
        if (e == 5) hkeep(next);
        if (two && t < B(2)) break;
        s16 x = (two ? 216 : 66) + gap[e] + (e == 2 || e == 6 ? k : 0) + (256 - ease(t - (two ? B(2) : 0), 100)), r = two ? 56 : 96;
        edge_rows(b, swing[two] + (ph & 255), swing[1 + two] + ((e * 7 + t * 3) & 255), x, x < r || x + r > 319, col[e]);
    }
    // the curtain opens from one row
    s16 open = t < 40 ? 1 : 1 + (ease(t - 40, 180) * 41 >> 8);
    if (t > B(4) - 24) open = imax(0, (B(4) - t) * 42 / 24);
    head(0x6a00, 160);
    put(COLOR(7), 0x0fc);
    captions(t);
    if (t < 6 || !open) { put(BPLCON0, 0x200); endlist(); return; }
    u16 r0 = 42 - open, r1 = 43 + open; if (r1 > AR) r1 = AR;
    put(DIWSTRT, ((44 + r0 * 3) << 8) | 0x81); put(DIWSTOP, (((44 + r1 * 3) & 255) << 8) | 0xc1);
    hview(show + mulu16(r0, HROW), 1);
    body(aucop + r0 * 24);      // the rows above the window are not fetched
}

// ==== pictures: 15 new base colours on every raster line
#define PULL 40
#define HELDN(id) ((id) ? 10 : 12)
static s16 pulled;
static const u16 *greens[2];
static void picture_prepare(u16 id, const u8 *file) {
    const w16 *p = (const w16 *)(file + PIC), *g;
    u16 n = id == 0 ? 12 : id == 6 ? 10 : 0, y, i;
    q = piclist[id & 1];
    g = p + mulu16(256, 15 - n);
    if (n) greens[id != 0] = piclist[id & 1] + 8300;
    for (y = 0; y < 256; y++) {
        before(44 + y);
        for (i = 1; i <= n; i++) { u16 v = *g++; ((u16 *)greens[id != 0])[mulu16(i - 1, 256) + y] = v; put(COLOR(i), v | 0x203); }
        for (; i < 16; i++) { u16 v = *p++; put(COLOR(v >> 12), v & 0xfff); }
    }
    endlist();
}
// one word column of six planes: the masked part from s, the rest becomes "keep"
static void column(u8 *s, u8 *d, u16 w, u16 mask) {
    s += w * 2; d += w * 2;
    wait_blit();
    CUST(BLTAFWM) = mask; CUST(BLTCON1) = 0; CUST(BLTAMOD) = 38; CUST(BLTDMOD) = 38; CUST(BLTBDAT) = ~mask;
    CUST(BLTCON0) = 0x09f0; CUSTL(BLTAPT) = (u32)s; CUSTL(BLTDPT) = (u32)d; CUST(BLTSIZE) = 1;       // 1024 rows
    wait_blit();
    CUST(BLTCON0) = 0x09fc; CUST(BLTSIZE) = (256 << 6) | 1;
    wait_blit();
    CUST(BLTCON0) = 0x09f0; CUST(BLTSIZE) = (256 << 6) | 1;
    wait_blit();
    CUST(BLTAFWM) = 0xffff;
}
// the skin: red and blue of a whole band are one colour register, so a wave costs one blit a band
static void skin(u16 t, u16 id, u16 len) {
    u16 n = HELDN(id), i, late = id ? B(2) : 60, part = id ? (t > late ? (t - late) / B(2) : 0) : 0;
    u16 *l = piclist[id & 1] + 3;
    static const u8 rate[3] = {3, 5, 6}, mod[3] = {0, 2, 4};
    if (part > 2) part = 2;
    wait_blit();
    CUST(BLTCON1) = 0; CUST(BLTBMOD) = 0; CUST(BLTDMOD) = 62; CUST(BLTAMOD) = mod[part];
    CUST(BLTADAT) = 0x203;
    for (i = 0; i < n; i++, l += 2) {
        u16 on = late + (id ? i % 5 : i % 6) * 14;          // it runs from the tail to the head
        wait_blit();
        CUSTL(BLTBPT) = (u32)(greens[id != 0] + i * 256); CUSTL(BLTDPT) = (u32)l;
        if (t < on) CUST(BLTCON0) = 0x05fc;
        else {
            u16 a = (t - on) * rate[part] + (i % (n >> 1)) * 22 + (i >= n >> 1 ? 96 : 0) + (kick < 8 ? (8 - kick) * 5 : 0);
            CUST(BLTCON0) = 0x0dfc; CUSTL(BLTAPT) = (u32)(huetab + part * 1280 + (255 - (a & 255)));
        }
        CUST(BLTSIZE) = (256 << 6) | 1;
    }
}
static void picture(u16 id, u16 t, u16 len) {
    u8 *src = id == 1 || id == 7 ? arena : pic, *dst = id == 1 || id == 7 ? pic : arena;
    if (t == 0) { CUST(BLTCON1) = 0; bl_set(dst, 0, 20, 0); pulled = 0; dark(); return; }
    if (t == 1) { bl_set(dst + 4 * PLANE, 0, (256 << 6) | 20, 0xffff); bl_set(dst + 5 * PLANE, 0, (256 << 6) | 20, 0); }
    else if (t <= PULL) {
        s16 c = t == PULL ? 40 : ease(t - 1, PULL + 4) * 40 >> 8;
        for (; pulled < c; pulled++) column(src, dst, pulled >> 1, pulled & 1 ? 0xffff : 0xff00);
    }
    if (t > len - 26) {                             // and it melts back into its left edge
        s16 c = 40 - (ease(t - (len - 26), 25) * 40 >> 8);
        while (pulled > c) { pulled--; column(pic, pic, pulled >> 1, pulled & 1 ? 0xff00 : 0); }
    }
    head(0x6a00, 0);
    if ((id == 0 || id == 6) && t < len - 26) skin(t, id, len);
    if (id == 7) captions(t + B(92));
    else if (id == 1 || id == 2 || id == 6) {
        s16 u = t - 60, x = u < 0 ? -48 : (u >> 1) + (u >> 2) - 48 + (sn(t * 7) >> 10), y = 70 + (sn(t * 9) >> 9) + (sn(t * 5 + 200) >> 9);
        if (id == 1) y += 40;
        if (id == 6) y -= 24;
        butterfly(x, y, t);
    } else nosprites();
    u8 *b = t <= PULL + 1 ? dst : pic;
    for (u16 i = 0; i < 6; i++) ptr(BPLPT(i), b + mulu16(i, PLANE));
    body(piclist[id & 1]);
}

// ==== chunky: 80 x 64 pixels of 4096 colours. A pixel is a word; blits turn four words into four
// planes. Seven planes are switched on: the chip fetches four and takes the two control planes from
// registers, where they never change: G R B B.
#define CHUNK arena
#define CX (arena + 10240L)
#define CY (arena + 12800L)
#define CPL(b) (arena + 15360L + mulu16(b, 10240))
#define CFREE (arena + 36000L)
#define CHUNK2 (arena + 112000L)
static u16 *cklist, *lamplist;
static void lists_prepare(void) {
    for (u16 k = 0; k < 2; k++) {
        q = k ? lamplist : cklist;
        for (u16 r = 0; r < 64; r++) hrow(44 + r * 4, 4, k ? 2 : 0, 0, 0, 0);
        endlist();
    }
}
static void ckhead(u8 *planes, u16 size, u16 wob) {
    head(0x7a00, -40);
    put(BPLCON1, wob * 17);
    put(0x118, 0xbbbb); put(0x11a, 0xcccc);
    for (u16 i = 0; i < 4; i++) ptr(BPLPT(i), planes + i * size);
}
static u8 *chunky;               // the picture that is being turned into planes
static void c2p(u16 s, u16 h, u16 b) {
    u8 *c = chunky + (h ? 5120 : 0), *p = CPL(b) + (h ? 1280 : 0);
    wait_blit();
    CUST(BLTCDAT) = s < 2 ? 0xff00 : 0xf0f0;
    if (s < 2) {
        CUST(BLTAMOD) = 4; CUST(BLTBMOD) = 4; CUST(BLTDMOD) = 0;
        if (!s) { CUST(BLTCON0) = 0x0de4; CUST(BLTCON1) = 0x8000; CUSTL(BLTAPT) = (u32)c; CUSTL(BLTBPT) = (u32)(c + 4); CUSTL(BLTDPT) = (u32)CX; }
        else { CUST(BLTCON0) = 0x8de4; CUST(BLTCON1) = 2; CUSTL(BLTAPT) = (u32)(c + 5120 - 6); CUSTL(BLTBPT) = (u32)(c + 5120 - 2); CUSTL(BLTDPT) = (u32)(CY + 2560 - 2); }
        CUST(BLTSIZE) = (640 << 6) | 2;
    } else {
        u8 *x = s < 4 ? CX : CY; p += s < 4 ? 5120 : 0;
        CUST(BLTAMOD) = 2; CUST(BLTBMOD) = 2; CUST(BLTDMOD) = 0;
        if (!(s & 1)) { CUST(BLTCON0) = 0x0de4; CUST(BLTCON1) = 0x4000; CUSTL(BLTAPT) = (u32)x; CUSTL(BLTBPT) = (u32)(x + 2); CUSTL(BLTDPT) = (u32)(p + 2560); }
        else { CUST(BLTCON0) = 0x4de4; CUST(BLTCON1) = 2; CUSTL(BLTAPT) = (u32)(x + 2560 - 4); CUSTL(BLTBPT) = (u32)(x + 2560 - 2); CUSTL(BLTDPT) = (u32)(p + 1280 - 2); }
        CUST(BLTSIZE) = (640 << 6) | 1;
    }
}
// field t: which half is drawn, which half of which picture is turned into planes, what is shown
#define CKHALF u16 h = t & 1, f = t >> 1, cb = h ? f & 1 : (f - 1) & 1
static void ckshow(u16 t, u16 wob) { ckhead(CPL(((t >> 1) - 1) & 1), 2560, wob); if (t < 4) put(BPLCON0, 0x200); }

// textures: RGB4 words -> screen words, darker by shade
static const u8 dim[6] = {16, 13, 10, 7, 4, 2};
static void shade(const u16 *s, u16 *d, u16 w, u16 h, u16 stride, u16 dup, u16 k) {
    u16 nr[16], ng[16], nb[16];
    for (u16 i = 0; i < 16; i++) {
        u16 v = (mulu16(i, dim[k]) + 8) >> 4;
        nr[i] = v << 8; ng[i] = v << 4; nb[i] = (mulu16(i, dim[k] + (k ? 2 : 0)) + 8) >> 4;     // shadows are a little blue
    }
    for (u16 y = h; y; y--) {
        u16 *e = d;
        for (u16 x = w; x; x--) {
            u16 c = *s++; c = swz[nr[c >> 8] | ng[(c >> 4) & 15] | nb[c & 15]];
            if (dup) { d[w] = c; w16 *r = (w16 *)((u8 *)d + mulu16(h, stride)); r[0] = c; r[w] = c; }
            *d++ = c;
        }
        d = (u16 *)((u8 *)e + stride);
    }
}
// a map file is opcodes, then displacements: weave them, with an RTS after every eight rows
static void mapcode(const u8 *file, u16 *c) {
    const w16 *o = (const w16 *)file, *d = o + 5120;
    for (u16 k = 0; k < 8; k++) { for (u16 i = 640; i; i--) { *c++ = *o++; *c++ = *d++; } *c++ = 0x4e75; }
}
#define EIGHT 2562
static void maprun(u16 t, const u8 *mc, const u32 *bases) {
    CKHALF; chunky = CHUNK;
    u16 *d = (u16 *)(CHUNK + (h ? 5120 : 0));
    mc += h ? 4 * EIGHT : 0;
    for (u16 i = 0; i < 4; i++, mc += EIGHT) { c2p(i, h ^ 1, cb); d = map_run(mc, d, bases); }
    c2p(4, h ^ 1, cb); c2p(5, h ^ 1, cb);
}
#define TEX(k) (pool + ((u32)(k) << 15))
#define CODE2 (pack + 100)
#define CODE3 (pack + 22000)
// ---- 3: through the eye, a tunnel; then a second one
static void mapped(u16 t) {
    if (!t) { dark(); return; }
    u32 b[6]; u16 p = t & ~1, two = t >= B(4);
    u16 u = two ? (sn(p * 3) >> 9) : p >> 1, v = p + (p >> 1);
    if (two) v += p >> 1;
    u32 o = mulu16(v & 63, 256) + (u & 63) * 2;
    for (u16 i = 0; i < 6; i++) b[i] = (u32)TEX(i) + o;
    maprun(t, two ? CODE2 : code, b);
    ckshow(t, 0);
    nosprites();
    body(cklist);
}
// ---- 3b: the eye itself follows the butterfly
#define EYETEX(k) (CFREE + 10240 + ((k) >> 1) * 16384L + ((k) & 1) * 128)
static void eyeball(u16 t) {
    u32 b[6]; u16 p = t & ~1;
    s16 fx = 136 + (sn(p * 5) >> 7), fy = 88 + (sn(p * 7 + 200) >> 8);
    s16 u = (fx - 136) >> 4, v = (fy - 88) >> 4;
    u = imax(-8, imin(7, -u)); v = imax(-6, imin(6, -v));
    s32 o = muls16(v, 256) + u * 2;
    for (u16 i = 0; i < 5; i++) b[i] = (u32)EYETEX(i) + o;
    b[5] = (u32)CFREE;
    maprun(t, CODE3, b);
    ckshow(t, 0);
    butterfly(fx - 24 + 24, fy - 40, t);
    body(cklist);
}

// ---- 6: rotozoom. One row of moves is written a picture, and every row runs it from another start
static void rotozoom(u16 t) {
    static u16 row[161], st[64]; CKHALF; chunky = CHUNK;
    u16 a = f * 9, i;
    s16 z = 300 + (sn(f * 11) >> 6) + (kick < 8 ? (8 - kick) * 6 : 0);
    if (!h) {
        s16 du = muls16(cs(a), z) >> 14, dv = muls16(sn(a), z) >> 14; u16 u = 0, v = 0, *c = row;      // 8.8
        for (i = 80; i; i--) {
            *c++ = 0x34e8; *c++ = ((v & 0x7f00) << 1) + ((u >> 7) & 254) - 32768;
            u += du; v += dv;
        }
        *c = 0x4e75;
        u = f * 300 - muls16(du, 40) + muls16(dv, 32); v = f * 170 - muls16(dv, 40) - muls16(du, 32);
        for (i = 0; i < 64; i++) { st[i] = ((v & 0x7f00) << 1) + ((u >> 7) & 254); u -= dv; v += du; }
    }
    u16 *d = (u16 *)(CHUNK + (h ? 5120 : 0)); u16 *s = st + (h ? 32 : 0);
    for (i = 0; i < 4; i++, s += 8) { c2p(i, h ^ 1, cb); d = roto_rows(row, d, pool + 32768, s, 8); }
    c2p(4, h ^ 1, cb); c2p(5, h ^ 1, cb);
    if (t > 3) ckshow(t, 0); else ckhead(CPL(0), 2560, 0);
    nosprites(); body(cklist);
}

// ---- 5: a cube, texture mapped with perspective. The texture place is worked out exactly on a grid of
// 16 x 8 pixels, one division each, and runs straight inside a cell. A picture takes three fields; each
// of them takes bands of eight rows from the queue until its time is up.
#define CUBETEX(k) ((k) < 2 ? CFREE + 10240 + ((k) << 15) : pool + 131072 + (((k) - 2) << 15))
#define FOC 74
#define HS 40
// p: n.r, u.r, v.r at the grid point of band 0 on the left border, their steps to the right, limit, offsets
typedef struct { s16 p[9], down[3], y0, y1; s32 num; const u16 *tex; u8 band[10][2]; } Face;
static Face fc[3]; static s16 lim[3][64][2], node[2][8 * 2]; static u16 nf, facenow, bandy, which, posed, boxed[2] = {0x0040, 0x0040};
#define TEXK (62 * 256 / (2 * HS))
// the grid points of this row that this band or the next one needs
static void cubenodes(Face *F, u16 c0, u16 c1, s16 *o) {
    tex_nodes(F->p, o + c0 * 2, F->num, c1 - c0 + 2, c0);
    F->p[0] += F->down[0]; F->p[1] += F->down[1]; F->p[2] += F->down[2];
}
static void cubepose(u16 t, u16 buf) {
    static s16 m[9], q8[3][3]; s16 T[3], D[3], off[3]; u16 i, k;
    mat(m, t * 3, t * 4 + (sn(t * 2) >> 7), t * 2);
    T[0] = sn(t * 4) >> 9; T[1] = sn(t * 6 + 100) >> 10; T[2] = 240 + (sn(t * 3) >> 9) - (kick < 8 ? (8 - kick) : 0);
    if (t < 64) T[2] += (64 - t) * (64 - t) >> 3;
    if (t > B(8) - 40) T[2] += (t - (B(8) - 40)) * 8;
    // for every axis of the cube: its distance from us, and its pace through the texture along x, y, z
    for (k = 0; k < 3; k++) {
        D[k] = (muls16(m[k], T[0]) + muls16(m[k + 3], T[1]) + muls16(m[k + 6], T[2])) >> 10;       // *16
        off[k] = (muls16(D[k], TEXK) >> 4) - 32 * 256;
        for (i = 0; i < 3; i++) q8[k][i] = muls16(m[i * 3 + k], TEXK) >> 14;
    }
    s16 vx[8], vy[8], e[3][3];
    for (k = 0; k < 9; k++) e[k / 3][k % 3] = m[k] * (HS / 8) >> 8;      // half an edge, *8
    s16 y0 = 64 * 16, y1 = 0;
    for (i = 0; i < 8; i++) {
        s16 x = T[0] << 3, y = T[1] << 3, z = T[2] << 3;
        for (k = 0; k < 3; k++) if (i >> k & 1) { x += e[0][k]; y += e[1][k]; z += e[2][k]; } else { x -= e[0][k]; y -= e[1][k]; z -= e[2][k]; }
        vx[i] = divs16(muls16(x, FOC * 16), z) + 40 * 16; vy[i] = divs16(muls16(y, FOC * 16), z) + 32 * 16;   // 12.4
        y0 = imin(y0, vy[i]); y1 = imax(y1, vy[i]);
    }
    boxed[buf] = imax(y0 >> 4, 0) << 8 | imin((y1 >> 4) + 1, 64);       // the rows to wipe next time
    nf = 0;
    for (u16 ax = 0; ax < 3; ax++) {
        u16 sd = D[ax] < 0;                             // the side that can face us
        s16 num = HS * 16 - (sd ? -D[ax] : D[ax]);      // its distance along its normal, *16
        if (num >= -40) continue;
        u16 a = ax == 2 ? 0 : ax + 1, b = 3 - ax - a;
        Face *F = &fc[nf];
        s16 n[3]; for (k = 0; k < 3; k++) n[k] = sd ? m[k * 3 + ax] : -m[k * 3 + ax];
        s16 n0 = n[0] >> 6, n1 = n[1] >> 6, n2 = n[2] >> 6, *A = q8[a], *C = q8[b];
        F->p[0] = -40 * n0 - 32 * n1 + FOC * n2; F->p[1] = -40 * A[0] - 32 * A[1] + FOC * A[2]; F->p[2] = -40 * C[0] - 32 * C[1] + FOC * C[2];
        F->p[3] = n0 << 4; F->p[4] = A[0] << 4; F->p[5] = C[0] << 4;
        F->down[0] = n1 << 3; F->down[1] = A[1] << 3; F->down[2] = C[1] << 3;
        F->p[6] = num * 3; F->p[7] = off[a]; F->p[8] = off[b];     // a grid point far off the face must not turn round
        F->num = (s32)num << 15;
        s16 li = (muls16(n[0], -80) + muls16(n[1], -110) + muls16(n[2], -190)) >> 14;       // light from the upper left, behind us
        k = li > 175 ? 0 : li > 105 ? 1 : li > 40 ? 2 : 3;
        F->tex = (const u16 *)CUBETEX(k) + (((ax + sd) & 3) << 6);
        // its outline: a span for every row
        u16 c[4]; u16 o = sd << ax; c[0] = o; c[1] = o | 1 << a; c[2] = o | 1 << a | 1 << b; c[3] = o | 1 << b;
        s16 (*L)[2] = lim[nf], ya = 64, yb = 0; u16 clip = 0;
        span_clear(L);
        for (i = 0; i < 4; i++) {
            s16 x0 = vx[c[i]], y0 = vy[c[i]], x1 = vx[c[(i + 1) & 3]], y1 = vy[c[(i + 1) & 3]];
            u16 side = sd ^ 1;
            if (y0 > y1) { s16 s = x0; x0 = x1; x1 = s; s = y0; y0 = y1; y1 = s; side ^= 1; }
            if (x0 < 0 || x1 < 0 || x0 > 80 * 16 || x1 > 80 * 16) clip = 1;
            s16 r0 = (y0 + 7) >> 4, r1 = (y1 + 7) >> 4;     // rows whose centre lies on the edge
            if (r0 >= r1) continue;
            s16 dy = y1 - y0; if (dy < 8) dy = 8;
            s16 q8 = divs16((s32)(x1 - x0) << 8, dy);        // 8.8
            s32 x = ((s32)x0 << 8) + muls16(q8, r0 * 16 + 8 - y0), sl = (s32)q8 << 4;
            if (r0 < ya) ya = r0;
            if (r1 > yb) yb = r1;
            if (r0 < 0) { x -= muls16(r0, sl >> 4) << 4; r0 = 0; }
            if (r1 > 64) r1 = 64;
            if (r0 < r1) edge_span(&L[r0][side], (x << 4) + 0x7fff, sl << 4, r1 - r0);
        }
        ya = imax(ya, 0) & ~7; yb = imin(yb, 64);
        if (yb <= ya) continue;
        for (i = ya >> 3; i; i--) { F->p[0] += F->down[0]; F->p[1] += F->down[1]; F->p[2] += F->down[2]; }
        F->y0 = ya; F->y1 = yb;
        if (clip) span_clip(L[ya], yb - ya);
        span_bands(L[ya], F->band[ya >> 3], (yb - ya + 7) >> 3);
        nf++;
    }
    facenow = 0; bandy = nf ? fc[0].y0 : 0;
}
static void stagecopy(void) {
    for (u16 i = 0; i < 2; i++) {
        wait_blit();
        CUST(BLTCON0) = 0x09f0; CUST(BLTCON1) = 0; CUST(BLTAMOD) = 0; CUST(BLTDMOD) = 0;
        CUSTL(BLTAPT) = (u32)CFREE; CUSTL(BLTDPT) = (u32)(i ? CHUNK2 : CHUNK); CUST(BLTSIZE) = (128 << 6) | 40;
    }
}
static void cubeshow(u16 t) {
    if (!t) { dark(); nf = posed = 0; boxed[0] = boxed[1] = 64; stagecopy(); return; }
    u16 begin = now(), h = t % 3, f = t / 3, cb = (f - 1) & 1, st = h * 4, se = st + 4;
    u8 *target = f & 1 ? CHUNK2 : CHUNK; chunky = f & 1 ? CHUNK : CHUNK2;
    #define STEP c2p(st % 6, st >= 6, cb); st++
    if (!h && !posed) cubepose(t, f & 1);
    if (!h) posed = 0;
    if (h == 2) {       // the other picture is in planes by now: put the stage back where the cube was
        u16 b0 = boxed[~f & 1] >> 8, b1 = (boxed[~f & 1] & 255) - b0;
        wait_blit();
        CUST(BLTCON0) = 0x09f0; CUST(BLTCON1) = 0; CUST(BLTAMOD) = 0; CUST(BLTDMOD) = 0;
        CUSTL(BLTAPT) = (u32)CFREE + mulu16(b0, 160); CUSTL(BLTDPT) = (u32)chunky + mulu16(b0, 160); CUST(BLTSIZE) = (b1 << 7) | 40;
    }
    while (facenow < nf && (h == 2 || (u16)(begin - now()) < 10000)) {
        Face *F = &fc[facenow];
        if (st < se && !(CUST(DMACONR) & 0x4000)) { STEP; }
        u16 b = bandy >> 3, c0 = F->band[b][0], c1 = F->band[b][1];
        if (c0 <= c1) {
            u16 last = bandy + 8 >= F->y1 || F->band[b + 1][0] > F->band[b + 1][1];
            if (bandy == F->y0) cubenodes(F, c0, c1, node[which ^ 1]);
            cubenodes(F, last ? c0 : imin(c0, F->band[b + 1][0]), last ? c1 : imax(c1, F->band[b + 1][1]), node[which]);
            tex_cells((u16 *)(target + mulu16(bandy, 160)) + (c0 << 4), lim[facenow][bandy], node[which ^ 1] + c0 * 2, node[which] + c0 * 2, F->tex, c0 << 4, c1 - c0 + 1);
            which ^= 1;
        }
        bandy += 8;
        if ((s16)bandy >= F->y1) { facenow++; bandy = facenow < nf ? fc[facenow].y0 : 0; }
    }
    while (st < se) { STEP; }
    if (h == 2 && (u16)(begin - now()) < 5000) { cubepose(t + 1, ~f & 1); posed = 1; }     // time to spare: the next picture
    ckhead(CPL(h == 2 ? cb : cb ^ 1), 2560, 0); if (t < 9) put(BPLCON0, 0x200);
    if (t < 9) nosprites(); else butterfly(136 + (muls16(cs(t * 6), 150) >> 14), 82 + (sn(t * 9) >> 8), t);
    body(cklist);
}

// ---- 4: three lamps. Red, green and blue are three pictures that move on their own; the blitter
// takes every fourth column from each, and the video chip adds the light
#define LSIZE 2688
#define LBUF(b) (arena + 4 + mulu16(b, 4 * LSIZE + 4))
#define LDISC (arena + 21600L)
#define LRINGS (arena + 21600L + 40960L)
static void lampshow(u16 t) {
    if (!t) { dark(); return; }
    if (t == B(8) - 1) { CUST(INTENA) = 0x0040; blit_queue = 0; dark(); return; }
    u8 *d = LBUF(t & 1), *s[3]; u16 w = 80, x[3], y[3], i, pl = 5120 * 2, c;
    u16 part = t < B(3) ? 0 : t < B(6) ? 1 : 2;
    if (part < 2) {
        s16 in = ease(t, 80);
        for (c = 0; c < 3; c++) {
            u16 a = t * (part ? 3 : 5) + c * 341, b = part ? t * 4 + c * 341 + 100 : a;
            s16 r = part ? 120 : 66 + (sn(t * 3) >> 9);
            x[c] = 160 + (muls16(cs(a), r) >> 14) + (part ? 0 : (256 - in) >> 1);
            y[c] = 32 + (muls16(sn(b), part ? 30 : 23) >> 14);
            s[c] = part ? LRINGS : LDISC;
        }
    } else {
        u16 u = t - B(6); w = 48; pl = 3072;
        s16 k = 256 - ease(u, B(1));                // the plates meet
        if (u > B(2) - 40) k = -(s16)ease(u - (B(2) - 40), 40);
        for (c = 0; c < 3; c++) { s[c] = LDISC + mulu16(c, 12288); y[c] = 0; }
        x[0] = 32 + (muls16(k, 30) >> 8); x[1] = 32 + (muls16(k, sn(t * 8) >> 9) >> 8); x[2] = 32 - (muls16(k, 30) >> 8);
    }
    for (c = 0; c < 3; c++) s[c] += mulu16(y[c], w) + (x[c] >> 4) * 2;
    #define SH(c) ((x[c] & 15) << 12)
    // left shift by n = right shift by 16 - n, one word further on
    u16 sh[3]; for (c = 0; c < 3; c++) { u16 r = x[c] & 15; if (r) sh[c] = (16 - r) << 12; else { sh[c] = 0; s[c] -= 2; } }
    // the eight blits run one after the other from the blitter's own interrupt
    static u16 bq[2][8 * 11 + 1]; u16 *e = bq[t & 1];
    #define L32(v) *(l32 *)e = (u32)(v); e += 2
    for (i = 0; i < 4; i++) {
        u8 *o = d + mulu16(i, LSIZE) - 2;
        *e++ = 0x0de4 | sh[1]; *e++ = sh[0]; L32(s[0] + i * (u32)pl); L32(s[1] + i * (u32)pl); *e++ = w - 42; *e++ = w - 42; L32(o); *e++ = 0x8888;   // green, else red
        *e++ = 0x0de4 | sh[2]; *e++ = 0;     L32(o); L32(s[2] + i * (u32)pl); *e++ = 0; *e++ = w - 42; L32(o); *e++ = 0x3333;                      // blue, else what is there
    }
    *e = 0;
    wait_blit(); CUST(BLTDMOD) = 0; CUST(INTREQ) = 0x40; CUST(INTENA) = 0x8040;
    blit_queue = bq[t & 1]; blit_next();
    // t's picture is finished well before field t + 1 begins
    ckhead(d, LSIZE, 0); if (t < 2) put(BPLCON0, 0x200);
    nosprites(); body(lamplist);
}

// ==== 1: vines. Square columns: three pixels a row each, the colours of the two sides from the Copper
#define VCOP(b) ((u16 *)(HLISTS + mulu16(b, 4200)))
static s16 vsway[512];
static void vines_prepare(void) {
    s16 *d = (s16 *)pool;
    for (u16 w = 0; w < 3; w++) for (u16 a = 0; a < 1024; a++) {
        u16 k = a >> 8; s16 p = (a & 255) - 128;
        d[0] = -(muls16(cs(p), 41) >> 14); d[1] = muls16(sn(p), 41) >> 14; d[2] = -d[0];
        d[1] = imax(d[0] + 1, imin(d[2] - 1, d[1]));       // two edges on one pixel would mix their numbers
        d[3] = vinepal[w][(3 - k) & 3][(p + 128) >> 3]; d[4] = vinepal[w][(4 - k) & 3][(p + 384) >> 3];
        d += 8;
    }
    for (u16 i = 0; i < 512; i++) vsway[i] = sn(i * 8) * 9L >> 14;
    for (u16 b = 0; b < 4; b++) {
        q = VCOP(b);
        for (u16 r = 0; r < AR; r++) hrow(44 + r * 3, 3, 160, 0, 1, 6);
        endlist();
    }
}
static void vines(u16 t) {
    if (!t) { dark(); return; }
    u16 world = (t / B(2)) % 3, k;
    u8 *b = hb(t & 3, AR), *next = hb((t + 1) & 3, AR);
    hclear(next);
    const u16 *tab = (const u16 *)(pool + ((u32)world << 14));
    for (k = 0; k < 3; k++) {
        if (k == 2) hkeep(next);
        s16 tw = 64 + (sn(t * 3 + k * 260) >> 7);       // how tightly it is twisted, a row, in 1/16 of a step
        if (k == 1) tw = -tw;
        u16 a = (((k == 1 ? -t * 6 : t * 5) + k * 170) << 4) - 42 * tw, g = (t + (t >> 1) + k * 40) & 127;
        s16 grown = imin(AR / 5, (s16)(t - k * 30) / 5);        // they grow down from the top, five rows at a time
        if (t > B(8) - 60) grown = imin(grown, (B(8) - 10 - t) * 2 / 5);
        if (grown > 0) vine_rows(b, VCOP(t & 3) + 3 + k * 4, a, tw, vsway + g, 58 + k * 102, tab, grown, k);
    }
    head(0x6a00, 160);
    nosprites();
    put(DIWSTOP, 0x2bc1);                   // 85 rows of three lines: one line less than the screen
    hview(hb((t + 3) & 3, AR), ((t - 1) / B(2)) % 3);
    if (t < 4) put(BPLCON0, 0x200);
    body(VCOP((t + 3) & 3));
}

// ==== 2: the canyon. Eighty lines of sight, each one a piece of code that main() writes before: 24 looks
// into the map, front to back. A picture takes three fields
#define CMAP pool
#define RAYB (RSTEPS * 20 + (FOGS - 1) * 4 + 2)         // bytes of code a ray
#define RCODE (pool + 114000L)
static u16 xt[RSTEPS][64];
static void canyon_prepare(const u16 *m) {      // 128 x 128 words -> 256 x 222
    for (u16 y = 0; y < 222; y++) {
        const u16 *s = m + ((y & 127) << 7); u16 *d = (u16 *)(CMAP + mulu16(y, 512));
        for (u16 x = 0; x < 128; x++) d[x + 128] = d[x] = s[x];
    }
    u16 *c = (u16 *)RCODE;
    for (s16 r = 0; r < 80; r++) {
        u16 fog = 0;
        for (u16 i = 0; i < RSTEPS; i++) {
            s16 z = rayz[i], u = (muls16(z, (r * 2 - 79) * 9) + 8192) >> 14;     // z in 1/16 cells
            if (mulu16(i, FOGS) >= mulu16(fog + 1, RSTEPS)) { fog++; *c++ = 0x47eb; *c++ = 128; }    // lea 128(a3),a3
            *c++ = 0x3028; *c++ = ((z >> 4) - 48) * 512 + u * 2;    // move.w off(a0),d0; a0 is 48 rows ahead
            *c++ = 0x1400;                                          // move.b d0,d2
            *c++ = 0x3631; *c++ = 0x2000;                           // move.w (a1,d2.w),d3
            *c++ = 0xb644;                                          // cmp.w d4,d3
            *c++ = 0x6c02;                                          // bge.s past the plot
            *c++ = 0x4e96;                                          // jsr (a6)
            *c++ = 0x43e9; *c++ = 128;                              // lea 128(a1),a1
        }
        *c++ = 0x4e75;
    }
    for (u16 i = 0; i < RSTEPS; i++) for (s16 h = 0; h < 64; h++) {
        s16 y = HORIZON + (divs16(muls16(CAM - h, ZOOM), rayz[i]) >> 1);
        xt[i][h] = imax(0, imin(64, y)) * 4;
    }
}
static u16 cancol_[FOGS * 64];
static void canyonride(u16 t) {
    static u16 col, u, v;
    if (!t) { dark(); stagecopy(); col = 80; return; }
    u16 begin = now(), h = t % 3, f = t / 3, cb = (f - 1) & 1, st = h * 4, se = st + 4;
    u8 *target = f & 1 ? CHUNK2 : CHUNK; chunky = f & 1 ? CHUNK : CHUNK2;
    if (!h) {
        u16 a; col = 0; v = (t >> 1) & 127; a = (v + 14) * 8;
        u = 64 + (muls16(sn(a), 15) >> 14) + (muls16(sn(a * 2 + 163), 6) >> 14) + (sn(t * 4) >> 12);
    }
    if (h == 2) {       // the other picture is in planes by now: give it the sky back
        wait_blit();
        CUST(BLTCON0) = 0x09f0; CUST(BLTCON1) = 0; CUST(BLTAMOD) = 0; CUST(BLTDMOD) = 0;
        CUSTL(BLTAPT) = (u32)CFREE; CUSTL(BLTDPT) = (u32)chunky; CUST(BLTSIZE) = (76 << 6) | 40;      // lower down it is all rock
    }
    while (col < 80 && (h == 2 || (u16)(begin - now()) < 11400)) {
        if (st < se && !(CUST(DMACONR) & 0x4000)) { STEP; }
        ray_run(RCODE + mulu16(col, RAYB), (u16 *)target + col, (const u16 *)(CMAP + (v + 48) * 512L) + u + (u < 48 ? 128 : 0), xt[0], cancol_, 2, RAYB);
        col += 2;
    }
    while (st < se) { STEP; }
    ckhead(CPL(h == 2 ? cb : cb ^ 1), 2560, 0); if (t < 9) put(BPLCON0, 0x200);
    if (t < 9) nosprites(); else butterfly(130 + (sn(t * 6) >> 8), 84 + (sn(t * 5) >> 8), t);
    body(cklist);
}

// ==== 7: the solid. Seen from the front it is 593 faces; what has to be drawn are only the pixels where the
// colour changes from left to right. Which ones was worked out before, with all that is hidden left out.
// The other half of the turn is the same pictures in the mirror. A picture takes three fields
#define SROWS 200
#define SPICS 48
#define SPIECES ((u16 *)(pool + 131072))
static u32 sfirst[SPICS / 2 + 1]; static u16 scount[SPICS / 2 + 1];
static void solid_prepare(const u8 *raw) {
    u16 *d = SPIECES;
    for (u16 i = 0; i <= SPICS / 2; i++) {
        const u8 *s = raw + ((const u16 *)raw)[i]; u16 n = *(const w16 *)s, y = 0; s += 2;
        const u8 *r = s + n, *c = r + n, *xh = (const u8 *)(((u32)(c + n) + 1) & ~1L), *xl = xh + n, *th = xl + n, *tl = th + n;
        sfirst[i] = d - SPIECES; scount[i] = n;
        while (n--) { y += *s++; *d++ = *xh++ << 8 | *xl++; *d++ = *th++ << 8 | *tl++; *d++ = mulu16(y, HROW); *d++ = *r++ << 8 | *c++; }
    }
    for (u16 k = 0; k < 3; k++) {
        q = piclist[1] + k * 900;
        for (u16 y = 0; y < SROWS; y++) { put(((72 + y) << 8) | 0x07, 0xfffe); put(COLOR(8), solsky[k * 200 + y]); if (y == 183) put(0xffdf, 0xfffe); }
        endlist();
    }
}
static void solid(u16 t) {
    static const u16 *p; static u16 left, mirror;
    if (!t) { dark(); left = 0; return; }
    u16 begin = now(), f = t / 3, h = t % 3, i;
    u8 *b = hb(f % 3, SROWS), *n = hb((f + 1) % 3, SROWS);
    if (!h) {
        u16 k = (f + 12) % SPICS; mirror = k > SPICS / 2; if (mirror) k = SPICS - k;
        p = SPIECES + sfirst[k]; left = scount[k];
    }
    if (h < 2) bl_set(n + (h ? 100L * HROW : 0), 0, (500 << 6) | 20, 0);
    else bl_set(n + 160, 160, (SROWS << 6) | 20, 0xffff);
    while (left && (h == 2 || (u16)(begin - now()) < 12000)) { i = imin(left, 8); solid_run(p, b, i, mirror); p += i * 4; left -= i; }
    if (h == 2) {       // every line starts with colour 8, the sky
        wait_blit();
        CUST(BLTCON0) = 0x01f0; CUST(BLTCON1) = 0; CUST(BLTDMOD) = 198; CUST(BLTADAT) = 0x7fff; CUSTL(BLTDPT) = (u32)(n + 160); CUST(BLTSIZE) = (SROWS << 6) | 1;
        wait_blit(); CUST(BLTADAT) = 0x8000; CUSTL(BLTDPT) = (u32)(n + 120); CUST(BLTSIZE) = (SROWS << 6) | 1;
    }
    // green is the component that is kept at zero, or, with one plane less, blue
    u16 set = (t / B(2)) % 3;
    head(set == 1 ? 0x6a00 : 0x5a00, 160);
    put(DIWSTRT, 0x4881); put(DIWSTOP, 0x10c1);
    for (i = 1; i < 16; i++) if (i != 8) put(COLOR(i), solcol[set * 16 + i]);
    put(COLOR(8), solsky[set * 200]);
    nosprites();
    if (t < 9) put(BPLCON0, 0x200);
    hview(hb((f + (h == 2 ? 0 : 2)) % 3, SROWS), 2);
    body(piclist[1] + set * 900);
}
