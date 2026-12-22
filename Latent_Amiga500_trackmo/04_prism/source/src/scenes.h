static u16 fade(u16 col,u16 k){
    if(k>=16)return col;
    return ((mulu16(col&0xf0f,k)>>4)&0xf0f)|((mulu16(col&0xf0,k)>>4)&0xf0);
}
static void palette(const u16 *pal,u16 n,u16 k){
    for(u16 i=0;i<n;i++)put(COLOR(i),fade(pal[i],k));
}
static void planes(u8 *base,u16 n,u16 stride){
    for(u16 i=0;i<n;i++){ptr(BPLPT(i),base);base+=stride;}
}
static void mod(s16 d){put(BPL1MOD,d);put(BPL2MOD,d);}
static void window(u16 y,u16 h,u16 n,u16 extra){
    put(BPLCON0,0x200|(n<<12));put(BPLCON1,0);put(BPLCON2,0x24);
    put(DIWSTRT,(y<<8)|129);put(DIWSTOP,((y+h)<<8)|193);
    put(DDFSTRT,extra?0x30:0x38);put(DDFSTOP,0xd0);mod(0);
}
static void logo(u16 t,u16 len){
    u16 k=(t<len-t?t:len-t);
    u16 y=76+(sn(t)>>4);
    window(y,176,4,1);
    palette(metal,16,k>>1);
    planes((u8*)work,4,3696);
    for(u16 i=0;i<88;i+=3){
        at(y+i);
        put(BPLCON1,(8+(sn(t*3+i*2)>>(k<64?4:6)))*17);
    }
    // Reverse the source walk on the last line, then darken the reflection.
    mod(-84);
    at(y+88);
    for(u16 i=1;i<16;i++)put(COLOR(i),fade(metal[i],k<32?k>>2:8));
    for(u16 i=89;i<176;i+=3){
        at(y+i);
        put(BPLCON1,(8+(sn(t*4+i*3+((i-89)*(i-89)>>5))>>4))*17);
    }
}
static s8 sine2[512];
void helix_lines(u16 *,s8 *,u32,u32,u32);
static void twist(u16 t){
    window(60,224,5,1);
    palette(alloy,32,(t<576?t:1152-t)>>1);
    put(BPLCON1,0x77);
    u16 phase=t*3,step=220+sn(t>>1)*2;
    u16 off=((phase+sn(t*2))&511)*42;
    planes(turn[0]+off,5,21504);
    helix_lines(q,sine2+((t*2+1)&255),(u16)(phase<<7),step,off);
    q+=224*6+2;
}
static void plasma(u16 t){
    window(44,256,4,1);mod(18);
    u16 scroll=0;
    for(u16 i=0;i<2;i++){
        u16 x=72+(sn(t+(i?83:0))>>1);
        u16 y=72+(sn((i?t*3:t*2)>>1)>>1);
        u8 *s=turn[1]+y*60+(x>>4)*2;
        ptr(BPLPT(i),s);ptr(BPLPT(i+2),s+48000);
        scroll|=(15-(x&15))<<(i*4);
    }
    put(BPLCON1,scroll);
    for(u16 i=0;i<16;i++){
        u16 a=(i&1)+((i>>1)&2),b=((i>>1)&1)+((i>>2)&2);
        u16 c=spectrum[((t>>1)+4*(a+b)+(16+(sn(t>>1)>>4))*((a-b)&3))&63];
        put(COLOR(i),fade(i?c:0x102,(t<768?t:1536-t)>>1));
    }
}
static void cover(u16 t){
    u16 k=(t<360?t:720-t);
    // Open from the centre. Keep the end of DIW beyond line 255 on OCS.
    window(68,208,5,0);
    planes(picture,5,8320);
    palette(painting,32,k>>2);
    put(BPLCON0,0x200);
    u16 crop=k<104?104-k:0;
    if(crop){
        planes(picture+crop*40,5,8320);
        at(68+crop);put(BPLCON0,0x5200);
        at(276-crop);put(BPLCON0,0x200);
    }else{
        put(BPLCON0,0x5200);
        // A narrow light sweeps over the chrome highlights.
        u16 y=(t-104)%192;
        if(y<168){
            at(79+y);
            for(u16 i=20;i<32;i++)put(COLOR(i),painting[i]|0x557);
            at(85+y);
            for(u16 i=20;i<32;i++)put(COLOR(i),painting[i]);
        }
    }
}
void road_lines(u16 *,s32);
static void highway(u16 t){
    u16 end=1920-t;
    u16 k=(t<end?t:end)>>1;
    window(44,256,4,1);
    put(DDFSTRT,0x38);
    if(t<960){
        planes(turn[1],4,4480);
        palette(sunset,16,(960-t<32?(960-t)>>1:k));
    }else{
        put(BPLCON0,0x1200);
        ptr(BPLPT(0),turn[1]+17920+((t-960)*19/20)*40);
        put(COLOR(0),0);put(COLOR(1),fade(0xbff,k));
    }
    at(156);put(BPLCON0,0x200);
    for(u16 i=0;i<32;i++)
        put(COLOR(i),fade(i?asphalt[(i&16)|((i+t)&15)]:0x013,k));
    put(DDFSTRT,0x30);
    planes(turn[0]+8,5,8640);
    at(159);put(BPLCON0,0x5200);
    road_lines(q,(sn(t)+sn(t*2)/2)/2);
    q+=141*8+2;
}
static void scene(u16 t){
    u16 *p=fx[t&1];
    q=p;crossed=0;
    if(t<768)logo(t,768);
    else if(t<1920&&ready>=2)twist(t-768);
    else if(t>=1920&&t<3456&&ready>=3)plasma(t-1920);
    else if(t>=3456&&t<4176&&ready>=5)cover(t-3456);
    else if(t>=STOP&&t<5760&&ready>=10)logo(t-STOP,384);
    else if(t>=5760&&t<END&&ready>=13)highway(t-5760);
    else{
        put(BPLCON0,0x200);put(COLOR(0),0);
        if(t>=4176&&t<START){
            u16 h=(t-4176)*2;
            at(170-h);put(COLOR(0),fade(0x7ef,h>>2));
            at(174+h);put(COLOR(0),0);
        }
    }
    put(0xffff,0xfffe);
    pending=p;
}
void vbl_interrupt(void){
    frame_count++;
    if(!running)return;
    u16 t=clock50;
    u16 start=now();
    if(t>=START&&t<STOP&&ready>=9){
        u16 f=t-START;
        pending=knot(f>=576?f-576:f,f>=576);
        if(f>=576){
            for(u16 i=1;i<16;i++){
                u16 c=colors[i];
                pending[31+i*2]=((c&15)<<8)|(c>>4);
            }
        }
    }
    CUSTL(COP1LC)=(u32)pending;CUST(COPJMP1)=0;CUST(DMACON)=0x8380;
    if(t==END){
        CUST(DMACON)=15;running=0;dbg[30]=load_retries;return;
    }
    clock50=t+1;
    music(t);
    if(t+1<START||t+1>=STOP)scene(t+1);
    peak(20+t/960,start-now());
    dbg[29]=t;
    if(raster_line()>300)dbg[28]++;
}
static u8 *saved;
static void fetch(u16 id,u8 *dst){
    u8 *stage=(u8*)tex[0];
    u32 bytes=load_size(id);
    if(bytes>TILE*16||bytes<=4)for(;;)CUST(COLOR(0))=0xf80;
    load_file(id,stage);
    if(id==1)for(u16 i=0;i<bytes;i++)saved[i]=stage[i];
    if(*(u32*)stage!=lengths[id-1]||lz_unpack(stage+4,bytes-4,dst)!=dst+lengths[id-1])
        for(;;)CUST(COLOR(0))=0xff0;
    dbg[2]=id;
}
static void until(u16 t){while(clock50<t){}}
int main(void){
    for(u16 i=0;i<512;i++)sine2[i]=sn(i);
    dbg[0]=0x4442;dbg[1]=0x4721;
    for(u16 i=0;i<4;i++){dbg[2]=10+i;turn[i]=alloc(sizes[i],i<2?MEMF_CHIP:0);}
    for(u16 i=0;i<8;i++){cop[i]=alloc(2560,MEMF_CHIP);display(i);}
    for(u16 i=0;i<2;i++)fx[i]=alloc(4096,MEMF_CHIP);
    picture=alloc(PITCH*16,MEMF_CHIP);
    screen[0]=(u16*)picture+GUARD;
    screen[1]=screen[0]+PITCH*4;
    work=alloc(WORDS*8,MEMF_CHIP);
    tex[0]=alloc(TILE*16,MEMF_CHIP);
    tex[1]=tex[0]+2*TILE;
    tex[2]=alloc(TILE*8,0);
    pcm=alloc(sizeof(samples),MEMF_CHIP);
    for(u16 i=0;i<sizeof(samples);i++)pcm[i]=samples[i];

    void *buf=alloc(LOAD_TRACKBUF,MEMF_CHIP);
    load_init(buf,0);saved=alloc(load_size(1),0);sys_take();
    LO=255;HI=255;CRA=0x11;
    CUST(BPLCON0)=0x200;CUST(COLOR(0))=0;
    CUST(DMACON)=0x8240;
    fetch(1,(u8*)work);
    scene(0);dbg[12]=frame_count+1;running=1;
    fetch(2,turn[0]);dbg[13]=clock50;ready=2;
    fetch(3,turn[1]);dbg[14]=clock50;ready=3;
    fetch(4,turn[2]);fetch(5,picture);dbg[15]=clock50;ready=5;
    fetch(6,turn[3]);
    until(1922);fetch(7,turn[0]);dbg[16]=clock50;
    until(3458);fetch(8,turn[1]);load_motor_off();prepare();dbg[17]=clock50;
    until(4178);
    for(u16 i=0;i<PITCH*4;i++)((u32*)picture)[i]=0;
    for(u16 i=0;i<WORDS*2;i++)((u32*)work)[i]=0;
    dbg[18]=clock50;ready=9;
    u16 pose=0,style=0,age=0;
    for(u16 f=0;f<576;f++){
        u16 due=START-1+f*2;
        until(due);
        u16 start=now(),bank=f&1;
        u8 *base=turn[pose/36];
        u8 *src=base+((u32*)base)[pose%36];
        u32 *p=tex[style]+(style?(((f<288?f:-f)&31)<<4):0);
        u16 t0=now();
        map_spans(src,p,p+TILE,work);
        u16 t1=now();
        scatter(screen[bank]);
        u16 end=now();
        peak(4,start-t0);peak(5,t0-t1);peak(6,t1-end);peak(7,start-end);
        dbg[3]=f;dbg[8]=start-end;dbg[9]=raster_line();
        if(++pose==144)pose=0;
        if(++age==96){
            static const u16 next[]={1,2,1,2,0,0};
            age=0;style=next[f/96];
        }
        if(clock50>=due+2)dbg[10]++;
    }
    lz_unpack(saved+4,load_size(1)-4,(u8*)work);ready=10;
    until(STOP+2);
    fetch(9,turn[0]);fetch(10,turn[1]);fetch(11,turn[1]+17920);
    load_motor_off();dbg[19]=clock50;ready=13;
    for(;;){}
}
