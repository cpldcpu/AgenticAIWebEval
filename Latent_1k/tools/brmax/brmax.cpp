// brmax: slow, exhaustive-minded Brotli encoder for very small files (one meta-block, up to ~8 KB).
//   brmax in out.br [seconds] [threads] [start.br]   start.br: improve on this encoding of the same file
// Beam-search parsing over exact code costs, iterated with random perturbation; literal contexts clustered by
// true cost; code lengths tuned against the cost of their own header. Output is a normal RFC 7932 stream.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
#include <string>
#include <thread>
#include <mutex>
#include <random>
#include <chrono>
#include <unordered_map>
extern "C" {
#include "common/dictionary.h"
#include "common/transform.h"
}
using namespace std; typedef vector<int> VI; typedef unsigned char u8;
static const int insB[24]={0,1,2,3,4,5,6,8,10,14,18,26,34,50,66,98,130,194,322,578,1090,2114,6210,22594},insX[24]={0,0,0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,7,8,9,10,12,14,24};
static const int cpB[24]={2,3,4,5,6,7,8,9,10,12,14,18,22,30,38,54,70,102,134,198,326,582,1094,2118},cpX[24]={0,0,0,0,0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,7,8,9,10,24};
static int code24(const int*B,int v){int c=23;while(B[c]>v)c--;return c;}
static int cmdSym(int ic,int cc,bool imp){int b=(cc&7)|((ic&7)<<3);if(imp)return cc<8?b:b|64;int o=2*((cc>>3)+3*(ic>>3));o=(o<<5)+0x40+((0x520D40>>o)&0xC0);return o|b;}
struct Bits{vector<u8>o;int n=0;void put(unsigned v,int k){for(int i=0;i<k;i++){if(!(n&7))o.push_back(0);if(v>>i&1)o.back()|=1<<(n&7);n++;}}};
static void huff(const VI&h,int maxl,VI&L){int n=h.size();L.assign(n,0);VI s;for(int i=0;i<n;i++)if(h[i])s.push_back(i);if(s.size()<2){if(s.size())L[s[0]]=0;return;}
 for(int fl=1;;fl*=2){struct N{long c;int a,b;};vector<N>t;for(int i:s)t.push_back({max(h[i],fl),-1,i});stable_sort(t.begin(),t.end(),[](const N&a,const N&b){return a.c<b.c;});
  size_t m=t.size(),i=0,j=m;auto pick=[&](){if(i<m&&(j>=t.size()||t[i].c<=t[j].c))return (int)i++;return (int)j++;};
  for(size_t k=1;k<m;k++){int a=pick(),b=pick();t.push_back({t[a].c+t[b].c,a,b});}
  VI d(t.size(),0);int mx=0;for(int k=t.size()-1;k>=0;k--)if(t[k].a>=0){d[t[k].a]=d[t[k].b]=d[k]+1;}else{L[t[k].b]=d[k];mx=max(mx,d[k]);}
  if(mx<=maxl)return;}}
static const int clOrd[18]={1,2,3,4,0,5,17,6,16,7,8,9,10,11,12,13,14,15},clV[6]={0,7,3,2,1,15},clN[6]={2,4,3,2,2,4};
struct Tok{int s,x;};
static void rep(vector<Tok>&t,int r,int sym){ // sym 16: 3-6 ->base4, 17: 3-10 base8
 int b=sym==16?2:3;vector<int>e;r-=3;for(;;){e.push_back(r&((1<<b)-1));r>>=b;if(!r)break;r--;}for(int i=e.size()-1;i>=0;i--)t.push_back({sym,e[i]});}
