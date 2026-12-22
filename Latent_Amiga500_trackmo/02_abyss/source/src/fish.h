static u16 *mapdata,*tex;
static void fish_init(void){
    static const u16 shape[]={0x8000,0,0x4200,0x07c0,0x3fc0,0x1ff0,0x27e0,0x0ff0,0x43c0,0,0x8000,0};
    for(u16 b=0;b<2;b++)for(u16 i=0;i<6;i++){
        u16 *s=sprites[b]+4+i*340;
        for(u16 j=0;j<24;j++,s+=14)for(u16 k=0;k<12;k++)s[k+2]=shape[k];
        s[0]=s[1]=0;
    }
}
static void shoal(u16 f,u16 crop,u16 bank){
    static const u16 colors[]={0x189,0x4fe,0xffd,0x158,0x2ad,0x8fe,0xb47,0xf97,0xffb};
    for(u16 i=0;i<9;i++)put(COLOR(17+i+(i/3)),colors[i]);
    const u16 *p=tex+mulu16(f%168,288);
    for(u16 i=0;i<6;i++){
        u16 *s=sprites[bank]+4+i*340;
        ptr(SPRPT(i),s);
        for(u16 j=0;j<24;j++,s+=14){
            s[0]=*p++;s[1]=*p++;
        }
    }
}
