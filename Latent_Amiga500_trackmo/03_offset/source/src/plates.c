// Plate engine: shared plumbing and Makeready (plan 3.1). See plates.h.
//
// The copper lists are rebuilt every frame in the vertical blank for the frame after (two buffers; the list that is
// on screen is never touched) and handed over by writing COP1LC. The list of a frame is: header (display setup, sprite
// pointers, palette, plane pointers), per-line events, tail (the slug strip).
//
// Makeready: four plates of 352x128 on four lowres planes. Plane order yellow, teal, pink, key = hardware planes
// 1, 2, 3, 4, so yellow and pink share the fine scroll of the odd planes, teal and key that of the even planes.
// Each plate sits in a padded bitmap (stride 90 bytes) so that it can slide in from outside the screen:
//   group A (yellow, pink): 1 word of padding left, 22 words right (stride 90);  group B (teal, key): 23 words left, 1 word right (92).
// A plate shows from screen line y to y + 128; above and below the copper points the plane at a zero buffer.
// The display is 352 wide (overscan) so that the whole logo shows. Screen x of plate column c is c + g, g = the group's offset
// (0 = in register); 23 words are fetched, the first one is hidden by the fine scroll.
#include "plates.h"
#include "arena.h"
#include "loader.h"
#include "files.h"
#include "audio.h"
#include "slug.h"
#include "rainbow.h"
#include "pool.h"
#include "lz.h"
#include "sched.h"

volatile u16 pdbg[256] = { 0x504c, 0x5421 };
// [2] part  [3] song frame  [4] ticks of this build  [5] error bits  [6..8] longest total handler per part (Makeready, Run, Proof)
// [9..11] longest build per part  [12..14] arrival frame (song frames) of the files: logo A, logo B, tab  [15] strip  [16] hero
// [17] first frame the hero plates were needed ready  [18..21] chip/slow bytes taken  [22] caption id  [23] caption chars
// [24..27] files' sizes check  [28..31] spare; records from word 32 (4 x 32 words)
// [160..183] histograms of the build ticks per part  [224..232] Run's longest steps (cfg step 0-6 at 228..234, drums 226, punch 227, gui 227)  [236..238] frame of the longest
// build per part  [240..242] frame of the longest handler  [244/245] longest caption call and its frame  [246..249] Proof: palette, build, flip build, a table fill
u8 plt_first = 1;
u8 *plt_a, *plt_b, *plt_tab, *plt_rwork;
static const u8 *tfont;
static u16 *lists[2];
u8 plt_cur;                                     // the list on screen
u8 plt_marks = 1;                               // 1: the four registration marks (sprites) are shown; 0: all sprites null
u16 *plt_list(u8 i) { return lists[i]; }
static u8 *spr_data;                            // four marks (72 bytes each) and a null sprite
u32 plt_spr_addr(u8 n, u8 marks) { return (u32)(n < 4 && marks ? spr_data + n * 72 : spr_data + 4 * 72); }
static u8 enabled;
static u8 active;

const u16 pal_logo[16] = { 0xfec, 0xfd3, 0x4ba, 0x4a3, 0xf57, 0xf43, 0x446, 0x433, 0x434, 0x433, 0x333, 0x333, 0x433, 0x433, 0x333, 0x333 };
const u16 pal_web[16]  = { 0xfec, 0xfc3, 0x4ba, 0x4a3, 0xf57, 0xf43, 0x446, 0x433, 0x434, 0x433, 0x333, 0x333, 0x433, 0x433, 0x333, 0x333 };
const u16 pal_hero[16] = { 0xfec, 0xfc3, 0x4ba, 0x4a3, 0xf57, 0xf43, 0x446, 0x433, 0x434, 0x433, 0x333, 0x333, 0x433, 0x433, 0x333, 0x333 };   // = pal_web: the guillotine's gap shows it next to Run's
static const u16 slug_pal[4] = { 0xfed, 0xbaa, 0x657, 0x214 };

