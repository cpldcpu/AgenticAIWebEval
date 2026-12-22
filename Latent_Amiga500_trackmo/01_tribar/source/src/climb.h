// The climbers: 16 figures on the endless staircase, on 8 hardware sprites (each sprite shows
// several figures at different heights).
#pragma once
#include "hw.h"

void climb_frame(u16 f, u16 shown);     // f: frames since the climbing began; shown: how many
