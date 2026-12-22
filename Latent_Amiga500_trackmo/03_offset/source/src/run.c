// Run (plan 3.2): the title sheet and the web over cylinders (bars 8-24).
//
// Region B (chip, from plates_alloc): the make-ready web ring (drawn here, no disk data), the art web ring (cyl_strip_*.bin), the
// shade patterns and the front sheet (two bitmaps).  A ring plane is 194 rows of 40 bytes: rows 0..191 the web (period 192),
// row 192 all ones (the crease), row 193 zeros.  proto/cyl.py describes the geometry and mirrors this file in its simulator.
//
// Per frame: the copper list of the frame after (plates.c) holds one entry per line; the static words (waits, registers, shade
// pointers, palette reloads) are written when the configuration changes (once per buffer), the drum loops (run.asm) rewrite the
// modulo values of the drum lines every frame.
#include "plates.h"
#include "pool.h"
#include "audio.h"
#include "files.h"

#define RROWS 194
#define RPLANE (RROWS * 40)                     // 7,760
#define ONE_OFF (192 * 40)
#define SHADE_BYTES (66 * 40)
#define SHEET_ROWS 448
#define SHEET_PLANE (SHEET_ROWS * 40)           // 17,920
#define ENT 16                                  // words in a list entry (32 bytes)
#define LIST_WORDS 3900                         // 7,800 bytes: header 140 words, 223 entries, the guillotine blocks, tail
static u8 *rb, *mr_rg, *art_rg, *shade, *sheet1, *sheet3;
static u16 *blist[4];                            // the copper lists of Run: two pairs, [0..1] in region B, [2..3] the (otherwise idle) lists of the plate engine
static u32 *cfg_map;                             // per configuration 224 words: ro << 16 | ptl
static u8 run_ready, art_ready;
static u16 *wt;                                  // ring row offsets for rows -128..319 (slow RAM)
static u16 pal5[5][32];

typedef struct { u8 ri, H, c; s8 dir; u8 lev; } Drum;
typedef struct { u8 ring, n; Drum d[4]; } Cfg;
enum { CFG_TITLE, CFG_ONE, CFG_TWO, CFG_FOUR, CFG_FLAT, CFG_ACC, CFG_N };
static const Cfg cfgs[CFG_N] = {
    { 0, 2, { { 1, 48, 56, 1, 4 }, { 1, 48, 168, -1, 4 } } },
    { 0, 1, { { 0, 100, 112, 1, 4 } } },
    { 0, 2, { { 1, 48, 56, 1, 2 }, { 1, 48, 168, -1, 4 } } },
    { 0, 4, { { 2, 24, 28, 1, 1 }, { 2, 24, 84, -1, 2 }, { 2, 24, 140, 1, 3 }, { 2, 24, 196, -1, 4 } } },
    { 1, 1, { { 3, 96, 112, 1, 4 } } },
    { 1, 4, { { 2, 24, 28, 1, 4 }, { 2, 24, 84, -1, 4 }, { 2, 24, 140, 1, 4 }, { 2, 24, 196, -1, 4 } } },
};

static const u8 *tab;
static const s32 *rS[4];
static const u16 *rP[4];
static const u8 *letp[6];                        // letter records in the table
static u16 let_n;
u32 run_chip_need(void) { return 2 * 4 * RPLANE + 2 * SHADE_BYTES + 2 * SHEET_PLANE + 2 * LIST_WORDS * 2; }
void run_set_region(u8 *b) { rb = b; }

u16 run_rows_f(u8 *prev, const s32 *S, s32 rc32, const u16 *wtb, u16 prev_ro, u16 n);
u16 run_rows_r(u8 *prev, const s32 *S, s32 rc32, const u16 *wtb, u16 prev_ro, u16 n);
u16 run_rows2_f(u8 *prev, const s32 *S, s32 rc32, const u16 *wtb, u16 prev_ro, u16 n);
u16 run_rows2_r(u8 *prev, const s32 *S, s32 rc32, const u16 *wtb, u16 prev_ro, u16 n);

u8 *run_plane(u8 i) { return art_rg + i * RPLANE; }
void run_strip_done(void) {
    for (u8 i = 0; i < 4; i++) {
        u32 *o = (u32 *)(run_plane(i) + ONE_OFF);
        for (u8 k = 0; k < 10; k++) { o[k] = 0xffffffff; o[10 + k] = 0; }
    }
    art_ready = 1;
}

static u16 rd16(const u8 *p) { return (u16)((p[0] << 8) | p[1]); }
static u32 rd32(const u8 *p) { return ((u32)p[0] << 24) | ((u32)p[1] << 16) | ((u32)p[2] << 8) | p[3]; }