u16 *pd_record(u16 t) { return (u16 *)&pdbg[32 + (t & 3) * 32]; }

// ---------------------------------------------------------------- eases
s16 plt_es(u16 t, u16 d) {
    if (t >= d) return 256;
    u32 s = ((u32)t << 8) / d;
    return (s16)((s * s * (768 - 2 * s)) >> 16);
}
s16 plt_ei(u16 t, u16 d) {
    if (t >= d) return 256;
    u32 s = ((u32)t << 8) / d;
    return (s16)((s * s) >> 8);
}
s16 plt_eo(u16 t, u16 d) {
    if (t >= d) return 256;
    u32 u = 256 - (((u32)t << 8) / d);
    return (s16)(256 - ((u * u) >> 8));
}

// ---------------------------------------------------------------- copper plumbing
void pc_begin(PCop *c) {
    c->base = c->p = lists[plt_cur ^ 1];
    c->wrapped = 0;
}
void pc_wait(PCop *c, u16 line, u8 h) {
    if (line > 255 && !c->wrapped) { *c->p++ = 0xffdf; *c->p++ = 0xfffe; c->wrapped = 1; }
    *c->p++ = (u16)(((line & 0xff) << 8) | (h | 1)); *c->p++ = 0xfffe;
}
void pc_ptr(PCop *c, u8 plane, u32 a) { pc_move(c, BPLPT(plane), (u16)(a >> 16)); pc_move(c, BPLPT(plane) + 2, (u16)a); }
void pc_colors(PCop *c, u16 first, const u16 *pal, u16 n) { for (u16 i = 0; i < n; i++) pc_move(c, COLOR(first + i), pal[i]); }

static const u16 mark_col[3] = { 0x434, 0xf57, 0x434 };

void pc_header(PCop *c, u16 bplcon0, u16 ddfstrt, u16 ddfstop, u16 bplcon1, u16 bplcon2, u16 mod1, u16 mod2) {
    pc_move(c, DIWSTRT, 0x2c81); pc_move(c, DIWSTOP, 0x2cc1);
    pc_move(c, DDFSTRT, ddfstrt); pc_move(c, DDFSTOP, ddfstop);
    pc_move(c, BPLCON0, bplcon0); pc_move(c, BPLCON1, bplcon1); pc_move(c, BPLCON2, bplcon2);
    pc_move(c, BPL1MOD, mod1); pc_move(c, BPL2MOD, mod2);
    for (u8 n = 0; n < 8; n++) {
        u32 a = (u32)(n < 4 && plt_marks ? spr_data + n * 72 : spr_data + 4 * 72);
        pc_move(c, SPRPT(n), (u16)(a >> 16)); pc_move(c, SPRPT(n) + 2, (u16)a);
    }
    for (u8 k = 0; k < 3; k++) { pc_move(c, COLOR(17 + k), mark_col[k]); pc_move(c, COLOR(21 + k), mark_col[k]); }
}

void pc_tail(PCop *c) {
    pc_wait(c, 267, 0xe1);
    pc_move(c, DIWSTRT, 0x2c81); pc_move(c, DIWSTOP, 0x2cc1);
    pc_move(c, BPLCON0, 0xa200); pc_move(c, DDFSTRT, 0x003c); pc_move(c, DDFSTOP, 0x00d4);
    pc_ptr(c, 0, (u32)slug_plane(0)); pc_ptr(c, 1, (u32)slug_plane(1));
    pc_move(c, BPLCON1, 0); pc_move(c, BPL1MOD, 0); pc_move(c, BPL2MOD, 0); pc_move(c, BPLCON2, 0);
    for (u8 k = 0; k < 4; k++) pc_move(c, COLOR(k), slug_pal[k]);
    *c->p++ = 0xffff; *c->p++ = 0xfffe;
}

void pc_install(PCop *c) {
    plt_cur ^= 1;
    CUSTL(COP1LC) = (u32)c->base;
    if (plt_first) { plt_first = 0; CUST(COPJMP1) = 0; CUST(DMACON) = 0x8020; }
}

