static u32 part(const u8 *z, u8 *dst) { u32 n = *(const l32 *)z; lz_unpack(z + 4, n, dst); return n + 4; }
static void world(u16 f) {                      // near city; lights and far city share a plane; the strip behind; the sky
    const u8 *z = stagebuf; u32 a = CITYH * ROW; u8 *l = n0[0] + SPARE * ROW;
    load_file(f, stagebuf);
    z += part(z, n1 + SPARE * ROW); z += part(z, l); z += part(z, farp); part(z, star);
    copy_longs(l, n0[1] + SPARE * ROW, (a + 31) >> 2); copy_longs(l + (CITYH - FARH) * ROW, near0, FARH * ROW >> 2);
    done();
}
static void daylight(u16 t, u8 *p) { until(t); stage_day(p); done(); }       // while the night covers everything
int main(void) {
    dbg[0] = 0x4442; dbg[1] = 0x4721;
    dbg[20] = sys_avail(MEMF_CHIP) >> 4; dbg[21] = sys_avail(MEMF_FAST) >> 4;
    pcm = CHIP(load_size(FILE_SND0) + load_size(FILE_SND1));
    day0 = CHIP(DAYSIZE); pic = CHIP(69120L); piclist = CHIP(256L * 64 + 8);
    n1 = CHIP((SPARE + CITYH) * ROW); near0 = CHIP(FARH * ROW); farp = CHIP((u32)FARH * FARB); star = CHIP(32768);
    u16 *l = CHIP(2 * (128 + 256L * LINE * 2 + 16));
    for (u16 i = 0; i < 2; i++, l += 64 + 256L * LINE + 8) { hd[i] = CHIP(600); first[i] = l; body2[i] = l + 64; mask[i] = CHIP(256L * MASKROW); n0[i] = CHIP((SPARE + CITYH) * ROW + 32); sprman[i] = CHIP(6 * MANB); }
    nosprite = CHIP(16);
    u8 *tb = CHIP(LOAD_TRACKBUF);
    men = SLOW((u32)MANFRAMES * MANH * 24);       // the largest first
    pool[0] = SLOW(93000L); pool[1] = SLOW(78000L); stagebuf = SLOW(56000L);
    dbg[22] = sys_avail(MEMF_CHIP) >> 4; dbg[23] = sys_avail(MEMF_FAST) >> 4;
    for (u16 i = 0; i < 280; i++) { drummul[i] = mulu16(54 + i % 140, ROW); if (i < 194) rowmul[i] = mulu16(i, ROW); }
    for (u32 i = 0; i < 2; i++) for (l32 *p = (l32 *)mask[i], *e = p + 3072; p < e; ) *p++ = 0xffffffff;
    full[0] = full[1] = 256;
    load_init(tb, 0);
    sys_take();
    *(volatile u8 *)0xbfe001 |= 2;              // the audio low-pass filter off
    LO = 255; HI = 255; CRA = 0x11;
    CUST(COLOR(0)) = 0; CUSTL(BLTAFWM) = 0xffffffff;
    CUST(DMACON) = 0x8240;
    load_file(FILE_SND0, pcm);
    get(FILE_PLAZA, day0); world(FILE_CITY); get(FILE_SH_LOGO, pool[0]);
    stage_night(); stage_day(day0);
    q = hd[1]; scene(0); pending = hd[1]; wait_blit(); CUSTL(COP1LC) = (u32)pending; CUST(COPJMP1) = 0;
    clock50 = 0; running = 1;
    // behind the show; "due" is the bar when the file is seen or heard
    get(FILE_SH_TITLE, pool[1]);                                    // 8
    load_file(FILE_SND1, pcm + load_size(FILE_SND0)); done();       // 8
    get(FILE_HARBOUR, pic); get(FILE_MAN, men);                     // 8, 14
    daylight(T_TITLE - 18, pic);
    until(T_TITLE + 4); get(FILE_SQUARE, day0); get(FILE_SH_SQUARE, pool[0]);    // 14
    daylight(T_SQUARE - 18, day0);
    until(T_SQUARE + 4); get(FILE_THEATRE, pic); get(FILE_SH_THEATRE0, pool[1]); // 25
    daylight(T_THEATRE - 60, pic);
    until(T_THEATRE + 4); get(FILE_FAIR, day0); get(FILE_SH_THEATRE1, pool[0]);  // 37, 31
    until(T_THEATRE + B(6) + 4); get(FILE_SH_FAIR0, pool[1]); get(FILE_SH_FAIR1, pool[1] + SH_FAIR0); get(FILE_SH_FAIR2, pool[1] + SH_FAIR0 + SH_FAIR1);
    daylight(T_FAIR - 18, day0);
    until(T_FAIR + 4); get(FILE_HAM_ROOF0, pic); get(FILE_HAM_ROOF1, pic + 34560L); picture_prepare();  // 45
    get(FILE_SH_STREET0, pool[0]);                                  // 49
    until(T_ROOF + 4); wset = 1; get(FILE_STREET, day0); world(FILE_SEA); stage_night(); stage_day(day0); done();
    get(FILE_SH_STREET1, pool[1]);                                  // 55
    until(T_STREET + 4); get(FILE_HAM_WALTZ0, pic); get(FILE_HAM_WALTZ1, pic + 34560L); picture_prepare();            // 61
    until(T_STREET + B(6) + 4); get(FILE_SH_FINALE, pool[0]);       // 65
    until(T_WALTZ + 4); wset = 2; world(FILE_CITY); get(FILE_SQUARE, day0); stage_night(); stage_day(day0); done();
    until(T_FINALE + 4); get(FILE_HAM_END0, pic); get(FILE_HAM_END1, pic + 34560L); picture_prepare(); // 75
    load_motor_off();
    for (;;) { }
}
