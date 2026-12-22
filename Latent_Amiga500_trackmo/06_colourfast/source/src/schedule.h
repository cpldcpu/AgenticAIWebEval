    // what main() does behind the show. The stage buffer holds one packed file, pack one packed picture
    load_file(FILE_LATENT, pack); unpack(FILE_LATENT, pic); picture_prepare(0, pic); done();
    load_file(FILE_SND1, pcm + load_size(FILE_SND0)); load_file(FILE_FLY, flies); done();
    lists_prepare();
    until(B(4) + PULL + 4); wipe(arena, 78000);
    packed(FILE_TITLE); unpack(FILE_TITLE, arena); picture_prepare(1, arena); done();       // due at bar 8
    packed(FILE_TRUNK); done();
    until(B(8) + PULL + 4); wipe(arena, 86000); vines_prepare(); done();                    // 12
    until(B(12) + 4); unpack(FILE_TRUNK, pic); picture_prepare(2, pic); done();              // 20
    packed(FILE_EYE); done();
    until(B(20) + 2); get(FILE_CANYON, code);
    until(B(20) + PULL + 4); wipe(arena, 36000); canyon_prepare((u16 *)code);
    get(FILE_SKY, code); shade((u16 *)code, (u16 *)CFREE, 80, 64, 160, 0, 0);
    for (u16 i = 0; i < FOGS * 64; i++) cancol_[i] = swz[cancol[i]];
    done();                          // 24
    until(B(24) + 4); unpack(FILE_EYE, pic); picture_prepare(3, pic); done();                // 32
    packed(FILE_LAMPS); done();
    until(B(32) + PULL + 4); wipe(arena, 36000);
    get(FILE_SKIN, CFREE); for (u16 i = 0; i < 6; i++) shade((u16 *)CFREE, (u16 *)TEX(i), 64, 64, 256, 1, i);
    get(FILE_TUN1, CFREE); mapcode(CFREE, (u16 *)code); done();                              // 36
    until(B(36) + 4); unpack(FILE_LAMPS, pic); picture_prepare(4, pic); done();              // 48
    get(FILE_TUN2, CFREE); mapcode(CFREE, (u16 *)CODE2); done();                             // 40
    get(FILE_BALL, CFREE); mapcode(CFREE, (u16 *)CODE3);
    get(FILE_EYETEX, CFREE); for (u16 i = 0; i < 5; i++) shade((u16 *)CFREE, (u16 *)EYETEX(i), 64, 64, 256, 0, i);
    get(FILE_FACE, CFREE + 60000L); shade((u16 *)(CFREE + 60000L), (u16 *)CFREE, 80, 64, 160, 0, 2); done();     // 44
    until(B(48) + 4); packed(FILE_CUBE); done();
    until(B(48) + PULL + 4); get(FILE_DISC, LDISC); get(FILE_RINGS, LRINGS); wipe(arena, 21600); done();         // 52
    until(B(52) + 4); unpack(FILE_CUBE, pic); picture_prepare(5, pic); done();               // 60
    get(FILE_FACES, code); shade((u16 *)code, (u16 *)CUBETEX(2), 256, 64, 512, 0, 2); shade((u16 *)code, (u16 *)CUBETEX(3), 256, 64, 512, 0, 3);
    until(B(55) + 4); get(FILE_PLATES, LDISC); done();                                       // 58
    packed(FILE_HERO); done();
    until(B(60) + PULL + 4); wipe(arena, 36000); shade((u16 *)code, (u16 *)CUBETEX(0), 256, 64, 512, 0, 0); shade((u16 *)code, (u16 *)CUBETEX(1), 256, 64, 512, 0, 1);
    get(FILE_STAGE, code); shade((u16 *)code, (u16 *)CFREE, 80, 64, 160, 0, 0); done();     // 64
    get(FILE_ROTO, code);
    { u16 *s = (u16 *)code, *d = (u16 *)pool;       // 128 x 128, four times
      for (u16 y = 0; y < 128; y++, d += 256) for (u16 x = 0; x < 128; x++) { u16 c = swz[*s++]; d[x] = c; d[x + 128] = c; ((u16 *)((u8 *)d + 65536L))[x] = c; ((u16 *)((u8 *)d + 65536L))[x + 128] = c; } }
    done();                                                                                  // 72
    until(B(64) + 4); unpack(FILE_HERO, pic); picture_prepare(6, pic); done();               // 84
    packed(FILE_NIGHT); done();
    until(B(72) + 4); get(FILE_SOLID, CFREE); solid_prepare(CFREE); done();                   // 76
    until(B(84) + PULL + 4); unpack(FILE_NIGHT, arena); picture_prepare(7, arena); done();  // 92
    load_motor_off();