// ---------------------------------------------------------------- registration marks (sprites)
static void make_marks(void) {
    static const s16 mx[4] = { 6, 298, 6, 298 }, my[4] = { 6, 6, 202, 202 };
    u16 *d = (u16 *)spr_data;
    for (u8 n = 0; n < 4; n++) {
        u16 hs = 0x81 + mx[n], vs = 0x2c + my[n], ve = vs + 16;
        *d++ = (u16)(((vs & 0xff) << 8) | (hs >> 1));
        *d++ = (u16)(((ve & 0xff) << 8) | (((vs >> 8) & 1) << 2) | (((ve >> 8) & 1) << 1) | (hs & 1));
        for (u8 y = 0; y < 16; y++) {
            u16 p0 = 0, p1 = 0;
            for (u8 x = 0; x < 16; x++) {
                s16 dx = 2 * x - 15, dy = 2 * y - 15;
                s16 d2 = dx * dx + dy * dy;
                u8 ring = d2 >= 121 && d2 <= 169;
                u8 cross = (y == 7 || x == 7);
                u8 v = (cross ? 1 : 0) | (ring ? 2 : 0);
                if (v & 1) p0 |= 0x8000 >> x;
                if (v & 2) p1 |= 0x8000 >> x;
            }
            *d++ = p0; *d++ = p1;
        }
        *d++ = 0; *d++ = 0;
    }
    *d++ = 0; *d++ = 0;                         // the null sprite
}

// ---------------------------------------------------------------- memory
#define A_SIZE 70400
#define MK_SA 90                                // stride of group A (yellow, pink)
#define MK_SB 92                                // stride of group B (teal, key)
static const u16 mk_off[4] = { 0, 11520, 23296, 34816 };
#define MK_BLANK 46592                          // 224 lines of zeros (at the larger stride) follow

u8 plates_alloc(void) {
    plt_a = pool_base + POOL_A;                         // lead's memory map: A = logo, then hero plates; B = Run (dead after bar 24)
    plt_b = pool_base + POOL_B;
    lists[0] = arena_chip(PLC_LIST); lists[1] = arena_chip(PLC_LIST);
    spr_data = arena_chip(4 * 72 + 8);
    u32 ps = proof_slow_need();
    u8 *ws = arena_slow(ps > RAW_CYL_TAB ? ps : RAW_CYL_TAB);   // one slow region: cyl_tab during Run, the Proof wave tables after it
    plt_tab = ws;
    plt_rwork = arena_slow(8192);
    if (!plt_a || !plt_b || !lists[0] || !lists[1] || !spr_data || !plt_tab || !ws || !plt_rwork) { pdbg[5] |= 1; return 0; }
    run_set_region(plt_b);
    proof_set_slow(ws);
    make_marks();
    if (!proof_init()) { pdbg[5] |= 16; return 0; }
    enabled = 1;
    pdbg[18] = (u16)((2 * PLC_LIST + 296 + 2 * 2560) >> 8);   // chip taken, 256-byte units
    pdbg[19] = (u16)((RAW_CYL_TAB + ps) >> 8);
    return 1;
}

void *plates_pool(u32 *size_a, void **region_b, u32 *size_b) {
    *size_a = A_SIZE; *region_b = plt_b; *size_b = POOL_MECH_SIZE;      // B and what follows it in the pool
    return plt_a;
}

void plates_set_font(const u8 *font) { tfont = font; }

// plate p (0..3) of the logo into region A, padded: lp words of zeros before, the rest after
static void expand_logo(u8 p, const u8 *src) {
    u8 *dst = plt_a + mk_off[p];
    u16 lp = (p & 1) ? 23 : 1, stride = (p & 1) ? MK_SB : MK_SA;
    u32 *z = (u32 *)dst;
    for (u16 i = 0; i < (u16)(stride * 128 / 4); i++) z[i] = 0;
    for (u16 r = 0; r < 128; r++) {
        const u16 *s = (const u16 *)(src + r * 44);
        u16 *d = (u16 *)(dst + r * stride + lp * 2);
        for (u8 w = 0; w < 22; w++) d[w] = s[w];
    }
}

