// The display: two screens of two interleaved planes (the movies), a text plane, 8 sprite lists
// per screen, and a copper list per screen that shades the three face colours down the screen,
// fades everything, and can turn the lower part into a rippling mirror.
#pragma once
#include "hw.h"
u16 prof_now(void);                     // CIA-B timer A (counts down, 1.41 us)
extern u16 prof[5];                     // show_draw: start, lines done, fill started; show_end: start, end

#define MARG 24                         // rows above and below the visible screen
#define PH (256 + 2 * MARG)
#define SPRW (16 * 34 + 2)              // words per sprite list: 16 sprites of 16 rows, the end

extern u8 fade;                         // pictures: 0 full .. 16 black
extern u8 text_fade;                    // the text plane, the same
extern u16 mirror;                      // 0: none, else the display row the floor reflects at
extern u8 *text_plane;                  // 256 rows of 80 bytes (the first 40 shown)

u32 show_chip_size(void);
void show_init(u8 *chip, u16 *slow);    // slow: SHOW_SLOW bytes, any memory
#define SHOW_SLOW (17 * 256 * 2)
u16 *show_copper(void);                 // the list rendered last time: show it this frame
u16 *show_sprites(u16 channel);         // the sprite list being built for the next frame
void show_begin(void);                  // before decoding: start clearing the screen to be drawn
void show_copper_build(u16 t);           // the copper list of the frame (after decoding)
void show_draw(void);                   // draw the movie picture if this screen lacks it
void show_end(void);                    // wait for the blitter, swap screens