static double lensCost(const VI&L,int tz,int tr,Bits*out){ // complex header
 int n=L.size();while(n&&!L[n-1])n--;vector<Tok>t;t.clear();int pv=8;for(int i=0;i<n;){int v=L[i],j=i;while(j<n&&L[j]==v)j++;int r=j-i;if(!v){if(r>=tz)rep(t,r,17);else for(int k=0;k<r;k++)t.push_back({0,0});}
  else{if(v!=pv){t.push_back({v,0});pv=v;r--;}if(r>=tr)rep(t,r,16);else for(int k=0;k<r;k++)t.push_back({v,0});}i=j;}
 VI h(18,0),c;for(auto&k:t)h[k.s]++;int u=0;for(int x:h)u+=x>0;if(u<2)return 1e9;huff(h,5,c);int last=17;while(!c[clOrd[last]])last--;int sk=0;if(!c[1]&&!c[2])sk=c[3]?2:3;
 double b=2;for(int i=sk;i<=last;i++)b+=clN[c[clOrd[i]]];for(int i=0;i<18;i++)b+=h[i]*(c[i]+(i==16?2:i==17?3:0));
 if(out){out->put(sk,2);for(int i=sk;i<=last;i++)out->put(clV[c[clOrd[i]]],clN[c[clOrd[i]]]);int code=0;VI cd(18,0);for(int l=1;l<=5;l++){for(int i=0;i<18;i++)if(c[i]==l){int r=0;for(int k=0;k<l;k++)r|=(code>>k&1)<<(l-1-k);cd[i]=r;code++;}code<<=1;}
  for(auto&k:t){out->put(cd[k.s],c[k.s]);if(k.s==16)out->put(k.x,2);if(k.s==17)out->put(k.x,3);}}
 return b;}
static double bestLens(const VI&L,bool full,Bits*out){double b=1e9;int bz=3,br=3;for(int z=3;z<=(full?7:4);z++)for(int r=3;r<=(full?7:4);r++){double c=lensCost(L,z,r,0);if(c<b){b=c;bz=z;br=r;}}if(out)lensCost(L,bz,br,out);return b;}
struct Tree{VI L;double bits;/*header+data*/bool simple;};
static int abits(int n){int b=0;while((1<<b)<n)b++;return b;}
static double dataC(const VI&h,const VI&L){double d=0;for(size_t i=0;i<h.size();i++)d+=(double)h[i]*L[i];return d;}
static Tree build(const VI&h,int alpha,int full,mt19937*rng){Tree T;T.simple=false;VI s;for(size_t i=0;i<h.size();i++)if(h[i])s.push_back(i);int ab=abits(alpha);
 if(s.size()<=1){T.L.assign(h.size(),0);T.simple=true;T.bits=4+ab;return T;}
 huff(h,15,T.L);T.bits=dataC(h,T.L)+bestLens(T.L,full>0,0);
 if(s.size()<=4){VI L(h.size(),0),o=s;stable_sort(o.begin(),o.end(),[&](int a,int b){return h[a]>h[b];});double b=4+ab*(int)s.size();if(s.size()==2)L[o[0]]=L[o[1]]=1;else if(s.size()==3){L[o[0]]=1;L[o[1]]=L[o[2]]=2;}else{b++;if(h[o[0]]>h[o[2]]+h[o[3]]){L[o[0]]=1;L[o[1]]=2;L[o[2]]=L[o[3]]=3;}else for(int x:o)L[x]=2;}b+=dataC(h,L);if(b<=T.bits){T.bits=b;T.L=L;T.simple=true;return T;}}
 if(full&&rng){ // local search on code lengths against the exact header cost
  VI C=T.L;double c=T.bits;int N=full;for(int it=0;it<N;it++){VI D=C;auto rs=[&](){return s[(*rng)()%s.size()];};int m=(*rng)()%3;
   if(m==0){swap(D[rs()],D[rs()]);}else if(m==1){int a=rs(),b=rs(),e=rs();if(b==e||a==b||a==e)continue;int l=D[a];if(D[b]!=l+2||D[e]!=l+2)continue;D[a]=l+1;D[b]=D[e]=l+1;}
   else{int a=rs(),b=rs(),e=rs();if(b==e||a==b||a==e)continue;int l=D[a];if(l<2||D[b]!=l||D[e]!=l||l>14)continue;D[a]=l-1;D[b]=D[e]=l+1;}
   double x=dataC(h,D)+bestLens(D,false,0);if(x<=c){c=x;C=D;}}
  if(c<T.bits){T.bits=c;T.L=C;}}
 return T;}
