// g++ -O3 -march=native -std=c++17 -pthread f3.cpp -o f3; ./f3 420 151000 439500 900 8   (balls, cycles, bytes, sweeps, passes) -> sol420.bin
#include "full.h"
// every frame gets its own price for memory, so that all of them take about the same time; the price of routines follows the total
void saveF(Full&F,const char*n){FILE*f=fopen(n,"wb");for(auto&r:F.R){int a[3]={(int)r.f.size(),(int)r.clr.size(),r.cyc};fwrite(a,4,3,f);fwrite(r.f.data(),sizeof(Frag),r.f.size(),f);fwrite(r.clr.data(),sizeof(Clr),r.clr.size(),f);}fclose(f);}
int main(int ac,char**av){N=atoi(av[1]);double T=atof(av[2]),Mem=atof(av[3]);int sw=atoi(av[4]);int slow=atoi(av[5]);ball();regs();Full F;vector<int>all;for(int t=0;t<=90;t++)all.push_back(t);vector<double>lam(91,4);double lb=1;string n="sol"+to_string(N)+".bin";
 F.run(60,all,lam);F.stat();
 for(int k=0;k<10;k++){for(int t=0;t<91;t++)lam[t]=min(40.,max(.05,lam[t]*exp((T*1.045-F.R[t].cyc)/3500.)));F.price(lb,400);F.run(60,all,lam);F.stat();double mem60=F.data*.93+4*(F.bank[0]+F.bank[1])*.965;printf("lb %.2f est.mem %.0f ",lb,mem60);F.print("balance");lb*=pow(mem60/Mem,k<4?12:20);lb=min(lb,12.);}
 F.price(lb,400);F.run(sw,all,lam);F.stat();F.print("long");saveF(F,n.c_str());
 for(int p=0;p<slow;p++){vector<pair<int,int>>v;for(int t=0;t<=90;t++)v.push_back({F.R[t].cyc,t});sort(v.rbegin(),v.rend());vector<int>w;for(auto&q:v)if(q.first>T-500&&w.size()<30)w.push_back(q.second);bool memo=w.size()<4;if(memo||F.total()>Mem+3000){for(int j=60;j<91;j++)w.push_back(v[j].second);}for(int t:w)lam[t]=min(40.,max(.02,lam[t]*exp((T-300-F.R[t].cyc)/2500.)));
  auto old=F.R;F.price(lb,400);SEED+=977;F.run(sw*2,w,lam);for(int t:w){bool o=old[t].cyc>T,nn=F.R[t].cyc>T;bool keep=o&&F.R[t].cyc>=old[t].cyc;if(!o&&(nn||F.R[t].by>=old[t].by))keep=true;if(keep)F.R[t]=old[t];}F.stat();printf("%zu ",w.size());F.print("refined");saveF(F,n.c_str());}}
