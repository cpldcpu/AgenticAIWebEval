// The sample files: where each one is in memory, whether it has arrived, and two fix-ups made when it has.
//   - Slots and keys (read by the fused kernel a tick at a time) get SONG_SIL bytes of their layer's offset
//     behind them, so the last tick of a sound reads on into silence: the file is re-laid out in place.
//   - The sounds the mixer resamples (bass, lead tones for the echo) get padded copies, read up to a tick
//     past their end with the loop continued behind the data, instead of wrapping inside the kernel.
#include "audio.h"
#include "arena.h"

const u8 *file_base[SONG_NFILES];
volatile u8 file_loaded[SONG_NFILES];
volatile u16 file_loaded_frame[SONG_NFILES];
volatile u16 file_use_frame[SONG_NFILES];
const u8 *res_src[SONG_NSMP];
u32 smp_off[SONG_NSMP];

typedef struct { u32 size; u16 need; u8 chip; } FileInfo;
static const FileInfo finfo[SONG_NFILES] = { SONG_FILE_TABLE };
u16 file_need[SONG_NFILES];

u32 bank_size(u8 fid) { return finfo[fid].size; }
u8 bank_chip(u8 fid) { return finfo[fid].chip; }

static u8 is_padded(const Smp *s) { u8 k = s->flags & FL_KIND; return k == K_SLOT || k == K_KEYS; }

// in place, from the last sample to the first: every sample moves up by SIL bytes for each padded sample before it
static void relayout(u8 fid, u8 *base) {
    u16 before = 0;
    for (u16 i = 0; i < SONG_NSMP; i++) if (SMPS[i].file == fid && is_padded(&SMPS[i])) before++;   // total; counted down below
    for (s16 i = SONG_NSMP - 1; i >= 0; i--) {
        const Smp *s = &SMPS[i];
        if (s->file != fid) continue;
        u8 pad = is_padded(s);
        if (pad) before--;                                 // padded samples with a lower index
        u32 no = s->off + (u32)before * SONG_SIL;
        smp_off[i] = no;
        if (no != s->off) {
            u16 len = s->len;
            if (len & 1) { len--; base[no + len] = base[s->off + len]; }       // an odd length: the last byte first
            u16 *d = (u16 *)(base + no + len); const u16 *sr = (const u16 *)(base + s->off + len);
            for (u16 n = len >> 1; n; n--) *--d = *--sr;
        }
        if (pad) { u8 *f = base + no + s->len; u8 v = (u8)s->lstart; for (u16 k = 0; k < SONG_SIL; k++) f[k] = v; }
    }
}

// the padded copies of the resampled sources (bass, lead tones): one slow region, taken at start (sched.h: fixed item), bumped here
static u8 *copy_mem;
static u32 copy_used, copy_size;
u32 bank_copies_need(void) {
    u32 n = 0;
    for (u16 i = 0; i < SONG_NSMP; i++) if (SMPS[i].flags & FL_RESAMP) n += (((u32)SMPS[i].len + ((SMPS[i].flags & FL_KIND) == K_BASS ? SONG_PAD_BASS : SONG_PAD_ECHO)) + 3) & ~3UL;
    return n;
}

static void padded_copies(u8 fid) {
    for (u16 i = 0; i < SONG_NSMP; i++) {
        const Smp *s = &SMPS[i];
        if (s->file != fid || !(s->flags & FL_RESAMP)) continue;
        u16 extra = (s->flags & FL_KIND) == K_BASS ? SONG_PAD_BASS : SONG_PAD_ECHO;
        u32 need = ((u32)s->len + extra + 3) & ~3UL;
        u8 *d = 0;
        if (copy_used + need <= copy_size) { d = copy_mem + copy_used; copy_used += need; }
        const u8 *src = file_base[fid] + smp_off[i];
        if (!d) { res_src[i] = 0; continue; }
        for (u16 k = 0; k < s->len; k++) d[k] = src[k];
        u16 j = s->lstart;                                  // the loop, continued
        for (u16 k = 0; k < extra; k++) { d[s->len + k] = src[j]; if (++j >= s->lstart + s->llen) j = s->lstart; }
        res_src[i] = d;
    }
}

void bank_init(void) {
    for (u8 f = 0; f < SONG_NFILES; f++) {
        file_loaded[f] = 0; file_loaded_frame[f] = 0xffff; file_use_frame[f] = 0xffff;
        file_need[f] = finfo[f].need;
    }
    for (u16 i = 0; i < SONG_NSMP; i++) smp_off[i] = SMPS[i].off;
    copy_size = bank_copies_need(); copy_mem = arena_slow(copy_size); copy_used = 0;
    if (!copy_mem) for (;;) { }
    u8 *e = arena_slow(finfo[0].size);                      // the embedded sounds: a copy with the silence behind each
    if (!e) for (;;) { }
    for (u16 i = 0; i < SONG_EMB_RAW; i++) e[i] = emb_snd[i];
    bank_set(0, e);
}

void bank_set(u8 fid, const u8 *base) {
    relayout(fid, (u8 *)base);
    file_base[fid] = base;
    padded_copies(fid);
    file_loaded_frame[fid] = song_on ? song_frame : 0;
    file_loaded[fid] = 1;
}