static void writeTree(const Tree&T,const VI&h,int alpha,Bits&o){int ab=abits(alpha);if(!T.simple){bestLens(T.L,true,&o);return;}VI s;for(size_t i=0;i<h.size();i++)if(h[i])s.push_back(i);if(s.empty())s.push_back(0);
 o.put(1,2);o.put(s.size()-1,2);stable_sort(s.begin(),s.end(),[&](int a,int b){return T.L[a]<T.L[b];});for(int x:s)o.put(x,ab);if(s.size()==4)o.put(T.L[s[0]]==1,1);}
static VI codes(const VI&L){VI c(L.size(),0);int code=0;for(int l=1;l<=15;l++){for(size_t i=0;i<L.size();i++)if(L[i]==l){int r=0;for(int k=0;k<l;k++)r|=(code>>k&1)<<(l-1-k);c[i]=r;code++;}code<<=1;}return c;}
// ---- input and matches
static string S;static int n;static vector<unsigned short>ML; // ML[q*(n+1)+d]
struct DM{int out,wl;int id;};static vector<vector<DM>>dm;
static const int utf8L0[256]={0,0,0,0,0,0,0,0,0,4,4,0,0,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,8,12,16,12,12,20,12,16,24,28,12,12,32,12,36,12,44,44,44,44,44,44,44,44,44,44,32,32,24,40,28,12,12,48,52,52,52,48,52,52,52,48,52,52,52,52,52,48,52,52,52,52,52,48,52,52,52,52,52,24,12,28,12,12,12,56,60,60,60,56,60,60,60,56,60,60,60,60,60,56,60,60,60,60,60,56,60,60,60,60,60,24,12,28,12,0};
static int ctxOf(int m,int p){u8 a=p>0?S[p-1]:0,b=p>1?S[p-2]:0;if(m==0)return a&63;if(m==1)return a>>2;if(m==2){int x=a<128?utf8L0[a]:64+(a&1);int y=0;if(b>=128)y=b<192?0:2;else if((b>='0'&&b<='9')||(b>='A'&&b<='Z'))y=2;else if(b>='a'&&b<='z')y=3;else if(b>32&&b<127)y=1;if(a>=128)return a<192?(a&1)|(y&2?2:0):2+(a&1);return x|y;}
 auto g=[](u8 v){return v==0?0:v<16?1:v<64?2:v<128?3:v<192?4:v<240?5:v<255?6:7;};return g(a)<<3|g(b);}
static void prep(){n=S.size();ML.assign((size_t)(n+1)*(n+1),0);for(int q=n-1;q>0;q--)for(int d=1;d<=q;d++)if(S[q]==S[q-d])ML[(size_t)q*(n+1)+d]=q+1<n?ML[(size_t)(q+1)*(n+1)+d]+1:1;
 dm.assign(n+1,{});const BrotliDictionary*D=BrotliGetDictionary();const BrotliTransforms*T=BrotliGetTransforms();unordered_map<unsigned,VI>ix;for(int i=0;i+4<=n;i++){unsigned k;memcpy(&k,&S[i],4);ix[k].push_back(i);}
 for(int l=4;l<=24;l++){int nb=D->size_bits_by_length[l];if(!nb)continue;for(int w=0;w<1<<nb;w++)for(int t=0;t<(int)T->num_transforms;t++){u8 b[64];int o=BrotliTransformDictionaryWord(b,D->data+D->offsets_by_length[l]+w*l,l,T,t);if(o<3||o>40)continue;auto chk=[&](int p){if(p+o<=n&&!memcmp(&S[p],b,o))dm[p].push_back({o,l,w+(t<<nb)});};if(o>=4){unsigned k;memcpy(&k,b,4);auto f=ix.find(k);if(f!=ix.end())for(int p:f->second)chk(p);}else for(int p=0;p+o<=n;p++)chk(p);}}
 for(auto&v:dm){sort(v.begin(),v.end(),[](const DM&a,const DM&b){return a.id<b.id;});vector<DM>r;for(auto&d:v){int c=0;for(auto&e:r)if(e.out==d.out&&e.wl==d.wl)c++;if(c<40)r.push_back(d);}v=r;}}