// ---------------------------------------------------------------- set-up (main thread, after cyl_tab is loaded)
static const u8 bayer[4][4] = { { 0, 8, 2, 10 }, { 12, 4, 14, 6 }, { 3, 11, 1, 9 }, { 15, 7, 13, 5 } };
static const u8 mr_bands[12] = { 1, 4, 2, 5, 6, 3, 7, 8, 1, 4, 2, 15 };
static void pattern(u8 *dst, u8 y, const u8 *thr) {  // 40 bytes: bit x set when bayer[y & 3][x & 3] < thr[x]
    for (u8 b = 0; b < 40; b++) {
        u8 v = 0;
        for (u8 k = 0; k < 8; k++) {
            u16 x = b * 8 + k;
            if (bayer[y & 3][x & 3] < thr[x]) v |= 0x80 >> k;
        }
        dst[b] = v;
    }
}
static void fill(u8 *d, u8 v, u16 n) { while (n--) *d++ = v; }

static void skel_init(void);
static void maps_init(void);
void run_prepare(void) {
    pdbg[28] = 1;
    tab = plt_tab;
    if (!rb || !tab || rd32(tab) != 0x43595432) { pdbg[5] |= 4; return; }
    mr_rg = rb;
    art_rg = rb + 4 * RPLANE;
    u32 a = (u32)(art_rg + 4 * RPLANE);
    if ((a & 0xffff) + SHADE_BYTES > 0x10000) a = (a + 0xffff) & ~0xffffUL;   // the shade rows share one pointer high word
    shade = (u8 *)a;
    sheet1 = shade + SHADE_BYTES; sheet3 = sheet1 + SHEET_PLANE;
    blist[0] = (u16 *)(sheet3 + SHEET_PLANE); blist[1] = blist[0] + LIST_WORDS;
    blist[2] = plt_list(0); blist[3] = plt_list(1);
    if ((u32)(blist[1] + LIST_WORDS) > (u32)(rb + POOL_B_SIZE)) { pdbg[5] |= 8; return; }
    // tables
    u16 nrad = rd16(tab + 4), nlet = rd16(tab + 6), ro = rd16(tab + 8);
    for (u8 i = 0; i < nrad && i < 4; i++) {
        const u8 *e = tab + ro + 12 * i;
        rS[i] = (const s32 *)(tab + rd32(e + 4));
        rP[i] = (const u16 *)(tab + rd32(e + 8));
    }
    const u8 *p = tab + rd16(tab + 12);
    for (u8 i = 0; i < nlet && i < 6; i++) {
        letp[i] = p;
        u16 nw = rd16(p + 4), h = rd16(p + 6);
        p += 8 + 2 * nw * h * 2;
    }
    let_n = nlet > 6 ? 6 : nlet;
    // palettes
    static const u8 lmask[5] = { 0, 1, 5, 7, 15 };
    for (u8 l = 0; l < 5; l++)
        for (u8 n = 0; n < 32; n++) {
            u16 c = pal_web[(n & 15) & lmask[l]];
            if (n >= 16) {
                u16 r = (c >> 8) & 15, g = (c >> 4) & 15, b = c & 15;
                r = (r * 10 + 8) >> 4; g = (g * 10 + 8) >> 4; b = (b * 10 + 8) >> 4;
                if (r < 3) r = 3;
                if (g < 3) g = 3;
                if (b < 3) b = 3;
                c = (r << 8) | (g << 4) | b;
            }
            pal5[l][n] = c;
        }
    // ring row offsets
    wt = (u16 *)plt_rwork;
    cfg_map = (u32 *)(plt_rwork + 1024);
    for (s16 r = -128; r < 320; r++) { s16 m = r % 192; if (m < 0) m += 192; wt[r + 128] = (u16)(m * 40); }
    // make-ready web
    u8 thr[320], pat[4][40];
    for (u16 x = 0; x < 320; x++) thr[x] = (u8)(4 + (12 * x) / 319);
    for (u8 y = 0; y < 4; y++) pattern(pat[y], y, thr);
    for (u8 i = 0; i < 4; i++) {
        u8 *d = mr_rg + i * RPLANE;
        for (u16 y = 0; y < 192; y++) {
            u8 r = y & 15, m = mr_bands[y >> 4];
            u8 *row = d + y * 40;
            if (r == 0 || r == 15 || !(m >> i & 1)) fill(row, 0, 40);
            else if (r == 1 || r == 14) fill(row, 0xff, 40);
            else for (u8 b = 0; b < 40; b++) row[b] = pat[y & 3][b];
        }
        fill(d + ONE_OFF, 0xff, 40); fill(d + ONE_OFF + 40, 0, 40);
    }
    // shade patterns: row L * 4 + ph = pattern(ph, threshold L); 64 = ones, 65 = zeros
    for (u8 l = 0; l < 16; l++) {
        for (u16 x = 0; x < 320; x++) thr[x] = l;
        for (u8 ph = 0; ph < 4; ph++) pattern(shade + (l * 4 + ph) * 40, ph, thr);
    }
    fill(shade + 64 * 40, 0xff, 40); fill(shade + 65 * 40, 0, 40);
    // the front sheet: plane 1 = sheet (ones; the rows after the edge zeros), plane 3 = the rim of the edge and of the holes
    fill(sheet1, 0xff, 224 * 40); fill(sheet1 + 224 * 40, 0, (SHEET_ROWS - 224) * 40);
    fill(sheet3, 0, 224 * 40); fill(sheet3 + 224 * 40, 0xff, 3 * 40); fill(sheet3 + 227 * 40, 0, (SHEET_ROWS - 227) * 40);
    skel_init();
    maps_init();
    run_ready = 1;
    pdbg[28] = 2;
}

