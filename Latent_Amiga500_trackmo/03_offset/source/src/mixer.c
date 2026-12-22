// OFFSET mixer: builds the stream ahead of Paula, one frame (a tick of 226 or 228 bytes) at a time.
// Same arithmetic as song/render.mjs, whose output the rings must equal byte for byte.
//
// A tick is the sum of seven unsigned byte layers (offsets 22+20+28+18+10+22+8 = 128 on each side), added four
// bytes at a time without carries, then one eor $80 makes it signed:
//   fused (stream.asm)  pad (stereo loop, the right side half a loop later) + keys (L, R) + kick + snare + aux,
//                       with the offsets of the layers that are silent folded into two constants
//   bass                resampled at half rate through 16 volume tables, added to both sides
//   echo                the lead again three rows later, resampled, right side only
// The left side carries the echo's offset (8) as a constant.
#include "audio.h"

typedef struct { const u8 *dst, *d0, *d1, *d2, *pad, *keysL, *keysR; u32 kl, kr; } FArgs;
typedef void (*FusedFn)(const FArgs *a, u16 n);
extern const FusedFn fused_tab[96];             // [rd * 32 + drums * 8 + keys * 2 + disp b]: stream.asm
u32 st_bass(u8 *dst, u16 n, const u8 *src, u32 pos, u32 step, const u16 *vt);
u32 st_echo_add(u8 *dst, u16 n, const u8 *src, u32 pos, u32 step, const u16 *vt);
u32 st_echo_set(u8 *dst, u16 n, const u8 *src, u32 pos, u32 step, const u16 *vt);

volatile u16 mix_under, mix_unloaded, mix_frame_now, mix_la_min = 0xffff, mix_la_max;
volatile u16 mix_ticks, mix_ticks_part[4], mix_endline, mix_runs;
volatile u16 mix_bass_echo_max, mix_none_max, mix_bass_max, mix_echo_max;
#ifndef MIXPROF
#define MIXPROF 0                                // 1: time the parts of a frame into mix_k (each prof_now() costs 19 ticks, so the run totals grow)
#endif
#if MIXPROF
#define PN() prof_now()
#else
#define PN() 0
#endif
volatile u16 mix_k[8];                          // longest control (rows, voices, sources), fused, bass and echo kernel call (ticks)
volatile u32 mix_w;
volatile u16 mix_over, mix_worst_frame, mix_hist[16];   // runs over 3100 ticks, the frame of the longest run, runs by length (512-tick bins)
volatile u8 mix_part;

#define SIL SONG_SIL                            // bytes of silence behind a sound (a tick is at most 228)
static u8 *ringL, *ringR;
static u8 *sil_pad;
static u16 *vt_bass, *vt_echo;                  // 16 levels x 256 words, each byte twice: (O + sample * level) in both lanes
static u8 *mem;
static u32 mem_size;

typedef struct { const u8 *p; u16 left; u32 sil; } Slot;   // sil: the layer's silent bytes, replicated (folded into the kernel's constants)
static Slot kick, snare, aux, keysL, keysR;
static const u8 *padp; static u16 pL;
static const Ev4 *e_kick, *e_snare, *e_aux, *e_pad, *e_keys;
static const u8 *bsrc; static u32 bpos, bstep, bend, bloop; static u8 blvl;
static const u8 *esrc; static u32 epos, estep, eend, eloop; static u8 elvl, eon;
static u16 mf, mrow, mtick;
static const u8 *bprog, *eprog, *bkeys, *ekeys;
static const u16 *eperp;
static u16 e_lastper;
static u32 e_laststep;

static volatile u8 on;

const u8 *mix_ring(void) { return ringL; }
u32 mix_slow_need(void) { return 6144 + 2 * 8192 + 16; }

static void fillb(u8 *d, u16 n, u8 v) { while (n--) *d++ = v; }

static void make_table(u16 *t, u8 off, u16 k1) {
    for (u16 l = 0; l < 16; l++) {
        s16 k = (s16)(l * k1);
        for (u16 x = 0; x < 256; x++) {
            s32 p = muls16((s8)x, k);
            u8 v = (u8)(off + (s16)((p + 32768) >> 16));
            t[l * 256 + x] = (u16)((v << 8) | v);
        }
    }
}