struct Cmd{int ins,cp,out,sym,dsym,dx,dn;}; // cp: coded copy length, out: bytes produced; dsym -1 = none
struct P{int np,nd,mode;};
static void distSym(int d,const P&p,int&s,int&x,int&nx){if(d<=p.nd){s=15+d;x=nx=0;return;}int v=d-p.nd-1,lc=v&((1<<p.np)-1),h=v>>p.np;int nb=1;while(h>=((4<<nb)-4)+0&&h+4>=(4<<nb))nb++;int o2=(2<<nb)-4,hb=h-o2>=(1<<nb);int off=((2+hb)<<nb)-4;s=16+p.nd+(((2*(nb-1)+hb)<<p.np)|lc);x=h-off;nx=nb;}
struct Cost{vector<double>lit[64];vector<double>cmd,dst;};
static const int rI[16]={0,1,2,3,0,0,0,0,0,0,1,1,1,1,1,1},rO[16]={0,0,0,0,-1,1,-2,2,-3,3,-1,1,-2,2,-3,3};
struct St{double c;int r[4];int pp,ps;Cmd k;};
static void parse(const Cost&C,const P&pr,int beam,vector<Cmd>&out){vector<vector<St>>V;V.assign(n+1,{});vector<double>LC(n+1,0);for(int i=0;i<n;i++)LC[i+1]=LC[i]+C.lit[ctxOf(pr.mode,i)][(u8)S[i]];
 vector<vector<Cmd>>cand(n);vector<vector<double>>cc(n);vector<double>dc(n+1,1e9);vector<int>ds(n+1),dx(n+1),dn(n+1);for(int d=1;d<=n;d++){distSym(d,pr,ds[d],dx[d],dn[d]);dc[d]=C.dst[ds[d]]+dn[d];}
 for(int q=1;q<n;q++){vector<int>bl;vector<double>bc;int mx=0;bl.assign(n-q+2,0);bc.assign(n-q+2,1e9);for(int d=1;d<=q;d++){int m=ML[(size_t)q*(n+1)+d];if(m>=2){if(dc[d]<bc[m]){bc[m]=dc[d];bl[m]=d;}mx=max(mx,m);}}for(int m=mx-1;m>=2;m--)if(bc[m+1]<bc[m]){bc[m]=bc[m+1];bl[m]=bl[m+1];}for(int m=2;m<=mx;m++){int d=bl[m];if(m>30&&m<mx&&bl[m+1]==d&&m%8)continue;cand[q].push_back({d,m,m,0,ds[d],dx[d],dn[d]});cc[q].push_back(bc[m]);}}
 for(int q=0;q<n;q++)for(auto&d:dm[q]){int s,x,nx;distSym(q+1+d.id,pr,s,x,nx);if(s>=(int)C.dst.size())continue;cand[q].push_back({-1,d.wl,d.out,0,s,x,nx});cc[q].push_back(C.dst[s]+nx);}
 auto add=[&](int p,const St&s){auto&v=V[p];for(auto&e:v)if(!memcmp(e.r,s.r,16)){if(s.c<e.c)e=s;return;}if((int)v.size()<beam){v.push_back(s);return;}int w=0;for(int i=1;i<(int)v.size();i++)if(v[i].c>v[w].c)w=i;if(s.c<v[w].c)v[w]=s;};
 St z;z.c=0;z.r[0]=4;z.r[1]=11;z.r[2]=15;z.r[3]=16;z.pp=-1;V[0].push_back(z);St fin;fin.c=1e18;
 vector<vector<double>>cs;cs.assign(24,vector<double>(48));for(int i=0;i<24;i++)for(int c=0;c<24;c++){cs[i][c]=C.cmd[cmdSym(i,c,false)]+insX[i]+cpX[c];cs[i][24+c]=i<8&&c<16?C.cmd[cmdSym(i,c,true)]+insX[i]+cpX[c]:1e9;}
 for(int p=0;p<=n;p++)for(int si=0;si<(int)V[p].size();si++){St s=V[p][si];if(p==n){if(s.c<fin.c)fin=s,fin.pp=s.pp;continue;}
  {int ic=code24(insB,n-p);double b=1e18;int bc=0,bi=0;for(int c=0;c<8;c++)for(int im=0;im<2;im++){double x=cs[ic][c+24*im];if(x<b)b=x,bc=c,bi=im;}St t=s;t.c=s.c+LC[n]-LC[p]+b;t.pp=p;t.ps=si;t.k={n-p,cpB[bc],0,cmdSym(ic,bc,bi),-1,0,0};if(t.c<fin.c)fin=t;}
  for(int i=0;p+i<n&&i<90;i++){int q=p+i;double b=s.c+LC[q]-LC[p];if(i&&V[q].size()){double w=1e18;for(auto&e:V[q])w=min(w,e.c);if(b>w+16)continue;}int ic=code24(insB,i);
   for(size_t k=0;k<cand[q].size();k++){auto&m=cand[q][k];int c=code24(cpB,m.cp);St t;t.c=b+cc[q][k]+cs[ic][c];if((int)V[q+m.out].size()>=beam){double w=0;for(auto&e:V[q+m.out])w=max(w,e.c);if(t.c>=w)continue;}memcpy(t.r,s.r,16);if(m.ins>0&&m.ins!=s.r[0]){t.r[3]=s.r[2];t.r[2]=s.r[1];t.r[1]=s.r[0];t.r[0]=m.ins;}else if(m.ins>0){t.r[3]=s.r[2];t.r[2]=s.r[1];t.r[1]=s.r[0];t.r[0]=m.ins;}t.pp=p;t.ps=si;t.k={i,m.cp,m.out,cmdSym(ic,c,false),m.dsym,m.dx,m.dn};add(q+m.out,t);}
   for(int rc=0;rc<16;rc++){int d=s.r[rI[rc]]+rO[rc];if(d<=0||d>q)continue;int M=ML[(size_t)q*(n+1)+d];for(int m=2;m<=M;m++){if(m>30&&m<M&&m%8)continue;int c=code24(cpB,m);St t;memcpy(t.r,s.r,16);if(rc){t.r[3]=s.r[2];t.r[2]=s.r[1];t.r[1]=s.r[0];t.r[0]=d;}t.pp=p;t.ps=si;double x=b+C.dst[rc]+cs[ic][c];bool im=false;if(!rc&&b+cs[ic][24+c]<x){x=b+cs[ic][24+c];im=true;}if((int)V[q+m].size()>=beam){double w=0;for(auto&e:V[q+m])w=max(w,e.c);if(x>=w)continue;}t.c=x;t.k={i,m,m,cmdSym(ic,c,im),im?-1:rc,0,0};add(q+m,t);}}}}
 out.clear();St s=fin;int guard=0;while(s.pp>=0&&guard++<n+5){out.push_back(s.k);St t=V[s.pp][s.ps];s=t;}reverse(out.begin(),out.end());}
