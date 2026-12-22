#include "fish.h"
static void reef(u16 f,u16 crop,u16 bank){
    shoal(f,crop,bank);
    put(DDFSTRT,0x30);put(BPLCON2,0x64);
    put(BPLCON1,0x77+(sn(f)>>5)*16+(sn(f*2)>>5));
    put(COLOR(1),0x6ab);put(COLOR(2),0x146);put(COLOR(3),0x124);
    put(COLOR(9),0xf98);put(COLOR(10),0x224);put(COLOR(11),0x102);
    u16 a=(f+crop)&511,b=(2*f+crop)&511;
    for(u16 i=0;i<4;i++){
        u8 *p=pic[2]+mulu16((i>>1)+(i&1)*2,21504);
        ptr(BPLPT(i),p+mulu16(i&1?b:a,42));
    }
    at(60+crop);put(BPLCON0,0x4600);
    // Visit just the wrap lines and the copper gradient stops.
    u16 wa=crop+511-a,wb=crop+511-b;
    for(u16 y=crop;y<224-crop;){
        if(y!=crop)at(60+y);
        if(y==wa||y==wa+1)put(BPL1MOD,y==wa?-21504:0);
        if(y==wb||y==wb+1)put(BPL2MOD,y==wb?-21504:0);
        if(!(y&15)||y==crop)put(COLOR(0),0x012+((224-y)>>5)*0x11);
        u16 next=(y+16)&~15;
        if(y==wa||y==wb)next=y+1;
        if(wa>y&&wa<next)next=wa;
        if(wb>y&&wb<next)next=wb;
        y=next;
    }
    at(284-crop);put(BPLCON0,0x200);put(COLOR(0),0);
}