u8 run_is_ready(void) { return run_ready; }

static u8 punched;
static void punch(u8 k) {
    const u8 *p = letp[k];
    u16 xw = rd16(p), y = rd16(p + 2), nw = rd16(p + 4), h = rd16(p + 6);
    const u16 *m = (const u16 *)(p + 8), *s = m + nw * h;
    u16 *a = (u16 *)(sheet1 + y * 40) + xw, *b = (u16 *)(sheet3 + y * 40) + xw;
    for (u16 r = 0; r < h; r++) {
        for (u16 w = 0; w < nw; w++) { a[w] &= ~m[w]; b[w] |= s[w]; }
        m += nw; s += nw; a += 20; b += 20;
    }
}
static const u16 punch_at[6] = { 832, 871, 904, 936, 988, 1040 };      // melody notes of bars 8-10 (song/out/cue.json)

// ---------------------------------------------------------------- the list
// Two lists of Run in region B share one layout: header (display set-up, sprites, 32 colours, five plane pointers), 223 entries of 32 bytes
// (line y = 1..223: wait for the end of line 43 + y, then BPL1MOD, BPL2MOD, BPL5PTH, BPL5PTL and two spare moves), the slug strip tail.
// The skeleton is written once (main thread); a configuration change rewrites the plane pointers and the per-line shade pointers and
// moduli from a 224-word map (asm), the frames only the moduli of the drum lines.
static u16 H_con0, H_mod, H_spr, H_pal, H_ptr, H_jmp, E_first, T_off, G_off;     // word offsets in the list
static u8 stamp[4] = { 0xff, 0xff, 0xff, 0xff }, built[4];
static u8 dirty[4][48], ndirty[4];                           // lines whose spare moves hold a palette reload

#define ENTRY(l, y) ((l) + E_first + ((y) - 1) * ENT)

// the skeleton in three parts (so that it can be written a little a frame): header, entries y0..y1-1, tail
static void skel_hdr(u16 *base) {
    PCop c; c.base = c.p = base; c.wrapped = 0;
    H_spr = (u16)(c.p - base);                          // the sprite pointers first: the sprite DMA reads them at the top of the frame
    for (u8 n = 0; n < 8; n++) { pc_move(&c, SPRPT(n), 0); pc_move(&c, SPRPT(n) + 2, 0); }
    pc_move(&c, DIWSTRT, 0x2c81); pc_move(&c, DIWSTOP, 0x2cc1);
    pc_move(&c, DDFSTRT, 0x0038); pc_move(&c, DDFSTOP, 0x00d0);
    H_con0 = (u16)(c.p - base); pc_move(&c, BPLCON0, 0x5200);
    pc_move(&c, BPLCON1, 0); pc_move(&c, BPLCON2, 0x24);    // sprites in front of both playfields (the marks of the title sheet)
    H_mod = (u16)(c.p - base); pc_move(&c, BPL1MOD, 0); pc_move(&c, BPL2MOD, 0xffd8);
    H_pal = (u16)(c.p - base);
    for (u8 n = 0; n < 32; n++) pc_move(&c, COLOR(n), 0);
    H_ptr = (u16)(c.p - base);
    for (u8 i = 0; i < 5; i++) { pc_move(&c, BPLPT(i), 0); pc_move(&c, BPLPT(i) + 2, 0); }
    H_jmp = (u16)(c.p - base);                          // the guillotine jumps over the lines that slid out of the top: three nops until then
    for (u8 i = 0; i < 3; i++) { *c.p++ = 0x01fe; *c.p++ = 0; }
    E_first = (u16)(c.p - base);
}
static void skel_ent(u16 *base, u16 y0, u16 y1) {
    u16 hi = (u16)((u32)shade >> 16);
    u16 *p = base + E_first + (y0 - 1) * ENT;
    for (u16 y = y0; y < y1; y++) {
        *p++ = 0x01fe; *p++ = 0;                       // (no wrap barrier: the entries follow each other line by line; the tail has its own)
        *p++ = (u16)(((43 + y) & 0xff) << 8 | 0xe1); *p++ = 0xfffe;
        *p++ = BPL1MOD; *p++ = 0; *p++ = BPL2MOD; *p++ = 0xffd8;
        *p++ = BPLPT(4); *p++ = hi; *p++ = BPLPT(4) + 2; *p++ = 0;
        *p++ = 0x01fe; *p++ = 0; *p++ = 0x01fe; *p++ = 0;
    }
}
static void skel_tl(u16 *base) {
    PCop c; c.base = base; c.p = base + E_first + 223 * ENT;
    c.wrapped = 1;                                      // the copper is past line 255 here: a wrap barrier would block it until the next frame
    T_off = (u16)(c.p - base);
    pc_tail(&c);
    G_off = (u16)(c.p - base);                          // after the end of the list: the blocks of the guillotine (reached by jumps only)
}
static void skel_one(u16 *base) { skel_hdr(base); skel_ent(base, 1, 224); skel_tl(base); }
static void skel_init(void) { skel_one(blist[0]); skel_one(blist[1]); }   // [2..3] are the Makeready's lists until Run starts: run_frame

