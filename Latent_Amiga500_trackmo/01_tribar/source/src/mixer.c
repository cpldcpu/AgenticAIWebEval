// Tribar's stream: a stereo mix that Paula 0 (left) and 1 (right) play from two ring buffers.
//
// Period 313 gives exactly 227 samples a PAL frame, so where Paula is reading follows from the
// frame counter alone. The mixer runs from a level-1 software interrupt that the vertical blank
// requests every frame: the VBL and the render (level 2) interrupt it, it interrupts the main
// program (synth, disk). It fills the rings 40 frames ahead, two frames (454 samples) at a time;
// a song row is three such blocks, a beat twelve.
//
// It reads the song's drums, bass and pad channels itself, ahead of the replayer. Each block is:
//   pad   copied (one-beat stereo loops), or the pad's offset when there is none
//   bass  added to both sides (pre-rendered notes), or its offset
//   drums added to both sides (kick, snare), or their offset
//   echo  right only: the lead three rows later (the replayer's voice code run again from the
//         song), resampled at half rate through a volume table; the left pad carries this offset
//         instead
//   eor   the offsets add up to 128: one eor makes the bytes signed
#include "audio.h"
#include "song.h"

void st_copy(u8 *dl, u8 *dr, const u8 *sl, const u8 *sr, u16 n);
void st_fill(u8 *dl, u8 *dr, u32 cl, u32 cr, u16 n);
void st_add2(u8 *dl, u8 *dr, const u8 *s, u16 n);
void st_addc(u8 *d, u32 c, u16 n);
void st_eor(u8 *d, u16 n);
u32 st_echo2(u8 *d, u16 n, const s8 *src, u32 pos, u32 step2, const u8 *vt);
u16 prof_now(void);
extern volatile u16 frame_count;

#define LOOK (40 * ST_FRAME)
#define ECHO_FR 18
#define REP(b) ((u32)(b) * 0x01010101UL)

volatile u16 mix_under, mix_ticks, mix_last;
static u8 *rl, *rr, *vt;
static u32 w;                            // samples written since the start
static u16 blk, row, fstart;
static volatile u8 on, started;

static const u8 *pl, *pr; static u16 ppos;
static const u8 *bs; static u16 bleft;
static const u8 *ds; static u16 dleft;
static const s8 *eb; static u32 epos, estep, eend, elen; static const u8 *evt; static u8 eon;
static Voice sh; static u16 sfr, srow; static u8 stick;     // the lead again, for its echo

void mix_init(u8 *ring_l, u8 *ring_r, u8 *voltab) {
    rl = ring_l; rr = ring_r; vt = voltab;
    // echo volume table: row l (the lead's volume / 4), column: the sample as an unsigned byte
    for (u16 l = 0; l < 16; l++) {
        u16 k = (u16)mulu16(l, 650);                  // (O_ECHO - 1) / 15 / 128 in 1/65536
        for (u16 x = 0; x < 256; x++) {
            s32 v = (s8)x;
            __asm__("muls.w %1,%0" : "+d"(v) : "d"(k));
            vt[l * 256 + x] = (u8)(O_ECHO + (s16)((v + 32768) >> 16));
        }
    }
    for (u16 i = 0; i < RING; i++) rl[i] = rr[i] = 0;
    w = 0; blk = 0; row = 0; started = 0; on = 1;
    pl = 0; bleft = 0; dleft = 0; eon = 0;
    voice_reset(&sh); sfr = 0; srow = 0; stick = 0;
}

// 313 / per in 16.16: two 32/16 divides
static u32 step_of(u16 per) {
    u32 q = ST_PERIOD;
    __asm__("divu.w %1,%0" : "+d"(q) : "dm"(per));
    u32 f = q & 0xffff0000UL;
    __asm__("divu.w %1,%0" : "+d"(f) : "dm"(per));
    return (q << 16) | (f & 0xffff);
}

static void read_row(void) {
    u16 bar = row >> 4, r = row & 15;
    row++;
    if (bar >= SONG_BARS) { pl = 0; bleft = 0; dleft = 0; return; }
    const u8 *e = song_pat[song_order[C_DRUMS][bar]][r];
    if (e[0] && e[0] < 3 && drum_src[e[0] - 1]) { ds = drum_src[e[0] - 1]; dleft = e[0] == 1 ? KICK_LEN : SNARE_LEN; }
    e = song_pat[song_order[C_BASS][bar]][r];
    if (e[0] == 0xff) bleft = 0;
    else if (e[0] && e[0] <= NBASS) { bs = bass_src[e[0] - 1]; bleft = bs ? BASS_LEN : 0; }
    e = song_pat[song_order[C_PAD][bar]][r];
    if (e[0] == 0xff) pl = 0;
    else if (e[0] && e[0] <= NPAD) { pl = pad_src[e[0] - 1][0]; pr = pad_src[e[0] - 1][1]; ppos = (r & 3) * ST_ROW; }
}