struct Enc{double bits;P p;vector<Cmd>c;VI cl;/*ctx->cluster*/vector<VI>lh;vector<Tree>lt;VI ch,dh;Tree ct,dt;int nc;};
static int distAlpha(const P&p){return 16+p.nd+(48<<p.np);}
static double mapCost(const VI&m,int k,Bits*o){ // context map, no IMTF, try RLEMAX 0..5 and IMTF
 double best=1e9;int br=0,bi=0;for(int pass=0;pass<2;pass++){for(int im=0;im<2;im++)for(int R=0;R<6;R++){if(pass&&(R!=br||im!=bi))continue;VI v=m;if(im){VI l(k);for(int i=0;i<k;i++)l[i]=i;for(int&x:v){int j=find(l.begin(),l.end(),x)-l.begin();int t=l[j];l.erase(l.begin()+j);l.insert(l.begin(),t);x=j;}}
   vector<Tok>t;vector<int>nx;for(size_t i=0;i<v.size();){if(v[i]){t.push_back({v[i]+R,0});nx.push_back(0);i++;continue;}size_t j=i;while(j<v.size()&&!v[j])j++;int r=j-i;while(r){if(!R||r<2){t.push_back({0,0});nx.push_back(0);r--;}else{int e=min(R,31-__builtin_clz(r));t.push_back({e,r>=(2<<e)?(1<<e)-1:r-(1<<e)});nx.push_back(e);r-=(1<<e)+t.back().x;}}i=j;}
   VI h(k+R,0);for(auto&x:t)h[x.s]++;Tree T=build(h,k+R,1,0);double b=(R?5:1)+T.bits+1;for(int x:nx)b+=x;if(b<best){best=b;br=R;bi=im;}
   if(pass&&o){o->put(R?1|(R-1)<<1:0,R?5:1);writeTree(T,h,k+R,*o);VI c=codes(T.L);for(size_t i=0;i<t.size();i++){o->put(c[t[i].s],T.L[t[i].s]);o->put(t[i].x,nx[i]);}o->put(im,1);}}if(!o)break;}
 return best;}
