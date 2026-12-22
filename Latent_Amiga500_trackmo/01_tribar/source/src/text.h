// The text plane: 8x16 characters (a 5x7 font, bold, rows doubled), 40 columns, typed one
// character a frame. Lines are queued and typed in order.
#pragma once
#include "hw.h"

void text_line(u16 y, const char *s);   // queue a line, centred, top at display row y
void text_clear(u16 y, u16 h);          // clear rows y..y+h-1 now (and drop queued lines)
void text_tick(void);                   // once a frame: type the next character