static u16 arrive_frame(void) { return song_on ? song_frame : 0; }

void plates_load(u8 step) {
    switch (step) {
    case PL_LOGO_A:
        lz_open(FILE_PK_LOGO);                                   // packed (proto/lzpack.py): both pairs in one file, one stream each
        lz_part(0, plt_b);                                       // staging: region B is not in use before the strip arrives
        expand_logo(0, plt_b); expand_logo(1, plt_b + 44 * 128);
        pdbg[12] = arrive_frame();
        break;
    case PL_LOGO_B:
        lz_part(1, plt_b);                                       // (the staging buffer still holds pk_logo: PL_LOGO_B follows PL_LOGO_A at once)
        expand_logo(2, plt_b); expand_logo(3, plt_b + 44 * 128);
        pdbg[13] = arrive_frame();
        break;
    case PL_TAB:
        lz_open(FILE_PK_CYL_TAB); lz_part(0, plt_tab);
        run_prepare();                                           // the make-ready web, shade rows, sheet and tables of Run (run.c)
        pdbg[14] = arrive_frame();
        break;
    case PL_STRIP:
        lz_open(FILE_PK_STRIP);                                  // four streams: y, t, p, k
        for (u8 i = 0; i < 4; i++) lz_part(i, run_plane(i));
        run_strip_done();
        pdbg[15] = arrive_frame();
        break;
    case PL_HERO:
        while (song_frame < RUN_PRESS + 4) { }                  // region A is free once Run has started: wait for it
        lz_open(FILE_PK_HERO);
        for (u8 i = 0; i < 4; i++) {
            lz_part(i, proof_plane(i) + 704);
            u32 *a = (u32 *)proof_plane(i), *z = (u32 *)(proof_plane(i) + 704 + 288 * 44);
            for (u16 n = 0; n < 176; n++) { a[n] = 0; z[n] = 0; }       // the 16 blank rows above and below the picture
        }
        pdbg[16] = arrive_frame();
        break;
    }
}

// ---------------------------------------------------------------- captions (typed into the slug strip from the vertical blank)
// One glyph a frame at most (the type engine draws with the blitter); the pen advances like text_draw's.
static u8 cap_cur = 0xff, cap_idx, cap_prev;
static s16 cap_pen;
static SlugField fld;
static const char *const caps[] = {
    "LATENT / JOB 03 / MAKEREADY",
    "OFFSET: A TRACKMO PRINTED IN FOUR PASSES",
    "RUN: A WEB ON A DRUM",
    "RUN: 1, 2, 4 DRUMS",
    "PROOF: FOUR PLATES, ONE POSTER",
};
static const char *const labels[] = { "BPLCON1", "ROW", "ROW", "ROW" };
static u8 cap_every = 1, cap_live, cap_clr = 4;

static void caption(u8 id, u16 t, u8 every) {
    if (id != cap_cur) {
        cap_cur = id; cap_idx = 0; cap_pen = 8; cap_prev = 0; cap_every = every; cap_live = 0;
        cap_clr = 0;                                           // the strip is cleared a quarter a frame (the whole clear takes 5,700 ticks)
        cap_live = 0;
    }
    (void)t;
}

