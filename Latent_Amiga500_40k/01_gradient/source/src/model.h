#pragma once
#include "hw.h"

#define MW 40
#define MH 32
#define MR 10

extern s16 mU[MW][MR], mV[MH][MR];
extern u16 m_epoch, m_pix;
extern u32 m_steps;
extern u8 m_lastx, m_lasty;      // pixel of the last training step
extern s16 m_loss;                 // running MSE, Q12

void model_init(void);
void model_train(u16 steps);
s16 model_eval(u16 x, u16 y);      // Q12, -1..1
void model_row(u16 y, u8 *dst);    // heat palette indices
