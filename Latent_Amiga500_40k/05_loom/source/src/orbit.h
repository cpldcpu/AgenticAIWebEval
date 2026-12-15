// Rotate 48 points about two axes. Each depth bin selects a different
// Blitter stamp. Four prior instants remain visible while we draw the fifth.
static u8 *history[5],*stud,*dial;
static u16 *orb[2],*display;
static u16 tailSlot;
static u16 *heads[2][4],*emptySprite;
static void actuators(u16 side,u16 **program){
    u16 *p=*program;
    for(u16 c=0;c<8;c++){
        u16 *a=emptySprite;
        if(c<4 && !shutter){
            a=heads[side][c];
            u16 x=c<2?144:418;
            u16 amp=vol[c]>>4;
            if(ins[c]<4||ins[c]>=12)amp=age[c]>=16?0:amp*(16-age[c])>>4;
            u16 y=(c&1)?183+amp:142-amp;
            a[0]=(y<<8)|(x>>1);
            a[1]=((y+17)<<8)|((y+17)&256?2:0);
        }
        MOVE(SPRPT(c),(u32)a>>16);MOVE(SPRPT(c)+2,(u16)(u32)a);
    }
    *program=p;
}
static s16 blend[144];
static const s16 *between(const s16 *a,const s16 *b,u16 amount){
    for(u16 j=0;j<144;j++)blend[j]=a[j]+(muls16(b[j]-a[j],amount)>>6);
    return blend;
}
static void orbit(u16 side,u16 f,u16 shape,u16 stamp){
    u8 *dst=history[tailSlot];
    wait_blit();
    CUSTL(BLTCON0)=0x01000000;CUST(BLTDMOD)=0;
    CUSTL(BLTDPT)=(u32)dst;CUST(BLTSIZE)=(H<<6)|21;
    const s16 *pts=forms+shape*144;
    s16 sa=sine[(u8)f],ca=sine[(u8)(f+64)];
    s16 sb=sine[(u8)(f*2)]>>1,cb=127-(sb*sb>>8);
    if(f>=1376&&f<1440)pts=between(pts,forms+144,f-1376);
    if(f>=1536&&f<1600)pts=between(pts,forms+288,f-1536);
    if(f>=2752){
        if(f<2816)pts=between(pts,signature,f-2752);
        else{pts=signature;sa=sb=0;ca=cb=128;}
    }
    u16 *p=display=orb[side];
    MOVE(BPLCON0,0x5200);MOVE(BPLCON1,8);MOVE(BPLCON2,0x24);
    MOVE(DIWSTRT,0x3c81+(shutter<<8));MOVE(DIWSTOP,0x1cc1-(shutter<<8));
    MOVE(DDFSTRT,0x30);MOVE(DDFSTOP,0xd0);
    MOVE(BPL1MOD,0);MOVE(BPL2MOD,0);
    u16 k=tailSlot;
    for(u16 i=0;i<5;i++){
        u32 a=(u32)(i==4?dial:history[k]);
        a+=42*shutter;
        MOVE(BPLPT(i),a>>16);MOVE(BPLPT(i)+2,a);
        k=k?k-1:4;
    }
    static const u16 glow[][5]={
        {0x113,0x047,0x08b,0x5ff,0xffe},
        {0x212,0x821,0xe51,0xfb3,0xffc},
        {0x113,0x528,0xa3e,0xf6a,0xffc},
        {0x113,0x056,0x0fa,0xbff,0xfff}};
    for(u16 i=0;i<32;i++){
        u16 local=f-(shape==3?2560:1280);
        u16 bits=local<4?(i&((2<<local)-1)):i;
        u16 j=(bits&1)?((bits&14)?4:3):(bits&2)?3:(bits&4)?2:(bits&8)?1:0;
        u16 col=j?glow[shape][j]:(i&16)?(thump>7?0x957:0x436):0;
        MOVE(COLOR(i),col);
    }
    actuators(side,&p);
    for(u16 k=17;k<=21;k+=4){
        MOVE(COLOR(k),glow[shape][1]);
        MOVE(COLOR(k+1),glow[shape][3]);
        MOVE(COLOR(k+2),0xffe);
    }
    MOVE(0xffff,0xfffe);
    wait_blit();
    CUSTL(BLTAFWM)=0xffff0000;
    CUST(BLTCON1)=0;CUST(BLTAMOD)=0;CUST(BLTCMOD)=38;CUST(BLTDMOD)=38;
    for(u16 n=0;n<48;n++){
        s16 x=*pts++,y=*pts++,z=*pts++;
        s16 dx=(muls16(x,ca)+muls16(z,sa))>>7;
        s16 depth=(muls16(z,ca)-muls16(x,sa))>>7;
        s16 dy=(muls16(y,cb)+muls16(depth,sb))>>7;
        u16 sx=160+dx,sy=104+dy; if(sy>208)continue;
        u8 *target=dst+sy*42+((sx>>4)<<1);
        u16 size=f>=2816?2:(depth+128)>>6;
        wait_blit();
        CUST(BLTCON0)=(sx<<12)|0x0bfa;
        CUSTL(BLTAPT)=(u32)(stud+(stamp<<8)+(size<<6));
        CUSTL(BLTCPT)=(u32)target;CUSTL(BLTDPT)=(u32)target;
        CUST(BLTSIZE)=(16<<6)|2;
    }
    if(++tailSlot==5)tailSlot=0;
    wait_blit();
}