// the echo: the lead voice again, ECHO_FR frames (three rows) behind this block, played by the
// replayer's own voice code from the song (so the mixer can run as far ahead as it likes)
static void read_echo(void) {
    u8 trig = 0;
    for (u16 k = 0; k < 2; k++) {                   // the block's two frames
        if ((s16)(blk * 2 + k) < ECHO_FR) continue;
        sfr++;
        sh.trig = 0;
        if (stick == 0) {
            u16 bar = srow >> 4;
            if (bar < SONG_BARS) voice_row(&sh, song_pat[song_order[C_LEAD][bar]][srow & 15]);
            else sh.vol = 0;
            srow++;
        }
        u16 per = sh.in ? voice_frame(&sh, stick, sfr) : 0;
        if (++stick >= ROW_FRAMES) stick = 0;
        trig |= sh.trig;
        if (k) {
            if (trig && sh.in) {
                const Inst *in = sh.in;
                eb = sh.start; epos = 0;
                eend = (u32)(in->data + in->lenw * 2 - sh.start) << 16;
                elen = in->looplenw > 2 ? (u32)in->looplenw * 2 << 16 : 0;
                eon = 1;
            }
            if (!sh.in || !sh.vol || !per) { eon = 0; return; }
            estep = step_of(per) << 1;                 // half rate: each value is written twice
            u16 l = sh.vol >> 2;
            evt = vt + (l > 15 ? 15 : l) * 256;
        }
    }
}

static void render(u16 o, u16 n) {
    u8 *L = rl + o, *R = rr + o;
    u32 cl = 0;
    if (pl) { st_copy(L, R, pl + ppos, pr + ppos, n); ppos += n; if (ppos >= PAD_LEN) ppos -= PAD_LEN; }
    else st_fill(L, R, REP(O_PAD + O_ECHO), REP(O_PAD), n);
    if (bleft) { st_add2(L, R, bs, n); bs += n; bleft -= n; } else cl += O_BASS;
    if (dleft) { st_add2(L, R, ds, n); ds += n; dleft -= n; } else cl += O_DRUM;
    if (cl) { st_addc(L, REP(cl), n); st_addc(R, REP(cl), n); }
    if (eon) {
        epos = st_echo2(R, n, eb, epos, estep, evt);
        while (epos >= eend) { if (elen) epos -= elen; else { eon = 0; break; } }
    } else st_addc(R, REP(O_ECHO), n);
    st_eor(L, n); st_eor(R, n);
}

volatile u16 mix_bmin[2] = { 0xffff, 0xffff };   // the cheapest block without and with the echo (debug)
static void block(void) {
    u16 t0 = prof_now();
    if (blk == (u16)(row * 3)) read_row();
    read_echo();
    u16 o = (u16)w & (RING - 1);
    if (o + ST_BLOCK <= RING) render(o, ST_BLOCK);
    else { u16 a = RING - o; render(o, a); render(0, ST_BLOCK - a); }
    w += ST_BLOCK; blk++;
    u16 d = t0 - prof_now();
    if (d < mix_bmin[eon]) mix_bmin[eon] = d;
}

void mix_service(void) {
    if (!on) return;
    u16 t0 = prof_now();
    for (;;) {
        u32 p = started ? mulu16(frame_count - fstart, ST_FRAME) : 0;
        if (w + ST_BLOCK > p + LOOK) break;
        if (w < p) { mix_under++; mix_last = frame_count; }   // Paula is already past this block
        block();
    }
    u16 d = t0 - prof_now();
    if (d > mix_ticks) mix_ticks = d;
}

void mix_start(void) {
    for (int c = 0; c < 2; c++) {
        CUSTL(AUDLC(c)) = (u32)(c ? rr : rl);
        CUST(AUDLEN(c)) = RING / 2;
        CUST(AUDPER(c)) = ST_PERIOD;
    }
    fstart = frame_count;
    started = 1;
    CUST(DMACON) = 0x8003;
}

void mix_stop(void) { on = 0; CUST(DMACON) = 0x0003; }
