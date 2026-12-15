// Graphics primitives, fragmentation-proof Chip allocator, Copper & Blitter helpers, 8x8 font.
#include "gfx.h"

#define MAX_ALLOCS 32
static void *perm_ptrs[MAX_ALLOCS];
static u32   perm_sizes[MAX_ALLOCS];
static u8    nperm;

static void *part_ptrs[MAX_ALLOCS];
static u32   part_sizes[MAX_ALLOCS];
static u8    npart;

void *chip_alloc_perm(u32 size) {
    if (nperm >= MAX_ALLOCS) return 0;
    size = (size + 3UL) & ~3UL;
    void *p = sys_alloc(size, MEMF_CHIP | MEMF_CLEAR);
    if (!p) return 0;
    perm_ptrs[nperm] = p;
    perm_sizes[nperm] = size;
    nperm++;
    return p;
}

void chip_reset_part(void) {
    while (npart > 0) {
        npart--;
        sys_free(part_ptrs[npart], part_sizes[npart]);
    }
}

void *chip_alloc_part(u32 size) {
    if (npart >= MAX_ALLOCS) return 0;
    size = (size + 3UL) & ~3UL;
    void *p = sys_alloc(size, MEMF_CHIP | MEMF_CLEAR);
    if (!p) return 0;
    part_ptrs[npart] = p;
    part_sizes[npart] = size;
    npart++;
    return p;
}

void chip_free_all(void) {
    chip_reset_part();
    while (nperm > 0) {
        nperm--;
        sys_free(perm_ptrs[nperm], perm_sizes[nperm]);
    }
}

u16 col_lerp(u16 c0, u16 c1, u16 t16) {
    if (t16 >= 16) return c1;
    if (t16 == 0) return c0;
    u16 inv = (u16)(16 - t16);
    u16 r = (u16)((((c0 >> 8) & 15) * inv + ((c1 >> 8) & 15) * t16 + 8) >> 4);
    u16 g = (u16)((((c0 >> 4) & 15) * inv + ((c1 >> 4) & 15) * t16 + 8) >> 4);
    u16 b = (u16)((((c0) & 15) * inv + ((c1) & 15) * t16 + 8) >> 4);
    return (u16)((r << 8) | (g << 4) | b);
}

void cop_palette(u16 **pp, const u16 *pal, u16 count, u16 start_reg) {
    u16 *p = *pp;
    for (u16 i = 0; i < count; i++) CMOVE(p, COLOR(start_reg + i), pal[i]);
    *pp = p;
}

void cop_palette_fade(u16 **pp, const u16 *pal, u16 count, u16 fade16, u16 fade_col, u16 start_reg) {
    u16 *p = *pp;
    for (u16 i = 0; i < count; i++) CMOVE(p, COLOR(start_reg + i), col_lerp(fade_col, pal[i], fade16));
    *pp = p;
}

u16 *cop_std_header(u16 *p, u16 bplcon0, u8 nplanes, u8 **planes, u16 bplmod,
                    u16 diwstrt, u16 diwstop, u16 ddfstrt, u16 ddfstop) {
    CMOVE(p, DIWSTRT, diwstrt);
    CMOVE(p, DIWSTOP, diwstop);
    CMOVE(p, DDFSTRT, ddfstrt);
    CMOVE(p, DDFSTOP, ddfstop);
    CMOVE(p, BPLCON0, bplcon0);
    CMOVE(p, BPLCON1, 0x0000);
    CMOVE(p, BPLCON2, 0x0024);
    CMOVE(p, BPL1MOD, bplmod);
    CMOVE(p, BPL2MOD, bplmod);
    for (u8 i = 0; i < nplanes; i++) {
        u32 addr = (u32)planes[i];
        CMOVE(p, BPLPT(i), (u16)(addr >> 16));
        CMOVE(p, BPLPT(i) + 2, (u16)(addr & 0xffff));
    }
    return p;
}

void cop_set_sprites_null(u16 **pp, u32 *null_spr) {
    u16 *p = *pp;
    u32 addr = (u32)null_spr;
    for (u16 i = 0; i < 8; i++) {
        CMOVE(p, SPRPT(i), (u16)(addr >> 16));
        CMOVE(p, SPRPT(i) + 2, (u16)(addr & 0xffff));
    }
    *pp = p;
}

void cop_show(u16 *cop) {
    CUSTL(COP1LC) = (u32)cop;
    CUST(COPJMP1) = 0;
}

void cop_swap(u16 *cop) {
    CUSTL(COP1LC) = (u32)cop;
}

typedef struct {
    const u8 *p;
    u16 rem;
    u8 rep;
    u8 val;
} RleStream;

static inline u8 rle_next(RleStream *rs) {
    if (rs->rem == 0) {
        u8 c = *rs->p++;
        if (c < 128) {
            rs->rem = (u16)(c + 1);
            rs->rep = 0;
        } else {
            rs->rem = (u16)(257 - c);
            rs->rep = 1;
            rs->val = *rs->p++;
        }
    }
    rs->rem--;
    return rs->rep ? rs->val : *rs->p++;
}