// the line maps of the configurations (main thread)
static void maps_init(void) {
    u16 shlo = (u16)((u32)shade);
    for (u8 cfg = 0; cfg < CFG_N; cfg++) {
        const Cfg *k = &cfgs[cfg];
        u32 *m = cfg_map + cfg * 224;
        for (u16 y = 0; y < 224; y++) m[y] = ((u32)ONE_OFF << 16) | (u16)(shlo + 64 * 40);
        for (u8 j = 0; j < k->n; j++)
            for (u16 i = 0; i < (u16)(2 * k->d[j].H); i++) m[k->d[j].c - k->d[j].H + i] = (u32)(u16)(shlo + rP[k->d[j].ri][i]);   // ro 0: patched by the drum loops
    }
}

u16 run_rows_f(u8 *prev, const s32 *S, s32 rc32, const u16 *wtb, u16 prev_ro, u16 n);
u16 run_rows_r(u8 *prev, const s32 *S, s32 rc32, const u16 *wtb, u16 prev_ro, u16 n);
u16 run_rows2_f(u8 *prev, const s32 *S, s32 rc32, const u16 *wtb, u16 prev_ro, u16 n);
u16 run_rows2_r(u8 *prev, const s32 *S, s32 rc32, const u16 *wtb, u16 prev_ro, u16 n);
void run_apply(u8 *e, const u32 *map, u16 prev_ro, u16 n);

static void tmax(u8 w, u16 c0) { u16 e = (u16)(c0 - prof_now()); if (e > pdbg[w]) pdbg[w] = e; }

