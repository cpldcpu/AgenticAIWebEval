// Spin a 5 by 3 bed of flywheels. Adjacent axes turn in opposite directions.
static void gears(u16 side,u16 f){
    u8 *dst=history[side]+16*42;
    wait_blit();
    CUSTL(BLTCON0)=0x09f00000;
    CUSTL(BLTAFWM)=0xffffffff;
    CUST(BLTAMOD)=0;CUST(BLTDMOD)=34;
    u16 phase=f>>1;
    for(u16 y=0;y<3;y++){
        for(u16 x=0;x<5;x++){
            u16 n=((x+y)&1)?phase:2-phase;
            wait_blit();
            CUSTL(BLTAPT)=(u32)(history[2]+((n&15)<<9));
            CUSTL(BLTDPT)=(u32)(dst+x*8);
            CUST(BLTSIZE)=(64<<6)|4;
        }
        dst+=42*64;
    }
}
// Recycle four idle orbit screens. Assemble the bore in mirrored pairs
// while the foil runs. No burst of decompression on the transition.
static u16 unfolded;
static void unfold(void){
    if(unfolded==448)return;
    for(u16 n=0;n<2;n++){
        u16 j=unfolded++;
        u16 b=j/112,y=j%112;
        const u8 *s=bore+j*20;
        u8 *lo=history[b]+(112+y)*42;
        u8 *hi=history[b]+(111-y)*42;
        for(u16 x=0;x<20;x++){
            u8 v=*s++;
            hi[21+x]=lo[21+x]=v;
            hi[20-x]=lo[20-x]=reverse[v];
        }
    }
}
static void tunnel(u16 side,u16 f,u16 t){
    u16 *p=display=orb[side];
    MOVE(BPLCON0,0x5200);MOVE(BPLCON1,0x88);MOVE(BPLCON2,0x24);
    MOVE(DIWSTRT,0x3c81+(shutter<<8));MOVE(DIWSTOP,0x1cc1-(shutter<<8));
    MOVE(DDFSTRT,0x30);MOVE(DDFSTOP,0xd0);
    MOVE(BPL1MOD,0);MOVE(BPL2MOD,0);
    for(u16 i=0;i<5;i++){
        u32 a=(u32)(i==4?dial:history[i]);
        a+=42*shutter;
        MOVE(BPLPT(i),a>>16);MOVE(BPLPT(i)+2,a);
    }
    static const u16 colors[][15]={
        {0x001,0x012,0x124,0x237,0x259,0x29b,0x5de,0xdff,0xffe,0xfb5,0xf53,0xb14,0x614,0x312,0x102},
        {0x012,0x025,0x05a,0x3af,0xaff,0x24d,0x213,0x000,0x213,0x513,0xc17,0xf36,0xfb7,0xffd,0xf34}};
    // 330 is congruent to 240 mod 15 and stays positive up to tick 319.
    // Wrapping a negative remainder through u16 holds one frame every turn.
    u16 shift=(t<160?t>>1:330-t)%15;
    for(u16 i=0;i<32;i++){
        u16 idx=i&15;
        u16 c=idx?colors[t>=160][(idx+shift)%15]:0;
        if(i&16)c=thump>7?0xffe:0x735;
        MOVE(COLOR(i),shade(c,13+(thump>>2)));
    }
    MOVE(0xffff,0xfffe);
}
