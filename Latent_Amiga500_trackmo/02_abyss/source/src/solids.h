#include "rblit.h"
static u16 rows[224];
static u8 *glasspage[2],*ball;
// The old sunset becomes a fifth display plane. Two copies for a seamless pan.
static void plankton(void){
    u16 seed=7727;
    for(u32 j=0;j<35840;j++)pic[1][j]=0;
    for(u16 j=0;j<510;j++){
        seed=seed*25173u+13849u;
        u16 x=(seed>>8)+32;
        seed=seed*25173u+13849u;
        u16 y=(seed>>8)%224;
        u8 *p=pic[1]+rows[y]+(x>>3);
        *p|=(j%11==0?0xc0:0x80)>>(x&7);
        p[17920]=*p;
    }
}
static void init_fx(void){
    for(u16 i=0;i<224;i++)rows[i]=i*80;
    glasspage[0]=trail;
    glasspage[1]=trail+35840;
    // Mask and two interleaved data planes, each with a zero guard word.
    for(s16 y=0;y<16;y++)for(s16 x=0;x<16;x++){
        s16 a=x*2-15,b=y*2-15,d=muls16(a,a)+muls16(b,b);
        if(d>225)continue;
        u16 c=d>180?2:d>138?1:a+b<-7?3:a+b<5?2:1;
        if((a+5)*(a+5)+(b+5)*(b+5)<19)c=3;
        for(u16 i=0;i<2;i++){
            u16 off=y*8+4*i+(x>>3);
            ball[off]|=128>>(x&7);
            if(c&(1<<i))ball[128+off]|=128>>(x&7);
        }
    }
}
static void gem(u16 f,u16 crop){
    u16 k=f&1;
    // Don't draw into either of the two pages being scanned.
    u8 *dst=trail+mulu16(f%3,17920);
    const u8 *cmd=(const u8*)mapdata+mulu16(f,136);
    const u8 *box=cmd+48;
    if(f>3){
        const u8 *last=box-408;
        rb_clear(dst,last[0],last[1],last[2],last[3]);
    }
    rb_segs(dst,(const s16*)cmd,box+5,box[4],rows);
    rb_fill(dst,box[0],box[1],box[2],box[3]);
    glasspage[k]=dst;
    static const u16 pal[]={0,0x126,0x18a,0x7ff,0x413,0x647,0x69c,0xaff,
        0xb35,0xc58,0xdfd,0xcff,0xf97,0xfac,0xfec,0xfff};
    for(u16 i=1;i<16;i++)put(COLOR(i),pal[i]);
    for(u16 i=0;i<16;i++)put(COLOR(i+16),i?0xffe:0x48a);
    ptr(BPLPT(4),pic[1]+rows[f%224]+rows[crop]);
    for(u16 i=0;i<4;i++)ptr(BPLPT(i),glasspage[i>>1]+rows[crop]+(i&1)*40);
    put(BPL1MOD,40);put(BPL2MOD,40);
    at(60+crop);put(BPLCON0,0x5200);
    if(crop<37){
        at(246);put(BPL1MOD,-120);put(BPL2MOD,-120);
        at(247);put(COLOR(0),0x026);
        for(u16 i=1;i<16;i++)put(COLOR(i),(pal[i]>>1)&0x777);
        for(u16 i=249;i<284-crop;i+=2){
            at(i);put(BPLCON1,(7+(sn(i*13+f*4)>>5))*17);
            put(COLOR(0),i<258?0x014:0x013);
        }
    }
    at(284-crop);put(BPLCON0,0x200);put(COLOR(0),0);
    wait_blit();
}
static void swarm(u16 f,u16 crop){
    u8 *dst=trail+mulu16(f%5,17920);
    if(f<6)rb_clear(dst,0,19,0,223);
    wait_blit();
    CUSTL(BLTAFWM)=0xffffffff;
    CUST(BLTAMOD)=0;CUST(BLTBMOD)=0;
    CUST(BLTCMOD)=36;CUST(BLTDMOD)=36;
    for(u16 i=0;i<5;i++){
        u16 t=f+i*51;
        s16 x=150+(sn(t)>>1)+(sn(t*2+i*11)>>1);
        s16 y=104+(sn(t*2+64)>>1)+(sn(t*3+i*11)>>2);
        u8 *p=dst+rows[y]+((x>>3)&~1);
        wait_blit();
        CUST(BLTCON0)=((x&15)<<12)|0xfca;
        CUST(BLTCON1)=(x&15)<<12;
        CUSTL(BLTAPT)=(u32)ball;CUSTL(BLTBPT)=(u32)(ball+128);
        CUSTL(BLTCPT)=(u32)p;CUSTL(BLTDPT)=(u32)p;
        CUST(BLTSIZE)=32*64+2;
    }
    ptr(BPLPT(0),dst+rows[crop]);ptr(BPLPT(1),dst+rows[crop]+40);
    put(BPL1MOD,40);put(BPL2MOD,40);
    ptr(BPLPT(2),pic[1]+rows[223-(f%224)]+rows[crop]);
    put(COLOR(4),0x38b);put(COLOR(5),0x9be);put(COLOR(6),0xdef);put(COLOR(7),0xfff);
    at(60+crop);put(BPLCON0,0x3200);
    for(u16 i=crop;i<224-crop;i+=4){
        if(i>crop)at(60+i);
        u16 l=(sn(i+f*2)+128)>>5;
        put(COLOR(1),0x124+0x101*l);
        put(COLOR(2),0x18a+0x100*l);put(COLOR(3),0xffd-l);
    }
    at(284-crop);put(BPLCON0,0x200);
    wait_blit();
}

