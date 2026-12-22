#include "rainbow.h"
#include "arena.h"
#include "slug.h"
#include "colophon.h"
#include "rb_anim.h"

#define COP2LC   0x084
#define COPJMP2  0x08a

// display window and fetch (hires 640): see the M1 notes in plan.md for the values that passed
#ifndef RB_DIWSTRT
#define RB_DIWSTRT 0x2c81
#define RB_DIWSTOP 0x2cc1
#define RB_DDFSTRT 0x003c
#define RB_DDFSTOP 0x00d4
#define RB_PTOFF   0                    // bytes added to each plane pointer (576 mode: a centred cut)
#define RB_MOD     0
#endif
#ifndef RB_WAITH
#define RB_WAITH 0xd9                   // horizontal position of every block's WAIT (low bit = instruction flag)
#endif
#ifndef RB_TAILH
#define RB_TAILH 0xe1                   // the tail waits for the end of the last picture line
#endif
#define FIRST_LINE 0x2c
#define HDR_VAR_LINE 0x28                 // first display line
#define W0 ((u16)RB_WAITH)              // block WAIT, first word: vertical 0 (bit 15 = VP7 set per block), horizontal
#define W1 0x80fe                       // second word: blitter-finish ignored, vertical compare masked, horizontal compared
#define VP7 0x8000
#define PAL_BPLCON0 0x0200
#define RB_BPLCON0 0xc200               // hires, 4 planes
#define SLUG_BPLCON0 0xa200             // hires, 2 planes
#define SKY_CONST 0

static u16 *hdr, *tail_a, *tail_b, *tail_c, *bands;
static u16 *s_bplcon0, *s_cop1, *s_cop2, *s_jump, *s_pt[4], *s_col[16], *s_slug[2];
static u8 *blocks, *planes;
static const u16 *pal;
static u16 ex_blk = 0xffff;             // the block now patched into the exit strobe
static u16 *ex_ptr;
static u16 vt = 0xffff;                 // top line the VP7 flags were set for (0xffff: none)
static u16 vfl = 1, vfh;                 // the blocks now flagged VP7: vfl..vfh (empty: vfl > vfh)
static u8 runoff_built, rc_n;
static u16 *rc_col[3], *rc_c2, *rc_c2lo, *rc_f0, *rc_f1;
#define RC_NB 26                                // the colophon's paper bands (colophon.c NB)
#define RC_WORDS 40
static u8 cur_mode = 0xff;
static u16 last_t = 0xffff, last_ph = 0xffff;

#define MV(r, v) do { *q++ = (r); *q++ = (v); } while (0)
#define MVS(slot, r, v) do { *q++ = (r); slot = q; *q++ = (v); } while (0)

void rb_anim(u8 *blk, const u16 *s14, const u16 *s15, u16 passes);
u16 prof_now(void);
#ifdef RB_PROF                          // -DRB_PROF: time the three steps (each prof_now() costs about 19 ticks)
#define PROF(v) u16 v = prof_now();
#define prof_now_if prof_now
#else
#define PROF(v) u16 v = 0;
#define prof_now_if() 0
#endif
u16 rb_prof[4];                         // ticks of the last rb_frame: un-patch + VP7, rb_anim, header

u16 rb_pan(u16 ph) {
    if (ph >= RB_RUNOFF_PH) return (u16)(RB_H - RB_WIN + (ph - RB_RUNOFF_PH));   // past the poster's bottom: the colophon page follows
    u16 p = ph % (2 * (RB_H - RB_WIN));
    return p <= RB_H - RB_WIN ? p : (u16)(2 * (RB_H - RB_WIN) - p);
}