void mix_init(u8 *ring, u8 *slow, u32 slow_size) {
    ringL = ring; ringR = ring + RING;
    mem = slow; mem_size = slow_size;
    u8 *p = slow;
    sil_pad = p; p += 6144;
    vt_bass = (u16 *)p; p += 8192; vt_echo = (u16 *)p; p += 8192;
    fillb(sil_pad, 6144, 22);
    make_table(vt_bass, 22, 717);
    make_table(vt_echo, 8, 239);
    for (u16 i = 0; i < 2 * RING / 4; i++) ((u32 *)ring)[i] = 0;
    kick = (Slot){ 0, 0, 0x1c1c1c1cUL }; snare = (Slot){ 0, 0, 0x12121212UL }; aux = (Slot){ 0, 0, 0x0a0a0a0aUL };
    keysL = (Slot){ 0, 0, 0x14141414UL }; keysR = (Slot){ 0, 0, 0x14141414UL };
    e_kick = EV4(SONG_OFF_KICK); e_snare = EV4(SONG_OFF_SNARE); e_aux = EV4(SONG_OFF_AUX); e_pad = EV4(SONG_OFF_PAD); e_keys = EV4(SONG_OFF_KEYS);
    bprog = song_blob + SONG_OFF_BPROG; eprog = song_blob + SONG_OFF_EPROG; eperp = (const u16 *)(song_blob + SONG_OFF_EPER);
    bkeys = song_blob + SONG_OFF_BKEYS; ekeys = song_blob + SONG_OFF_EKEYS; e_lastper = 0;
    padp = sil_pad; pL = 0; bsrc = 0; blvl = 0; esrc = 0; eon = 0; elvl = 0;
    mf = 0; mrow = 0; mtick = 0; mix_w = 0; on = 1;
}

// 313 * 65536 / per, exactly: two 32/16 divides
static u32 echo_step(u16 per) {
    u32 q = ST_PERIOD;
    __asm__("divu.w %1,%0" : "+d"(q) : "dm"(per));
    u32 f = q & 0xffff0000UL;
    __asm__("divu.w %1,%0" : "+d"(f) : "dm"(per));
    return (q << 16) | (f & 0xffff);
}

static const u8 *smp_use(u8 i, u8 *ok) {
    const Smp *s = &SMPS[i];
    if (!file_loaded[s->file]) { mix_unloaded++; *ok = 0; return 0; }
    if (file_use_frame[s->file] == 0xffff) file_use_frame[s->file] = mf;
    *ok = 1;
    return file_base[s->file] + smp_off[i];
}

static void slot_trig(Slot *s, u8 i) {
    u8 ok; const u8 *d = smp_use(i, &ok);
    if (!ok) { s->p = 0; return; }
    s->p = d; s->left = SMPS[i].len;
}

// the source of this tick for a slot: the sound (its end is followed by silence), or 0 when it is silent
static const u8 *slot_src(Slot *s, u16 n) {
    if (!s->p) return 0;
    const u8 *r = s->p;
    if (s->left > n) { s->p += n; s->left -= n; } else s->p = 0;
    return r;
}

static void row_events(void) {
    if (e_pad->row == mrow) {
        if (e_pad->a == 0xff) padp = sil_pad;
        else { u8 ok; const u8 *d = smp_use(e_pad->a, &ok); padp = ok ? d : sil_pad; }
        pL = 0;
        e_pad++;
    }
    if (e_kick->row == mrow) { slot_trig(&kick, e_kick->a); e_kick++; }
    if (e_snare->row == mrow) { slot_trig(&snare, e_snare->a); e_snare++; }
    if (e_aux->row == mrow) { slot_trig(&aux, e_aux->a); e_aux++; }
    if (e_keys->row == mrow) {
        u8 side = e_keys->b;
        if (side != 1) slot_trig(&keysL, e_keys->a);
        if (side != 0) slot_trig(&keysR, e_keys->a);
        e_keys++;
    }
}

// bass and echo control of frame f: the replayer voices of the bass track and of the lead three rows later were run
// offline (pack.mjs, render.mjs runVoice); here only what changed shows

