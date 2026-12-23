// Letters folded out of strips of paper: title and credits.
// Five planes from four bitmaps: 1 = side of the paper, 3 = where paper lies, 5 = the strips that are
// turning over right now. Planes 2 and 4 show the bitmaps of planes 3 and 5 again, a few lines up and
// some pixels to the right: the shadows, without drawing anything.
#include "parts.h"

#define GUARD (24 * ROWB)
typedef struct { s16 cx[4], cy[4], hx[4], hy[4], lift[4]; Pt fin[4]; u8 step, side; } Seg;
#define MAXSEG 280
static Seg *seg;
static u16 nseg, item_first[8], item_steps[8];
static const Item *items;
static u8 *side, *cover, *mov[2];
static Box mbox[2];
u16 *type_cop;
static u16 *c_mov, *c_pal, *c_grad, *c_shadow;
static const Papers *pap;
static s16 cut_line;
static u16 cut_save[4];

void type_alloc(void) {
    seg = slow(sizeof(Seg) * MAXSEG);
    type_cop = chip(2600);
}

static const u8 *glyph(char ch, u8 big) {
    const char *set = big ? BIG_CHARS : SMALL_CHARS;
    for (u16 i = 0; set[i]; i++) if (set[i] == ch) return big ? big_seg + big_at[i] : small_seg + small_at[i];
    return 0;
}
#define ADVANCE(big) ((big) ? 50 : 14)

static void add_item(const Item *it) {
    s16 x = it->x;
    for (const char *s = it->s; *s; s++, x += ADVANCE(it->big)) {
        const u8 *g = glyph(*s, it->big);
        if (!g) continue;
        for (u8 n = *g++; n; n--) {
            Seg *q = &seg[nseg++];
            q->step = *g & 127; q->side = *g >> 7; g++;
            for (int i = 0; i < 4; i++) {
                s16 fx = (s8)g[i * 2], fy = (s8)g[i * 2 + 1], mx = (s8)g[8 + i * 2], my = (s8)g[9 + i * 2];
                q->fin[i].x = x + fx; q->fin[i].y = it->y + fy;
                q->cx[i] = (x << 1) + fx + mx; q->cy[i] = (it->y << 1) + fy + my;     // in half pixels
                s16 hx = fx - mx, hy = fy - my;
                q->hx[i] = hx; q->hy[i] = hy;
                if (hx < 0) hx = -hx;
                if (hy < 0) hy = -hy;
                q->lift[i] = hx > hy ? hx + (hy >> 1) : hy + (hx >> 1);
                if (q->lift[i] < 3) q->lift[i] = 0;
            }
            g += 16;
        }
    }
}

// letters laid flat one strip at a time: writer_step paints the current strip into planes; with `next`
// it moves on (so a strip can go into two buffers, in two frames). Returns 0 at the end of the text
void writer_start(Writer *w, const char *s, s16 x, s16 y) { w->s = s; w->x = x - ADVANCE(0); w->y = y; w->left = 0; }
u8 writer_step(Writer *w, u8 *const *planes, u8 np, u8 cf, u8 cb, u8 next) {
    while (!w->left) {
        if (!*w->s) return 0;
        w->x += ADVANCE(0);
        w->g = glyph(*w->s++, 0);
        if (w->g) w->left = *w->g++;
    }
    const u8 *g = w->g; Pt p[4];
    for (int i = 0; i < 4; i++) { p[i].x = w->x + (s8)g[1 + i * 2]; p[i].y = w->y + (s8)g[2 + i * 2]; }
    poly_paint(planes, np, p, 4, *g >> 7 ? cb : cf);
    if (next) { w->g += 17; w->left--; }
    return 1;
}

// darker by a factor of about 5/8, towards blue
static u16 shade(u16 c) { return mix(c, 0x012, 105); }

static void moving_colour(u16 c) { for (int i = 0; i < 16; i++) c_mov[i * 2 + 1] = c; }

static u16 fade_step, fade_every = 1;                       // the gradient is changed a part at a time
FAST void type_colours(const Papers *p, u16 fade, u16 to) {
    u16 f = mix(p->front, to, fade), b = mix(p->back, to, fade), fs = shade(f), bs = shade(b);
    for (int i = 1; i < 16; i++) {
        u16 c = i & 4 ? (i & 1 ? (i & 8 ? bs : b) : (i & 8 ? fs : f)) : mix(p->shade, to, fade);
        c_pal[(i - 1) * 2 + 1] = c;
    }
    for (u16 i = fade_step; i < 64; i += fade_every) {
        // four lines, alternately rounded up and down (green against red and blue)
        u16 c0 = mix_d(p->table0, p->table1, i << 2, 0), c1 = mix_d(p->table0, p->table1, i << 2, 1);
        if (fade) { c0 = mix(c0, to, fade); c1 = mix(c1, to, fade); }
        u16 *g = c_grad + i * 16;
        g[3] = g[11] = c0; g[7] = g[15] = c1;
    }
    if (++fade_step >= fade_every) fade_step = 0;
}

