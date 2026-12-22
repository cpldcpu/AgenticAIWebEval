// What main() does behind the show. The number is the bar at which a file is needed.
int main(void) {
    dbg[0] = 0x4442; dbg[1] = 0x4721;
    dbg[20] = sys_avail(MEMF_CHIP) >> 4; dbg[21] = sys_avail(MEMF_FAST) >> 4;
    pcm = CHIP(load_size(FILE_SND0) + load_size(FILE_SND1));
    arena = CHIP(ARENA); pic = CHIP(69600L); piclist = (u16 *)(pic + RAW); arlist = (u16 *)(arena + RAW);
    drifts = CHIP(8320); panel = CHIP(48 * PROW + 96); panel += 48; drift = CHIP(160);
    for (u16 i = 0; i < 2; i++) { hd[i] = CHIP(5200); snowspr[i] = CHIP(8 * (FLAKES * 32 + 4)); }
    badges = CHIP(960); sleighs = CHIP(12 * (4 * SLEIGHH + 8)); nosprite = CHIP(16);
    u8 *tb = CHIP(LOAD_TRACKBUF);
    pool = SLOW(EDGES(DEERRAW, 60) + 16); stagebuf = SLOW(59400L);
    dbg[22] = sys_avail(MEMF_CHIP) >> 4; dbg[23] = sys_avail(MEMF_FAST) >> 4;
    load_init(tb, 0);
    sys_take();
    *(volatile u8 *)0xbfe001 |= 2;              // the audio low-pass filter off
    LO = 255; HI = 255; CRA = 0x11;
    CUST(COLOR(0)) = 0; CUSTL(BLTAFWM) = 0xffffffff;
    CUST(DMACON) = 0x8240;
    for (u16 i = 0; i < 90; i++) { u16 x = random_() % 320, y = mulu16(random_() & 255, 150) >> 8; if (y < 142) arena[ARENA - PLANE + y * 40 + (x >> 3)] |= 128 >> (x & 7); }     // stars, and the wood
    for (u16 i = 0; i < 2560; i++) arena[ARENA - 2560 + i] = ((const u8 *)pines)[i];
    for (u16 b = 0; b < 12; b++) for (u16 i = 0; i < 34; i++) ((u16 *)(badges + b * 80))[2 + i] = badge[b % 6][i];
    split = SHOW; frame_prepare(); sleigh_prepare(); snow_prepare();
    load_file(FILE_SND0, pcm); get(FILE_LATENT, pic); latent_prepare();
    q = hd[1]; scene(0); pending = hd[1]; wait_blit(); CUSTL(COP1LC) = (u32)pending; CUST(COPJMP1) = 0;
    clock50 = 0; running = 1;
    load_file(FILE_SND1, pcm + load_size(FILE_SND0)); done();
    load_file(FILE_ROLL, pool); lz_unpack(pool, load_size(FILE_ROLL), arena); done(); until(T_LATENT + 4); roll_prepare(); done();                 // 12
    until(T_ROLL + 4); get(FILE_SANTA6, pic); picture_prepare(pic, piclist);            // 20
    load_file(FILE_SANTAM, stagebuf); done();
    until(T_SIX + 4); lz_unpack(stagebuf, load_size(FILE_SANTAM), arena); picture_prepare(arena, arlist); done();   // 24
    get(FILE_DEER, pool + EDGES(DEERRAW, 60) - DEERRAW); movie_prepare(pool + EDGES(DEERRAW, 60) - DEERRAW, 60); done();                                                               // 28
    until(T_MITTEN + 4); get(FILE_DEERLAND, pic); deer_prepare();                       // 28
    until(T_DEER + 4); get(FILE_BALLS, BALLS); tree_prepare();                                          // 38
    until(T_TREE + 4); get(FILE_LETTER, pic); picture_prepare(pic, piclist);            // 46
    load_file(FILE_TRAIN, pool); done(); load_file(FILE_TRAIN2, stagebuf); done();
    until(T_LETTER + 4); lz_unpack(pool, load_size(FILE_TRAIN), arena); picture_prepare(arena, arlist); done();     // 48.75
    lz_unpack(stagebuf, load_size(FILE_TRAIN2), arena + 69600L); picture_prepare(arena + 69600L, arlist + 34800); done();   // 51.5
    get(FILE_GIFT, pool + EDGES(GIFTRAW, 180) - GIFTRAW); movie_prepare(pool + EDGES(GIFTRAW, 180) - GIFTRAW, 180); done();                                                               // 54
    load_file(FILE_CANES, stagebuf); lz_unpack(stagebuf, load_size(FILE_CANES), stagebuf + 1000); canes_prepare(stagebuf + 1000); done();
    until(T_CANES + 4); get(FILE_HEARTH, arena); fire_prepare(); done();                // 70
    until(T_FIRE + 4); get(FILE_VILLAGE, pic); picture_prepare(pic, piclist);           // 76
    load_motor_off();
    for (;;) { }
}