static void bass_echo_frame(u16 f) {
    u8 b = bprog[f], e = eprog[f];
    if (b & 0x80) {
        u8 ins = *bkeys++, note = *bkeys++;
        const Smp *s = &SMPS[ins];
        u8 ok; smp_use(ins, &ok);
        bsrc = ok ? res_src[ins] : 0;
        bpos = 0; bstep = BASSSTEP[note]; bend = (u32)s->len << 16; bloop = (u32)s->llen << 16;
    }
    blvl = b & 15;
    if (e & 0x80) {
        u8 ins = *ekeys++;
        const Smp *s = &SMPS[ins];
        u8 ok; smp_use(ins, &ok);
        if (ok && res_src[ins]) { esrc = res_src[ins]; epos = 0; eend = (u32)s->len << 16; eloop = (u32)s->llen << 16; eon = 1; }
    }
    if (!esrc || !(e & 0x10)) eon = 0;
    else {
        u16 per = eperp[f];
        if (per != e_lastper) { e_lastper = per; e_laststep = echo_step(per) << 1; }
        estep = e_laststep; elvl = e & 15;
    }
}

static void render_seg(u16 o, u16 n, FArgs *a, u8 fi, u8 bass_on, u8 echo_on) {
    a->dst = ringL + o;
    u16 t0 = PN(), t1 = t0;
    // bass and echo first (the bass sets both sides, the echo sets or adds to the right), then the fused kernel adds the rest and makes it signed
    if (bass_on) { bpos = st_bass(ringL + o, n, bsrc, bpos, bstep, vt_bass + (u16)(blvl << 8)); t1 = PN(); if ((u16)(t0 - t1) > mix_k[2]) mix_k[2] = t0 - t1; }
    if (echo_on) {
        epos = (bass_on ? st_echo_add : st_echo_set)(ringR + o, n, esrc, epos, estep, vt_echo + (u16)(elvl << 8));
        u16 t2 = PN(); if ((u16)(t1 - t2) > mix_k[3]) mix_k[3] = t1 - t2; t1 = t2;
    }
    fused_tab[fi](a, n);
    u16 t3 = PN();
    if ((u16)(t1 - t3) > mix_k[1]) mix_k[1] = t1 - t3;
}

// pos beyond the end of a looped sound: back by whole loops (a short loop can be many loops behind)
static u32 wrap(u32 pos, u32 end, u32 loop) {
    if (pos < end) return pos;
    u32 over = (pos - end) >> 16;
    u16 llen = (u16)(loop >> 16);
    u32 q = over;
    __asm__("divu.w %1,%0" : "+d"(q) : "dm"(llen));         // over < 65536 / loop samples: the quotient fits
    q = (q & 0xffff) + 1;
    return pos - mulu16((u16)q, llen) * 65536UL;
}

static void render_tick(u16 f) {
    u16 tp0 = PN();
    u32 s0 = (mulu16(f, ST_FRAME) + 1) & ~1UL, s1 = (mulu16(f + 1, ST_FRAME) + 1) & ~1UL;
    u16 n = (u16)(s1 - s0), o = (u16)s0 & (RING - 1);
    u8 bass_on = bsrc && blvl, echo_on = eon;
    FArgs a;
    u32 sil = 0x08080808UL;                         // the echo's offset on the left side
    const u8 *p;
    const u8 *dp[3];
    u8 nd = 0;
    if ((p = slot_src(&kick, n))) dp[nd++] = p; else sil += kick.sil;
    if ((p = slot_src(&snare, n))) dp[nd++] = p; else sil += snare.sil;
    if ((p = slot_src(&aux, n))) dp[nd++] = p; else sil += aux.sil;
    a.d0 = dp[0]; a.d1 = dp[1]; a.d2 = dp[2];
    u8 km = 0, kl = 0, kr = 0;
    if ((p = slot_src(&keysL, n))) { a.keysL = p; km |= 1; } else kl = 1;
    if ((p = slot_src(&keysR, n))) { a.keysR = p; km |= 2; } else kr = 1;
    a.pad = padp + pL;
    if (!bass_on) sil += 0x16161616UL;
    a.kl = sil + (kl ? keysL.sil : 0);
    a.kr = sil - 0x08080808UL + (echo_on ? 0 : 0x08080808UL) + (kr ? keysR.sil : 0);
    u8 rd = bass_on ? 1 : echo_on ? 2 : 0;
    u8 fi = (u8)((rd << 5) | (nd << 3) | (km << 1) | (pL >= PAD_LOOP / 2 + 1));   // right side at pL - 2952 instead of pL + 2950
    u16 tp1 = PN();
    if (o + n <= RING) render_seg(o, n, &a, fi, bass_on, echo_on);
    else {
        u16 n1 = RING - o;
        render_seg(o, n1, &a, fi, bass_on, echo_on);
        a.d0 += n1; a.d1 += n1; a.d2 += n1; a.keysL += n1; a.keysR += n1; a.pad += n1;
        render_seg(0, n - n1, &a, fi, bass_on, echo_on);
    }
    u16 tp2 = PN();
    if (padp != sil_pad) { pL += n; if (pL >= PAD_LOOP) pL -= PAD_LOOP; }
    if (bass_on) bpos = wrap(bpos, bend, bloop);
    if (echo_on) epos = wrap(epos, eend, eloop);
    mix_w = s1;
    { u16 tp3 = PN(); u16 c = (u16)(tp0 - tp1) + (u16)(tp2 - tp3); if (c > mix_k[7]) mix_k[7] = c; }
}