void type_enter(const Item *it, const Papers *pp, u8 *const *mem) {
    side = mem[0] + GUARD; cover = mem[1] + GUARD; mov[0] = mem[2] + GUARD; mov[1] = mem[3] + GUARD;
    pap = pp; items = it; nseg = 0; cut_line = -1;
    for (int i = 0; i < 4; i++) blit_clear(mem[i], 304, ROWB / 2, 0);
    for (u16 i = 0; it[i].s; i++) {
        item_first[i] = nseg; add_item(&it[i]); item_first[i + 1] = nseg;
        u8 m = 0;
        for (u16 k = item_first[i]; k < nseg; k++) if (seg[k].step > m) m = seg[k].step;
        item_steps[i] = m + 1;
    }
    for (int i = 0; i < 2; i++) mbox[i].y1 = -1;
    mbox[0].y0 = mbox[1].y0 = 0;
    u16 *p = type_cop;
    CMOVE(p, 0x084, 0); CMOVE(p, 0x086, 0);              // COP2LC: where a cut goes on, set by title_frame
    p = cop_sprites(p, 0);
    p = cop_header(p, 5, 0);
    p[-7] = 0x0040;                                      // BPLCON1: the even planes (shadows) 4 pixels right
    CPTR(p, BPLPT(0), side); CPTR(p, BPLPT(2), cover);
    CPTR(p, BPLPT(1), cover - 3 * ROWB);
    c_shadow = p; CPTR(p, BPLPT(3), mov[0]); CPTR(p, BPLPT(4), mov[0]);
    c_pal = p; for (int i = 1; i < 16; i++) CMOVE(p, COLOR(i), 0);
    c_mov = p; for (int i = 16; i < 32; i++) CMOVE(p, COLOR(i), 0);
    c_grad = p;
    for (u16 i = 0; i < 256; i++) {
        u16 l = 0x2c + i;
        CWAIT(p, l, 7); CMOVE(p, COLOR(0), 0);
        if (l == 0x100) p[-4] = 0xffdf;                 // the wait past line 255
    }
    CEND(p);
    // the first gradient line starts at the top of the screen
    c_grad[0] = 0x0107;
    fade_step = 0; fade_every = 1; type_colours(pp, 256, 0); fade_every = 8;
}

void type_cut(s16 line) {
    if (cut_line >= 0) for (int i = 0; i < 4; i++) c_grad[cut_line * 4 + i] = cut_save[i];
    cut_line = -1;
    if (line < 1) return;
    cut_line = line - 1;                                // the set-up runs during the line before
    u16 *e = c_grad + cut_line * 4;
    for (int i = 0; i < 4; i++) cut_save[i] = e[i];
    e[2] = 0x08a; e[3] = 0;                             // COPJMP2
}

u16 *type_tail(u16 line) { return c_grad + line * 4; }        // the empty table from this line on

// height-dependent factor: 256 = flat on the table
FAST static void put_moving(u8 *pl, const Seg *q, s16 co, s16 si) {
    Pt p[4];
    for (int i = 0; i < 4; i++) {
        if (!q->lift[i]) { p[i] = q->fin[i]; continue; }                       // on the crease: does not move
        p[i].x = (q->cx[i] + mulf(q->hx[i], co) + 1) >> 1;
        p[i].y = (q->cy[i] + mulf(q->hy[i], co) - (mulf(q->lift[i], si) >> 1) + 1) >> 1;
        if (p[i].x < 0) p[i].x = 0;
        if (p[i].x > 319) p[i].x = 319;
        if (p[i].y < 0) p[i].y = 0;                      // strips that fold in from beyond the edge
        if (p[i].y > 255) p[i].y = 255;
    }
    xpoly(pl, p, 4);
    Box *b = &mbox[pl == mov[1]];
    s16 x0 = b->x0, x1 = b->x1, y0 = b->y0, y1 = b->y1;
    for (const Pt *o = p; o < p + 4; o++) {
        s16 x = o->x, y = o->y;
        if (x < x0) x0 = x;
        if (x > x1) x1 = x;
        if (y < y0) y0 = y;
        if (y > y1) y1 = y;
    }
    b->x0 = x0; b->x1 = x1; b->y0 = y0; b->y1 = y1;
}