void rb_init(void) {
    u16 *q = hdr = arena_chip(1024);
    MV(DIWSTRT, RB_DIWSTRT); MV(DIWSTOP, RB_DIWSTOP); MV(DDFSTRT, RB_DDFSTRT); MV(DDFSTOP, RB_DDFSTOP);
    MV(BPLCON1, 0); MV(BPLCON2, 0);
    MV(BPL1MOD, RB_MOD); MV(BPL2MOD, RB_MOD);
    // the part the 68000 rewrites every frame comes after a WAIT, so the copper reads it when the work is done
    *q++ = (u16)((HDR_VAR_LINE << 8) | 0x01); *q++ = 0xfffe;
    MVS(s_bplcon0, BPLCON0, PAL_BPLCON0);
    for (u16 p = 0; p < 4; p++) { MV(BPLPT(p), 0); s_pt[p] = q - 1; MV(BPLPT(p) + 2, 0); }
    for (u16 c = 0; c < 16; c++) MVS(s_col[c], COLOR(c), 0);
    s_col[0][0] = 0xfed; s_col[1][0] = 0xf37; s_col[2][0] = 0x3ab; s_col[3][0] = 0xfc3;      // paper values; the picture's own 0-3 are set on entry
    MV(COP1LC, 0); s_cop1 = q - 1; MV(COP1LC + 2, 0);
    MV(COP2LC, 0); s_cop2 = q - 1; MV(COP2LC + 2, 0);
    *q++ = (u16)(((FIRST_LINE - 1) << 8) | 0x05); *q++ = 0xfffe;     // line 43: the first block colours display line 0
    MVS(s_jump, 0x88, 0);                                             // COPJMP1 (paper) or COPJMP2 (picture)
    s_jump = q - 2;
    *q++ = 0xffff; *q++ = 0xfffe;

    // tail: slug strip. tail_a (entered from the paper header at line 44) first waits for line 256.
    q = tail_a = arena_chip(256);
    *q++ = 0xffdf; *q++ = 0xfffe;
    tail_b = q;
    *q++ = (u16)((0x0b << 8) | RB_TAILH); *q++ = 0xfffe;              // line 267 (the last picture line), end
    MV(COP1LC, (u16)((u32)hdr >> 16)); MV(COP1LC + 2, (u16)(u32)hdr);
    MV(BPLCON0, SLUG_BPLCON0);
    for (u16 p = 0; p < 2; p++) { MV(BPLPT(p), 0); s_slug[p] = q - 1; MV(BPLPT(p) + 2, 0); }
    MV(COLOR(0), 0xfed); MV(COLOR(1), 0xbaa); MV(COLOR(2), 0x657); MV(COLOR(3), 0x214);
    *q++ = 0xffff; *q++ = 0xfffe;

    // blocks (pal is set later: the blocks are built in rb_set_picture)
    blocks = arena_chip((RB_H + 1 + 32) * RB_BLK);          // +32: the animation works in passes of 32 blocks
    tail_c = arena_chip(RC_WORDS * 2);                       // the run-off tail and its band list (built when the run-off starts)
    bands = arena_chip(2 * (RC_NB * 8 + 8));
}

void rb_set_slug(u8 *sp) {
    for (u16 p = 0; p < 2; p++) {
        u32 a = (u32)(sp + p * SLUG_PLANE);
        s_slug[p][0] = (u16)(a >> 16); s_slug[p][2] = (u16)a;
    }
}

void rb_set_picture(u8 *pl, const u16 *palette) {
    planes = pl; pal = palette;
    u16 *q = (u16 *)blocks;
    for (u16 b = 0; b <= RB_H; b++) {
        u16 l = b < RB_H ? b : RB_H - 1;                              // the line this block colours (block RB_H is only ever the exit)
        *q++ = W0; *q++ = W1;
        for (u16 c = 4; c < 16; c++) { *q++ = COLOR(c); *q++ = c < 14 ? palette[l * 16 + c] : 0; }
        for (u16 k = 0; k < RB_PAD; k++) { *q++ = 0x1fe; *q++ = 0; }
    }
    vt = 0xffff; vfl = 1; vfh = 0; ex_blk = 0xffff; ex_ptr = 0; last_t = last_ph = 0xffff;
}

void rb_start(void) {
    CUSTL(COP1LC) = (u32)hdr;
    CUST(COPJMP1) = 0;
}

static inline u16 *blk(u16 b) { return (u16 *)(blocks + mulu16(b, RB_BLK)); }

// VP7 flags: block k runs at the end of screen line 43 + k - t, and a WAIT whose vertical compare is
// masked still compares bit 7 of the line number (hardware: the compare is VP7 | masked VP6..0). So the
// blocks that run in lines 128..255 need VP7 set: k = t + 85 .. t + 212. A pan step moves that range.

