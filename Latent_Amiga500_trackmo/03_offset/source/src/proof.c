// Proof (plan 3.3): the hero poster as four one-ink plates, each with its own row mapping per group of four lines.
//
// Display: 320 x 224 lowres, four planes (yellow, teal, pink, key = planes 1-4), DDF $30-$d0 (21 words a line, one hidden by the fine scroll),
// modulo 2. The copper list (plist, chip, two buffers) has one entry a group of four lines: WAIT, BPL1PTL..BPL4PTL, BPLCON1 (proofrows.asm
// writes them from the wave tables, proto/prfwave.py). The pointer high words are fixed by the header (each plate sits in one 64 KB page).
//   plate row of screen line y of plate q = 48 + y + v_q + wave_q(group)      (plate buffers have 16 blank rows above and below the 288 of the picture)
//   fine scroll of the odd planes (yellow, pink) / the even planes (teal, key): hw[a][phase] pixels to the right, a per pair
// Frames: the guillotine (run.c) opens the gap with the plates in it (rows offset, converging), then Proof proper from the cues, then the flip
// at the end (the picture squeezed to a line, palette darkened). proto/pltsim.py expected_prf / expected_gui mirror all of it.
#include "plates.h"
#include "audio.h"
#include "arena.h"

#define GRP 4
#define NG 56                                           // groups in 224 lines
#define PE 12                                           // words in a group entry
#define PL_ROWS 320
#define PL_BYTES (PL_ROWS * 44)                         // 14080: 16 blank rows, 288 picture rows, 16 blank rows
#define ROW0 48                                         // plate row of screen line 0 (16 pad + 32 crop)
#define PRF_LIST 2560                                   // bytes of a Proof list
#define FLIP_LEN 14
#define FLIP_FROM (PLT_END - 13)

void prf_plate(u16 *dst, const s16 *wave, u16 lin, u16 ph, u16 step, u16 n);
void prf_scroll(u16 *dst, const u8 *hwa, const u8 *hwb, u16 pha, u16 sta, u16 phb, u16 stb, u16 n);

static s16 *VWt;                                        // wave tables (slow RAM), built in proof_init with the integer maths of proto/prfwave.py
static u8 *HWt, *HWHt;
#define VW(a) (VWt + (a) * 256)
#define HW(a) (HWt + (a) * 256)
#define HWH(a) (HWHt + (a) * 256)
static u16 SQ[128];                                     // sin(pi x / 128) in Q15, integer (proto/prfwave.py)
static u8 filled;                                       // amplitudes 0..filled-1 of the wave tables are there
static u8 *pp[4];
static u8 *slow;
static u16 *plist[2];
static u16 P_spr, P_con1, P_pal, P_ptr, P_ent;
static u8 pon;                                          // the list on screen (0/1)
static u8 ready;

u32 proof_a_need(void) { return 4 * PL_BYTES; }
u32 proof_slow_need(void) { return 24 * 1024; }
void proof_set_slow(u8 *p) { slow = p; }
void proof_prepare(void) { }
u8 proof_ready(void) { return ready; }
// the guillotine's frames: six phases (of the 128 of a half wave) a frame, 22 frames, for all 16 amplitudes (the region held cyl_tab until the end of Run)
void proof_prepare_step(u16 t) {
    if (!ready || t <= PRF_FROM || filled >= 22) return;       // (not in the first frame: that one rebuilds the web)
    u16 tq = prof_now();
    u16 x0 = (u16)(filled * 6), x1 = (u16)(x0 + 6 < 128 ? x0 + 6 : 128);
    for (u16 x = x0; x < x1; x++) {
        u16 s = SQ[x];
        u32 acc = 0, hacc = 32768;
        s16 *v = VWt + x; u8 *h = HWt + x, *hh = HWHt + x;
        for (u8 a = 0; a < 16; a++) {
            u16 vm = (u16)((acc + 16384) >> 15);
            s16 d = (s16)(vm * 32 + vm * 8 + vm * 4);
            v[0] = d; v[128] = (s16)-d;
            u8 hv = (u8)(hacc >> 16);
            h[0] = hv; hh[0] = (u8)(hv << 4);
            h[128] = (u8)(a - hv); hh[128] = (u8)((a - hv) << 4);
            acc += s; hacc += 32768 + (u32)s;
            v += 256; h += 256; hh += 256;
        }
    }
    filled++;
    { u16 e = (u16)(tq - prof_now()); if (e > pdbg[249]) pdbg[249] = e; }
}
static void layout(void) {
    u32 a = (u32)plt_a;
    for (u8 i = 0; i < 4; i++) {
        if ((a & 0xffff) + PL_BYTES > 0x10000) a = (a + 0xffff) & ~0xffffUL;
        pp[i] = (u8 *)a; a += PL_BYTES;
    }
}
u8 *proof_plane(u8 i) { if (!pp[0]) layout(); return pp[i]; }

