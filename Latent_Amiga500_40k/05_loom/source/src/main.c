// LOOM / Latent 05. PAL OCS, no runtime pixel renderer.
#include "hw.h"
#include "rom.h"
#define H 224
#define STRIDE 42
#define SIZE (H*STRIDE)
#define END 3200
extern u8 *bootbuf;
extern void mill(u16 *,u32);
extern void weave(u16 *program,const u16 *warp,const u16 *weft,const u16 *params);
volatile u16 frame_count;
static volatile u16 running;
static volatile u16 meter[]={0x4c4f,0x4f4d,0x3546,0,0,0,0};
static u8 *base,*cloth,*mask,*credits;
static u16 *cop[2],*lines[2],*pal[2],*plane[2];
#include "replay.h"
void vbl_interrupt(void){
    if(running && frame_count<END)music(frame_count);
    frame_count++;
}
#define MOVE(r,v) do{*p++=(r);*p++=(v);}while(0)
static void copper(u16 side){
    u16 *p=cop[side];
    MOVE(BPLCON0,0x5200);MOVE(BPLCON2,0x24);
    MOVE(DIWSTRT,0x3c81);MOVE(DIWSTOP,0x1cc1);
    MOVE(DDFSTRT,0x30);MOVE(DDFSTOP,0xd0);
    MOVE(BPL1MOD,0);MOVE(BPL2MOD,0);
    for(u16 i=0;i<4;i++)MOVE(BPLPT(i),(u32)base>>16);
    plane[side]=p+1;
    MOVE(BPLPT(4),0);MOVE(BPLPT(4)+2,0);
    pal[side]=p+1;
    for(u16 i=0;i<32;i++)MOVE(COLOR(i),0);
    lines[side]=p+2;
    for(u16 y=60;y<60+H;y++){
        if(y==256)MOVE(0xffdf,0xfffe);
        MOVE((y<<8)|5,0xfffe);
        MOVE(BPLPT(0)+2,0);MOVE(BPLPT(1)+2,0);
        MOVE(BPLPT(2)+2,0);MOVE(BPLPT(3)+2,0);
        MOVE(BPLCON1,0);
        MOVE(0x1fe,0); // BPL5PTL during weaving, Copper NOP elsewhere
    }
    MOVE(0xffff,0xfffe);
}
static const u16 ramps[][6]={
    {0x124,0x38a,0x9ee,0x521,0xf43,0xfb3},
    {0x124,0x07b,0x6ff,0x411,0xe42,0xff9},
    {0x224,0x768,0xffd,0x312,0xf25,0xfba},
    {0x312,0xf41,0xfd8,0x114,0x45f,0xaff},
    {0x122,0x396,0xbfe,0x223,0xbac,0xfff},
    {0x214,0x80e,0xf9f,0x024,0x09d,0xaff},
    {0x311,0xe22,0xfd8,0x223,0xbac,0xfff},
    {0x114,0x24d,0x9ff,0x311,0xf43,0xffb},
    {0x413,0xf05,0xfa4,0x123,0x1bd,0xcff},
    {0x123,0x475,0x5da,0x321,0xe52,0xfa5}
};
static u16 shade(u16 rgb,u16 v){
    return ((((rgb&0xf0f)*v)>>4)&0xf0f)|((((rgb&0xf0)*v)>>4)&0xf0);
}
static u16 paint[10][4][32];
static void pigments(void){
    for(u16 part=0;part<10;part++){
        const u16 *ink=ramps[part];
        for(u16 i=0;i<32;i++){
            u16 a=(i&1)+((i>>1)&2), b=((i>>1)&1)+((i>>2)&2);
            u16 col=a?ink[a-1]:0;
            if(b&&(!a||(i&16)))col=ink[b+2];
            // Foil is translucent. Both halves of the palette agree.
            if(part==6&&a&&b)col=shade(ink[a-1],8)+shade(ink[b+2],8);
            if(part==3)col=(i&16)?(a?0xffe:0xf85):a?ink[a-1]:b?shade(ink[2+b],7):0;
            if(part==0||part==9)col=(i&16)?0xffe:shade(col,8);
            for(u16 k=0;k<4;k++)
                paint[part][k][i]=shade(col,13+k);
        }
    }
}
static u16 shutter,useSpr;
#include "orbit.h"
#include "mill.h"
static void render(u16 side,u16 f){
    u16 part=f/320,t=f%320;
    if(part>=10)part=9;
    useSpr=0;
    display=cop[side];
    // Two steel shutters break the field at the major gear changes.
    u16 edge=t<160?t:319-t;
    shutter=0;
    if((part==0&&t<36)||(part==9&&t>283))shutter=(35-edge)*3;
    else if(edge<12 && (part!=4||t<160) && (part!=5||t>160))shutter=(11-edge)*8;
    display[5]=0x3c81+(shutter<<8);
    display[7]=0x1cc1-(shutter<<8);
    if(part==7){tunnel(side,f,t);return;}
    if(part==3)gears(side,f);
    if(part==6)unfold();
    if(part==4||part==5||part==8){
        u16 shape=part==4?(t<160?0:1):part==5?2:3;
        useSpr=1;
        orbit(side,f,shape,part==5?2:part==8?1:0);
        return;
    }
    static const u8 choices[][4]={
        {1,0,0,1},{1,1,1,1},{0,1,0,1},{2,1,0,1},{2,2,0,0},
        {3,3,2,3},{3,3,2,1},{2,0,0,3},{0,0,3,3},{1,0,0,7}};
    const u8 *sc=choices[part];
    u16 par[10];
    s16 swing=sine[(u8)f],bend=sine[(u8)(f+64)];
    par[0]=f*301;par[1]=-f*261;
    par[2]=155+(swing>>1);par[3]=153-(swing>>1);
    par[4]=f*128;par[5]=-f*128;
    if(part==1){
        par[2]=84+(swing>>2);par[3]=84-(swing>>2);
        par[0]=f*212;par[1]=0x8000-f*192;
        par[4]=par[5]=0;
    }
    if(part==2){
        par[2]=150+(swing>>1);
        par[3]=220+(bend>>1);
        par[4]=0;par[5]=0;
    }

    if(part==6){
        par[0]=f*162;par[1]=f*152;
        par[2]=154+swing;par[3]=154-swing;
        par[4]=0;par[5]=0;
    }
    par[6]=sc[0]<<14;par[7]=sc[1]<<14;
    // The mask follows the same material coordinates as planes 1 and 3.
    // The title and credit plates still advance linearly.
    u16 woven=part==1||part==2;
    par[8]=woven?BPLPT(4)+2:0x1fe;
    par[9]=woven?(u16)(u32)(cloth+(part==2?64:0)):0;
    if(part==3)mill(lines[side],f*128UL);
    else weave(lines[side],paths+(sc[2]<<9),paths+(sc[3]<<9),par);
    u16 *q=plane[side];
    u32 ptr=(u32)(part==0||part==6?mask:part==9?credits:part==3?history[side]:cloth);
    if(part==2)ptr+=64;
    if(!woven)ptr+=shutter*42;
    q[0]=ptr>>16;q[2]=ptr;
    u16 level=f<16?f:f>=END-32?(END-f)>>1:13+(thump>>2);
    u16 *qcol=pal[side];
    // Keep the 224-line loop within one PAL frame even when we are
    // unpacking the tunnel and a new tracker row arrives together.
    if(level>=13){
        const u16 *rgb=paint[part][level-13];
        for(u16 i=0;i<32;i++)qcol[2*i]=rgb[i];
    }else{
        for(u16 i=0;i<32;i++)qcol[2*i]=shade(paint[part][3][i],level);
    }
    if(part==0||part==9){
        u16 white=shade(0xffe,f<16?f:f>=END-32?(END-f)>>1:16);
        for(u16 i=16;i<32;i++)qcol[2*i]=white;
    }
    if(part==3)wait_blit();
}
static void copy(u8 *dst,const u8 *src,u32 len){
    for(u32 i=0;i<len;i++)dst[i]=src[i];
}
int main(void){
    u8 *raw=sys_alloc(131072UL,MEMF_CHIP);
    if(!raw)return 0;
    base=(u8*)(((u32)raw+65535UL)&0xffff0000UL);
    u8 *mem=bootbuf?bootbuf:sys_alloc(42000UL,MEMF_CHIP);
    if(!mem){sys_free(raw,131072UL);return 0;}
    u8 *extra=sys_alloc(27000UL,MEMF_CHIP|MEMF_CLEAR);
    if(!extra){
        if(!bootbuf)sys_free(mem,42000UL);
        sys_free(raw,131072UL);return 0;
    }
    // Alignment leaves 64 KiB split over the two ends of the arena.
    // Even losing one partial page at each end, five 9408-byte planes fit.
    u8 *before=raw,*after=base+65536UL;
    for(u16 i=0;i<5;i++){
        if(before+SIZE<=base){history[i]=before;before+=SIZE;}
        else{history[i]=after;after+=SIZE;}
        for(u16 j=0;j<SIZE;j++)history[i][j]=0;
    }
    pigments();
    copy(history[2],wheel,sizeof wheel);
    dial=extra;stud=dial+SIZE;blank=stud+sizeof stamps;
    copy(dial,engraving,SIZE);copy(stud,stamps,sizeof stamps);
    u8 *sm=blank+4;
    copy(sm,(const u8*)pcm,sizeof pcm);
    for(u16 i=0;i<14;i++){samples[i]=sm;sm+=lengths[i];}
    emptySprite=(u16*)sm;
    sm+=8;
    for(u16 i=0;i<8;i++){
        heads[i>>2][i&3]=(u16*)sm;
        copy(sm+4,piston,sizeof piston);
        sm+=sizeof piston+8;
    }
    orb[0]=(u16*)(mem+40200);orb[1]=(u16*)(mem+40800);
    cop[0]=(u16*)mem;cop[1]=(u16*)(mem+6496);
    // Each list uses 6464 bytes, followed by two full title planes.
    mask=mem+2*6496;credits=mask+SIZE;
    // 18496 bytes remain across the two ends. Keep both priority
    // maps within one 64 KiB page for low-word Copper updates.
    cloth=before+sizeof crossings<=base?before:after;
    copy(cloth,crossings,sizeof crossings);
    copy(base,atlas,65536UL);

    copy(mask,face,SIZE);
    copy(credits,reverseFace,SIZE);
    copper(0);copper(1);
    sys_take();
    CUST(BPLCON0)=0x200;CUST(COLOR(0))=0;
    CUST(DMACON)=0x8240;
    u16 side=0;
    wait_vbl();frame_count=0;running=1;
    while(frame_count<END && (*(volatile u8*)0xbfe001&64)){
        u16 f=frame_count;
        render(side,f);
        if(frame_count!=f){meter[4]++;meter[6]=f;}
        wait_vbl();
        CUST(DMACON)=useSpr?0x8020:0x0020;
        CUSTL(COP1LC)=(u32)display;CUST(COPJMP1)=0;
        CUST(DMACON)=0x8180;
        meter[3]++;meter[5]=f;
        side^=1;
    }
    running=0;
    if(bootbuf){
        CUST(DMACON)=0x7fff;CUST(BPLCON0)=0x200;CUST(COLOR(0))=0;
        for(;;)wait_vbl();
    }
    sys_restore();sys_free(extra,27000UL);sys_free(mem,42000UL);sys_free(raw,131072UL);
    return 0;
}