// configuration change of list b, in steps (RS_N): 0 header set-up and sprites, 1 palette and plane pointers, 2/3 the per-line shade pointers and
// moduli of lines 2-112 / 113-223 (asm, from the 224-word map; the drum lines get their moduli from the drum loops), 4 palette reloads of the creases (4-6: one crease a step)
enum { RS_N = 7 };
static void cfg_step(u8 b, u8 cfg, u8 step) {
    u16 *l = blist[b];
    const Cfg *k = &cfgs[cfg];
    const u8 *ring = k->ring ? art_rg : mr_rg;
    u8 title = cfg == CFG_TITLE;
    const u32 *mp = cfg_map + cfg * 224;
    u16 qa = prof_now();
    switch (step) {
    case 0:
        while (ndirty[b]) { u16 *e = ENTRY(l, dirty[b][--ndirty[b]] + 0) + 12; e[0] = 0x01fe; e[1] = 0; e[2] = 0x01fe; e[3] = 0; }
        l[H_con0 + 1] = title ? 0x4600 : 0x5200;
        l[H_mod + 1] = title ? 0 : 0xffd8; l[H_mod + 3] = 0xffd8;
        for (u8 n = 0; n < 8; n++) { u32 a = plt_spr_addr(n, title); l[H_spr + 4 * n + 1] = (u16)(a >> 16); l[H_spr + 4 * n + 3] = (u16)a; }
        for (u8 i = 0; i < 6; i += 2) { l[H_jmp + i] = 0x01fe; l[H_jmp + i + 1] = 0; }
        break;
    case 1:
        if (title) {
            for (u8 n = 0; n < 32; n++) l[H_pal + 2 * n + 1] = 0;
            l[H_pal + 2 * 0 + 1] = 0xdcb; l[H_pal + 2 * 1 + 1] = 0xfec; l[H_pal + 2 * 2 + 1] = 0x877; l[H_pal + 2 * 3 + 1] = 0x655;
            l[H_pal + 2 * 9 + 1] = pal_web[2]; l[H_pal + 2 * 10 + 1] = pal_web[4]; l[H_pal + 2 * 11 + 1] = pal_web[6];
            static const u16 mk[3] = { 0x434, 0xf57, 0x434 };
            for (u8 q = 0; q < 3; q++) { l[H_pal + 2 * (17 + q) + 1] = mk[q]; l[H_pal + 2 * (21 + q) + 1] = mk[q]; }
            for (u8 q = 0; q < 5; q++) { l[H_ptr + 4 * q + 1] = 0; l[H_ptr + 4 * q + 3] = 0; }
            u32 p;
            p = (u32)(mr_rg + 1 * RPLANE + ONE_OFF); l[H_ptr + 4 * 1 + 1] = (u16)(p >> 16); l[H_ptr + 4 * 1 + 3] = (u16)p;
            p = (u32)(mr_rg + 2 * RPLANE + ONE_OFF); l[H_ptr + 4 * 3 + 1] = (u16)(p >> 16); l[H_ptr + 4 * 3 + 3] = (u16)p;
            p = (u32)shade + 65 * 40; l[H_ptr + 4 * 4 + 1] = (u16)(p >> 16); l[H_ptr + 4 * 4 + 3] = (u16)p;
        } else {
            const u16 *pl = pal5[k->d[0].lev];
            for (u8 n = 0; n < 32; n++) l[H_pal + 2 * n + 1] = pl[n];
            for (u8 q = 0; q < 4; q++) { u32 p = (u32)(ring + q * RPLANE + ONE_OFF); l[H_ptr + 4 * q + 1] = (u16)(p >> 16); l[H_ptr + 4 * q + 3] = (u16)p; }
            u32 p = (u32)shade + 64 * 40; l[H_ptr + 4 * 4 + 1] = (u16)(p >> 16); l[H_ptr + 4 * 4 + 3] = (u16)p;
        }
        break;
    case 2:
        ENTRY(l, 1)[11] = (u16)mp[1];                                        // line 1: its shade pointer; its modulus (line 0's) is in the header
        l[H_mod + 3] = (u16)((mp[1] >> 16) - ONE_OFF - 40);
        if (!title) l[H_mod + 1] = l[H_mod + 3];
        run_apply((u8 *)ENTRY(l, 2), mp + 2, (u16)(mp[1] >> 16), 111);
        break;
    case 3:
        run_apply((u8 *)ENTRY(l, 113), mp + 113, (u16)(mp[112] >> 16), 111);
        if (title) for (u16 y = 1; y < 224; y++) ENTRY(l, y)[5] = 0;          // BPL1MOD of the sheet stays 0
        break;
    default:
        if (!title) {
            u8 j = (u8)(step - 4);
            if (j + 1 < k->n) {
                u16 y0 = k->d[j].c + k->d[j].H, y1 = k->d[j + 1].c - k->d[j + 1].H;
                u8 la = k->d[j].lev, lb = k->d[j + 1].lev, cnt = 0, idx[32];
                for (u8 n = 0; n < 32; n++) if (pal5[la][n] != pal5[lb][n]) idx[cnt++] = n;
                u16 nl = y1 - y0, qd = cnt ? nl / cnt : 0, rd = cnt ? nl % cnt : 0, q = 0, r = 0;   // line = y0 + m * nl / cnt, exactly, without a division a step
                for (u8 m = 0; m < cnt; m++) {
                    u16 line = y0 + q, slot = 0;
                    q += qd; r += rd; if (r >= cnt) { r -= cnt; q++; }
                    u16 *e = ENTRY(l, line) + 12;
                    if (e[0] != 0x01fe) slot = 2;
                    e[slot] = COLOR(idx[m]); e[slot + 1] = pal5[lb][idx[m]];
                    if (!slot) dirty[b][ndirty[b]++] = (u8)line;
                }
            }
        }
        break;
    }
    tmax((u8)(228 + step), qa);
}
static void cfg_apply(u8 b, u8 cfg) { u16 c0 = prof_now(); for (u8 st = 0; st < RS_N; st++) cfg_step(b, cfg, st); tmax(224, c0); }

// ---------------------------------------------------------------- the part
static u32 rcs[4];

static u16 row_c(s32 rc32, s32 s, u16 *e_prev, u16 prev_ro, u8 two) {
    s16 row = (s16)((rc32 + s) >> 16);
    u16 ro = wt[row + 128];
    u16 m = (u16)(ro - prev_ro - 40);
    e_prev[7] = m;
    if (two) e_prev[5] = m;
    return ro;
}