extern u16 run_live;
static void caption_step(u16 t, u32 live) {
    if (!tfont) return;
    if (cap_clr < 4) {
        u32 *p = (u32 *)slug_plane(0) + cap_clr * (SLUG_PLANE / 8);
        for (u16 i = 0; i < SLUG_PLANE / 8; i++) p[i] = 0;
        cap_clr++;
        return;
    }
    const char *s = caps[cap_cur];
    u8 c = (u8)s[cap_idx];
    if (c && (cap_idx == 0 || (t % cap_every) == 0)) {
        char one[2]; one[0] = (char)c; one[1] = 0;
        if (cap_idx) cap_pen += text_kern(tfont, cap_prev, c);
        slug_text((u16)cap_pen, 5, one);
        cap_pen += text_adv(tfont, c);
        cap_prev = c; cap_idx++;
        if (!s[cap_idx]) {                                     // the caption is complete: the live register, if there is room
            // the live register: label and four tight hex digits after the caption, when they fit ("BPL2MOD 0000")
            const char *lb = labels[cap_cur > 3 ? 3 : cap_cur];
            u16 lx = (u16)(cap_pen + 12), ex = (u16)(lx + text_width(tfont, lb) + 4);
            u16 cell = (u16)((ex + 15) >> 4);
            cap_live = cell * 16 + 64 <= 640;
            if (cap_live) { slug_text(lx, 5, lb); slug_field_init16(&fld, cell, 5, 4); }
        }
    }
    if (cap_live) slug_field(&fld, live);
}

// ---------------------------------------------------------------- kicks
static u16 kick_n, kick_f = 0xffff;
u16 plt_kick_age(u16 t) {
    if (cue_kick.n != kick_n) { kick_n = cue_kick.n; kick_f = cue_kick.frame; }
    return kick_f == 0xffff ? 0xffff : (u16)(t - kick_f);
}

// ---------------------------------------------------------------- Makeready
typedef struct { s16 line; u8 plane; u32 ptr; } Ev;

u8 mk_frame(u16 t) {
    s16 xg[2], y[4];
    xg[0] = -352; xg[1] = 352;
    y[0] = y[1] = 48; y[2] = y[3] = -128;
    if (t >= 2 * BARF) xg[0] = -352 + (s16)(((s32)352 * plt_eo(t - 2 * BARF, 46)) >> 8);
    if (t >= 3 * BARF) xg[1] = 352 - (s16)(((s32)352 * plt_eo(t - 3 * BARF, 46)) >> 8);
    for (u8 i = 2; i < 4; i++) {
        u16 t0 = (i == 2 ? 4 : 5) * BARF;
        if (t >= t0) {
            u16 a = t - t0;
            static const s8 reb[8] = { 0, -5, -8, -7, -4, -2, -1, 0 };
            y[i] = -128 + (s16)((176L * plt_ei(a, 26)) >> 8);
            if (a >= 26 && a < 34) y[i] += reb[a - 26];
        }
    }
    u16 age = plt_kick_age(t);
    s16 jit = 0;
    if (t >= 2 * BARF + 40 && age < 4) jit = age < 2 ? 1 : 0;
    xg[0] += jit; xg[1] -= jit;
    if (t >= 7 * BARF + 78) {
        s16 up = (s16)((176L * plt_ei(t - (7 * BARF + 78), 26)) >> 8);
        for (u8 i = 0; i < 4; i++) y[i] -= up;
    }
    if (t >= RUN_FROM) { y[0] = y[1] = y[2] = y[3] = -128; }

    s16 s[2]; u16 w0[2];
    for (u8 g = 0; g < 2; g++) {
        s16 X = -xg[g] + 16 * (g ? 23 : 1);
        s[g] = (-X) & 15;
        w0[g] = (u16)(((X + s[g]) >> 4) - 1);
    }
    u16 *rec = pd_record(t);
    rec[0] = t; rec[1] = xg[0]; rec[2] = xg[1]; rec[3] = y[0]; rec[4] = y[1]; rec[5] = y[2]; rec[6] = y[3]; rec[7] = 0;

    u32 blank = (u32)(plt_a + MK_BLANK);
    u32 init[4];
    Ev ev[8]; u8 n = 0;
    for (u8 i = 0; i < 4; i++) {
        u8 g = i & 1;
        u32 pp = (u32)(plt_a + mk_off[i]) + 2 * w0[g];
        s16 yi = y[i], ye = yi + 128;
        if (yi <= 0 && ye > 0) init[i] = pp + (u32)(-yi) * (g ? MK_SB : MK_SA); else init[i] = blank;
        if (yi > 0 && yi < 224) { ev[n].line = yi; ev[n].plane = i; ev[n].ptr = pp; n++; }
        if (ye > 0 && ye < 224) { ev[n].line = ye; ev[n].plane = i; ev[n].ptr = blank; n++; }
    }
    for (u8 a = 1; a < n; a++) {                                // insertion sort by line
        Ev e = ev[a]; s8 b = a - 1;
        while (b >= 0 && ev[b].line > e.line) { ev[b + 1] = ev[b]; b--; }
        ev[b + 1] = e;
    }
    PCop c;
    pc_begin(&c);
    pc_header(&c, 0x4200, 0x0028, 0x00d8, (u16)((s[1] << 4) | s[0]), 0, MK_SA - 46, MK_SB - 46);
    pc_move(&c, DIWSTRT, 0x2c71); pc_move(&c, DIWSTOP, 0x2cd1);
    pc_colors(&c, 0, pal_logo, 16);
    for (u8 i = 0; i < 4; i++) pc_ptr(&c, i, init[i]);
    for (u8 a = 0; a < n;) {
        s16 line = ev[a].line;
        pc_wait(&c, 43 + line, 0xe1);
        for (; a < n && ev[a].line == line; a++) pc_ptr(&c, ev[a].plane, ev[a].ptr);
    }
    pc_tail(&c);
    pc_install(&c);
    return 1;
}