static double vl(int k){return k==1?1:4+floor(log2(k-1));}
static void evalE(Enc&E,int full,mt19937*rng,const VI*reuse=0,int rn=0){vector<VI>h(64,VI(256,0));E.ch.assign(704,0);E.dh.assign(distAlpha(E.p),0);double x=0;int p=0;for(auto&c:E.c){E.ch[c.sym]++;int ic=code24(insB,c.ins),cc=code24(cpB,c.cp);x+=insX[ic]+cpX[cc];for(int i=0;i<c.ins;i++,p++)h[ctxOf(E.p.mode,p)][(u8)S[p]]++;p+=c.out;if(c.dsym>=0){E.dh[c.dsym]++;x+=c.dn;}}
 VI used;for(int i=0;i<64;i++)if(*max_element(h[i].begin(),h[i].end()))used.push_back(i);
 VI bcl;if(reuse){bcl=*reuse;E.nc=rn;}else{struct G{VI h;double b;VI m;};vector<G>g;for(int u:used)g.push_back({h[u],build(h[u],256,0,0).bits,{u}});
 auto mg=[&](const G&a,const G&b){VI z=a.h;for(int i=0;i<256;i++)z[i]+=b.h[i];return z;};int k=g.size();vector<vector<double>>pc(k,vector<double>(k,0));vector<char>al(k,1);for(int i=0;i<k;i++)for(int j=i+1;j<k;j++)pc[i][j]=build(mg(g[i],g[j]),256,0,0).bits;
 double best=1e18;int live=k;for(;;){double t=0;VI cl(64,-1);int id=0;VI order;for(int c=0;c<64;c++)for(int i=0;i<k;i++)if(al[i]&&find(g[i].m.begin(),g[i].m.end(),c)!=g[i].m.end()){if(find(order.begin(),order.end(),i)==order.end())order.push_back(i);cl[c]=find(order.begin(),order.end(),i)-order.begin();}
   id=order.size();int pv=0;for(int c=0;c<64;c++){if(cl[c]<0)cl[c]=pv;else pv=cl[c];}for(int i=0;i<k;i++)if(al[i])t+=g[i].b;if(live<=12){t+=vl(id);if(id>1)t+=mapCost(cl,id,0);if(t<best){best=t;bcl=cl;E.nc=id;}}
   if(live<=1)break;double bd=1e18;int bi=0,bj=0;for(int i=0;i<k;i++)if(al[i])for(int j=i+1;j<k;j++)if(al[j]){double d=pc[i][j]-g[i].b-g[j].b;if(d<bd)bd=d,bi=i,bj=j;}
   g[bi].h=mg(g[bi],g[bj]);g[bi].b=pc[bi][bj];g[bi].m.insert(g[bi].m.end(),g[bj].m.begin(),g[bj].m.end());al[bj]=0;live--;for(int j=0;j<k;j++)if(al[j]&&j!=bi){double v=build(mg(g[bi],g[j]),256,0,0).bits;pc[min(bi,j)][max(bi,j)]=v;}}}
 E.cl=bcl;E.lh.assign(E.nc,VI(256,0));for(int c:used)for(int i=0;i<256;i++)E.lh[bcl[c]][i]+=h[c][i];
 double b=1+2+16+3+6+2+vl(E.nc)+1+x+1;if(E.nc>1)b+=mapCost(bcl,E.nc,0);E.lt.clear();for(auto&q:E.lh){E.lt.push_back(build(q,256,full,rng));b+=E.lt.back().bits;}E.ct=build(E.ch,704,full,rng);E.dt=build(E.dh,distAlpha(E.p),full,rng);E.bits=b+E.ct.bits+E.dt.bits;}