static void vp7_run(u16 lo, u16 hi, u16 on) {           // blocks lo..hi: VP7 on or off (empty when lo > hi)
    if (lo > hi) return;
    u16 n = hi - lo + 1;
    u16 *p = blk(lo);
    if (on) while (n--) { *p |= VP7; p += RB_BLK / 2; }
    else while (n--) { *p &= ~VP7; p += RB_BLK / 2; }
}

static void vp7(u16 t) {
    u16 nl = t + 85, nh = t + 212;                      // blocks past the poster (RB_H - 1) are never executed
    if (nh > RB_H - 1) nh = RB_H - 1;
    if (nl > nh) { nl = 1; nh = 0; }
    if (vfl <= vfh) {
        vp7_run(vfl, vfh < nl - 1 ? vfh : nl - 1, 0);   // old blocks left of the new range
        vp7_run(vfl > nh + 1 ? vfl : nh + 1, vfh, 0);   // and right of it
    }
    if (vfl > vfh) vp7_run(nl, nh, 1);
    else {
        vp7_run(nl, nh < vfl - 1 ? nh : vfl - 1, 1);    // new blocks left of the old range
        vp7_run(nl > vfh + 1 ? nl : vfh + 1, nh, 1);    // and right of it
    }
    vfl = nl; vfh = nh;
    vt = t;
}

// the run-off tail (Rainbow -> Colophon): entered by the exit strobe, it waits for the end of the last poster line, then switches to
// the colophon page (hires, 2 planes, the page from its first row) and runs through the paper-gradient bands below that line
static void runoff_step(void) {                         // one step a frame (the work must end before the header is read at line 40)
    const u16 *cb = colophon_bands();
    if (rc_n < RC_NB) {                                 // band j: from line 44 + 8 j, three paper colours
        u16 j = rc_n++;
        u16 *q = bands + 8 * j;
        *q++ = (u16)(((44 + 8 * j - 1) << 8) | 0xdf | 1); *q++ = 0xfffe;
        MV(COLOR(0), cb[3 * j]); MV(COLOR(1), cb[3 * j + 1]); MV(COLOR(2), cb[3 * j + 2]);
        return;
    }
    u8 *pg = colophon_page();
    u16 *q = bands + 8 * RC_NB;
    MVS(rc_f0, COP2LC, 0); MVS(rc_f1, COP2LC + 2, 0); MV(0x8a, 0);    // then the common tail: the slug strip at line 268 (tail_a waits for the wrap)
    q = tail_c;
    *q++ = 0xfffe; *q++ = 0xfffe; *q++ = 0xfffe; *q++ = 0xfffe;        // two WAIT slots (runoff_set patches them)
    MV(BPLCON0, SLUG_BPLCON0);
    MV(BPLPT(0), (u16)((u32)pg >> 16)); MV(BPLPT(0) + 2, (u16)(u32)pg);
    MV(BPLPT(1), (u16)((u32)(pg + 80 * 224) >> 16)); MV(BPLPT(1) + 2, (u16)((u32)(pg + 80 * 224)));
    MVS(rc_col[0], COLOR(0), 0); MVS(rc_col[1], COLOR(1), 0); MVS(rc_col[2], COLOR(2), 0);
    MVS(rc_c2, COP2LC, 0); MVS(rc_c2lo, COP2LC + 2, 0);
    MV(0x8a, 0);
    runoff_built = 1;
    colophon_continue();                                // the colophon does not open a shutter: the window is already open
}

static void runoff_set(u16 t) {                         // tail_c for top line t > 176
    u16 e = 443 - t;                                    // the last poster line on screen (44 .. 266)
    u16 *w = tail_c;
    // the chain reaches the exit at the end of line e - 1; the vertical counter wraps after line 255 (a WAIT for a smaller line would
    // pass at once), so the wrap WAIT is only for exits at lines before 256
    if (e < 256) { w[0] = w[2] = (u16)((e << 8) | 0xe1); w[1] = w[3] = 0xfffe; }
    else if (e == 256) { w[0] = 0xffdf; w[1] = 0xfffe; w[2] = 0x00e1; w[3] = 0xfffe; }
    else { w[0] = w[2] = (u16)(((e - 256) << 8) | 0xe1); w[1] = w[3] = 0xfffe; }
    u32 fin = (u32)(e >= 257 ? tail_b : tail_a);                 // past the wrap the slug tail has nothing to wait for
    rc_f0[0] = (u16)(fin >> 16); rc_f1[0] = (u16)fin;
    u16 j = (e + 1 - 44) >> 3;                           // the band the first page line is in
    if (j > RC_NB - 1) j = RC_NB - 1;
    const u16 *cb = colophon_bands();
    for (u8 c = 0; c < 3; c++) rc_col[c][0] = cb[3 * j + c];
    u32 a = (u32)bands + (u32)(j + 1) * 16;                  // band chain entry: the next band (8 words each: WAIT + 3 MOVEs)
    rc_c2[0] = (u16)(a >> 16); rc_c2lo[0] = (u16)a;
}

