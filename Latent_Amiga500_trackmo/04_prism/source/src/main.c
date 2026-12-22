#include "hw.h"
#include "loader.h"
#include "files.h"
#include "tables.h"
#define WORDS 1920
#define GUARD (18*20)
#define PITCH (WORDS+2*GUARD)
#define TILE 7680
#define LO (*(volatile u8 *)0xbfd400)
#define HI (*(volatile u8 *)0xbfd500)
#define CRA (*(volatile u8 *)0xbfde00)
static u16 now(void){
    u16 h,l;
    do{h=HI;l=LO;}while(h!=HI);
    return h*256+l;
}
volatile u16 frame_count;
static volatile u16 dbg[32];
static u16 *cop[8],*work,*screen[2];
static volatile u16 clock50,running,ready;
static u8 *turn[4];
static u32 *tex[3];
void map_spans(const void *,const u32 *,const u32 *,u16 *);
u8 *lz_unpack(const u8 *,u32,u8 *);

static void *alloc(u32 n,u32 type){
    void *p=sys_alloc(n,type|MEMF_CLEAR);
    if(!p)for(;;)CUST(COLOR(0))=0xf00;
    return p;
}
static void prepare(void){
    for(u16 m=0;m<3;m++){
        u32 *p=tex[m];
        for(u16 j=0;j<TILE;j++){
            u16 c=tiles[m][j];
            u32 mask=0;
            for(u16 b=0;b<4;b++)mask=(mask<<8)|((c>>b)&1?15:0);
            p[j]=mask<<4;p[j+TILE]=mask;
        }
    }
}
static void display(u16 phase){
    u16 *p=cop[phase];
#define MOVE(r,v) do{*p++=(r);*p++=(v);}while(0)
    MOVE(BPLCON0,0x4200);MOVE(BPLCON1,0);MOVE(BPLCON2,0x24);
    MOVE(DIWSTRT,0x2c81);MOVE(DIWSTOP,0x2cc1);
    MOVE(DDFSTRT,0x30);MOVE(DDFSTOP,0xd0);
    for(u16 i=0;i<4;i++){
        MOVE(BPLPT(i),0);MOVE(BPLPT(i)+2,0);
    }
    for(u16 i=0;i<16;i++)MOVE(COLOR(i),colors[i]);
    // Eight phases allow a one-scanline vertical step even with 3/2/3 repeats.
    u16 crossed=0;
    for(u16 y=44;y<300;y++){
        u16 advance=(((y-44)*3+phase)&7)>=5;
        if(y>44 && !advance && (((y-45)*3+phase)&7)<5)continue;
        if(!crossed&&y>=256){MOVE(0xffdf,0xfffe);crossed=1;}
        MOVE((y<<8)|7,0xfffe);MOVE(BPL1MOD,advance?-2:-42);MOVE(BPL2MOD,advance?-2:-42);
    }
    MOVE(0xffff,0xfffe);
#undef MOVE
}
static void scatter(u16 *dst){
    wait_blit();
    CUSTL(BLTCON0)=0x09f00000;
    CUSTL(BLTAFWM)=0xffffffff;
    CUST(BLTAMOD)=6;CUST(BLTDMOD)=0;
    for(u16 i=0;i<4;i++)for(u16 j=0;j<2;j++){
        wait_blit();
        CUSTL(BLTAPT)=(u32)(work+i+j*3840);
        CUSTL(BLTDPT)=(u32)dst;
        CUST(BLTSIZE)=960*64+1;dst+=960;
        if(j)dst+=2*GUARD;
    }
    wait_blit();
}
static void peak(u16 i,u16 ticks){if(dbg[i]<ticks)dbg[i]=ticks;}
static u16 *knot(u16 field,u16 second){
    s16 dx=pan[field][0],bias=1-3*pan[field][1];
    if(second)dx=-dx;
    u16 *p=cop[bias&7];
    p[3]=(dx&15)*17;
    u16 *src=screen[(field>>1)&1]+(bias>>3)*20-(dx>>4)-1;
    for(u16 i=0;i<4;i++){
        p[15+4*i]=(u32)src>>16;
        p[17+4*i]=(u32)src;
        src+=PITCH;
    }
    return p;
}

#include "show.h"
#define END 7680
#define START 4224
#define STOP 5376
static u8 *pcm,*picture;
static u16 *fx[2],*pending,*q;
static u16 crossed;
static inline s16 sn(u16 n){return wave[n&255];}
static inline void put(u16 reg,u16 val){*q++=reg; *q++=val;}
static inline void ptr(u16 r,void *v){u32 a=(u32)v;put(r,a>>16);put(r+2,a);}
static void at(u16 y){
    if(y>=256 && !crossed){put(0xffdf,0xfffe);crossed=1;}
    put((y<<8)|7,0xfffe);
}
static void pause_lines(void){
    u16 a=CUST(VHPOSR)>>8;
    while(((CUST(VHPOSR)>>8)-a+256)%256<3){}
}
static void music(u16 t){
    static u16 tick,row;
    if(tick){tick--;return;}
    tick=5;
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
#include "scenes.h"

