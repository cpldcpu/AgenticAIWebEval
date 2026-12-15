// MOLT / Latent 03
#include "hw.h"
#include "data.h"
#define PL (44*208)
#define FIELD (76UL*256)
#define SIZE 56000UL
#define END 3072
static u8 *pool,*plate[13][2],*field[2],*dots[3],*light[2],*silence;
static u16 *list[2];
static u8 *take(u32 n){u8 *p=pool;pool+=n;return p;}
extern void dust(u8 *,const s8 *,u32,u32);

static const s8 *const waves[]={bass,reed,glass,minor,major,kick,snare,hat};
static const u16 lengths[]={sizeof bass,sizeof reed,sizeof glass,sizeof minor,sizeof major,sizeof kick,sizeof snare,sizeof hat};
static u8 *sample[8];
volatile u16 frame_count;
static volatile u16 running;
static volatile u16 vol[4];
static u16 voice[4],period[4],tick;
static const u16 *event=score;
static void music(u16 f){
    u16 mask=0;
    if(!tick){
        for(u16 c=0;c<4;c++) if(event[c*3]) mask|=1<<c;
        CUST(DMACON)=mask;
        u16 line=raster_line();
        while((u16)(raster_line()-line)<7){}
    }
    for(u16 c=0;c<4;c++){
        if(mask&(1<<c)){
            u16 k=voice[c]=event[c*3+1];
            CUSTL(AUDLC(c))=(u32)sample[k];
            CUST(AUDLEN(c))=lengths[k]>>1;
            period[c]=event[c*3];
            vol[c]=event[c*3+2]<<4;
        }else{
            if(voice[c]>=5){
                CUSTL(AUDLC(c))=(u32)silence;
                CUST(AUDLEN(c))=2;
            }else{
                u16 rate=voice[c]==2?3:voice[c]==0?5:6;
                vol[c]-=(vol[c]+((1<<rate)-1))>>rate;
            }
        }
        CUST(AUDPER(c))=period[c]+(voice[c]==1?(sn[(u8)(f*7)]>>5):0);
        u16 v=vol[c]>>4;
        if(f>=END-64)v=(v*(END-f))>>6;
        if(f>=1896 && f<1920)v=(v*(1920-f))>>5;
        CUST(AUDVOL(c))=v;
    }
    if(mask)CUST(DMACON)=0x8000|mask;
    if(++tick==6){tick=0;event+=12;}
}
void vbl_interrupt(void){
    if(running && frame_count<END)music(frame_count);
    frame_count++;
}
// Six slots. Expand the next engraving over a retired one in small strips.
static void decode(u16 i,u16 first,u16 count){
    for(u16 b=0;b<2;b++){
        u16 full=i==0||i==2||i==4;
        const u8 *src=art[i][b]+first*(full?40:20);
        u8 *dst=plate[i][b]+first*44;
        if(i==11)dst+=44*5+8;
        for(u16 y=0;y<count;y++,dst+=44){
            if(full){
                for(u16 j=1;j<41;j++)dst[j]=*src++;
            }else for(u16 j=2;j<22;j++){
                u8 v=*src++;
                dst[j-1]=v;dst[42-j]=rev[v];
            }
        }
    }
}
static void prepare(void){
    silence=take(4);
    for(u16 i=0;i<8;i++){
        sample[i]=take(lengths[i]);
        for(u16 j=0;j<lengths[i];j++)sample[i][j]=waves[i][j];
    }
    for(u16 i=0;i<6;i++)decode(i<4?i:i+6,0,208);
    for(u16 b=0;b<2;b++){
        u8 *dst=field[b];
        for(u16 y=0;y<256;y++){
            const u8 *src=(b?silk:rings)+((y<128?y:255-y)<<4);
            for(u16 j=0;j<76;j++){
                u16 k=j&31;
                *dst++=k<16?src[k]:rev[src[31-k]];
            }
        }
        list[b]=(u16*)take(2048);
        light[b]=take(PL);
    }
    for(u16 j=0;j<3;j++)dots[j]=take(PL);
}
static const u16 inks[][7]={
    // ground, hatch, weave, crossing, shadow, silk, paper
    {0x102,0x315,0x213,0x634,0x101,0xf54,0xffc},
    {0x012,0x034,0x023,0x066,0x001,0x4ca,0xffc},
    {0x110,0x331,0x231,0x553,0x010,0xcd4,0xffc},
    {0x102,0x324,0x214,0x536,0x101,0xf75,0xfec},
    {0x102,0xa13,0x215,0xf84,0x102,0xf31,0xffc},
    {0x113,0x235,0x124,0x458,0x101,0xf56,0xffc},
    {0x102,0x403,0x214,0x715,0x101,0x7ed,0xffe},
    {0x102,0x315,0x213,0x634,0x101,0xf54,0xffc}
};
static u16 shade(u16 rgb,u16 v){
    return ((((rgb&0xf0f)*v)>>4)&0xf0f)|((((rgb&0xf0)*v)>>4)&0xf0);
}
#define MOVE(r,v) do{*p++=(r);*p++=(v);}while(0)
static void pointer(u16 **pos,u16 n,u8 *a){
    u16 *p=*pos;
    MOVE(BPLPT(n),(u32)a>>16);MOVE(BPLPT(n)+2,(u16)(u32)a);
    *pos=p;
}
static void screen(u16 side,u16 f,u16 part,u16 t){
    u16 *p=list[side];
    u16 fade=t<16?t:t>367?383-t:16;
    u16 beat=24-(t%24);
    u16 pic=part<4?part:part==7?4:part==4?10:5;
    u16 hatch=0;
    if(part==1 && t>=288){
        hatch=((t-288)*9>>3)&~3;
        if(hatch>104)hatch=104;
        fade=16;
    }
    if(part==2 && t<16)fade=16;
    u16 lake=(part==6 && t>=192)||part==7;
    u16 crop=0,flight=0;
    s16 bank=0;
    if(!part && t<64)crop=102-((t*13)>>3);
    if(part==1||part==3){
        // A short impulse follows each bass attack.
        bank=(vol[0]>>7);
    }
    if(part==4){
        // The narrow slit is an actual change of the PAL display window.
        s16 d=(s16)t-167;
        if(d<0)d=-d;
        if(t<22)crop=102-(t*19>>2);
        else if(d<15)crop=102-d*7;
        else if(t>340)crop=((t-340)*19)>>3;
        if(t>=16)fade=16;
    }
    if(part==5||part==6){
        u16 phase=part==5?t*4+128:t*6;
        s16 fold=sn[(u8)(phase+64)];
        pic=5+((fold+128)>>6);
        if(fold>112 && part==5)pic=9;
        if(part==6 && t>168 && t<192)fade=(192-t)*2/3;
        if(part==5 && t<96)pic=5;
        if(part==5 && t<20)fade=16;
        if(part==5 && t>346)pic=5;
        crop=5;
        flight=5+(sn[(u8)(f*2)]>>5);
        bank=sn[(u8)f]>>5;
    }
    if(lake){
        pic=12;crop=flight=0;
        fade=part==6?(t<208?t-192:16):(t>335?(383-t)/3:16);
    }
    u16 x=128+sn[(u8)(f*2)],y=24+(sn[(u8)(f+43)]>>3);
    u16 z=24+(sn[(u8)(f*3+90)]>>3);
    MOVE(BPLCON0,0x5200);MOVE(BPLCON2,0x24);
    MOVE(DIWSTRT,0x4481+(crop<<8));MOVE(DIWSTOP,0x14c1-(crop<<8));
    MOVE(DDFSTRT,0x30);MOVE(DDFSTOP,0xd0);
    MOVE(BPL1MOD,2);MOVE(BPL2MOD,34);
    u16 start=44*(flight?flight:crop);
    pointer(&p,0,plate[pic][0]+start);
    pointer(&p,2,plate[pic][1]+start);
    pointer(&p,4,light[side]+start);
    if(lake){
        MOVE(BPL2MOD,2);
        pointer(&p,1,plate[4][0]);
        pointer(&p,3,plate[4][1]);
        x=7;
    }else if(part==4){
        // The socket masks a second independently scrolling two-plane image.
        x=56+(sn[(u8)(t*2)]>>2);
        u16 offset=44*(crop+5+(sn[(u8)(t*3)]>>5))+((x>>4)<<1);
        MOVE(BPL2MOD,2);
        pointer(&p,1,plate[11][0]+offset);
        pointer(&p,3,plate[11][1]+offset);
    }else{
        pointer(&p,1,field[part==2]+(y+crop)*76+((x>>4)<<1));
        pointer(&p,3,field[part==6?0:1]+(z+crop)*76+((x>>4)<<1));
    }
    const u16 *ink=inks[part];
    u16 credits=part==7?(t<64?t>>2:16):0;
    u16 dusk=fade;
    if(credits)dusk=(fade*(16-credits))>>4;
    MOVE(COLOR(0),0);
    for(u16 i=1;i<32;i++){
        u16 a=(i&1)+((i>>1)&2),b=((i>>1)&1)+((i>>2)&2);

        u16 color=a?ink[3+a]:ink[b];
        if(i&16)color=a?(a==1?ink[5]:ink[6]):(beat>18?0xfff:ink[6]);
        if(part==0||part==7)color=a?ink[3+a]:((i&16)?0x924:shade(ink[b],11));
        if(part==4){
            static const u16 iris[]={0xfda,0x101,0xf32,0xffe};
            color=a==3?iris[b]:a?ink[3+a]:(i&16)?0x822:ink[0];
        }
        if(part==2||part==6||part==7){
            if(i&16)color=a?ink[4]:(part==7?0xf75:ink[6]);
        }
        // Paper-white downbeat. Let the flock take over in the last bar.
        if(part==5 && t<12)color=a?0xffe:0xb74;
        if(lake){
            static const u16 duskInk[]={0,0x514,0x824,0xffc};
            color=shade(duskInk[a],dusk);
            if(i&16)color=a==3?0x201:0xfd9;
            if(credits && b)color=shade(b==3?0xffc:0xf63,credits);
        }
        MOVE(COLOR(i),shade(color,fade));
    }
    // Per-band refraction and a moving band of light in the midtone ink.
    for(u16 j=0;j<208;j+=4){
        u16 v=j+68;
        if(v==256)MOVE(0xffdf,0xfffe);
        MOVE((v<<8)|7,0xfffe);
        // Uncover the next engraving from the centre out. Both DMA
        // pointers must be set before fetch starts on this scanline.
        if(hatch && (j==104-hatch || j==104+hatch)){
            u16 layer=j<104?2:1;
            pointer(&p,0,plate[layer][0]+j*44);
            pointer(&p,2,plate[layer][1]+j*44);
        }
        s16 w=sn[(u8)(j+f*3)];
        u16 shift=8+(w>>(part==3?4:6));
        if(!flight && bank)shift=8+((w*bank)>>7);
        if(flight)shift=8+bank+((s16)(j-104)*bank>>7);
        if(part==4)shift=8;
        if(t<32 && !flight && part!=4)shift=8+((w*(32-t))>>9);
        if(part==0)shift=8;
        if(lake)shift=j<152?8:8+(w>>4);
        MOVE(BPLCON1,((15-(x&15))<<4)|shift);
        u16 glow=12+(sn[(u8)(j+f*2)]>>5);
        u16 mid=shade(ink[5],(glow*fade)>>4);
        if(lake){
            static const u16 sky[]={0x113,0x224,0x325,0x535,0x735,0x934,0xb44,0xd54,0xe64,0xf85,0xf96,0xfa7,0xf76};
            u16 skycol=shade(sky[j<152?j/12:(207-j)/6],dusk);
            if(!credits){
                MOVE(COLOR(6),skycol);MOVE(COLOR(12),skycol);MOVE(COLOR(14),skycol);
            }
            mid=skycol;
        }
        if(part==5 && t<12)mid=0xffe;
        MOVE(COLOR(4),mid);
        if(part==1||part==3||part==5){
            // Reflect the lower field below a rippling horizon.
            if(j==108)MOVE(BPL2MOD,(u16)-118);
            if(j>=108)MOVE(COLOR(2),shade(ink[3],(glow*fade)>>4));
        }
        if(part==3 && t>264){
            // The rip starts white and cools to the red of the eye.
            u16 heat=sn[(u8)(j+f*3)]+128;
            MOVE(COLOR(0),shade(t<302?0xfab:0xe32,((heat>>5)+8)*fade>>4));
        }
        if(!j && !crop && !lake)MOVE(COLOR(0),shade(ink[0],fade));
    }
    MOVE(0x1407,0xfffe);MOVE(COLOR(0),0);
    MOVE(0xffff,0xfffe);
}
static void swarm(u8 *plane,u16 f,u16 part){
    for(u16 i=0;i<32;i++){
        u16 near=i&1,phase=f+i*73;
        u16 x=(phase*(near?3:2))&511;
        if(x>332)continue;
        u16 y=98+(sn[(u8)(phase+i*41)]>>1)+(sn[(u8)(f*2+i*11)]>>2);
        if(part==2)y=4+(y>>2);
        if(part==6 && f>=2496)y=(y>>1)+16;
        if(part==7)y=i&2?y>>2:151+(y>>2);
        u16 frame=((phase>>(near?2:3))&3)+(near<<2);
        const u16 *mask=flock+frame*12;
        u32 *d=(u32*)(plane+y*44+((x>>4)<<1));
        u16 sh=16-(x&15);
        for(u16 j=0;j<(near?12:6);j++,d+=11)*d|=(u32)*mask++<<sh;
    }
}
// Two antipodal threads around a spindle. Tilt in the YZ plane
// projects the depth component back onto the long axis.
static void spindle(u8 *plane,u16 f,u16 part){
    s16 lean=sn[(u8)f]>>1;
    s16 r=part==1?54+(sn[(u8)(f*3)]>>3):43;
    u16 phase=f*4;
    for(s16 i=0;i<80;i++){
        s16 radius=r+((s16)sn[(u8)(i*2)]>>2);
        s16 dx=muls16(radius,sn[(u8)phase])>>7;
        s16 dz=muls16(radius,sn[(u8)(phase+64)])>>7;
        s16 dy=muls16(dz,lean)>>8;
        s16 y=24+i*2;
        for(u16 k=0;k<2;k++){
            u16 x=168+dx;
            u8 *a=plane+44*(y+dy)+(x>>3);
            u8 dot=128>>(x&7);
            *a|=dot;
            if(dz>0)a[44]|=dot;
            dx=-dx;dy=-dy;dz=-dz;
        }
        phase+=part==1?5:11;
    }
}
static void spores(u16 side,u16 f,u16 part){
    static u16 slot;
    u8 *dst=dots[slot];
    if(++slot==3)slot=0;
    wait_blit();
    CUSTL(BLTCON0)=0x01000000;
    CUST(BLTDMOD)=0;CUSTL(BLTDPT)=(u32)dst;
    CUST(BLTSIZE)=(208<<6)|22;
    static const u16 steps[]={0x0503,0x0704,0x0207,0x0902,0x0b07,0x0305,0x0803,0x0503};
    u16 step=steps[part];
    wait_blit();
    if(part==2||part==6||part==7){
        swarm(dst,f,part);
        CUSTL(BLTCON0)=0x09f00000;
        CUSTL(BLTAFWM)=0xffffffff;
        CUST(BLTAMOD)=0;
        CUSTL(BLTAPT)=(u32)dst;
        CUSTL(BLTDPT)=(u32)light[side];
        CUST(BLTSIZE)=(208<<6)|22;
        return;
    }
    if(part==1||part==3)spindle(dst,f,part);
    else dust(dst,sn,((u32)(u8)(f*3)<<16)|(u8)(f*2),((u32)(step>>8)<<16)|(step&255));
    CUSTL(BLTCON0)=0x0ffe0000;
    CUSTL(BLTAFWM)=0xffffffff;
    CUSTL(BLTAMOD)=0;CUSTL(BLTCMOD)=0;
    CUSTL(BLTAPT)=(u32)dots[0];CUSTL(BLTBPT)=(u32)dots[1];
    CUSTL(BLTCPT)=(u32)dots[2];CUSTL(BLTDPT)=(u32)light[side];
    CUST(BLTSIZE)=(208<<6)|22;
}
// In-place scrolling away from the seam. The source and destination
// coincide. Traverse each half from the centre out, with a blank edge
// word so no carry enters the following scanline.
static void split(u16 pixels){
    for(u16 b=0;b<2;b++)for(u16 left=0;left<2;left++){
        u8 *start=plate[3][b]+(left?PL-24:22);
        wait_blit();
        CUST(BLTCON0)=0x09f0|(pixels<<12);
        CUST(BLTCON1)=left?2:0;
        CUSTL(BLTAFWM)=0xffff0000;
        CUST(BLTADAT)=0;
        CUST(BLTAMOD)=22;CUST(BLTDMOD)=22;
        CUSTL(BLTAPT)=(u32)start;
        CUSTL(BLTDPT)=(u32)start;
        CUST(BLTSIZE)=(208<<6)|11;
    }
}
extern u8 *bootbuf;
int main(void){
    u8 *mem=pool=sys_alloc(SIZE,MEMF_CHIP|MEMF_CLEAR);
    if(!mem)return 0;
    for(u16 b=0;b<2;b++){
        field[b]=bootbuf?bootbuf+b*FIELD:sys_alloc(FIELD,MEMF_CHIP);
        if(!field[b])goto cleanup;
        for(u16 i=0;i<6;i++){
            plate[i][b]=sys_alloc(i==5?PL+440:PL,MEMF_CHIP|MEMF_CLEAR);
            if(!plate[i][b])goto cleanup;
        }
    }
    for(u16 b=0;b<2;b++){
        plate[10][b]=plate[4][b];
        plate[11][b]=plate[5][b];
        for(u16 j=0;j<5;j++)plate[j+5][b]=plate[j][b];
        plate[4][b]=plate[11][b];
        plate[12][b]=plate[9][b];
    }
    prepare();
    sys_take();
    CUST(BPLCON0)=0x200;
    CUST(COLOR(0))=0;
    CUST(DMACON)=0x8240;
    frame_count=0;running=1;
    u16 side=0,last=0,row=0,opened=0;
    while(frame_count<END && (*(volatile u8*)0xbfe001&64)){
        u16 f=frame_count,part=f/384,t=f%384;
        if(part>=8)break;
        if(part!=last){last=part;row=0;}
        if(part && part<=6 && row<208){
            if(part==6)decode(12,row,8);
            decode(part==6?4:part+4,row,8);
            row+=8;
        }
        if(part==3 && t>264){
            u16 dt=t-264;
            u16 target=dt*dt>>6;
            if(target>opened){
                u16 shift=target-opened;
                if(shift>15)shift=15;
                split(shift);
                opened+=shift;
            }
        }
        spores(side,f,part);
        screen(side,f,part,t);
        wait_blit();
        wait_vbl();
        CUSTL(COP1LC)=(u32)list[side];
        CUST(COPJMP1)=0;
        CUST(DMACON)=0x8180;
        side^=1;
    }
    running=0;
    if(bootbuf){
        CUST(DMACON)=0x7fff;
        CUST(COLOR(0))=0;
        CUST(BPLCON0)=0x200;
        for(;;)wait_vbl();
    }
    sys_restore();
    for(u16 b=0;b<2;b++){
        plate[4][b]=plate[10][b];plate[5][b]=plate[11][b];
    }
cleanup:
    for(u16 b=0;b<2;b++){
        if(!bootbuf && field[b])sys_free(field[b],FIELD);
        for(u16 i=0;i<6;i++)if(plate[i][b])sys_free(plate[i][b],i==5?PL+440:PL);
    }
    sys_free(mem,SIZE);
    return 0;
}



