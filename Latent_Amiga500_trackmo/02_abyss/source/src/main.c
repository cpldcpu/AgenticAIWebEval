#include "hw.h"
#include "loader.h"
#include "files.h"
#include "assets.h"

#define BAR 112
#define LEN (8*BAR)
#define END (9*LEN)
#define HEIGHT 224
#define PLANE (40*HEIGHT)
volatile u16 frame_count;
static volatile u16 dbg[24];
static volatile u16 meter[6];
static volatile u16 running,ready;
static u8 *pic[5],*type,*pcm,*trail;
static u16 *list[2],*pending,*q,*sprites[2];
static u16 crossed;
static inline void put(u16 reg,u16 val){*q++=reg; *q++=val;}
static inline void ptr(u16 r,void *v){u32 a=(u32)v;put(r,a>>16);put(r+2,a);}
static void at(u16 y){
    if(y>=256 && !crossed){put(0xffdf,0xfffe);crossed=1;}
    put((y<<8)|7,0xfffe);
}
static inline s16 sn(u16 n){return sine[n&255];}
static void pause_lines(void){
    u16 a=CUST(VHPOSR)>>8;
    while(((CUST(VHPOSR)>>8)-a+256)%256<3){}
}
static void music(u16 t){
    static u16 tick,row;
    if(tick){tick--;return;}
    tick=6;
    const u16 *p=score+row*16;
    row++;
    u16 mask=0;
    for(u16 c=0;c<4;c++)if(p[4*c+3]&256)mask|=1<<c;
    if(mask){CUST(DMACON)=mask; pause_lines();}
    for(u16 c=0;c<4;c++,p+=4){
        if(c==3 && !p[3])continue;
        if(p[3]&256){
            CUSTL(AUDLC(c))=(u32)(pcm+p[0]);
            CUST(AUDLEN(c))=p[1];
            CUST(AUDPER(c))=p[2];
        }
        u16 vol=p[3]&255;
        if(t>=END-224)vol=mulu16(vol,END-t)>>8;
        CUST(AUDVOL(c))=vol;
    }
    if(mask)CUST(DMACON)=0x8000|mask;
    if(mask&8){
        pause_lines();
        CUSTL(AUDLC(3))=(u32)(pcm+sizeof(samples)-4);
        CUST(AUDLEN(3))=2;
    }
}
static void window(u16 mode,u16 start,u16 end){
    at(start);put(BPLCON0,mode);at(end);put(BPLCON0,0x200);
}
// Hires type sits between two rising curtains of lores plankton.
static void dust(u16 f,u16 edge){
    for(u16 i=0;i<4;i++){
        put(COLOR(17+i*4),0x246);put(COLOR(18+i*4),0x489);put(COLOR(19+i*4),0xace);
    }
    for(u16 i=0;i<8;i++){
        u16 *s=sprites[f&1]+4+i*180;
        ptr(SPRPT(i),s);
        for(u16 j=0;j<12;j++){
            u16 y=62+j*18+((19*i-f*(1+(i&1)))%18);
            if(y<156-edge*2||y>154+edge*2)continue;
            u16 x=289+(sn(i*35+j*51+f)>>1)+(sn(i*61+j*37)>>1);
            if(y>99&&y<213)x=i&1?141+(x&15):414+(x&15);
            *s++=(y<<8)|(x>>1);
            *s++=((y+2)<<8)|((y>>6)&4)|(((y+2)>>7)&2)|(x&1);
            *s++=0xc000;*s++=(j&1)?0x8000:0;
            *s++=0x8000;*s++=(i&1)?0x8000:0;
        }
        *s++=0;*s=0;
    }
}
static void card(u16 n,u16 f){
    u16 v=f%448,idx=(n?2:0)+(f>=448);
    u16 edge=v<447-v?v:447-v;
    if(edge>52)edge=52;
    dust(f,edge);
    u16 top=156-edge+sn(f>>1)/24;
    ptr(BPLPT(0),type+mulu16(idx,8320)+mulu16(52-edge,80));
    put(DDFSTRT,0x3c);put(DDFSTOP,0xd4);
    put(COLOR(1),0x6dc);
    if(!edge)return;
    at(top);put(BPLCON0,0x9200);
    for(u16 i=2;i<edge*2;i+=2){
        at(top+i);
        s16 y=52-edge+i;
        s16 d=y-((v&255)-60);
        if(d<0)d=-d;
        put(COLOR(1),d<8?0xfff:y<48?0x9ff-((y>>3)*0x110):y<53?0xfda:0xf97-((y-53)>>3)*0x11);
    }
    at(top+2*edge);put(BPLCON0,0x200);
}
static void unpack(const u8 *src,u8 *dst,u32 bytes){
    u8 *end=dst+bytes;
    while(dst<end){
        u16 n=*src++;
        if(n<128){do{*dst++=*src++;}while(n--);}
        else{
            u16 distance=(src[0]<<8)+src[1];src+=2;
            u8 *p=dst-distance;
            n-=125;
            do{*dst++=*p++;}while(n--);
        }
    }
}
static u16 delay[2][256];
static void painting(u16 id,u16 f,u16 crop){
    u16 *pal=(u16*)pic[id];
    for(u16 i=1;i<16;i++)put(COLOR(i),pal[i]);
    if(id==3)put(COLOR(1),0xddb+((sn(f*2)+128)>>7)*0x110);
    if(id==4)put(COLOR(1),0x899+((sn(f*3)+128)>>6)*0x111);
    u16 y0=id==1?f/14:id==3?64-f/14:32+(sn((f>>2)+64)>>2);
    u8 *p=pic[id]+32+mulu16(y0+crop,42);
    for(u16 b=0;b<6;b++){ptr(BPLPT(b),p);p+=12096;}
    put(DDFSTRT,0x30);put(BPLCON1,0x77);
    at(60+crop);put(BPLCON0,0x6a00);
    u16 y=id==1?190-y0:crop;
    if(y<crop)y=crop;
    u16 phase=f*(id==1?3:5),step=id==1?1:3;
    const u16 *wave=delay[id!=1];
    for(;y<HEIGHT-crop;y+=step){
        if(y>crop)at(60+y);
        put(BPLCON1,wave[phase&255]);
        phase+=id==1?11:7;
    }
    at(284-crop);put(BPLCON0,0x200);
}
#include "ocean.h"
#include "effects.h"
static void render(u16 t){
    u16 n=t/LEN,f=t%LEN;
    u16 edge=f<895-f?f:895-f;
    u16 crop=edge>=56?0:112-2*edge;
    u16 bank=t&1;
    if(n==3|| (n==6&&f>=560)){
        u16 lens=n==6;
        if(ready>=(lens?8:5)){tunnel(lens?f-560:f,lens);return;}
        dbg[13]++;
    }
    if(n==6)crop=f<56?112-2*f:f>=520?(f-520)*2:0;
    q=list[bank];crossed=0;
    put(BPLCON0,0x200);put(COLOR(0),0);
    put(DIWSTRT,0x2c81);put(DIWSTOP,0x2cc1);
    put(DDFSTRT,0x38);put(DDFSTOP,0xd0);
    put(BPLCON1,0);put(BPLCON2,0x24);put(BPL1MOD,0);put(BPL2MOD,0);
    for(u16 i=0;i<8;i++)ptr(SPRPT(i),sprites[bank]);
    if(n==0||n==8)card(n,f);
    else if(crop<112){
        u16 id=n==1?1:n==2?2:n==4?3:n==6?4:0;
        if((id==4?7:id)>ready)dbg[13]++;
        else if(id==2)reef(f,crop,bank);
        else if(id)painting(id,f,crop);
        else if(n==5){if(ready>=6)gem(f,crop);else dbg[13]++;}else swarm(f,crop);
    }
    put(0xffff,0xfffe);pending=list[bank];
}
void vbl_interrupt(void){
    static u16 t;
    frame_count++;
    if(!running)return;
    CUSTL(COP1LC)=(u32)pending;CUST(COPJMP1)=0;
    if(t==END){
        CUST(DMACON)=15;
        for(u16 c=0;c<4;c++)CUST(AUDVOL(c))=0;
        running=0;return;
    }
    music(t);
    render(t);
    u16 line=raster_line(),s=t/LEN;
    if(line>dbg[4+s])dbg[4+s]=line;
    if(CUST(INTREQR)&32){meter[3]++;meter[5]=t;}
    meter[2]++;meter[4]=t++;
}
static void *chip(u32 bytes){
    void *p=sys_alloc(bytes,MEMF_CHIP|MEMF_CLEAR);
    if(!p)for(;;)CUST(COLOR(0))=0xf00;
    return p;
}
int main(void){
    pic[1]=chip(72608);pic[2]=chip(89600);
    pic[3]=chip(72608);pic[4]=chip(72608);
    chunk[0]=chip(8704);chunk[1]=chip(8704);setup(); u8 *lz=(u8*)mapdata;
    if(!lz)for(;;)CUST(COLOR(0))=0xf80;
    for(u16 i=0;i<256;i++){
        s16 a=sn(i)+sn(i*2+17);
        delay[0][i]=(8+(a>>5))*17;
        delay[1][i]=(8+(a>>6))*17;
    }
    for(u16 i=0;i<2;i++){list[i]=chip(4096);sprites[i]=chip(4200);}
    type=chip(sizeof(titles));pcm=chip(sizeof(samples));trail=pic[2]; ball=chip(256);init_fx();
    void *buf=chip(LOAD_TRACKBUF),*stage=sys_alloc(load_staging_size(),0);
    if(!stage)for(;;)CUST(COLOR(0))=0xff0;
    for(u32 i=0;i<sizeof(titles);i++)type[i]=titles[i];
    for(u16 i=0;i<sizeof(samples);i++)pcm[i]=samples[i];
    dbg[0]=0x4442;dbg[1]=0x4721;meter[0]=0x4449;meter[1]=0x5645;
    sys_take();load_init(buf,stage);
    pending=list[1];pending[0]=BPLCON0;pending[1]=0x200;
    pending[2]=COLOR(0);pending[3]=0;pending[4]=pending[5]=0xffff;
    CUSTL(COP1LC)=(u32)pending;CUST(COPJMP1)=0;
    CUST(DMACON)=0x83e0;
    dbg[2]=1;running=1;
    load_file(FILE_SURFACE,lz);unpack(lz,pic[1],72608);ready=1;dbg[14]=frame_count;
    load_file(FILE_REEF,pic[2]);
    load_file(FILE_SHOAL,tex);
    while(frame_count<902){}
    fish_init();ready=2;dbg[15]=frame_count;
    load_file(FILE_CITY,lz);unpack(lz,pic[3],72608);ready=3;dbg[16]=frame_count;
    loadmaps();
    for(u32 j=0;j<89600;j++)trail[j]=0;
    plankton();while(frame_count<3586){}
    load_file(FILE_GLASS,tex);unpack((u8*)tex,(u8*)mapdata,121856);ready=6;dbg[20]=frame_count;
    load_file(FILE_WHALE,tex);unpack((u8*)tex,pic[4],72608);ready=7;dbg[17]=frame_count;
    while(frame_count<5379){}
    load_file(FILE_LENS,mapdata);
    u16 *s=mapdata+24*1824;
    for(u16 i=0;i<2;i++){
        u16 *d=tex+mulu16(i,16384);
        for(u16 j=0;j<8192;j++)d[j+8192]=d[j]=*s++;
    }
    ready=8;dbg[21]=frame_count;dbg[3]=8;
    load_motor_off();dbg[18]=load_retries;
    for(;;){}
}
