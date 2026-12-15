// Developer: the developing engine. Five lowres planes: picture A (8 greys) on the odd planes
// 1, 3, 5 and B (4 levels) on the even planes 2, 4. B is either moving film grain or the top two
// bits of a picture (the same one shifted: out of focus; another one: double exposure).
// The 32 colours mix A and B per pair, so developing, focusing and dissolving are palette work.
#pragma once
#include "gfx.h"

#define CROWB 40                        // canvas row bytes
#define CROWS 256
typedef struct { u8 *pl[3]; } Canvas;   // 3 planes of 40 x 256 (2 spare bytes before and after)

Canvas canvas_new(void);
void canvas_clear(const Canvas *c, u8 grey);                          // fill with one grey (CPU)
void canvas_put(const Canvas *c, const u8 *src, u16 w, u16 h, u16 x, u16 y);   // 3-plane image, x multiple of 8
void canvas_put_half(const Canvas *c, const u8 *src, u16 w, u16 h, u16 x, u16 y); // 2x smaller (box filter)
// the same for a w x h crop of an image with rows of wb bytes and planes ps bytes apart (w multiple of 16)
void canvas_put_half_s(const Canvas *c, const u8 *src, u16 wb, u16 ps, u16 w, u16 h, u16 x, u16 y);

enum { B_GRAIN, B_IMAGE };
typedef struct {
    const Canvas *a; s16 ax, ay;        // picture, scroll position (ax: pixels, ay: rows)
    u8 bmode;                           // B_GRAIN or B_IMAGE
    const Canvas *b; s16 bx, by;        // for B_IMAGE: the picture whose top bits are B, and its offset
    u16 t;                              // 0..256: how much of A is visible
    u8 base;                            // 0..255: the level A develops from (paper white 255, black 0)
    u8 grain;                           // grain spread in level units (B_GRAIN), applied with weight (256 - t)
    u8 film;                            // grain left in the developed picture
    u16 wb;                             // B_IMAGE: weight of B against A, 0..256
    u16 light;                          // 0..256: overall brightness (safelight flicker, fades)
    u16 tone_r, tone_g, tone_b;         // 0..256 per gun: the toning of white
    u8 red;                             // if non-zero, grey red-1 of A shows the grease-pencil red
    u8 neg;                             // show A (and B) as a negative: light where the picture is dark
    const u8 *lv;                       // if set: the levels (0..255) of A's 8 greys
    u8 ripple;                          // 0..7 ripple amplitude (per-line BPLCON1); 0 = none
    u16 rphase;
    u8 four;                            // 4 planes: B is one grain plane (BPL2), A on BPL1, 3, 4,
                                        // and colours 16-31 are free for sprites (sprpal)
    u16 *const *spr;                    // 8 sprite pointers or 0
    const u16 *sprpal;                  // colours 16..31 in 4-plane mode
} Dev;

void dev_init(void);                    // copper lists, grain bitmap, ripple tables (precalc)
void dev_frame(const Dev *d);           // build the back list and show it next frame
u16 *dev_line_con1(void);               // after dev_frame: the new list's BPLCON1 values (stride DEV_LSTRIDE bytes; wait_blit first)
#define DEV_LSTRIDE 12