void rb_frame(u8 mode, u16 t, u16 ph) {
    if (mode == 0) {
        if (cur_mode == 0) return;
        cur_mode = 0;
        *s_bplcon0 = PAL_BPLCON0; *s_jump = 0x88;
        s_col[0][0] = 0xfed; s_col[1][0] = 0xf37; s_col[2][0] = 0x3ab; s_col[3][0] = 0xfc3;
        s_cop1[0] = (u16)((u32)tail_a >> 16); s_cop1[2] = (u16)(u32)tail_a;
        return;
    }
    if (cur_mode == mode && t == last_t && ph == last_ph) return;
    if (cur_mode != mode) {
        s_cop1[0] = (u16)((u32)tail_b >> 16); s_cop1[2] = (u16)(u32)tail_b;
        *s_bplcon0 = RB_BPLCON0; *s_jump = COPJMP2;
        for (u16 c = 0; c < 4; c++) s_col[c][0] = pal[c];            // colours 0-3 are the poster's (the same on every line)
    }
    cur_mode = mode; last_t = t; last_ph = ph;
    PROF(p0)
    // 1. un-patch the old exit
    if (ex_ptr) { ex_ptr[0] = W0; ex_ptr[1] = W1; }
    // 2. blocks whose WAIT needs VP7: those that run in display lines 128..255, i.e. block index
    //    block k (display line k - t) runs at the end of screen line 43 + k - t: lines 128..255 = k = t + 85 .. t + 212
    vp7(t);
    if (!runoff_built && ph >= 200 && colo_ready) runoff_step();       // the run-off tail, built a piece a frame ahead of its use
    PROF(p1)
    // 3. the animated colours of the lines t .. t + 223 (block k colours line k), in passes of 32 blocks; past the poster's bottom only
    //    the blocks that are still shown
#ifdef RB_ANIM                          // off: the poster uses colours 0-13 only, so animating 14/15 changed nothing but cost 1,000+ ticks a frame
    rb_anim((u8 *)blk(t), rb_sky14 + ((t + 3 * ph) & 63), rb_sky15 + ((t + 3 * ph) & 63), t <= RB_H - RB_WIN ? 7 : (u16)((RB_H - t + 31) >> 5));
#endif
    PROF(p2)
    // 4. exit: block t + 224 strobes COPJMP1 (COP1LC = the tail); past the bottom it is the last block, and the tail is the run-off
    ex_blk = t <= RB_H - RB_WIN ? t + RB_WIN : RB_H;
    ex_ptr = blk(ex_blk); ex_ptr[0] = COPJMP1; ex_ptr[1] = 0;
    if (t > RB_H - RB_WIN) {
        runoff_set(t);
        s_cop1[0] = (u16)((u32)tail_c >> 16); s_cop1[2] = (u16)(u32)tail_c;
    } else {
        s_cop1[0] = (u16)((u32)tail_b >> 16); s_cop1[2] = (u16)(u32)tail_b;
    }
    // 5. header: planes, COP2LC, COP1LC = tail (entered at its WAIT: the exit comes at line 267)
    {
        u32 a = (u32)planes + mulu16(t, RB_LINE) + RB_PTOFF;
        u16 *d = s_pt[0];                                       // the four BPLxPT moves are consecutive: 4 words apart
        for (u16 p = 0; p < 4; p++, a += RB_H * RB_LINE, d += 4) { d[0] = (u16)(a >> 16); d[2] = (u16)a; }
    }
    { u32 a = (u32)blk(t); s_cop2[0] = (u16)(a >> 16); s_cop2[2] = (u16)a; }
    rb_prof[0] = p0 - p1; rb_prof[1] = p1 - p2; rb_prof[2] = p2 - prof_now_if();

}
