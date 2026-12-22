// Colophon and tail (plan 3.6): bars 60-72 of the song, then the fade. Hires, 2 planes, 4 grey levels: dark violet ink on
// cream paper. The text is set glyph by glyph with the glyph blitter (text.c), at most two blits a frame: words appear on the
// melody notes of the lead (the cue table counts them), each page lifts off again in reverse, two glyphs a frame. The paper is
// a copper gradient (colours 0-2 change every 8 lines); the tail fades it to white and then to black and stays black.
// All glyph positions come from proto/colo_gen.py (src/colo_data.h).
#include "colophon.h"
#include "arena.h"
#include "slug.h"
#include "cop.h"
#include "audio.h"
#include "colo_data.h"

#define COLO_FROM (60 * 104)
#define TAIL_FROM (72 * 104)
#define WHITE_STEPS 16
#define WHITE_LEN 52                    // frames of the fade to white
#define BLACK_FROM 7740                 // the fade to black: 16 steps of 10 frames, black from 7900
#define BLACK_STEP 10
#define PW 80
#define PH 224
#define NB 26                           // copper bands of 8 lines from line 44

u16 prof_now(void);
extern volatile u16 frame_count;
void blit_clear(u8 *dst, u32 bytes);

volatile u8 colo_ready;
static u8 *page;                        // 2 planes of 80 x 224 bytes
static u8 *bbuf;                        // the doubled title letters (text_bold_prep)
#define BBUF 2560
static u16 *lst[2];
static u8 cur_list, started, tail_started;
static const u8 *ft, *fb;
static Canvas cv;
static u16 base[NB][3];                 // the paper gradient: colours 0, 1, 2 of each band at full strength
static u16 cur[NB][3];                  // what the fade makes of it
static u16 ink_col = 0x214, ink_cur = 0x214;
static u8 fade_w = 0xff, fade_k = 0xff;
static u16 slugcol[4];
// text state
static u16 seen_n, base_n;
static u8 cur_page = 0xff;
static u16 rev_pos, rev_lim, lift_pos;
static u8 lifting;
static u16 revealed_units;
static SlugField fgl, fnote;
static u16 glyph_count;
static u16 note_idx;

// debug block shared with the mechanism part (mech.c)
extern volatile u16 mdbg[64];

static u16 mix3(u16 a, u16 b, u8 wa) {  // per channel (wa * a + (3 - wa) * b + 1) / 3, wa 1 or 2
    u16 r = 0;
    for (u8 s = 8; ; s -= 4) {
        u16 x = (a >> s) & 15, y = (b >> s) & 15;
        u16 v = wa == 2 ? 2 * x + y : x + 2 * y;
        r |= (u16)((((v + 1) * 171) >> 9) << s);
        if (!s) break;
    }
    return r;
}

void colophon_init(u8 *mem) {
    page = mem ? mem : arena_chip(2 * PW * PH);
    lst[0] = arena_chip(1024); lst[1] = arena_chip(1024);
    bbuf = arena_chip(BBUF);
    if (!page || !lst[0] || !lst[1]) { page = 0; return; }          // no room: the part stays off
    cv.pl[0] = page; cv.pl[1] = page + PW * PH; cv.stride = PW;
    // the gradient: cream at the top, warmer at the bottom
    for (u8 j = 0; j < NB; j++) {
        u16 g = 14, b = 14 - (j >= 9) - (j >= 18);
        u16 paper = (u16)(0xf00 | (g << 4) | b);
        base[j][0] = paper;
        base[j][1] = mix3(paper, ink_col, 2);       // 1/3 ink
        base[j][2] = mix3(ink_col, paper, 2);       // 2/3 ink
    }
    mdbg[10] = (u16)((u32)page >> 16); mdbg[11] = (u16)(u32)page;
}

u8 *colophon_page(void) { return page; }
const u16 *colophon_bands(void) { return &cur[0][0]; }
static u8 no_shutter;
void colophon_continue(void) { no_shutter = 1; }

static u16 lerp_ch(u16 a, u16 to, u8 w) { return a + (((to - a) * w + 8) >> 4); }

static u16 fadecol(u16 c, u8 w, u8 k) {            // toward white by w/16, then toward black by k/16
    u16 r = 0;
    for (u8 s = 8; ; s -= 4) {
        u16 v = (c >> s) & 15;
        if (w) v = lerp_ch(v, 15, w);
        if (k) v = (v * (16 - k)) >> 4;
        r |= v << s;
        if (!s) break;
    }
    return r;
}