// ---------------------------------------------------------------- the lists (skeleton: waits and register numbers, written once)
static void skel(u16 *base) {
    PCop c; c.base = c.p = base; c.wrapped = 0;
    P_spr = (u16)(c.p - base);
    for (u8 n = 0; n < 8; n++) { u32 a = plt_spr_addr(n, 1); pc_move(&c, SPRPT(n), (u16)(a >> 16)); pc_move(&c, SPRPT(n) + 2, (u16)a); }
    pc_move(&c, DIWSTRT, 0x2c81); pc_move(&c, DIWSTOP, 0x2cc1);
    pc_move(&c, DDFSTRT, 0x0030); pc_move(&c, DDFSTOP, 0x00d0);
    pc_move(&c, BPLCON0, 0x4200);
    P_con1 = (u16)(c.p - base); pc_move(&c, BPLCON1, 0);
    pc_move(&c, BPLCON2, 0x24);
    pc_move(&c, BPL1MOD, 2); pc_move(&c, BPL2MOD, 2);
    static const u16 mk[3] = { 0x434, 0xf57, 0x434 };
    for (u8 q = 0; q < 3; q++) { pc_move(&c, COLOR(17 + q), mk[q]); pc_move(&c, COLOR(21 + q), mk[q]); }
    P_pal = (u16)(c.p - base);
    for (u8 n = 0; n < 16; n++) pc_move(&c, COLOR(n), 0);
    P_ptr = (u16)(c.p - base);
    for (u8 q = 0; q < 4; q++) { pc_move(&c, BPLPT(q), 0); pc_move(&c, BPLPT(q) + 2, 0); }
    P_ent = (u16)(c.p - base);
    for (u8 g = 1; g < NG; g++) {                       // (no wrap barrier past line 255: like the entries of Run, see run.c)
        u16 r = (u16)(43 + GRP * g);
        *c.p++ = (u16)((r & 0xff) << 8 | 0xe1); *c.p++ = 0xfffe;
        for (u8 q = 0; q < 4; q++) pc_move(&c, BPLPT(q) + 2, 0);
        pc_move(&c, BPLCON1, 0);
    }
    c.wrapped = 1;
    pc_tail(&c);
}

static void init_pals(void);
u8 proof_init(void) {
    plist[0] = arena_chip(PRF_LIST); plist[1] = arena_chip(PRF_LIST);
    if (!plist[0] || !plist[1] || !slow) return 0;
    VWt = (s16 *)slow;                                  // the Proof's slow region (plt_tab: cyl_tab until the end of Run); filled by proof_prepare_step
    HWt = (u8 *)(VWt + 16 * 256); HWHt = HWt + 16 * 256;
    for (u32 x = 0; x < 128; x++) {
        u32 u = x * (128 - x), den = 81920 - 4 * u;
        SQ[x] = (u16)((16 * u * 32768 + den / 2) / den);
    }
    skel(plist[0]); skel(plist[1]);
    init_pals();
    ready = 1;
    return 1;
}

// ---------------------------------------------------------------- the guillotine's share: where the plates are while the gap opens
static const s8 V0[4] = { -14, 11, -9, 13 };           // misregistration in rows at the cut; converges to 0 by the end of the guillotine
s16 proof_gap_v(u8 q, u16 t) {
    u16 k = t - PRF_FROM;
    return (s16)(muls16(V0[q], (s16)(256 - plt_es(k, GUI_LEN))) >> 8);
}
// chip address of plate q at buffer row (ROW0 + v + line), word 1 (DDF $38: the picture column 16 at the left edge)
u32 proof_gap_ptr(u8 q, s16 line, u16 t) {
    return (u32)proof_plane(q) + 44 * (u32)(ROW0 + proof_gap_v(q, t) + line) + 2;
}

