#include "s3.h"
int FRAG=46; double LAM=0;u32 SEED=0; // cycles a run costs to start, and the price of its 4 bytes in cycles
vector<float> pen[NOP]; // extra price of a routine (shift,mask,end)
struct Frag{int i,op,M,a,b;}; struct Clr{int p,n;};
struct Solver{ vector<Spr>S;vector<u32>T,O;vector<char>need;vector<vector<pair<int,int>>>cand;vector<array<uint8_t,16>>nd[NOP];vector<float>pc[NOP];float ec[NOP][16][16][2];int tau;
 double lam=0; float open(int op=0){return (op?51:50)+4*lam;}
 void init(){for(int op=0;op<NOP;op++)for(int s=0;s<16;s++)for(int r=0;r<16;r++)for(int w=0;w<2;w++)ec[op][s][r][w]=val[s][r][w]?EC(s,r,w,op):0;}
 float dp(int i,int op,vector<Frag>*out=0){const Spr&s=S[i];const float INF=1e8;float c[17][5];int8_t from[17][5];auto&n=nd[op][i];bool any=0;for(int r=0;r<16;r++)any|=n[r];if(!any)return 0;
  static const int cov[5]={0,1,2,3,3};for(int j=0;j<5;j++)c[0][j]=j?INF:0;static const int tr[5][5]={{0,1,1,1,2},{0,0,1,1,1},{0,1,0,1,1},{0,1,1,0,2},{0,0,0,1,0}};float op_=open(op);const float*pp=pen[op].empty()?0:&pen[op][s.s*48];
  auto endp=[&](int q,int j,int r)->float{ // masks of state q that stop after row r-1 when going to j
    if(!pp||r==0)return 0;float e=0;auto on=[](int z,int k){return k==0?(z==1||z==4):k==1?(z==2||z==4):z==3;};for(int k=0;k<3;k++)if(on(q,k)&&!(j>=0&&on(j,k)))e+=pp[k*16+r-1];return e;};
  for(int r=0;r<16;r++){float e[2];for(int w=0;w<2;w++){u32 v=val[s.s][r][w];int p=(s.y+r)*C+s.c+w;if(!v)e[w]=0;else if(op==0&&!(n[r]>>w&1)&&v!=T[p])e[w]=INF;else e[w]=ec[op][s.s][r][w];}
   for(int j=0;j<5;j++){c[r+1][j]=INF;from[r+1][j]=0;if((cov[j]&n[r])!=n[r])continue;float el=(cov[j]&1?e[0]:0)+(cov[j]&2?e[1]:0);if(el>=INF)continue;for(int q=0;q<5;q++){if(c[r][q]>=INF)continue;float x=c[r][q]+tr[q][j]*op_+el+endp(q,j,r);if(x<c[r+1][j])c[r+1][j]=x,from[r+1][j]=q;}}}
  int bj=0;float res=INF;for(int j=0;j<5;j++){float x=c[16][j]+endp(j,-1,16);if(x<res)res=x,bj=j;}
  if(out){int st[17];st[16]=bj;for(int r=16;r>0;r--)st[r-1]=from[r][st[r]];int op1[3]={-1,-1,-1};auto mask=[&](int j,int k){return k==0?(j==1||j==4):k==1?(j==2||j==4):j==3;};
   for(int r=0;r<=16;r++)for(int k=0;k<3;k++){bool on=r<16&&mask(st[r+1],k);if(on&&op1[k]<0)op1[k]=r;if(!on&&op1[k]>=0){int a=op1[k],b=r-1;op1[k]=-1;auto z=[&](int q){return !((k!=1&&val[s.s][q][0])||(k!=0&&val[s.s][q][1]));};while(a<=b&&z(a))a++;if(a<=b)out->push_back({i,op,k,a,b});}}}
  return res;}
 struct Ch{int mv;vector<int>or_;};vector<Ch>ch;u32 vv(pair<int,int>c){return val[S[c.first].s][c.second>>1][c.second&1];}
 u32 vo(vector<pair<int,int>>&cd,int e){u32 v=vv(cd[e>>1]);return e&1?v&0xffff0000u:v;}
 bool build(int p,int mv,vector<int>&ors,u32 rnd,int ex=-1){auto&cd=cand[p];u32 cur=mv<0?O[p]:vv(cd[mv]);if(mv<0&&(cur&~T[p]))return false;ors.clear();int n=cd.size();
  while(cur!=T[p]){int best=-1;double bs=-1;for(int k=0;k<n;k++){if(k==ex)continue;u32 g=vv(cd[k])&~cur;if(!g)continue;int r=cd[k].second>>1,w=cd[k].second&1;for(int ty=0;ty<1;ty++){if(ty&&(!(g>>16)))continue;u32 gg=ty?g&0xffff0000u:g;auto&x=nd[1+ty][cd[k].first];double sc=__builtin_popcount(gg)*(1+(rnd%7)*.5);rnd=rnd*1103515245+12345;bool adj=(r&&x[r-1]>>w&1)||(r<15&&x[r+1]>>w&1);if(adj)sc+=(rnd>>16)%60;sc+=(rnd>>20)%16+(ty?((rnd>>25)&7):0);if(sc>bs)bs=sc,best=k*2+ty;}}if(best<0)return false;ors.push_back(best);cur|=vo(cd,best);}
  for(size_t j=0;j<ors.size();){u32 c=mv<0?O[p]:vv(cd[mv]);for(size_t q=0;q<ors.size();q++)if(q!=j)c|=vo(cd,ors[q]);if(c==T[p])ors.erase(ors.begin()+j);else j++;}return true;}
 void flag(int p,const Ch&c,bool on){auto&cd=cand[p];auto f=[&](int op,int k){auto&b=nd[op][cd[k].first][cd[k].second>>1];int m=1<<(cd[k].second&1);if(on)b|=m;else b&=~m;};if(c.mv>=0)f(0,c.mv);for(int e:c.or_)f(1+(e&1),e>>1);}
 double total;vector<Frag>fr;vector<Clr>clr;
 void solve(int tau_,int sweeps){tau=tau_;init();canon(tau,S);target(S,T);
  {vector<Spr>q;vector<u32>A,B;positions(88+tau,q);target(q,A);positions(88-tau,q);target(q,B);O.assign(NP,0);need.assign(NP,0);
   for(int y=0;y<H;y++)for(int c=0;c<20;c++){int p=y*C+c;u32 a=A[p],b=rv(B[(190-y)*C+19-c]);if(tau==0)b=a;if(tau==90)a=b;need[p]=(a!=T[p]||b!=T[p])?((a|b)?1:1):0;O[p]=a&b;if((a|b)&~T[p])O[p]=0xffffffffu;}}
  cand.assign(NP,{});for(int i=0;i<N;i++)for(int r=0;r<16;r++)for(int w=0;w<2;w++)if(val[S[i].s][r][w])cand[(S[i].y+r)*C+S[i].c+w].push_back({i,r*2+w});
  for(int op=0;op<NOP;op++){nd[op].assign(N,{});pc[op].assign(N,0);}ch.assign(NP,{-2,{}});clr.clear();vector<int>L;
  for(int c=0;c<20;c++){int st=-1,last=-1;auto fl=[&]{if(st>=0)clr.push_back({st*C+c,last-st+1});st=-1;};for(int y=0;y<H;y++){int p=y*C+c;if(T[p]){fl();continue;}if(need[p]){if(st>=0&&(y-last>3||y-st>=24))fl();if(st<0)st=y;last=y;}}fl();}
  for(int p=0;p<NP;p++)if(T[p]&&need[p])L.push_back(p);
  u32 R=tau*7919+12345+SEED;auto rnd=[&]{R^=R<<13;R^=R>>17;R^=R<<5;return R;};
  for(int p:L){int best=-1,bb=-1;for(size_t k=0;k<cand[p].size();k++){int b=__builtin_popcount(vv(cand[p][k]));if(b>bb)bb=b,best=k;}Ch c;c.mv=best;if(!(O[p]&~T[p])&&O[p])c.mv=-1;build(p,c.mv,c.or_,rnd());ch[p]=c;flag(p,c,true);}
  total=0;for(int op=0;op<NOP;op++)for(int i=0;i<N;i++)total+=pc[op][i]=dp(i,op);
  double hot=.5*open()+4;long it=(long)L.size()*sweeps;static thread_local int mark[2][1024];static thread_local int stamp=0;vector<int>ids;vector<float>nw;struct Un{int p;Ch o;};vector<Un>un;
  auto touch=[&](int op,int i){if(mark[op][i]!=stamp){mark[op][i]=stamp;ids.push_back(op*4096+i);}};auto touchc=[&](int p,const Ch&x){auto&cd=cand[p];if(x.mv>=0)touch(0,cd[x.mv].first);for(int e:x.or_)touch(1,cd[e>>1].first);};
  for(long q=0;q<it;q++){double temp=hot*pow(1-(double)q/it,2)+.3;stamp++;ids.clear();nw.clear();un.clear();u32 kind=rnd()&31;
   if(kind){int p=L[rnd()%L.size()];auto&cd=cand[p];if(cd.size()==1&&(!O[p]||(O[p]&~T[p])))continue;Ch old=ch[p],c;c.mv=(int)(rnd()%(cd.size()+1))-1;flag(p,old,false);if(!build(p,c.mv,c.or_,rnd())){flag(p,old,true);continue;}flag(p,c,true);touchc(p,old);touchc(p,c);un.push_back({p,old});ch[p]=c;}
   else{ // take one ball (or one run of it) out of one pass
    int op=rnd()&1,i=rnd()%N;auto n=nd[op][i];int r0=0,r1=15;bool ok=true,any=false;if(rnd()&1){r0=rnd()&15;while(r0>0&&n[r0-1])r0--;r1=r0;while(r1<15&&n[r1+1])r1++;}
    for(int r=r0;r<=r1&&ok;r++)for(int w=0;w<2&&ok;w++)if(n[r]>>w&1){int p=(S[i].y+r)*C+S[i].c+w;auto&cd=cand[p];int k=0;while(cd[k].first!=i||cd[k].second!=r*2+w)k++;Ch old=ch[p],c;flag(p,old,false);
      if(op==0){int m=-1,best=-1;if(cd.size()>1){for(int z=0;z<3;z++){int t=rnd()%cd.size();if(t==k)continue;auto&x=nd[0][cd[t].first];int rr=cd[t].second>>1,ww=cd[t].second&1;int sc=(__builtin_popcount(vv(cd[t]))+((rr&&x[rr-1]>>ww&1)||(rr<15&&x[rr+1]>>ww&1)?40:0));if(sc>best)best=sc,m=t;}}c.mv=m;ok=build(p,c.mv,c.or_,rnd());}
      else{c.mv=old.mv;ok=build(p,c.mv,c.or_,rnd(),k);}
      if(!ok){flag(p,old,true);break;}flag(p,c,true);touchc(p,old);touchc(p,c);un.push_back({p,old});ch[p]=c;any=true;}
    if(!ok||!any){for(int z=un.size()-1;z>=0;z--){flag(un[z].p,ch[un[z].p],false);ch[un[z].p]=un[z].o;flag(un[z].p,ch[un[z].p],true);}continue;}}
   float d=0;for(int z:ids){float v=dp(z&4095,z>>12);nw.push_back(v);d+=v-pc[z>>12][z&4095];}
   if(d<=0||exp(-d/temp)*4294967296.0>rnd()){for(size_t j=0;j<ids.size();j++)pc[ids[j]>>12][ids[j]&4095]=nw[j];total+=d;}
   else for(int z=un.size()-1;z>=0;z--){flag(un[z].p,ch[un[z].p],false);ch[un[z].p]=un[z].o;flag(un[z].p,ch[un[z].p],true);}}
  fr.clear();for(int op=0;op<NOP;op++)for(int i=0;i<N;i++)dp(i,op,&fr);}
 int cycles(){int c=400;bool g[NOP][16]={};for(auto&f:fr){int s=S[f.i].s;g[f.op][s]=1;c+=52;for(int r=f.a;r<=f.b;r++)for(int w=0;w<2;w++)if((f.M==2||f.M==w)&&val[s][r][w])c+=EC(s,r,w,f.op);}for(int k=0;k<NOP;k++)for(int s=0;s<16;s++)if(g[k][s])c+=k?110:132;for(auto&q:clr)c+=48+16*q.n;return c;}
 int bytes(){return 4*(fr.size()+clr.size()+1)+66;}
};
