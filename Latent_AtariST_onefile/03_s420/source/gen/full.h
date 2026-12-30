#include "s4.cpp"
struct Fr{vector<Frag>f;vector<Spr>S;vector<Clr>clr;int cyc,by;};
struct Full{vector<Fr>R;map<array<int,4>,pair<int,int>>use;long bank[2],data;int mx;double avg;
 int size(array<int,4>k,int a){auto[op,s,M,e]=k;int z=14;for(int r=a;r<=e;r++)for(int w=0;w<2;w++)if((M==2||M==w)&&val[s][r][w])z+=EB(s,r,w,op);return z;}
 void run(int sweeps,const vector<int>&which,const vector<double>&lam){R.resize(91);atomic<int>nx{0};vector<thread>th;for(int k=0;k<2;k++)th.emplace_back([&]{for(int j;(j=nx++)<(int)which.size();){int t=which[j];Solver s;s.lam=lam[t];s.solve(t,sweeps);Fr f{s.fr,s.S,s.clr,s.cycles(),s.bytes()};R[t]=f;}});for(auto&x:th)x.join();}
 void stat(){use.clear();mx=0;avg=0;data=0;for(auto&f:R){mx=max(mx,f.cyc);avg+=f.cyc/91.;data+=f.by;for(auto&g:f.f){array<int,4>k={g.op,f.S[g.i].s,g.M,g.b};auto it=use.find(k);if(it==use.end())use[k]={g.a,1};else{it->second.first=min(it->second.first,g.a);it->second.second++;}}}bank[0]=bank[1]=0;for(auto&u:use)bank[u.first[0]]+=size(u.first,u.second.first);}
 long total(){return data+4*(bank[0]+bank[1]);}
 void price(double lb,double cap,double mb=1){for(int op=0;op<NOP;op++){pen[op].assign(16*48,0);for(int s=0;s<16;s++)for(int M=0;M<3;M++)for(int e=0;e<16;e++){array<int,4>k={op,s,M,e};auto it=use.find(k);double z=it==use.end()?4*size(k,max(0,e-6)):4*size(k,it->second.first);int n=it==use.end()?1:it->second.second;pen[op][s*48+M*16+e]=min(cap,lb*(op?1:mb)*z/n);}}}
 void print(const char*n){printf("%s: avg %.0f max %d data %ld (%ld a frame) routines %zu bank %ld+%ld total %ld\n",n,avg,mx,data,data/91,use.size(),bank[0],bank[1],total());fflush(stdout);}
};