static void toCost(const Enc&E,Cost&C,double jit,double miss,mt19937&r){uniform_real_distribution<double>u(-1,1);auto f=[&](const Tree&T,const VI&h,vector<double>&o){o.resize(h.size());double tot=0;for(int x:h)tot+=x;double ml=0;for(size_t i=0;i<h.size();i++)ml=max(ml,(double)T.L[i]);for(size_t i=0;i<h.size();i++){double c=h[i]?(T.L[i]*.6+.4*-log2(h[i]/tot)):max(ml,log2(tot+1))+miss;if(h[i]==1)c+=miss*.35;o[i]=max(.05,c*(1+jit*u(r)));}};
 vector<vector<double>>t(E.nc);for(int i=0;i<E.nc;i++)f(E.lt[i],E.lh[i],t[i]);for(int c=0;c<64;c++)C.lit[c]=t[E.cl[c]];f(E.ct,E.ch,C.cmd);f(E.dt,E.dh,C.dst);}
static Bits write(const Enc&E){Bits o;o.put(0,1);o.put(1,1);o.put(0,1);o.put(0,2);o.put(n-1,16);o.put(0,3);o.put(E.p.np,2);o.put(E.p.nd>>E.p.np,4);o.put(E.p.mode,2);auto pv=[&](int k){if(k==1){o.put(0,1);return;}o.put(1,1);int e=31-__builtin_clz(k-1);o.put(e,3);o.put(k-1-(1<<e),e);};pv(E.nc);if(E.nc>1)mapCost(E.cl,E.nc,&o);pv(1);
 vector<VI>lc;for(int i=0;i<E.nc;i++){writeTree(E.lt[i],E.lh[i],256,o);lc.push_back(codes(E.lt[i].L));}writeTree(E.ct,E.ch,704,o);writeTree(E.dt,E.dh,distAlpha(E.p),o);VI cc=codes(E.ct.L),dc=codes(E.dt.L);int p=0;
 for(auto&c:E.c){o.put(cc[c.sym],E.ct.L[c.sym]);int ic=code24(insB,c.ins),k=code24(cpB,c.cp);o.put(c.ins-insB[ic],insX[ic]);o.put(c.cp-cpB[k],cpX[k]);for(int i=0;i<c.ins;i++,p++){int t=E.cl[ctxOf(E.p.mode,p)];o.put(lc[t][(u8)S[p]],E.lt[t].L[(u8)S[p]]);}p+=c.out;if(c.dsym>=0){o.put(dc[c.dsym],E.dt.L[c.dsym]);o.put(c.dx,c.dn);}}return o;}