// the fade target is worked into the band colours 7 bands a frame (a whole pass costs more than a frame)
static u8 rj = NB;
static void recolor(u8 w, u8 k) {
    if (w != fade_w || k != fade_k) { fade_w = w; fade_k = k; rj = 0; }
    u8 n = 7;
    while (n-- && rj < NB) {
        u8 j = rj++;
        u16 paper = fadecol(base[j][0], w, k);
        // levels 1 and 2 mix paper and ink again (the ink does not fade to white, only to black)
        u16 pw = fadecol(base[j][0], w, 0);
        cur[j][0] = paper;
        cur[j][1] = fadecol(mix3(pw, ink_col, 2), 0, k);
        cur[j][2] = fadecol(mix3(ink_col, pw, 2), 0, k);
        if (rj == NB) {
            ink_cur = fadecol(ink_col, 0, k);
            slugcol[0] = cur[NB - 1][0]; slugcol[1] = cur[NB - 1][1]; slugcol[2] = cur[NB - 1][2]; slugcol[3] = ink_cur;
        }
    }
}

static void build(u16 *list, u16 h, u8 black) {
    Cop c; c.p = list; c.wrapped = 0;
    if (black) {
        cop_move(&c, DIWSTRT, 0x2c81); cop_move(&c, DIWSTOP, 0x2cc1);
        cop_move(&c, BPLCON0, 0x0200);
        for (u8 i = 0; i < 4; i++) cop_move(&c, COLOR(i), 0);
        cop_end(&c);
        return;
    }
    u16 T = CENTER - h, B = CENTER + h;
    if (h == 0) { T = CENTER - 1; B = CENTER + 1; }
    cop_move(&c, DIWSTRT, DIW_STRT(T)); cop_move(&c, DIWSTOP, DIW_STOP(B));
    cop_move(&c, DDFSTRT, 0x003c); cop_move(&c, DDFSTOP, 0x00d4);
    cop_move(&c, BPLCON0, 0xa200); cop_move(&c, BPLCON1, 0); cop_move(&c, BPLCON2, 0);
    cop_move(&c, BPL1MOD, 0); cop_move(&c, BPL2MOD, 0);
    u32 off = mulu16(T - 44, PW);                        // the window crops the page: rows follow the window
    cop_ptr(&c, 0, (u32)page + off); cop_ptr(&c, 1, (u32)page + PW * PH + off);
    cop_move(&c, COLOR(0), T <= 44 ? cur[0][0] : ink_cur); cop_move(&c, COLOR(3), ink_cur);       // the border above the page is paper once the window is open
    for (u8 j = 0; j < NB; j++) {
        u16 s = 44 + 8 * j, e = s + 8;
        if (j == NB - 1) e = LINE_SLUG;
        if (e <= T) continue;
        if (s >= B) break;
        u16 L = s > T ? s : T;
        cop_wait(&c, L - 1, 0xdf);
        cop_move(&c, COLOR(0), cur[j][0]); cop_move(&c, COLOR(1), cur[j][1]); cop_move(&c, COLOR(2), cur[j][2]);
    }
    if (B < 300 && B - 1 < LINE_SLUG - 1) { cop_wait(&c, B - 1, 0xdf); cop_move(&c, COLOR(0), ink_cur); }
    u16 sc[4] = { slugcol[0], slugcol[1], slugcol[2], slugcol[3] };
    if (B <= LINE_SLUG) sc[0] = ink_cur;
    COP_SLUG(&c, slug_plane(0), slug_plane(1), sc);
    if (B < 300 && B - 1 >= LINE_SLUG - 1) { cop_wait(&c, B - 1, 0xdf); cop_move(&c, COLOR(0), ink_cur); }
    cop_end(&c);
}

void colophon_ready(const u8 *font_text, const u8 *font_bold) {
    if (!page) return;
    for (u8 i = 0; i < 8; i++) {                        // the page is memory that held the ring: the blitter clears it, 4,480 bytes a frame
        u16 fc = frame_count;
        while (frame_count == fc) { }
        blit_clear(page + (u32)i * 4480, 4480);
    }
    ft = font_text; fb = font_bold;
    if (bbuf) {                                         // the title letters: their doubled bitmaps, once (3,400 ticks a glyph if done while drawing)
        u8 ch[16]; u8 n = 0;
        for (u16 i = 0; i < (u16)(sizeof colo_g / sizeof colo_g[0]) && n < 16; i++) {
            u8 c = colo_g[i].ch;
            if (!(c & 0x80)) continue;
            u8 k = 0;
            while (k < n && ch[k] != c) k++;
            if (k == n) ch[n++] = c;
        }
        text_bold_prep(fb, bbuf, BBUF, ch, n);
    }
    while (rj < NB || fade_w != 0 || fade_k != 0) recolor(0, 0);
    colo_ready = 1;
}

// draw (or erase) glyph i of the current page; returns the cost in blits
static u8 draw(u16 i, u8 mode) {
    const CGlyph *g = &colo_g[colo_page_first[cur_page] + i];
    if (g->ch & 0x80) { text_bold(fb, &cv, g->x, g->base, g->ch & 0x7f, mode); return 2; }
    text_glyph(ft, &cv, g->x, g->base, g->ch, mode);
    return 1;
}