// ---------------------------------------------------------------- inks and palette
static const u16 inks[3][4] = { { 0xfc3, 0x4ba, 0xf57, 0x434 }, { 0xf92, 0x2ad, 0xd3a, 0x425 }, { 0x9d4, 0x39f, 0xf6b, 0x334 } };
static const u8 bar_set[12] = { 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 0, 0 };    // the ink set of bars 24..35
static inline s16 lerp4(s16 x, s16 y, s16 f) { return (s16)((x + (s16)(muls16((s16)(y - x), f) >> 8)) & 15); }
static u16 pmix(u16 a, u16 b, u16 f) {                  // f 0..256 from a to b (as run.c mixc)
    return (u16)(lerp4((a >> 8) & 15, (b >> 8) & 15, (s16)f) << 8 | lerp4((a >> 4) & 15, (b >> 4) & 15, (s16)f) << 4 | lerp4(a & 15, b & 15, (s16)f));
}
static void ink_pal_calc(u8 set, u16 *out) {                 // set 0: the poster's palette; the others: the inks printed over the cream paper (multiply)
    for (u8 n = 0; n < 16; n++) {
        if (!set) { out[n] = pal_hero[n]; continue; }
        u16 c = 0;
        for (u8 s = 8; ; s -= 4) {
            u16 v = (pal_hero[0] >> s) & 15;
            for (u8 i = 0; i < 4; i++) if (n >> i & 1) v = (u16)((v * ((inks[set][i] >> s) & 15) + 7) / 15);
            c |= v << s;
            if (!s) break;
        }
        out[n] = c;
    }
}
static u16 setpal[3][16];                                // the three ink sets' palettes, computed in proof_init
static void init_pals(void) { for (u8 s = 0; s < 3; s++) ink_pal_calc(s, setpal[s]); }
static void ink_pal(u8 set, u16 *out) { for (u8 n = 0; n < 16; n++) out[n] = setpal[set][n]; }
static u16 pal_cur[16];
static u32 pal_key = 0xffffffff;
static void palette(u8 prev, u8 cur, u16 f, u16 fd) {
    u32 key = ((u32)prev << 28) | ((u32)cur << 24) | ((u32)f << 12) | fd;
    if (key == pal_key) return;
    pal_key = key;
    u16 a[16], b[16];
    ink_pal(cur, b);
    if (prev != cur && f < 256) { ink_pal(prev, a); for (u8 n = 0; n < 16; n++) pal_cur[n] = pmix(a[n], b[n], f); }
    else for (u8 n = 0; n < 16; n++) pal_cur[n] = b[n];
    if (fd) for (u8 n = 0; n < 16; n++) pal_cur[n] = pmix(pal_cur[n], 0x112, fd);
}

// ---------------------------------------------------------------- state from the cues
static const u8 pk[4] = { 1, 5, 9, 3 }, psp[4] = { 2, 7, 13, 3 }, hkk[2] = { 2, 3 }, hsp[2] = { 5, 7 };
static volatile CueEv *const cues[4] = { &cue_pad, &cue_bass, &cue_keys, &cue_kick };    // yellow, teal, pink, key
static u16 ev_last[4], bar_start = PRF_FROM, hph[2];
static u8 env[4], bar_n, ph[4];
typedef struct { u8 a[4]; s8 v[4]; u8 ha[2]; } PS;
static PS ps;

static void state(u16 t) {
    while (t >= bar_start + BARF) { bar_start += BARF; bar_n++; }
    u16 r = t - bar_start;
    u8 gate = t < PRF_FROM + GUI_LEN || r < 4;           // the guillotine and the first frames of every bar: in register
    for (u8 p = 0; p < 4; p++) {
        u16 n = cues[p]->n;
        if (gate) { env[p] = 0; ev_last[p] = n; }
        else {
            if (n != ev_last[p]) { ev_last[p] = n; env[p] = 255; }
            else if (env[p]) { u8 d = (u8)((env[p] >> (p ? 3 : 5)) + 1); env[p] = env[p] > d ? (u8)(env[p] - d) : 0; }
        }
        ph[p] = (u8)(ph[p] + psp[p]);
        ps.a[p] = p == 3 ? env[p] >> 5 : env[p] >> 4;
        ps.v[p] = (s8)proof_gap_v(p, t);
    }
    ps.v[3] += (s8)(env[3] >> 5);
    if (!gate) { if (ps.a[1] < 2) ps.a[1] = 2; if (ps.a[2] < 2) ps.a[2] = 2; }     // the plates never stand still outside the register frames
    hph[0] = (u8)(hph[0] + hsp[0]); hph[1] = (u8)(hph[1] + hsp[1]);
    u8 a0 = ps.a[0] > ps.a[2] ? ps.a[0] : ps.a[2], a1 = ps.a[1] > ps.a[3] ? ps.a[1] : ps.a[3];
    ps.ha[0] = a0 >> 1; ps.ha[1] = a1 >> 1;
}

