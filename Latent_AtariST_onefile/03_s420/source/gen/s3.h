#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <cstdint>
#include <vector>
#include <array>
#include <map>
#include <set>
#include <algorithm>
#include <string>
#include <thread>
#include <atomic>
using namespace std; typedef uint32_t u32; typedef uint64_t u64;
// Same silhouette as his ball; the core is as large as his (44 -> 52 dots) but in the middle, so that the ball looks the same after a half turn
const int H=191,C=21,NP=H*C; int N=400; int img[16][16]; u32 val[16][16][2];
const char*BALL[8]={".....111111.....","...1111111111...","..111111111111..",".11111111111111.",".11111333311111.","1111133333311111","1111333223331111","1111333223331111"};
u32 rv(u32 v){u32 y=0;for(int h=0;h<2;h++){u32 x=v>>(16*h)&0xffff,z=0;for(int i=0;i<16;i++)if(x>>i&1)z|=1u<<(15-i);y|=z<<(16*h);}return y;}
void ball(){for(int y=0;y<16;y++)for(int x=0;x<16;x++){char c=BALL[y<8?y:15-y][x];img[y][x]=c=='.'?0:c-'0';}
 for(int y=0;y<16;y++)for(int x=0;x<16;x++)if(img[y][x]!=img[15-y][15-x]){puts("ball not symmetric");exit(1);}
 for(int s=0;s<16;s++)for(int y=0;y<16;y++){u32 p[2]={0,0};for(int x=0;x<16;x++)for(int b=0;b<2;b++)if(img[y][x]>>b&1)p[b]|=1u<<(31-s-x);val[s][y][0]=(p[0]>>16<<16)|p[1]>>16;val[s][y][1]=(p[0]<<16)|(p[1]&0xffff);}}
struct Spr{int x,y,s,c;};
// his curve: harmonics 4,7 and 3,6, speeds 2,-3,2,1 degrees per frame, amplitudes 76 and 44; N balls on it, ball 0 at his ball 129
void canon(int tau,vector<Spr>&v){static const int Hk[4]={4,7,3,6},Bk[4]={2,-3,2,1},ck[4]={204,267,333,36};v.resize(N);int t=90+tau;
 for(int i=0;i<N;i++){double g[4];for(int k=0;k<4;k++)g[k]=sin((Hk[k]*(129+360.0*i/N)+Bk[k]*t+ck[k])*M_PI/180);
  int x=(int)floor(152+76*(g[0]+g[1])+.5),y=(int)floor(88+44*(g[2]+g[3])+1e-9);x=min(max(x,0),304);y=min(max(y,0),175);v[i]={x,y,x&15,x>>4};}}
void positions(int t,vector<Spr>&v){t=((t%360)+360)%360;int tau;bool P,V;if(t>=90&&t<180)tau=t-90,P=V=0;else if(t>=270)tau=t-270,P=0,V=1;else if(t<90)tau=90-t,P=1,V=0;else tau=270-t,P=1,V=1;canon(tau,v);
 for(auto&s:v){int x=P?304-s.x:s.x,y=(P^V)?175-s.y:s.y;s={x,y,x&15,x>>4};}}
void target(const vector<Spr>&v,vector<u32>&T){T.assign(NP,0);for(auto&s:v)for(int r=0;r<16;r++)for(int w=0;w<2;w++)if(val[s.s][r][w])T[(s.y+r)*C+s.c+w]|=val[s.s][r][w];}
// operations: 0 MOVE.L, 1 OR of both planes (OR.W where the second is empty), 2 OR.W of the first plane only
const int NOP=2; int regOf[NOP][16][16][2]; u32 mask(int op){return op==2?0xffff0000u:0xffffffffu;}
u32 regVal(int op,int s,int r,int w){u32 v=val[s][r][w];return op==0?v:(op==1&&(v&0xffff))?v:v>>16;}
bool isLong(int op,int s,int r,int w){return op==0||(op==1&&(val[s][r][w]&0xffff));}
void regs(){for(int op=0;op<NOP;op++)for(int s=0;s<16;s++){map<u32,int>use;static const int wt[16]={2,3,4,4,6,8,9,9,9,9,8,6,4,4,3,2};
  for(int r=0;r<16;r++)for(int w=0;w<2;w++){u32 v=val[s][r][w];regOf[op][s][r][w]=v?-1:-2;if(v)use[regVal(op,s,r,w)]+=wt[r]*(isLong(op,s,r,w)?2:1);}
  vector<pair<int,u32>>q;for(auto&u:use)q.push_back({u.second,u.first});sort(q.rbegin(),q.rend());map<u32,int>m;int mx=op?8:11;for(auto&z:q)if((int)m.size()<mx){int k=m.size();m[z.second]=k;}
  for(int r=0;r<16;r++)for(int w=0;w<2;w++)if(val[s][r][w]&&m.count(regVal(op,s,r,w)))regOf[op][s][r][w]=m[regVal(op,s,r,w)];}}
int EC(int s,int r,int w,int op){int z=(r==7&&w==0)?4:0;bool im=regOf[op][s][r][w]<0,l=isLong(op,s,r,w);return (op==0?(im?24:16):l?(im?32:24):(im?20:16))-z;}
int EB(int s,int r,int w,int op){return (regOf[op][s][r][w]>=0?4:isLong(op,s,r,w)?8:6)-((r==7&&w==0)?2:0);}