static void drums_frame(u16 *l, u8 cfg) {
    const Cfg *k = &cfgs[cfg];
    u8 title = cfg == CFG_TITLE;
    for (u8 j = 0; j < k->n; j++) {
        const Drum *d = &k->d[j];
        u16 n = 2 * d->H, y0 = d->c - d->H;
        const s32 *S = rS[d->ri];
        s32 rc32 = (s32)rcs[j] << 8;
        s32 s0 = d->dir > 0 ? S[0] : S[n - 1];
        u16 ro = row_c(rc32, s0, ENTRY(l, y0 - 1), ONE_OFF, !title);
        u8 *a4 = (u8 *)ENTRY(l, y0);
        if (title) ro = d->dir > 0 ? run_rows2_f(a4, S + 1, rc32, wt + 128, ro, n - 1) : run_rows2_r(a4, S + n - 1, rc32, wt + 128, ro, n - 1);
        else ro = d->dir > 0 ? run_rows_f(a4, S + 1, rc32, wt + 128, ro, n - 1) : run_rows_r(a4, S + n - 1, rc32, wt + 128, ro, n - 1);
        u16 m = (u16)(ONE_OFF - ro - 40);          // the line after the drum's last line
        u16 *e = ENTRY(l, y0 + n - 1);
        e[7] = m;
        if (!title) e[5] = m;
    }
}

static u16 mixc(u16 a, u16 b, u16 f) {                   // f 0..256 from a to b
    u16 r = 0;
    for (u8 s = 8; ; s -= 4) {
        s16 x = (a >> s) & 15, y = (b >> s) & 15;
        r |= (u16)((x + (((y - x) * (s16)f) >> 8)) & 15) << s;
        if (!s) break;
    }
    return r;
}

static s32 rot_phase(u16 t, u8 cfg) {                    // rotation of the web in 8.8 rows
    if (cfg == CFG_ACC) {
        u32 tau = t - 2080;
        return (s32)(160UL * (t - 832) + 1888UL * tau * tau / 832);
    }
    return (s32)(160UL * (t - 832));
}

static u8 cfg_at(u16 t) {
    if (t < RUN_PRESS) return CFG_TITLE;
    if (t < 1352) return CFG_ONE;
    if (t < 1456) return CFG_TWO;
    if (t < 1664) return CFG_FOUR;
    if (t < 2080) return CFG_FLAT;
    return CFG_ACC;
}

static u16 modm(s32 x, u32 m) { s32 r = x % (s32)m; if (r < 0) r += m; return (u16)r; }

#define GUI_RO ((u16 *)(plt_rwork + 6400))
static u8 on = 0xff;                                     // the list on screen
static void ro_calc(const u16 *l) {                      // ring offset of every line of a built list (for the guillotine), from its moduli
    u16 ro = ONE_OFF, *ro_t = GUI_RO;
    ro_t[0] = ro;
    ro = (u16)(ro + 40 + l[H_mod + 1]);
    for (u16 y = 1; y < 224; y++) { ro_t[y] = ro; ro = (u16)(ro + 40 + ENTRY(l, y)[5]); }
}
static void install(u8 b) {
    PCop c; c.base = c.p = blist[b]; c.wrapped = 0;
    pc_install(&c);
    on = b;
}
u16 *run_onscreen(void) { return on == 0xff ? 0 : blist[on]; }

static u8 cfg_eff(u16 t) {
    u8 c = cfg_at(t);
    if (cfgs[c].ring && !art_ready) c = CFG_FOUR;                // the art web is not there yet: keep the make-ready web
    return c;
}
#define PREP_LEAD 16                                             // frames before a configuration change that the other pair of lists is prepared
static u8 prep_step, prep_cfg = 0xff;

// Makeready, the last frames: the first pair of lists (region B) gets the title configuration, a step a frame
void run_pre(u16 t) {
    (void)t;
    if (!run_ready || (stamp[0] == CFG_TITLE && stamp[1] == CFG_TITLE)) return;
    u16 qa = prof_now();
    cfg_step((u8)(prep_step >= RS_N), CFG_TITLE, (u8)(prep_step % RS_N));
    if (++prep_step == 2 * RS_N) { stamp[0] = stamp[1] = CFG_TITLE; prep_step = 0; }
    tmax(225, qa);
}

