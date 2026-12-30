// solution -> routines (four orientations are made on the ST), frame lists, reference pictures
#include "s4.cpp"
typedef vector<uint8_t> By;void w16(By&b,int v){b.push_back(v>>8);b.push_back(v);}void w32(By&b,u32 v){w16(b,v>>16);w16(b,v&0xffff);}
void save(const char*n,const By&b){FILE*f=fopen((string("o/")+n).c_str(),"wb");fwrite(b.data(),1,b.size(),f);fclose(f);printf("%s %zu\n",n,b.size());}
struct Fr{vector<Frag>f;vector<Clr>c;int cyc;};
int main(int ac,char**av){N=atoi(av[1]);ball();regs();vector<Fr>R(91);FILE*f=fopen(av[2],"rb");int mc=0;for(auto&r:R){int a[3];if(fread(a,4,3,f)!=3)return 1;r.f.resize(a[0]);r.c.resize(a[1]);r.cyc=a[2];mc=max(mc,r.cyc);if(fread(r.f.data(),sizeof(Frag),a[0],f)!=(size_t)a[0]||fread(r.c.data(),sizeof(Clr),a[1],f)!=(size_t)a[1])return 1;}fclose(f);
 map<array<int,4>,int>use;for(int t=0;t<91;t++){vector<Spr>S;canon(t,S);for(auto&g:R[t].f){array<int,4>k={g.op,S[g.i].s,g.M,g.b};auto it=use.find(k);if(it==use.end())use[k]=g.a;else it->second=min(it->second,g.a);}}
 By b[2];map<array<int,5>,int>at;int loadM[16],loadO[2][16],fin,clr0;
 // endings are written as id numbers; the ST-side generator turns the marker words 0x4AFA (M) and 0x4AFB (O) into the ending of each orientation
 auto tail=[&](By&q,int op){w16(q,op?0x4AFB:0x4AFA);for(int i=0;i<6;i++)w16(q,0x4E71);};
 auto shrt=[&](By&q,int op){w16(q,op?0x4AF9:0x4AF8);for(int i=0;i<4;i++)w16(q,0x4E71);}; // after a table load: only the routine follows
 tail(b[0],0); // offset 0: the way in
 for(int s=0;s<16;s++){loadM[s]=b[0].size();w16(b[0],0x4CF9);w16(b[0],0x1CFF);w32(b[0],s*44);shrt(b[0],0);}
 for(int k=0;k<2;k++)for(int s=0;s<16;s++){loadO[k][s]=b[k].size();w16(b[k],0x4CF9);w16(b[k],k?0x00FF:0x04FF);w32(b[k],704+s*36);shrt(b[k],1);}
 fin=b[1].size();w16(b[1],0x4EF9);w32(b[1],0);
 int cmax=0;for(auto&r:R)for(auto&c:r.c)cmax=max(cmax,c.n);clr0=b[0].size();for(int i=cmax-1;i>=0;i--){if(i){w16(b[0],0x2140);w16(b[0],i*160);}else w16(b[0],0x2080);}tail(b[0],0); // column of n empty long words: enter n before the end
 for(auto&u:use){auto[op,s,M,e]=u.first;By&q=b[op];for(int r=u.second;r<=e;r++){at[{op,s,M,e,r}]=q.size();for(int w=0;w<2;w++)if((M==2||M==w)&&val[s][r][w]){int g=regOf[op][s][r][w],d=(r-7)*160+w*8;bool l=isLong(op,s,r,w);u32 v=val[s][r][w];
   int M=d?5:2; // d(A0) or (A0)
   if(op==0){if(g>=0)w16(q,(g<8?0x2000|g:0x2008|(g-6))|M<<6);else{w16(q,0x203C|M<<6);w32(q,v);}}else if(l){if(g>=0)w16(q,0x8180|M<<3|g<<9);else{w16(q,0x0080|M<<3);w32(q,v);}}else{if(g>=0)w16(q,0x8140|M<<3|g<<9);else{w16(q,0x0040|M<<3);w16(q,v>>16);}}if(d)w16(q,d);}}tail(q,op);}
 By tab;for(int m=0;m<2;m++)for(int op=0;op<2;op++)for(int s=0;s<16;s++){u32 rg[12]={};for(int r=0;r<16;r++)for(int w=0;w<2;w++)if(regOf[op][s][r][w]>=0){u32 v=val[s][r][w];rg[regOf[op][s][r][w]]=regVal(op,s,r,w);if(m){u32 z=isLong(op,s,r,w)?rv(v):rv(v)>>16;rg[regOf[op][s][r][w]]=z;}}/* the 12th (MOVE) or 9th (OR) register is the base of the routines, filled in on the ST */for(int i=0;i<(op?9:11);i++)w32(tab,rg[i]);}
 // frame: pairs (address of ball row 7, routine), clears first; address = row*160+column*8
 By fr,ft;long nf=0;for(int t=0;t<91;t++){vector<Spr>S;canon(t,S);w32(ft,fr.size());for(auto&c:R[t].c){w16(fr,(c.p/C)*160+c.p%C*8);w16(fr,clr0+(cmax-c.n)*4);nf++;}
  for(int op=0;op<2;op++){bool first=true;for(int s=0;s<16;s++){bool any=false;for(auto&g:R[t].f)if(g.op==op&&S[g.i].s==s){auto&q=S[g.i];w16(fr,(q.y+7)*160+q.c*8);if(!any){any=true;w16(fr,op==0?loadM[s]:first?loadO[0][s]:loadO[1][s]);first=false;}w16(fr,at.at({op,s,g.M,g.b,g.a}));nf++;}}if(first){puts("empty pass");return 1;}}w16(fr,0);w16(fr,fin);}
 By st;for(int t:{358,359}){vector<Spr>S;positions(t,S);for(auto&q:S){w16(st,q.x);w16(st,q.y);}}save("start.bin",st);By bl;for(int y=0;y<16;y++)for(int p=0;p<2;p++){int v=0;for(int x=0;x<16;x++)if(img[y][x]>>p&1)v|=1<<(15-x);w16(bl,v);}save("ball.bin",bl);
 By ref;for(int t=0;t<360;t++){vector<Spr>S;vector<u32>T;positions(t,S);target(S,T);for(int y=0;y<H;y++)for(int c=0;c<20;c++)w32(ref,T[y*C+c]);}
 printf("N %d, model max cycles %d, runs per frame %ld, longest clear %d\n",N,mc,nf/91,cmax);save("bankm.bin",b[0]);save("banko.bin",b[1]);save("tab.bin",tab);save("frames.bin",fr);save("ftab.bin",ft);save("ref.bin",ref);
 FILE*g=fopen("o/gen.inc","w");fprintf(g,"\t.equ NBALL,%d\n\t.equ MSIZE,%zu\n\t.equ OSIZE,%zu\n\t.equ TABLEN,%zu\n\t.equ FIN,%d\n\t.equ CLR0,%d\n\t.equ FRLEN,%zu\n",N,b[0].size(),b[1].size(),tab.size(),fin,clr0,fr.size());fclose(g);}