// ---------------------------------------------------------------- the frame
u8 proof_frame(u16 t) {
    if (!ready || filled < 22) return mk_frame(t);                 // (the tables come during the guillotine)
    u8 b = pon ^ 1;
    u16 *l = plist[b];
    state(t);
    u8 flip = t >= FLIP_FROM;
    u16 f = (u16)plt_es((u16)(t - bar_start), 8), ff = flip ? (u16)plt_es((u16)(t - FLIP_FROM + 1), FLIP_LEN) : 0;
    u8 cur = bar_set[bar_n < 12 ? bar_n : 11], prev = bar_n ? bar_set[bar_n - 1 < 12 ? bar_n - 1 : 11] : 0;
    u16 tq = prof_now();
    palette(prev, cur, f, ff);
    { u16 e = (u16)(tq - prof_now()); if (e > pdbg[246]) pdbg[246] = e; }
    for (u8 n = 0; n < 16; n++) l[P_pal + 2 * n + 1] = pal_cur[n];
    u16 *rec = pd_record(t);
    rec[0] = t; rec[1] = flip ? 3 : 2;
    rec[2] = ps.ha[0]; rec[3] = hkk[0]; rec[4] = hph[0]; rec[5] = ps.ha[1]; rec[6] = hkk[1]; rec[7] = hph[1];
    rec[8] = (u16)(prev | cur << 4); rec[30] = f; rec[31] = ff;
    for (u8 q = 0; q < 4; q++) { rec[14 + 4 * q] = ps.a[q]; rec[15 + 4 * q] = pk[q]; rec[16 + 4 * q] = ph[q]; rec[17 + 4 * q] = (u16)(s16)ps.v[q]; }
    tq = prof_now();
    if (!flip) {
        for (u8 q = 0; q < 4; q++) {
            u32 base = (u32)proof_plane(q);
            u16 lin = (u16)(base + 44 * (u16)(ROW0 + ps.v[q]));
            const s16 *w = VW(ps.a[q]);
            l[P_ptr + 4 * q + 1] = (u16)(base >> 16);
            l[P_ptr + 4 * q + 3] = (u16)(lin + w[ph[q]]);
            prf_plate(l + P_ent + 3 + 2 * q, w, (u16)(lin + 4 * 44), (u16)(2 * ph[q]), (u16)(2 * pk[q]), NG - 1);
        }
        const u8 *ha = HW(ps.ha[0]), *hb = HWH(ps.ha[1]);
        l[P_con1 + 1] = (u16)(ha[(u8)hph[0]] | hb[(u8)hph[1]]);
        prf_scroll(l + P_ent + 11, ha, hb, (u8)hph[0], hkk[0], (u8)hph[1], hkk[1], NG - 1);
    } else {
        u16 k = (u16)(t - FLIP_FROM + 1);
        u16 ng = (u16)(NG - (u16)((55 * (u32)plt_es(k, FLIP_LEN)) >> 8));       // groups still showing the picture (1..56)
        u16 g0 = (u16)(NG / 2 - ng / 2), step8 = (u16)(57344UL / ng);
        rec[10] = ng; rec[11] = g0;
        l[P_con1 + 1] = 0;
        u16 acc = 0, lo[4];
        for (u8 q = 0; q < 4; q++) lo[q] = (u16)(u32)proof_plane(q);
        u16 *e = l + P_ent;
        for (u16 g = 0; g < NG; g++) {
            u16 off = 0;
            if (g >= g0 && g < g0 + ng) { off = (u16)mulu16(44, (u16)(ROW0 + (acc >> 8))); acc += step8; }
            if (!g) { for (u8 q = 0; q < 4; q++) { l[P_ptr + 4 * q + 1] = (u16)((u32)proof_plane(q) >> 16); l[P_ptr + 4 * q + 3] = (u16)(lo[q] + off); } }
            else {
                e[3] = (u16)(lo[0] + off); e[5] = (u16)(lo[1] + off); e[7] = (u16)(lo[2] + off); e[9] = (u16)(lo[3] + off); e[11] = 0;
                e += PE;
            }
        }
    }
    { u16 e = (u16)(tq - prof_now()); if (e > pdbg[247 + flip]) pdbg[247 + flip] = e; }
    PCop c; c.base = c.p = l;
    pc_install(&c);
    pon = b;
    return 1;
}
