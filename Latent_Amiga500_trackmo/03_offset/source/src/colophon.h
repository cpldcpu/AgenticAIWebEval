// The Colophon (bars 60-72) and the tail (fade to white, then black; the demo ends in a stable black screen).
#pragma once
#include "hw.h"

// mem: 2 * 80 * 224 = 35,840 bytes of chip RAM that are free from bar 48 on (0: taken from the arena); the lists come from the arena
void colophon_init(u8 *mem);
// after the fonts are loaded: font_text in chip RAM, font_bold anywhere. Clears the page (10,000 ticks of main-thread time:
// call it when the memory is free) and starts accepting frames.
void colophon_ready(const u8 *font_text, const u8 *font_bold);
extern volatile u8 colo_ready;
u8 *colophon_page(void);                        // the 640 x 224 two-plane page (plane 1 follows plane 0)
// per frame from the vertical blank, with the song frame. Call it every frame (before bar 60 it only follows the cue
// table); returns 1 from bar 60 on, when the part owns the screen.
u8 colophon_frame(u16 sf);
// Rainbow run-off (rainbow.c): the pan continues past the poster and the exit point moves up; the page follows in the same mode
#define COLO_NB 26
const u16 *colophon_bands(void);                // the paper bands' colours 0..2 (COLO_NB x 3 words), valid once colophon_ready has run
void colophon_continue(void);                   // the window is already open when the colophon takes over: no shutter
