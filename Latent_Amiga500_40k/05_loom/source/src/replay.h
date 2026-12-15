#include "song.h"
static u8 *samples[14],*blank;
static const u16 *row=steps;
static volatile u16 vol[4],ins[4],age[4];
static u16 per[4],fx[4],tick;
static volatile u16 thump,snap;
static void music(u16 f){
    u16 mask=0;
    if(!tick){
        for(u16 c=0;c<4;c++)if(row[c*2])mask|=1<<c;
        CUST(DMACON)=mask;
        u16 line=raster_line();
        while((u16)(raster_line()-line)<7){}
    }
    if(thump)thump--;
    if(snap)snap--;
    for(u16 c=0;c<4;c++){
        if(mask&(1<<c)){
            u16 code=row[c*2],cmd=row[c*2+1],k=code>>12;
            ins[c]=k;age[c]=0;per[c]=code&4095;
            vol[c]=(cmd&255)<<4;fx[c]=cmd>>8;
            CUSTL(AUDLC(c))=(u32)samples[k];
            CUST(AUDLEN(c))=lengths[k]>>1;
            if(!k)thump=12;
            if(k==1||k==3)snap=8;
        }else{
            age[c]++;
            if(ins[c]<4||ins[c]>=12){
                CUSTL(AUDLC(c))=(u32)blank;
                CUST(AUDLEN(c))=2;
            }else{
                u16 decay=fx[c]==4?3:fx[c]==2?5:4;
                vol[c]-=(vol[c]+((1<<decay)-1))>>decay;
            }
        }
        u16 p=per[c];
        if(fx[c]==3)p+=sine[(u8)(age[c]*10)]>>5;
        if(fx[c]==1&&age[c]==0)p-=p>>4;
        CUST(AUDPER(c))=p;
        u16 v=vol[c]>>4;
        if(f>=END-64)v=(v*(END-f))>>6;
        CUST(AUDVOL(c))=v;
    }
    if(mask)CUST(DMACON)=0x8000|mask;
    if(++tick==5){row+=8;tick=0;}
}
