// Vector movies (proto/scene.py): per frame the boundary segments of the visible picture. One movie
// plays at a time; show.c draws the decoded frame.
#pragma once
#include "hw.h"

#define MAXPT 160
#define MAXSEG 255
#define MAXBAND 12

typedef struct {
    s16 pt[2 * MAXPT];                  // x, y (screen rows, margin included)
    u8 seg[3 * MAXSEG];                 // a, b, planes
    u16 npt, nseg;
    u16 nband;                          // the rows to fill, in bands
    u16 band[MAXBAND][4];               // w0, w1 (words), y0, y1 (rows)
    u16 ramp[3];                        // 8.8 ramp index at the top of each axis colour
    u16 ver;                            // changes whenever the picture does
} Pic;
extern Pic pic;

void movie_start(const u8 *data);       // 0: no movie (an empty picture)
void movie_seek(u16 frame);             // decode up to this frame (forward only; back: from the start)
u16 movie_frames(void);
