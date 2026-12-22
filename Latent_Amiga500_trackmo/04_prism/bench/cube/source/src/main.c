#include "hw.h"
#include "loader.h"
#include "files.h"
#include "tables.h"

#define WORDS 1280
#define TILE 3073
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
static u16 *cop[2],*work,*screen[2];
static u8 *turn[2];
static u32 *tex[8];
void map_spans(const void *,const u32 *,const u32 *,u16 *);

static void *alloc(u32 n,u32 type){
    void *p=sys_alloc(n,type|MEMF_CLEAR);
    if(!p)for(;;)CUST(COLOR(0))=0xf00;
    return p;
}
static void prepare(void){
    for(u16 m=0;m<8;m++){
        u32 *p=tex[m];
        for(u16 face=0;face<3;face++){
            u16 tile=face==2?4:(m+face)&3;
            for(u16 j=0;j<1024;j++){
                u16 k=j;
                if(face==2)for(u16 i=0;i<(m&3);i++)k=((k&31)<<5)+31-(k>>5);
                u16 c=1+face*5+tiles[m>>2][tile][k];
                u32 mask=0;
                for(u16 b=0;b<4;b++)mask=(mask<<8)|((c>>b)&1?15:0);
                p++;p[0]=mask<<4;p[TILE]=mask;
            }
        }
    }
}
static void display(u16 bank){
    u16 *p=cop[bank];
#define MOVE(r,v) do{*p++=(r);*p++=(v);}while(0)
    MOVE(BPLCON0,0x4200);MOVE(BPLCON1,0);MOVE(BPLCON2,0x24);
    MOVE(DIWSTRT,0x2c81);MOVE(DIWSTOP,0x2cc1);
    MOVE(DDFSTRT,0x38);MOVE(DDFSTOP,0xd0);
    for(u16 i=0;i<4;i++){
        u32 address=(u32)(screen[bank]+WORDS*i);
        MOVE(BPLPT(i),address>>16);MOVE(BPLPT(i)+2,address);
    }
    for(u16 i=0;i<16;i++)MOVE(COLOR(i),colors[0][i]);
    for(u16 y=44;y<300;y+=4){
        if(y==256)MOVE(0xffdf,0xfffe);
        MOVE((y<<8)|7,0xfffe);MOVE(BPL1MOD,-40);MOVE(BPL2MOD,-40);
        MOVE(((y+3)<<8)|7,0xfffe);MOVE(BPL1MOD,0);MOVE(BPL2MOD,0);
    }
    MOVE(0xffff,0xfffe);
#undef MOVE
}
// One-word strips. Four consecutive words in work belong to four planes.
// The 51 active rows fit one 1020-word blit per plane.
static void scatter(u16 *dst){
    wait_blit();
    CUSTL(BLTCON0)=0x09f00000;
    CUSTL(BLTAFWM)=0xffffffff;
    CUST(BLTAMOD)=6;CUST(BLTDMOD)=0;
    dst+=7*20;
    for(u16 i=0;i<4;i++){
        wait_blit();
        CUSTL(BLTAPT)=(u32)(work+i);
        CUSTL(BLTDPT)=(u32)dst;
        CUST(BLTSIZE)=1020*64+1;dst+=WORDS;
    }
    wait_blit();
}
static void peak(u16 i,u16 ticks){if(dbg[i]<ticks)dbg[i]=ticks;}
void vbl_interrupt(void){frame_count++;}
int main(void){
    for(u16 i=0;i<2;i++){
        cop[i]=alloc(2048,MEMF_CHIP);
        screen[i]=alloc(10240,MEMF_CHIP);
        display(i);
    }
    work=alloc(10240,MEMF_CHIP);
    turn[0]=alloc(FILE_TURN0_SIZE,0);turn[1]=alloc(FILE_TURN1_SIZE,0);
    for(u16 i=0;i<8;i++)tex[i]=alloc(TILE*8,MEMF_CHIP);
    void *buf=alloc(LOAD_TRACKBUF,MEMF_CHIP);
    sys_take();load_init(buf,0);
    LO=255;HI=255;CRA=0x11;
    CUST(BPLCON0)=0x200;CUST(COLOR(0))=0x012;
    CUST(DMACON)=0x8240;
    dbg[0]=0x4442;dbg[1]=0x4721;
    load_file(FILE_TURN0,turn[0]);dbg[2]=1;
    load_file(FILE_TURN1,turn[1]);dbg[2]=2;load_motor_off();
    prepare();dbg[2]=3;
    u16 due=frame_count+2;
    dbg[12]=due;
    for(u16 f=0;;f++){
        while((s16)(frame_count-due)<0){}
        u16 start=now(),bank=f&1,i=f&63;
        CUSTL(COP1LC)=(u32)cop[bank^1];CUST(COPJMP1)=0;CUST(DMACON)=0x8380;
        u8 *base=turn[i>>5];
        u8 *src=base+((u32*)base)[i&31];
        u32 *p=tex[(f>>6)&7];
        for(u16 c=0;c<16;c++)cop[bank][31+2*c]=colors[f&127][c];
        wait_blit();
        u16 t0=now();
        map_spans(src,p,p+TILE,work);
        u16 t1=now();
        scatter(screen[bank]);
        u16 end=now();
        peak(4,start-t0);peak(5,t0-t1);peak(6,t1-end);peak(7,start-end);
        dbg[3]=f;dbg[8]=start-end;dbg[9]=raster_line();
        due++;
        if((s16)(frame_count-due)>=0){dbg[10]++;due=frame_count+1;}
        dbg[11]=frame_count;
    }
}