u16 run_live;                                                    // the web row the first drum starts at (its rotation), for the slug
u8 run_frame(u16 t) {
    if (!run_ready) return mk_frame(t);
    u8 cfg = cfg_eff(t);
    const Cfg *k = &cfgs[cfg];
    static u8 sk23;                                              // lists [2..3]: the Makeready's lists until Run starts; the skeleton, 12 steps each, a step a frame
    if (sk23 < 24 && t > RUN_FROM) {
        u16 *bs = blist[2 + (sk23 >= 12)];
        u8 st = sk23 % 12;
        if (st == 0) skel_hdr(bs); else if (st == 11) skel_tl(bs); else skel_ent(bs, 1 + (st - 1) * 23, st == 10 ? 224 : 1 + st * 23);
        stamp[2 + (sk23 >= 12)] = 0xff;
        sk23++;
    }
    if (on == 0xff) on = 1;                                      // the first frame builds list 0 (prepared by run_pre); the Makeready's lists are blist[2..3]
    s32 P = rot_phase(t, cfg);
    for (u8 j = 0; j < k->n; j++) {
        if (cfg == CFG_FLAT) rcs[j] = 96 * 256;
        else rcs[j] = modm(j * 12288 + k->d[j].dir * P, 49152);
    }
    u16 *rec = pd_record(t);
    rec[0] = t; rec[1] = cfg;
    for (u8 j = 0; j < 4; j++) rec[2 + j] = j < k->n ? (u16)rcs[j] : 0;
    rec[6] = 0; rec[7] = 0; rec[8] = 0;
    u8 b = on ^ 1;
    u8 op = on >> 1;
    u16 c0t = prof_now(), cr = c0t;
    if (stamp[b] != cfg) {
        u8 q = (u8)(2 * (op ^ 1));
        if (stamp[q] == cfg && stamp[q + 1] == cfg) b = q;              // the other pair was prepared (below): switch
        else { cfg_apply(b, cfg); stamp[b] = cfg; built[b] = 0; }
    }
    {   // prepare the other pair for the next configuration, a step a frame
        u8 fc = cfg_eff(t + PREP_LEAD);
        u8 q = (u8)(2 * ((b >> 1) ^ 1));
        if (fc != cfg && (stamp[q] != fc || stamp[q + 1] != fc)) {
            if (prep_cfg != fc) { prep_cfg = fc; prep_step = 0; }
            u16 qa = prof_now();
            cfg_step((u8)(q + (prep_step >= RS_N)), fc, (u8)(prep_step % RS_N));
            if (++prep_step == 2 * RS_N) { stamp[q] = stamp[q + 1] = fc; built[q] = built[q + 1] = 0; prep_step = 0; }
            tmax(225, qa);
        }
    }
    u16 *l = blist[b];
    tmax(224, c0t);
    rec[10] = (u16)(c0t - prof_now());
    if (cfg == CFG_TITLE) {
        plt_marks = 1;
        { u16 q = prof_now(); while (punched < let_n && t >= punch_at[punched]) punch(punched++); tmax(227, q); rec[11] = (u16)(q - prof_now()); }
        u16 u = t >= 1222 ? t - 1222 : 0, f = (u16)plt_es(u, 26);
        s16 s = (s16)((224L * f) >> 8);
        if (!u) { u16 age = plt_kick_age(t); if (age < 2) s = 2; else if (age < 4) s = 1; }
        u16 c0 = mixc(0xdcb, 0xfec, f);
        rec[6] = (u16)s; rec[7] = punched; rec[8] = c0;
        l[H_pal + 1] = c0;
        u32 p1 = (u32)sheet1 + s * 40, p3 = (u32)sheet3 + s * 40;
        u16 *h = l + H_ptr;
        h[1] = (u16)(p1 >> 16); h[3] = (u16)p1; h[9] = (u16)(p3 >> 16); h[11] = (u16)p3;
        u16 q = prof_now(); drums_frame(l, cfg); tmax(226, q); rec[12] = (u16)(q - prof_now()); run_live = (u16)(rcs[0] >> 8);
    } else {
        plt_marks = 0;
        if (cfg == CFG_FLAT && built[b] && built[b ^ 1] && on == (b ^ 1)) return 1;      // the hold: the list on screen stays
        u16 q = prof_now(); drums_frame(l, cfg); tmax(226, q); run_live = (u16)(rcs[0] >> 8);   // the slug's live field: the web row drum 0 starts at
        built[b] = 1;
    }
    if (t == PRF_FROM - 1) ro_calc(l);
    install(b);
    rec[13] = (u16)(cr - prof_now());
    return 1;
}

// ---------------------------------------------------------------- the guillotine (bar 24)
// The web stops (both lists hold the moduli of the same frame) and the picture is cut in the middle: lines 0-111 slide up by d, lines 112-223 slide down
// by d, the Proof's plates show in the gap (screen lines 112-d .. 111+d). Run's list is reused as it is: the header jumps over the entries of the lines that
// have slid off the top (COP2LC), the waits of the entries are rewritten for the shifted lines, the last visible top entry jumps to the block G1 after the
// end of the list, G1 points the planes at the plates (4 planes, modulo 4, DDF as Run), G2 points them back at the ring rows of line 112, switches the fifth
// plane on and jumps to the entry of line 112; the last visible bottom entry jumps to the tail. The ring offset of every line is read once from the list.
#define COP2LCH 0x084
#define COP2LCL 0x086
#define COPJMP2 0x08a
static u8 gpatch[4];                                     // the entry of a list that holds the jump to the tail (0: none)