// ---------------------------------------------------------------- dispatch
static u8 cur_part;

u8 plates_frame(u16 sf) {
    if (!enabled) return 0;
    if (sf >= PLT_END) {
        if (active) {                                           // hand the display back: the paper header of the Rainbow
            active = 0;
            CUST(DMACON) = 0x0020;
            rb_start();
        }
        return 0;
    }
    active = 1;
    u16 c0 = prof_now();
    u16 t = sf + 1;
    u8 part = t < RUN_FROM ? 0 : (t < PRF_FROM ? 1 : 2);
    cur_part = part;
    pdbg[2] = part; pdbg[3] = sf;
    u16 cq = prof_now();
    caption(t < 6 * BARF ? 0 : (t < RUN_FROM ? 1 : (t < RUN_PRESS ? 2 : (t < PRF_FROM ? 3 : 4))), t, t < 6 * BARF ? 2 : 3);
    { u16 ce = (u16)(cq - prof_now()); if (ce > pdbg[244]) { pdbg[244] = ce; pdbg[245] = t; } }
    if (part == 0) { mk_frame(t); if (t >= RUN_FROM - 20) run_pre(t); }
    else if (part == 1) run_frame(t);
    else { u8 g = (u8)run_gui(t); proof_prepare_step(t); if (!g) proof_frame(t); }   // (the tables overwrite cyl_tab: after Run's last read of it)                       // the guillotine opens the gap, Proof proper fills it
    u16 e = (u16)(c0 - prof_now());
    caption_step(t, part == 1 ? run_live : 0);           // the live value: the web row Run's first drum starts at
    pdbg[4] = e;
    { u8 bk = e < 1000 ? 0 : e < 2000 ? 1 : e < 3000 ? 2 : e < 4000 ? 3 : e < 6000 ? 4 : e < 9000 ? 5 : e < 14000 ? 6 : 7;   // histogram of the build ticks per part
      pdbg[160 + part * 8 + bk]++; pd_record(t)[9] = e; }
    if (e > pdbg[9 + part]) { pdbg[9 + part] = e; pdbg[236 + part] = t; }
    return 1;
}

void plates_note_total(u16 ticks) {
    if (active && ticks > pdbg[6 + cur_part]) { pdbg[6 + cur_part] = ticks; pdbg[240 + cur_part] = pdbg[3] + 1; }
}
