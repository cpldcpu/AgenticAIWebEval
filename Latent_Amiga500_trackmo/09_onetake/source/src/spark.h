// The light itself: two sprites side by side that never leave the screen, whatever the picture behind them is.
static void spark(u16 t, u16 b) {
    static u8 have[2] = {255, 255}, beat;
    u16 g, i = t >> 2, r = t & 3; s16 x, y; const u16 *col; static const u16 lamp[3] = {0xe82, 0xfd6, 0xffe}, ember[3] = {0xa20, 0xf62, 0xfc6};
    u16 fl = (++beat >> 1) & 1;                 // it flickers
    if (t < 100) g = 3 + fl; else if (t < BLOW) g = fl; else if (t < BLOW + 6) g = 2; else if (t < T_SMOKE) g = 3 + fl; else if (t < T_ROOM - 60) g = 4;
    else if (t < T_CRED + 44) g = 2 + fl; else if (t < T_DESK - 40) g = fl; else if (t < T_DESK + 690) g = 2 + fl; else if (t < T_DESK + 856) g = 4; else if (t < T_DESK + 940) g = 2 + fl;
    else if (t < T_END - 116 || t > T_END - 12) g = 5; else g = 4;
    col = (t >= BLOW + 4 && t < T_ROOM - 60) || t < 60 || g == 4 ? ember : lamp;
    x = (sparkx[i] * (4 - r) + sparkx[i + 1] * r + 32) >> 6; y = (sparky[i] * (4 - r) + sparky[i + 1] * r + 32) >> 6;
    x -= 16; y -= 16; if (y < 0) y = 0; if (y > 224) y = 224;
    for (u16 s = 0; s < 2; s++, x += 16) {
        u16 *d = spr[b] + s * 68, v = y + 44, w = v + 32; s16 h = x + 0x80;
        if (h < 0x60) h = 0x60;
        if (h > 0x1c8) h = 0x1c8;
        d[0] = v << 8 | h >> 1; d[1] = (w & 255) << 8 | (v >> 8) << 2 | (w >> 8) << 1 | (h & 1);
        if (g < 5 && have[b] != g) for (u16 k = 0; k < 64; k++) d[2 + k] = orbs[g][s * 64 + k];
    }
    if (g < 5) have[b] = g;
    for (u16 s = 0; s < 8; s++) ptr(SPRPT(s), s < 2 && g < 5 ? (void *)(spr[b] + s * 68) : nosprite);
    for (u16 k = 0; k < 3; k++) put(COLOR(17 + k), col[k]);
    put(BPLCON1, 0); put(BPLCON2, 0x24);
}