void unpack_rle_nibble_to_planar(u8 **planes, u8 nplanes, const u8 *src, u16 w, u16 h) {
    u32 total_bytes = (u32)(w >> 3) * h;
    RleStream rs = { src, 0, 0, 0 };
    for (u32 bi = 0; bi < total_bytes; bi++) {
        u8 p0 = 0, p1 = 0, p2 = 0, p3 = 0;
        for (u8 pair = 0; pair < 4; pair++) {
            u8 b = rle_next(&rs);
            u8 hi = (u8)(b >> 4);
            u8 lo = (u8)(b & 15);
            p0 = (u8)((p0 << 2) | ((hi & 1) << 1) | (lo & 1));
            p1 = (u8)((p1 << 2) | (((hi >> 1) & 1) << 1) | ((lo >> 1) & 1));
            p2 = (u8)((p2 << 2) | (((hi >> 2) & 1) << 1) | ((lo >> 2) & 1));
            p3 = (u8)((p3 << 2) | (((hi >> 3) & 1) << 1) | ((lo >> 3) & 1));
        }
        planes[0][bi] = p0;
        if (nplanes > 1) planes[1][bi] = p1;
        if (nplanes > 2) planes[2][bi] = p2;
        if (nplanes > 3) planes[3][bi] = p3;
    }
}

void blit_clear(void *dst, u16 words_w, u16 lines) {
    wait_blit();
    CUST(BLTCON0) = 0x0100;
    CUST(BLTCON1) = 0x0000;
    CUST(BLTDMOD) = 0;
    CUSTL(BLTDPT) = (u32)dst;
    CUST(BLTSIZE) = (u16)((lines << 6) | (words_w & 63));
}

void blit_copy(void *dst, u16 dst_mod, const void *src, u16 src_mod, u16 words_w, u16 lines) {
    wait_blit();
    CUST(BLTCON0) = 0x09f0;
    CUST(BLTCON1) = 0x0000;
    CUST(BLTAFWM) = 0xffff;
    CUST(BLTALWM) = 0xffff;
    CUST(BLTAMOD) = src_mod;
    CUST(BLTDMOD) = dst_mod;
    CUSTL(BLTAPT) = (u32)src;
    CUSTL(BLTDPT) = (u32)dst;
    CUST(BLTSIZE) = (u16)((lines << 6) | (words_w & 63));
}

// Blits a 32 px wide (4 B/plane/row interleaved 3-bpl) BOB + mask with cookie-cut D = AB + ~AC
void blit_bob3(u8 **dst_planes, u16 dst_stride, const u8 *bob_interleaved,
               const u8 *mask_interleaved, u16 bob_h, s16 x, s16 y) {
    if (x < 0 || x > SCREEN_W - 32 || y < 0) return;
    u16 shift = (u16)(x & 15);
    u32 byte_off = (u32)mulu16((u16)y, dst_stride) + (u32)((x >> 4) << 1);
    u16 bc0 = (u16)(0x0fca | (shift << 12));
    u16 bc1 = (u16)(shift << 12);
    u16 dst_mod = (u16)(dst_stride - 6);
    u16 bsize = (u16)((bob_h << 6) | 3);

    for (u8 p = 0; p < 3; p++) {
        const u8 *src = bob_interleaved + (u32)p * 4;
        const u8 *msk = mask_interleaved + (u32)p * 4;
        u8 *dst = dst_planes[p] + byte_off;
        wait_blit();
        CUST(BLTCON0) = bc0;
        CUST(BLTCON1) = bc1;
        CUST(BLTAFWM) = 0xffff;
        CUST(BLTALWM) = 0x0000;
        CUST(BLTAMOD) = 6; // 12 B interleaved stride - 6 B (3 words fetched)
        CUST(BLTBMOD) = 6;
        CUST(BLTCMOD) = dst_mod;
        CUST(BLTDMOD) = dst_mod;
        CUSTL(BLTAPT) = (u32)msk;
        CUSTL(BLTBPT) = (u32)src;
        CUSTL(BLTCPT) = (u32)dst;
        CUSTL(BLTDPT) = (u32)dst;
        CUST(BLTSIZE) = bsize;
    }
}

