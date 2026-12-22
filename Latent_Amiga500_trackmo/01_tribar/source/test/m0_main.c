// Tribar, M0 test: the trackmo loader. Part 1 is a copper gradient that fills with load
// progress while main() reads three files; part 2 shows the loaded picture, with a border
// line below it that is green when every file's byte sum matches and red when one does not.
// Replaced by the demo in M1.
#include "hw.h"
#include "loader.h"
#include "files.h"

volatile u16 frame_count;
// debug block: [2] stage, [3] sectors of the current file, [4] retries, [5] bad files (bits),
// [6..8] frames each load took, [15] frame counter
volatile u16 dbg[16] = { 0x4442, 0x4721 };

#define CMOVE(p, r, v) do { *p++ = (r); *p++ = (v); } while (0)
#define CWAIT(p, y) do { *p++ = (u16)((((y) & 0xff) << 8) | 0x07); *p++ = 0xfffe; } while (0)
#define CEND(p) do { *p++ = 0xffff; *p++ = 0xfffe; } while (0)

static u16 *cop1, *cop2, *grad;          // grad: the 256 COLOR0 values in cop1
static u8 *pic, *big, *text;
static volatile u8 show_pic;

void vbl_interrupt(void) {
    frame_count++;
    dbg[3] = load_sectors; dbg[4] = load_retries; dbg[15] = frame_count;
    if (show_pic) return;
    u16 fill = load_total ? (u16)((mulu16(load_sectors, 256)) / load_total) : 0;
    u16 *g = grad;
    for (u16 y = 0; y < 256; y++, g += 4) {
        if (y == 0x100 - 0x2c) g += 2;          // the PAL wait sits before this line
        u16 v = (y >> 4) & 15;
        *g = y < fill ? (u16)(0x0f0 | (v << 8)) : (u16)(((v >> 1) << 4) | v);
    }
}

static u32 bytesum(const u8 *p, u32 n) { u32 s = 0; while (n--) s += *p++; return s; }

int main(void) {
    cop1 = sys_alloc(4 * (256 * 2 + 8), MEMF_CHIP | MEMF_CLEAR);
    cop2 = sys_alloc(4 * 64, MEMF_CHIP | MEMF_CLEAR);
    void *tbuf = sys_alloc(LOAD_TRACKBUF, MEMF_CHIP);
    void *stage = sys_alloc(load_staging_size(), 0);
    pic = sys_alloc(FILE_TEST_PIC_SIZE, MEMF_CHIP);
    big = sys_alloc(FILE_TEST_BIG_SIZE, 0);
    text = sys_alloc(FILE_TEST_TEXT_SIZE, MEMF_CHIP);
    if (!cop1 || !cop2 || !tbuf || !stage || !pic || !big || !text) { for (;;) CUST(COLOR(0)) = 0xf0f; }

    u16 *q = cop1;
    CMOVE(q, BPLCON0, 0x0200);
    for (u16 y = 0; y < 256; y++) {
        if (0x2c + y == 256) { *q++ = 0xffdf; *q++ = 0xfffe; }
        CWAIT(q, 0x2c + y);
        *q++ = COLOR(0);
        if (y == 0) grad = q;
        *q++ = 0;
    }
    CWAIT(q, 0x2c);
    CMOVE(q, COLOR(0), 0);
    CEND(q);
    sys_take();
    CUSTL(COP1LC) = (u32)cop1; CUST(COPJMP1) = 0;
    CUST(DMACON) = 0x8280;                     // master, copper

    load_init(tbuf, stage);
    static const u16 ids[3] = { FILE_TEST_PIC, FILE_TEST_BIG, FILE_TEST_TEXT };
    u8 *dst[3] = { pic, big, text };
    static const u32 sums[3] = { FILE_TEST_PIC_SUM, FILE_TEST_BIG_SUM, FILE_TEST_TEXT_SUM };
    static const u32 sizes[3] = { FILE_TEST_PIC_SIZE, FILE_TEST_BIG_SIZE, FILE_TEST_TEXT_SIZE };
    u16 bad = 0;
    for (u16 i = 0; i < 3; i++) {
        dbg[2] = 1 + i;
        u16 f0 = frame_count;
        load_file(ids[i], dst[i]);
        dbg[6 + i] = frame_count - f0;
        if (bytesum(dst[i], sizes[i]) != sums[i]) bad |= 1 << i;
    }
    load_motor_off();
    dbg[5] = bad;
    dbg[2] = 9;

    q = cop2;
    for (u16 p = 0; p < 4; p++) {
        u32 a = (u32)(pic + 32 + mulu16(p, 10240));
        CMOVE(q, BPLPT(p), (u16)(a >> 16)); CMOVE(q, BPLPT(p) + 2, (u16)a);
    }
    CMOVE(q, DIWSTRT, 0x2c81); CMOVE(q, DIWSTOP, 0x2cc1);
    CMOVE(q, DDFSTRT, 0x0038); CMOVE(q, DDFSTOP, 0x00d0);
    CMOVE(q, BPL1MOD, 0); CMOVE(q, BPL2MOD, 0); CMOVE(q, BPLCON1, 0); CMOVE(q, BPLCON2, 0);
    for (u16 c = 0; c < 16; c++) CMOVE(q, COLOR(c), ((u16 *)pic)[c]);
    CMOVE(q, BPLCON0, 0x4200);
    *q++ = 0xffdf; *q++ = 0xfffe;
    CWAIT(q, 0x2c);
    CMOVE(q, COLOR(0), bad ? 0xf00 : 0x0f0);
    CEND(q);
    show_pic = 1;
    CUSTL(COP1LC) = (u32)cop2;
    CUST(DMACON) = 0x8380;                     // + bitplanes
    for (;;) { }
}