static void notes(u16 sf) {
    u16 n = cue_lead.n;
    while (seen_n != n) {
        seen_n++;
        u16 i = seen_n - base_n - 1;
        note_idx = i;
        if (i >= COLO_NOTES) continue;
        const CNote *cn = &colo_note[i];
        if (!cn->units) continue;
        if (cn->page != cur_page) {                      // a new page starts: the old one must be gone
            cur_page = cn->page; rev_pos = 0; rev_lim = 0; lift_pos = 0; lifting = 0; revealed_units = 0;
        }
        if (lifting || cn->units <= revealed_units) continue;
        revealed_units = cn->units;
        rev_lim = colo_unit_end[colo_unit_first[cur_page] + cn->units - 1];
    }
}

static void text_frame(u16 sf) {
    static u8 base_set;
    if (sf < COLO_FROM) { base_n = cue_lead.n; seen_n = base_n; base_set = 1; return; }
    if (!base_set) {                                     // nobody called us before bar 60: count the notes by their frames
        u16 c = 0;
        while (c < COLO_NOTES && colo_note_frame[c] <= sf) c++;
        base_n = cue_lead.n - c; seen_n = base_n; base_set = 1;
    }
    notes(sf);
    u8 budget = 2;
    if (cur_page != 0xff) {
        if (!lifting && sf >= COLO_FROM + (colo_lift[cur_page] - COLO_FROM) && rev_pos == rev_lim && rev_pos) {
            lifting = 1; lift_pos = rev_pos;
        }
        if (lifting) {
            while (budget && lift_pos) {
                u8 c = draw(lift_pos - 1, TX_ERASE);
                lift_pos--;
                budget = budget >= c ? budget - c : 0;
                glyph_count--;
            }
            if (!lift_pos) { rev_pos = rev_lim = 0; }
        } else {
            while (budget && rev_pos < rev_lim) {
                u8 c = draw(rev_pos, TX_OR);
                rev_pos++; glyph_count++;
                budget = budget >= c ? budget - c : 0;
            }
        }
    }
}

u8 colophon_frame(u16 sf) {
    if (!colo_ready) return 0;
    if (sf < COLO_FROM) { text_frame(sf); return 0; }
    u16 t0 = prof_now();
    u16 f = sf - COLO_FROM;
    u16 fd = started ? f + 1 : f;
    // the window opens over 13 frames
    u16 h = 128;
    if (fd < 13 && !no_shutter) h = (u16)((mulu16(26 * fd - fd * fd, 128)) / 169);
    // fades
    u8 w = 0, k = 0, black = 0;
    if (sf >= TAIL_FROM) {
        u16 u = sf - TAIL_FROM;
        w = u >= WHITE_LEN ? WHITE_STEPS : (u8)((u * WHITE_STEPS) / WHITE_LEN);
        if (sf >= BLACK_FROM) {
            u16 q = (sf - BLACK_FROM) / BLACK_STEP + 1;
            k = q > 16 ? 16 : (u8)q;
            if (k == 16) black = 1;
        }
    }
    recolor(w, k);
    u16 t1 = prof_now();
    cur_list ^= 1;
    build(lst[cur_list], h, black);
    if (!started) {
        started = 1;
        slug_field_init(&fgl, 11, 5, 3); slug_field_init(&fnote, 18, 5, 2);      // the strip's words follow one per frame (below)
        CUSTL(COP1LC) = (u32)lst[cur_list];
        CUST(COPJMP1) = 0;
    } else CUSTL(COP1LC) = (u32)lst[cur_list];
    if (sf < TAIL_FROM) {
        if (f == 0) slug_clear();
        else if (f == 1) slug_text(10, 5, "COLOPHON");
        else if (f == 2) slug_text(210, 5, "GLYPHS");
        else if (f == 3) slug_text(480, 5, "NOTE");
    } else {
        u16 u = sf - TAIL_FROM;
        if (u == 0) { slug_clear(); tail_started = 1; slug_field_init(&fgl, 13, 5, 4); }
        else if (u == 1) slug_text(10, 5, "OFFSET");
        else if (u == 2) slug_text(178, 5, "END OF RUN");
        else if (u == 3) slug_field(&fgl, sf);
    }
    u16 t2 = prof_now();
    text_frame(sf);
    u16 t3 = prof_now();
    if (sf < TAIL_FROM && f >= 4) { slug_field(&fgl, glyph_count); slug_field(&fnote, note_idx + 1); }
    u16 d = t0 - prof_now();
    u16 dt = t2 - t3;
    mdbg[12]++;
    if (d > mdbg[13]) mdbg[13] = d;
    if (dt > 1500) mdbg[30]++;
    if (dt > 100) mdbg[31]++;
    if (dt > mdbg[14]) mdbg[14] = dt;                     // the glyph work alone
    if (t1 - t2 > mdbg[15]) mdbg[15] = t1 - t2;           // list build and slug
    if (d > mdbg[24] && sf < TAIL_FROM) mdbg[24] = d;
    mdbg[19] = glyph_count; mdbg[20] = cur_page; mdbg[21] = note_idx;
    mdbg[22] = w; mdbg[23] = k;
    return 1;
}