static const u8 font8_rows[][7] = {
    {0x00,0x00,0x00,0x00,0x00,0x00,0x00}, // ' ' (0)
    {0x18,0x18,0x18,0x18,0x00,0x18,0x18}, // '!' (1)
    {0x00,0x00,0x00,0x7e,0x00,0x00,0x00}, // '-' (2)
    {0x00,0x00,0x00,0x00,0x00,0x18,0x18}, // '.' (3)
    {0x06,0x0c,0x18,0x30,0x60,0xc0,0x80}, // '/' (4)
    {0x3c,0x66,0x6e,0x76,0x66,0x66,0x3c}, // '0' (5)
    {0x18,0x38,0x18,0x18,0x18,0x18,0x7e}, // '1' (6)
    {0x3c,0x66,0x06,0x1c,0x30,0x60,0x7e}, // '2' (7)
    {0x3c,0x66,0x06,0x1c,0x06,0x66,0x3c}, // '3' (8)
    {0x0c,0x1c,0x3c,0x6c,0x7e,0x0c,0x0c}, // '4' (9)
    {0x7e,0x60,0x7c,0x06,0x06,0x66,0x3c}, // '5' (10)
    {0x3c,0x60,0x7c,0x66,0x66,0x66,0x3c}, // '6' (11)
    {0x7e,0x06,0x0c,0x18,0x30,0x30,0x30}, // '7' (12)
    {0x3c,0x66,0x66,0x3c,0x66,0x66,0x3c}, // '8' (13)
    {0x3c,0x66,0x66,0x3e,0x06,0x0c,0x38}, // '9' (14)
    {0x00,0x18,0x18,0x00,0x18,0x18,0x00}, // ':' (15)
    {0x00,0x18,0x18,0x7e,0x18,0x18,0x00}, // '+' (16)
    {0x18,0x3c,0x66,0x66,0x7e,0x66,0x66}, // 'A' (17)
    {0x7c,0x66,0x66,0x7c,0x66,0x66,0x7c}, // 'B' (18)
    {0x3c,0x66,0x60,0x60,0x60,0x66,0x3c}, // 'C' (19)
    {0x78,0x6c,0x66,0x66,0x66,0x6c,0x78}, // 'D' (20)
    {0x7e,0x60,0x60,0x78,0x60,0x60,0x7e}, // 'E' (21)
    {0x7e,0x60,0x60,0x78,0x60,0x60,0x60}, // 'F' (22)
    {0x3c,0x66,0x60,0x6e,0x66,0x66,0x3e}, // 'G' (23)
    {0x66,0x66,0x66,0x7e,0x66,0x66,0x66}, // 'H' (24)
    {0x3c,0x18,0x18,0x18,0x18,0x18,0x3c}, // 'I' (25)
    {0x1e,0x0c,0x0c,0x0c,0x6c,0x6c,0x38}, // 'J' (26)
    {0x66,0x6c,0x78,0x70,0x78,0x6c,0x66}, // 'K' (27)
    {0x60,0x60,0x60,0x60,0x60,0x60,0x7e}, // 'L' (28)
    {0x63,0x77,0x7f,0x6b,0x63,0x63,0x63}, // 'M' (29)
    {0x66,0x76,0x7e,0x7e,0x6e,0x66,0x66}, // 'N' (30)
    {0x3c,0x66,0x66,0x66,0x66,0x66,0x3c}, // 'O' (31)
    {0x7c,0x66,0x66,0x7c,0x60,0x60,0x60}, // 'P' (32)
    {0x3c,0x66,0x66,0x66,0x6a,0x6c,0x36}, // 'Q' (33)
    {0x7c,0x66,0x66,0x7c,0x6c,0x66,0x66}, // 'R' (34)
    {0x3c,0x66,0x60,0x3c,0x06,0x66,0x3c}, // 'S' (35)
    {0x7e,0x18,0x18,0x18,0x18,0x18,0x18}, // 'T' (36)
    {0x66,0x66,0x66,0x66,0x66,0x66,0x3c}, // 'U' (37)
    {0x66,0x66,0x66,0x66,0x66,0x3c,0x18}, // 'V' (38)
    {0x63,0x63,0x63,0x6b,0x7f,0x77,0x63}, // 'W' (39)
    {0x66,0x66,0x3c,0x18,0x3c,0x66,0x66}, // 'X' (40)
    {0x66,0x66,0x66,0x3c,0x18,0x18,0x18}, // 'Y' (41)
    {0x7e,0x06,0x0c,0x18,0x30,0x60,0x7e}, // 'Z' (42)
};

static u8 glyph_idx(char c) {
    if (c >= 'a' && c <= 'z') c = (char)(c - 'a' + 'A');
    if (c >= 'A' && c <= 'Z') return (u8)(17 + (c - 'A'));
    if (c >= '0' && c <= '9') return (u8)(5 + (c - '0'));
    if (c == '!') return 1;
    if (c == '-') return 2;
    if (c == '.') return 3;
    if (c == '/') return 4;
    if (c == ':') return 15;
    if (c == '+') return 16;
    return 0;
}

void font_char(u8 *plane, u16 stride, u16 x, u16 y, char c) {
    const u8 *g = font8_rows[glyph_idx(c)];
    u16 byte_x = (u16)(x >> 3);
    u8 shift = (u8)(x & 7);
    u8 *dst = plane + (u32)mulu16(y, stride) + byte_x;
    for (u8 r = 0; r < 7; r++) {
        u8 bits = g[r];
        if (shift == 0) {
            dst[0] = bits;
        } else {
            dst[0] |= (u8)(bits >> shift);
            dst[1] |= (u8)(bits << (8 - shift));
        }
        dst += stride;
    }
}

void font_draw(u8 *plane, u16 stride, u16 x, u16 y, const char *s) {
    while (*s) {
        font_char(plane, stride, x, y, *s++);
        x += 8;
    }
}

void font_center(u8 *plane, u16 stride, u16 y, const char *s) {
    u16 len = 0;
    const char *p = s;
    while (*p++) len++;
    font_draw(plane, stride, (u16)((SCREEN_W - (len << 3)) >> 1), y, s);
}
