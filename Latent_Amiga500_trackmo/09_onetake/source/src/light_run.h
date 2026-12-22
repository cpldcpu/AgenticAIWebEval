// The lit rooms. The picture never changes: each band of 8 lines has 28 surface patches, and each step of the light (every
// 4th field) says how bright each patch is. Main unpacks every 8th field; the ones between are averages.
#define RINGN 64
typedef struct { u16 w; u8 lev[WIN * 28]; } Step;
typedef struct { Step *ring; const u8 *src, *volatile seen; u16 steps, r, base; volatile u16 made; u8 state[STATE]; } Lit;    // made: steps of 4 fields that are ready
static Lit lit[2];
static u8 scrap[WIN * 28];
static s16 lined, line1; static u16 *band0, *banded;    // the raster lines of the list, and what the next field wants

static void one_step(Lit *l) {
    u16 r = l->r, w = *(const u16 *)l->src;
    Step *a = &l->ring[(r * 2 - 1) & (RINGN - 1)], *b = &l->ring[(r * 2) & (RINGN - 1)];
    l->src = light_step(l->src + 2, l->state + mulu16(w, 28), r ? a->lev : scrap, b->lev, huff);
    if (r) a->w = w;
    b->w = w; l->r = r + 1; l->made = r * 2 + 1;
}
static void lit_open(Lit *l, const u8 *data, u16 base) {
    l->made = 0; l->r = 0; l->base = base; l->steps = *(const u16 *)data; l->src = data + 2;
    for (u16 i = 0; i < STATE; i++) l->state[i] = 0;
}
static void feed(void) {                        // keep both rings full
    for (u16 i = 0; i < 2; i++) {
        Lit *l = &lit[i];
        while (l->r < l->steps) {
            u16 t = clock50, at = running == 2 && t > l->base ? (t - l->base) >> 2 : 0;
            if (l->made + 3 > at + RINGN || l->src + 1500 > l->seen) break;
            one_step(l);
        }
    }
}
#define BANDS 76
static void lit_lists(void) {                   // one list for the whole height of a wall; a field enters it at its first band
    u16 *c = cop; lined = line1 = -1;
    for (u16 n = 0; n < BANDS; n++) for (u16 l = 0; l < 8; l++) {
        *c++ = 0x20df; *c++ = 0xfffe;
        if (l < 7) for (u16 k = 0; k < 4; k++) { *c++ = COLOR(patch[l * 4 + k]); *c++ = 0; }
    }
    *c++ = 0xffff; *c++ = 0xfffe;
}
// first thing in a field, before the beam gets there
static inline void lit_scroll(void) { if (line1 != lined || band0 != banded) { lined = line1; banded = band0; relines(band0, lined); } }
static void lit_scene(Lit *l, u16 f, const u8 *pic, const u16 *cam, u16 h, const u16 *ramp) {
    u16 y = 0, b0;
    if (cam) { u16 i = f >> 2, r = f & 3; y = (mulu16(cam[i], 4 - r) + mulu16(cam[i + 1], r) + 2) >> 2; if (y > h - 256) y = h - 256; }
    b0 = (y + 2) >> 3;
    band0 = cop + mulu16(b0, 72);
    line1 = 43 + ((s16)b0 - 1) * 8 - y;
    // even patches change in even fields, the others half a step later
    for (u16 odd = f & 1, n = f ? 1 : 2; n--; odd ^= 1) {
        u16 g = (f + odd) >> 1, a0 = g >> 1, a1 = (g + 1) >> 1;
        if (a1 >= l->made) { if (l->made) dbg[105]++; break; }              // the light was late
        const Step *s0 = &l->ring[a0 & (RINGN - 1)], *s1 = &l->ring[a1 & (RINGN - 1)];
        if (b0 < s0->w || b0 < s1->w || b0 + 34 > s0->w + WIN || b0 + 34 > s1->w + WIN) dbg[109]++;
        relight(band0, s0->lev + mulu16(b0 - s0->w, 28), s1->lev + mulu16(b0 - s1->w, 28), ramp, odd);
        u16 lead = l->made - a1; if (l->r < l->steps && lead < dbg[108]) dbg[108] = lead;
    }
    const u8 *a = pic + mulu16(y, 240);
    for (u16 i = 0; i < 6; i++, a += 40) ptr(BPLPT(i), a);
    put(DIWSTRT, 0x2c81); put(DIWSTOP, 0x2cc1); put(DDFSTRT, 0x38); put(DDFSTOP, 0xd0); put(BPL1MOD, 200); put(BPL2MOD, 200); put(COLOR(0), 0); put(BPLCON0, 0x6200);
    body(band0);
}
