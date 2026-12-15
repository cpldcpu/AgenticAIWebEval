// Graphics primitives, Chip arena allocator, Copper builders, Blitter helpers, 8x8 font.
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
    for (u16 i = 0; i < count; i++) {
        CMOVE(p, COLOR(start_reg + i), pal[i]);
    }
    *pp = p;
}

void cop_palette_fade(u16 **pp, const u16 *pal, u16 count, u16 fade16, u16 fade_col, u16 start_reg) {
    u16 *p = *pp;
    for (u16 i = 0; i < count; i++) {
        CMOVE(p, COLOR(start_reg + i), col_lerp(fade_col, pal[i], fade16));
    }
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

void unpack_planar(u8 **planes, u8 nplanes, const u8 *src, u32 plane_bytes) {
    for (u8 p = 0; p < nplanes; p++) {
        u8 *dst = planes[p];
        const u8 *s = src + (u32)p * plane_bytes;
        for (u32 i = 0; i < plane_bytes; i++) dst[i] = s[i];
    }
}

void unpack_nibble_to_planar(u8 **planes, u8 nplanes, const u8 *src, u16 w, u16 h) {
    u16 bytes_row = (u16)(w >> 3);
    u32 total_bytes = (u32)bytes_row * h;
    for (u32 bi = 0; bi < total_bytes; bi++) {
        u8 p0 = 0, p1 = 0, p2 = 0, p3 = 0;
        const u8 *s = src + (bi << 2);
        for (u8 pair = 0; pair < 4; pair++) {
            u8 b = s[pair];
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

extern void dsp_unpack_chunky6(u8 **planes, const u8 *src, u32 plane_bytes);

void unpack_chunky_to_planar(u8 **planes, u8 nplanes, const u8 *src, u16 w, u16 h) {
    u32 total_bytes = (u32)(w >> 3) * h;
    if (nplanes == 6) {
        dsp_unpack_chunky6(planes, src, total_bytes);
        return;
    }
    for (u32 bi = 0; bi < total_bytes; bi++) {
        const u8 *s = src + (bi << 3);
        for (u8 p = 0; p < nplanes; p++) {
            u8 b = 0;
            for (u8 k = 0; k < 8; k++) {
                b = (u8)((b << 1) | ((s[k] >> p) & 1));
            }
            planes[p][bi] = b;
        }
    }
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

void unpack_rle_chunky_to_planar(u8 **planes, u8 nplanes, const u8 *src, u16 w, u16 h) {
    u16 bpl = (u16)(w >> 3);
    RleStream rs = { src, 0, 0, 0 };
    u8 line[320];
    for (u16 y = 0; y < h; y++) {
        for (u16 x = 0; x < w; x++) line[x] = rle_next(&rs);
        u32 off = (u32)mulu16(y, bpl);
        u8 *row_ptrs[6];
        for (u8 p = 0; p < nplanes; p++) row_ptrs[p] = planes[p] + off;
        if (nplanes == 6) {
            dsp_unpack_chunky6(row_ptrs, line, bpl);
        } else {
            for (u16 bi = 0; bi < bpl; bi++) {
                const u8 *s = line + (bi << 3);
                for (u8 p = 0; p < nplanes; p++) {
                    u8 b = 0;
                    for (u8 k = 0; k < 8; k++) b = (u8)((b << 1) | ((s[k] >> p) & 1));
                    row_ptrs[p][bi] = b;
                }
            }
        }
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

void blit_line_init(void *plane, u16 stride_bytes) {
    (void)plane;
    wait_blit();
    CUST(BLTAFWM) = 0xffff;
    CUST(BLTALWM) = 0xffff;
    CUST(BLTADAT) = 0x8000;
    CUST(BLTBDAT) = 0xffff;
    CUST(BLTCMOD) = stride_bytes;
    CUST(BLTDMOD) = stride_bytes;
}

// Exact scanline XOR edge plotter for Blitter area fill.
// Skips horizontal edges (y0 == y1) and plots y = y0 .. y1 - 1 (exact parity, zero leaks).
void blit_line_edge(s16 x0, s16 y0, s16 x1, s16 y1, void *plane, u16 stride_bytes) {
    if (y0 == y1) return;
    if (y0 > y1) {
        s16 t = x0; x0 = x1; x1 = t;
        t = y0; y0 = y1; y1 = t;
    }
    s16 dy = (s16)(y1 - y0);
    s32 dx = (s32)(x1 - x0) << 16;
    s32 step = dx / dy;
    s32 xf = ((s32)x0 << 16) + 0x8000L;
    u8 *row = (u8 *)plane + (u32)mulu16((u16)y0, stride_bytes);
    for (s16 y = 0; y < dy; y++) {
        s16 x = (s16)(xf >> 16);
        row[x >> 3] ^= (u8)(0x80 >> (x & 7));
        row += stride_bytes;
        xf += step;
    }
}

void blit_area_fill(void *plane, u16 words_w, u16 lines) {
    u32 end = (u32)plane + (u32)mulu16(words_w * 2, lines) - 2;
    wait_blit();
    CUST(BLTCON0) = 0x09f0;
    CUST(BLTCON1) = 0x000a; // DESC (bit1) + IFE (bit3 = inclusive fill? Wait: bit3=IFE inclusive, bit4=EFE exclusive!)
    // Actually bit 3 (0x08) is IFE (inclusive fill), bit 4 (0x10) is EFE (exclusive fill), bit 1 (0x02) is DESC.
    // Inclusive fill keeps the left edge pixel so 1-pixel borders are preserved cleanly.
    CUST(BLTAFWM) = 0xffff;
    CUST(BLTALWM) = 0xffff;
    CUST(BLTAMOD) = 0;
    CUST(BLTDMOD) = 0;
    CUSTL(BLTAPT) = end;
    CUSTL(BLTDPT) = end;
    CUST(BLTSIZE) = (u16)((lines << 6) | (words_w & 63));
}

// Compact 8x8 bitmap font (ASCII 32..95: space, punctuation, 0-9, :, /, -, +, A-Z)
// 1 byte per row, 7 rows per glyph (row 7 is 0), stored cleanly for A-Z, 0-9, basic symbols.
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
    {0x7c,0x66,0x66,0x7c,0x66,0x66,0x7c}, // 'B'
    {0x3c,0x66,0x60,0x60,0x60,0x66,0x3c}, // 'C'
    {0x78,0x6c,0x66,0x66,0x66,0x6c,0x78}, // 'D'
    {0x7e,0x60,0x60,0x78,0x60,0x60,0x7e}, // 'E'
    {0x7e,0x60,0x60,0x78,0x60,0x60,0x60}, // 'F'
    {0x3c,0x66,0x60,0x6e,0x66,0x66,0x3e}, // 'G'
    {0x66,0x66,0x66,0x7e,0x66,0x66,0x66}, // 'H'
    {0x3c,0x18,0x18,0x18,0x18,0x18,0x3c}, // 'I'
    {0x1e,0x0c,0x0c,0x0c,0x6c,0x6c,0x38}, // 'J'
    {0x66,0x6c,0x78,0x70,0x78,0x6c,0x66}, // 'K'
    {0x60,0x60,0x60,0x60,0x60,0x60,0x7e}, // 'L'
    {0x63,0x77,0x7f,0x6b,0x63,0x63,0x63}, // 'M'
    {0x66,0x76,0x7e,0x7e,0x6e,0x66,0x66}, // 'N'
    {0x3c,0x66,0x66,0x66,0x66,0x66,0x3c}, // 'O'
    {0x7c,0x66,0x66,0x7c,0x60,0x60,0x60}, // 'P'
    {0x3c,0x66,0x66,0x66,0x6a,0x6c,0x36}, // 'Q'
    {0x7c,0x66,0x66,0x7c,0x6c,0x66,0x66}, // 'R'
    {0x3c,0x66,0x60,0x3c,0x06,0x66,0x3c}, // 'S'
    {0x7e,0x18,0x18,0x18,0x18,0x18,0x18}, // 'T'
    {0x66,0x66,0x66,0x66,0x66,0x66,0x3c}, // 'U'
    {0x66,0x66,0x66,0x66,0x66,0x3c,0x18}, // 'V'
    {0x63,0x63,0x63,0x6b,0x7f,0x77,0x63}, // 'W'
    {0x66,0x66,0x3c,0x18,0x3c,0x66,0x66}, // 'X'
    {0x66,0x66,0x66,0x3c,0x18,0x18,0x18}, // 'Y'
    {0x7e,0x06,0x0c,0x18,0x30,0x60,0x7e}, // 'Z'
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
    u8 gi = glyph_idx(c);
    const u8 *g = font8_rows[gi];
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
    u16 x = (u16)((SCREEN_W - (len << 3)) >> 1);
    font_draw(plane, stride, x, y, s);
}