static void mix_one(void) {
    u16 t0 = PN();
    if (mtick == 0) row_events();
    u16 t1 = PN();
    if ((u16)(t0 - t1) > mix_k[4]) mix_k[4] = t0 - t1;
    u16 t2 = PN();
    if ((u16)(t1 - t2) > mix_k[5]) mix_k[5] = t1 - t2;
    bass_echo_frame(mf);
    { u16 c = t2 - PN(); if (c > mix_k[6]) mix_k[6] = c; }
    { u16 c = t0 - PN(); if (c > mix_k[0]) mix_k[0] = c; }
    render_tick(mf);
    if (++mtick >= row_frames(mrow)) { mtick = 0; mrow++; }
    mf++;
}

void mix_prefill(void) {
    while (mf < PREFILL) mix_one();
}

void mix_service(void) {
    if (!on) return;
    u16 t0 = prof_now(), va0 = vbl_acc;
    if (mf >= SONG_FRAMES) { on = 0; return; }
    u16 clk = song_on ? song_frame : 0;
    s16 la = (s16)(mf - clk);
    if (song_on) {
        if (la <= 0) { mix_under++; }
        if ((u16)la < mix_la_min) mix_la_min = (u16)la;
    }
    if (song_on ? (mf <= clk + LOOK) : (mf < PREFILL)) {
        u8 b0 = bsrc && blvl, e0 = eon;
        mix_one();
        mix_frame_now = mf;
        if (mf < SONG_FRAMES && (song_on ? mf <= (u16)(clk + LOOK) : 0)) CUST(INTREQ) = 0x8004;   // still behind: again
        u8 b1 = b0 | (u8)(bsrc && blvl), e1 = e0 | eon;
        u16 d = (u16)(t0 - prof_now()) - (u16)(vbl_acc - va0);   // own time: the vertical-blank handler that interrupted the run is not counted
        mix_runs++;
        if (d > mix_ticks) mix_ticks = d;
        if (mix_part == 0 && d > mix_ticks_part[0]) mix_worst_frame = mf;
        if (d > 3100) mix_over++;
        mix_hist[d >> 9 > 15 ? 15 : d >> 9]++;
        if (d > mix_ticks_part[mix_part & 3]) mix_ticks_part[mix_part & 3] = d;
        u16 *cat = b1 && e1 ? (u16 *)&mix_bass_echo_max : b1 ? (u16 *)&mix_bass_max : e1 ? (u16 *)&mix_echo_max : (u16 *)&mix_none_max;
        if (d > *cat) *cat = d;
        mix_endline = (u16)((CUSTL(VPOSR) >> 8) & 0x1ff);
        u16 la2 = mf - clk;
        if (la2 > mix_la_max) mix_la_max = la2;
    }
}

void mix_stop(void) { on = 0; }

void mix_reset_stats(void) {
    mix_ticks = 0; for (u8 i = 0; i < 4; i++) mix_ticks_part[i] = 0;
    for (u8 i = 0; i < 8; i++) mix_k[i] = 0;
    mix_bass_echo_max = mix_none_max = mix_bass_max = mix_echo_max = 0;
    mix_la_min = 0xffff; mix_la_max = 0; music_ticks = 0; mix_over = 0; for (u8 i = 0; i < 16; i++) mix_hist[i] = 0;
}