FAST void type_frame(u16 t) {
    // the item whose strips are turning over right now (one at a time)
    u16 k = 0, step = 0, dt = 0;
    for (; items[k].s; k++) if (t >= items[k].t0 && t < items[k].t0 + mulu16(items[k].period, item_steps[k])) break;
    const Item *it = &items[k];
    u16 spread = it->big ? 6 : 9, land = it->period - spread;           // the last frames: paint the landed strips for good
    if (it->s) for (dt = t - it->t0; dt >= it->period; step++) dt -= it->period;
    const Seg *q0 = seg + item_first[k], *q1 = seg + item_first[k + 1];
    u8 buf = t & 1; u8 *m = mov[buf]; u16 lift = 0;
    if (!it->s || dt < land + 2) {                       // later both buffers hold the strips lying flat
        u8 *const one[1] = { m };
        Box *b = &mbox[buf];
        planes_clear(one, 1, b);
        b->x0 = 999; b->x1 = -999; b->y0 = 999; b->y1 = -999;
        if (it->s) {
            u16 e = ease(dt, 0, land), a = 512 - (e << 1);       // 0 folded back .. 256 flat, as half a turn
            s16 co = fcos(a), si = fsin(a);
            poly_stride = ROWB; poly_setup();
            for (const Seg *q = q0; q < q1; q++) if (q->step == step) put_moving(m, q, co, si);
            planes_fill(one, 1, b);
            u16 c = (step & 1) ^ (e < 128) ? pap->back : pap->front;     // we see its other side until it stands upright
            s16 l = si >> 7;                                             // light: brightest when it leans towards the lamp
            moving_colour(e < 128 ? mix(c, 0x310, l >> 2) : mix(c, 0xfff, l >> 1));
            lift = (u16)(si >> 11);
        }
    }
    if (it->s && dt >= land) {
        u16 n = 0;
        u8 *const pp[2] = { side, cover };
        for (const Seg *q = q0; q < q1; q++) if (q->step == step && n++ % spread == dt - land) poly_paint(pp, 2, q->fin, 4, q->side ? 3 : 2);
    }
    u16 *p = c_shadow;
    CPTR(p, BPLPT(3), m - (3 + lift) * ROWB); CPTR(p, BPLPT(4), m);
}

// ---- the title ------------------------------------------------------------------------------------
static const Papers red = { 0xd43, 0xa22, 0x612, 0xfed, 0xda8 };
static const Item title_items[] = {
    { "LATENT", 13, 36, 1, 24, 48 },
    { "CREASE", 13, 120, 1, 24, 2 * 96 },
    { "A PAPER INTRO FOR", 42, 200, 0, 16, 4 * 96 },
    { "THE AMIGA 500", 70, 224, 0, 16, 5 * 96 },
    { 0 }
};
void title_prepare(void) { type_enter(title_items, &red, shared); }
void title_enter(void) { show(type_cop); }
void title_frame(u16 t) {
    if (t < 40) type_colours(&red, t < 32 ? 256 - (t << 3) : 0, 0x000);
    // from bar 8 a sheet of paper slides over the table. What was prepared in the last frame is put in
    // place now, at the top of the screen: the list began with the same frame's COP2LC
    static s16 cut;
    if (t >= 8 * BAR_FRAMES) {
        if (t > 8 * BAR_FRAMES) type_cut(cut);
        u16 s = t - 8 * BAR_FRAMES;
        cut = 255 - (s16)(((u32)ease(s, 0, 2 * BAR_FRAMES - 8) * 255) >> 8);
        cut &= ~1;
        if (cut == 212) cut = 210;                       // the hand-over does not work across raster line 255
        sheet_draw(s, cut);
        type_cop[1] = (u32)sheet_setup >> 16; type_cop[3] = (u16)(u32)sheet_setup;
    } else type_frame(t);
}

// ---- the end ----------------------------------------------------------------------------------------
static const Papers cream = { 0xfed, 0xca8, 0x976, 0xd43, 0x812 };
static const Item end_items[] = {
    { "CONCEPT CODE MUSIC", 35, 30, 0, 16, 48 },
    { "CLAUDE OPUS 5.6", 56, 54, 0, 16, 144 },
    { "AFTER THE FOLDS OF", 35, 92, 0, 16, 240 },
    { "MIURA AND HEIGHWAY", 35, 116, 0, 16, 336 },
    { "LATENT", 13, 168, 1, 24, 432 },
    { 0 }
};
void end_prepare(void) { type_enter(end_items, &cream, shared + 4); fade_every = 1; type_colours(&cream, 0, 0); fade_every = 8; }
void end_enter(void) { show(type_cop); }
void end_frame(u16 t) {
    type_frame(t);
    if (t == 7 * BAR_FRAMES) fade_every = 3;
    if (t >= 7 * BAR_FRAMES) type_colours(&cream, ease(t, 7 * BAR_FRAMES, BAR_FRAMES - 12), 0x000);
}
