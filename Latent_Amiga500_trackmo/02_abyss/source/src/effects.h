// 45 instructions per output row. Branch back after the horizontal wait
// until SKIP sees the last scanline of the quartet.
static u16 *chunk[2],*pixels[2];
static void build_chunk(u16 bank){
    q=chunk[bank];crossed=0;
    put(BPLCON0,0x200);put(COLOR(0),0);
    // A separate entry jump opens the viewport from its centre.
    at(64);ptr(0x084,q+6);put(0x08a,0);
    for(u16 y=64;y<256;y+=4){
        ptr(0x084,q+4);
        put((y<<8)|0x39,0x80fe);
        if(y==64)pixels[bank]=q+1;
        for(u16 x=0;x<38;x++)put(COLOR(0),0);
        put(COLOR(0),0);
        put((y<<8)|0xd9,0x80fe);
        put(((y+3)<<8)|0x31,0xffff);
        put(0x08a,0);
    }
    put(0xffff,0xfffe);
}
void texdraw(u16 *uv,u16 *src,u16 *dst);
static void tunnel(u16 f,u16 lens){
    u16 bank=f&1;
    u16 phase=lens?(f%24):((f>>2)&15);
    u16 base=(lens?(f/168):((f/224+3)&3))*16384;
    u16 offs=((f*128)+(sn(f)>>1)+64)&8191;
    if(lens)offs=(f>>1)&63;
    texdraw(mapdata+mulu16(phase,1824),tex+base+offs,pixels[bank]);
    static u16 old[2];
    u16 edge=(lens?335:895)-f;
    if(f<edge)edge=f;
    u16 skip=edge>=46?0:23-(edge>>1);
    u16 *start=chunk[bank]+12;
    if(old[bank]){
        q=start+mulu16(48-old[bank],90);
        ptr(0x084,q+4);
    }
    q=chunk[bank]+4;
    crossed=0;at(64+skip*4);ptr(0x084,start+mulu16(skip,90));
    if(skip){
        q=start+mulu16(48-skip,90);
        put(0xffff,0xfffe);
    }
    old[bank]=skip;
    pending=chunk[bank];
}
static void setup(void){
    mapdata=sys_alloc(FILE_MAPS_SIZE,0);
    tex=sys_alloc(131072,0);
    if(!mapdata||!tex)for(;;)CUST(COLOR(0))=0xf00;
    for(u16 i=0;i<2;i++)build_chunk(i);
}
static void loadmaps(void){
    load_file(FILE_MAPS,mapdata);
    u16 *s=mapdata+16*1824;
    for(u16 i=0;i<4;i++){
        if(i==1){ready=5;dbg[19]=frame_count;while(frame_count<2690){}}
        u16 *d=tex+mulu16((i+3)&3,16384);
        for(u16 j=0;j<8192;j++)d[j+8192]=d[j]=*s++;
    }
}
#include "solids.h"