static void put_jump(u16 *e, const u16 *target) {        // entry e: slot 0 loads COP2LCH, the two spare moves COP2LCL and the strobe
    u32 a = (u32)target;
    e[0] = COP2LCH; e[1] = (u16)(a >> 16);
    e[12] = COP2LCL; e[13] = (u16)a; e[14] = COPJMP2; e[15] = 0;
}
static void clr_jump(u16 *e) { e[0] = 0x01fe; e[1] = 0; e[12] = 0x01fe; e[13] = 0; e[14] = 0x01fe; e[15] = 0; }
static u16 *mv(u16 *p, u16 reg, u16 v) { p[0] = reg; p[1] = v; return p + 2; }

u16 run_gui(u16 t) {
    if (!run_ready || on == 0xff || cfg_eff(t - 1) != CFG_ACC) return 0;
    u16 k = t - PRF_FROM;
    u16 d = (u16)((112UL * (u16)plt_eo(k + 1, GUI_LEN)) >> 8);
    if (d >= 112) return 0;
    u8 b = on ^ 1;
    u16 *l = blist[b];
    u16 c0 = prof_now();
    if (k == 0) drums_frame(l, CFG_ACC);                  // the web of the frame before: both lists now hold it (the ring offsets were read at t - 1: run_frame)
    const u16 *ro_t = GUI_RO;
    for (u8 q = 0; q < 4; q++) {                          // the first line of the top half
        u32 p = (u32)(art_rg + q * RPLANE) + ro_t[d];
        l[H_ptr + 4 * q + 1] = (u16)(p >> 16); l[H_ptr + 4 * q + 3] = (u16)p;
    }
    u16 *j = l + H_jmp;
    j = mv(j, COP2LCH, (u16)((u32)ENTRY(l, d) >> 16)); j = mv(j, COP2LCL, (u16)(u32)ENTRY(l, d)); mv(j, COPJMP2, 0);
    for (u16 y = d; y < 112; y++) ENTRY(l, y)[2] = (u16)(((43 + y - d) & 0xff) << 8 | 0xe1);
    for (u16 y = 112; y <= 223 - d; y++) ENTRY(l, y)[2] = (u16)(((43 + y + d) & 0xff) << 8 | 0xe1);
    if (gpatch[b]) clr_jump(ENTRY(l, gpatch[b]));
    gpatch[b] = (u8)(223 - d);
    put_jump(ENTRY(l, 223 - d), l + T_off);
    u16 *g1 = l + G_off;
    put_jump(ENTRY(l, 111), g1);
    // G1: the plates
    u16 *p = g1;
    p[0] = (u16)(((155 - d) & 0xff) << 8 | 0xe1); p[1] = 0xfffe; p += 2;
    p = mv(p, BPLCON0, 0x4200); p = mv(p, BPL1MOD, 4); p = mv(p, BPL2MOD, 4);
    for (u8 q = 0; q < 4; q++) { u32 a = proof_gap_ptr(q, (s16)(112 - d), t); p = mv(p, BPLPT(q), (u16)(a >> 16)); p = mv(p, BPLPT(q) + 2, (u16)a); }
    // G2: back to the ring
    if (155 + d >= 256) { p[0] = 0xffdf; p[1] = 0xfffe; p += 2; }          // the gap ends past line 255: wait for the wrap first
    p[0] = (u16)(((155 + d) & 0xff) << 8 | 0xe1); p[1] = 0xfffe; p += 2;
    p = mv(p, BPLCON0, 0x5200);
    for (u8 q = 0; q < 4; q++) { u32 a = (u32)(art_rg + q * RPLANE) + ro_t[112]; p = mv(p, BPLPT(q), (u16)(a >> 16)); p = mv(p, BPLPT(q) + 2, (u16)a); }
    p = mv(p, COP2LCH, (u16)((u32)ENTRY(l, 112) >> 16)); p = mv(p, COP2LCL, (u16)(u32)ENTRY(l, 112)); mv(p, COPJMP2, 0);
    u16 *rec = pd_record(t);
    rec[0] = t; rec[1] = CFG_ACC; for (u8 i = 0; i < 4; i++) rec[2 + i] = (u16)rcs[i];
    rec[6] = d;
    for (u8 q = 0; q < 4; q++) rec[14 + q] = (u16)proof_gap_v(q, t);
    install(b);
    tmax(227, c0);
    return 1;
}