#include "dec.inc"
int main(int c,char**v){FILE*f=fopen(v[1],"rb");char b[65536];int k=fread(b,1,65536,f);fclose(f);S.assign(b,k);double sec=c>3?atof(v[3]):20;int nt=c>4?atoi(v[4]):8;prep();auto t0=chrono::steady_clock::now();auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
 mutex mu;Enc B;B.bits=1e18;if(c>5){vector<u8>d;f=fopen(v[5],"rb");int ch;while(f&&(ch=fgetc(f))!=EOF)d.push_back(ch);if(f)fclose(f);Enc e;bool one=false;if(seed(d,e.c,e.p,one)&&one){mt19937 r(1);evalE(e,400,&r);B=e;printf("start %d bytes, same commands with better tables: %.0f bits, mode %d trees %d\n",(int)d.size(),e.bits,e.p.mode,e.nc);}else printf("start file not usable (one meta-block: %d)\n",one);}long its=0;vector<thread>th;for(int t=0;t<nt;t++)th.emplace_back([&,t]{mt19937 r(1234+t);uniform_real_distribution<double>u(0,1);Enc loc;loc.bits=1e18;int since=0;Cost C;P pp{0,0,2};
  auto init=[&]{pp.mode=t%4==3?(int)(r()%3):2;pp.np=t%3==2?r()%3:0;pp.nd=t%3==1?(r()%5)<<pp.np:0;for(int i=0;i<64;i++){C.lit[i].assign(256,11);for(int j=32;j<127;j++)C.lit[i][j]=6.3+u(r);}C.cmd.assign(704,9);for(int i=0;i<704;i++)C.cmd[i]=i<128?6:8+u(r)*2;C.dst.assign(distAlpha(pp),5);for(int i=0;i<16;i++)C.dst[i]=4+i*.2;};
  init();if(B.bits<1e17&&t%4!=3){lock_guard<mutex>g(mu);loc=B;pp=B.p;toCost(loc,C,.01*t,2,r);}while(el()<sec){Enc e;e.p=pp;parse(C,pp,since>6?6:3,e.c);if(loc.bits<1e17&&loc.p.mode==pp.mode){evalE(e,0,0,&loc.cl,loc.nc);if(e.bits<loc.bits+40){Enc e3=e;evalE(e3,0,0);if(e3.bits<e.bits)e=e3;}}else evalE(e,0,0);{lock_guard<mutex>g(mu);its++;}
   if(e.bits<loc.bits+12){Enc e2=e;evalE(e2,250,&r,&e.cl,e.nc);e=e2;}
   if(e.bits<loc.bits-.5){loc=e;since=0;lock_guard<mutex>g(mu);if(e.bits<B.bits)B=e;}else since++;
   if(since>120){init();since=0;loc.bits=1e18;if(r()%2){lock_guard<mutex>g(mu);loc=B;pp=B.p;toCost(loc,C,.05,3,r);}continue;}
   const Enc&s=since>4?loc:e;toCost(s,C,since>2?.02+.12*u(r):0,1.5+4*u(r),r);}});
 for(auto&t:th)t.join();double T1=el()+min(6.,sec*.3);th.clear();const Enc B0=B;for(int t=0;t<nt;t++)th.emplace_back([&,t]{mt19937 r(t);do{Enc e=B0;evalE(e,3000,&r,&B0.cl,B0.nc);lock_guard<mutex>g(mu);if(e.bits<B.bits)B=e;}while(el()<T1);});for(auto&t:th)t.join();
 Bits o=write(B);f=fopen(v[2],"wb");fwrite(o.o.data(),1,o.o.size(),f);fclose(f);printf("%s: %d -> %d bytes (%d bits, estimate %.0f), trees %d mode %d postfix %d direct %d, %ld parses\n",v[1],n,(int)o.o.size(),o.n,B.bits,B.nc,B.p.mode,B.p.np,B.p.nd,its);}
