#version 300 es
precision highp float;
precision highp int;
out vec4 O;
const float TAU=6.283185;
float H(int x){uint u=uint(x)*747796405u;u^=u>>16;u*=2246822519u;u^=u>>13;return float(u)*4.66e-10-1.;}
float vn(float x){float i=floor(x),f=fract(x);f*=f*(3.-2.*f);return mix(H(int(i)*7+1),H(int(i)*7+8),f);}
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hz(float m){return 440.*exp2((m-69.)/12.);}
float reed(float f,float a,float ph){
 float x=TAU*f*a;
 float v=sin(x+.5*sin(TAU*5.2*a+ph))+.5*sin(2.*x+.3*sin(TAU*5.2*a+ph))+.33*sin(3.*x)+.2*sin(4.*x)+.12*sin(5.*x);
 return exp(-a*2.6)*ss(0.,.012,a)*v;
}
float cel(float f,float a){float x=TAU*f*a;return exp(-a*3.4)*ss(0.,.006,a)*(sin(x)+.42*sin(2.76*x)*exp(-a*5.)+.18*sin(5.4*x)*exp(-a*10.));}
float plk(float f,float a,float d){float x=TAU*f*a;float v=sin(x)+.5*sin(2.*x)*exp(-a*d*.6)+.33*sin(3.*x)*exp(-a*d)+.2*sin(4.*x)*exp(-a*d*1.5);return exp(-a*d)*ss(0.,.008,a)*v;}
float kick(float a,float f0){float ph=TAU*(f0*a+55.*(1.-exp(-a*16.))/16.);return exp(-a*11.)*tanh(2.*sin(ph));}
const int ML[288]=int[288](74,99,78,81,78,74,76,99,79,83,79,76,74,78,79,81,99,83,81,99,78,74,99,78,74,99,78,86,83,81,83,79,78,74,99,99,76,78,79,85,83,81,81,99,74,78,74,99,83,99,81,78,81,83,86,83,81,79,78,79,81,99,78,74,78,81,85,99,81,76,81,85,83,81,78,83,99,86,83,79,74,79,99,83,85,81,76,81,99,85,85,81,76,81,85,81,79,99,83,86,83,79,78,99,81,86,81,78,79,81,83,86,99,83,81,85,88,85,81,99,79,99,83,86,83,79,78,99,81,86,81,78,81,85,88,85,88,85,86,83,81,78,74,99,83,86,83,81,83,81,78,81,83,86,83,81,79,83,86,83,79,83,81,85,88,85,81,85,83,86,83,81,78,81,79,83,79,78,76,78,81,85,88,85,88,85,88,85,81,76,81,85,79,99,99,83,99,99,76,99,99,79,99,99,83,99,99,78,99,99,81,99,99,85,99,99,79,99,83,86,99,83,76,99,99,79,99,76,81,99,85,88,99,85,86,99,81,78,74,78,74,78,81,86,99,86,83,86,83,79,83,99,86,83,81,78,81,83,85,88,85,81,85,99,74,78,81,86,90,86,83,86,83,79,83,86,85,88,85,81,85,81,86,99,99,86,99,99);
const int CH[48]=int[48](50,50,55,50,50,-47,57,50,-47,55,50,57,-47,55,57,57,55,50,55,57,55,50,57,50,-47,-47,55,57,-47,55,57,57,55,-52,-47,57,55,-52,57,50,50,55,50,57,50,55,57,50);
void main(){
 int i=int(gl_FragCoord.x)+4096*int(gl_FragCoord.y);
 float t=float(i)/48000.;
 O=vec4(0.);
 if(t>90.5)return;
 float b=t/1.8;
 int act=min(5,int(b/8.));
 float bt=t/.3;
 int bar=min(47,int(bt/6.));
 float lt=t-float(bar)*1.8;
 int cr=CH[bar]; int mn=cr<0?1:0; int root=cr<0?-cr:cr; int th=mn>0?3:4;
 float L=0.,R=0.,snd=0.,mel=0.,pl=0.,dm=0.;
 // lead melody (look back 5 eighths)
 for(int j=-5;j<=0;j++){
  int k=bar*6+j;
  if(k>=0){
   int n=ML[k];
   if(n<99){
    float age=t-float(k)*.3;
    if(age>=0.&&age<1.2){
     int bar2=k/6; int sec2=min(5,bar2/8);
     float f=hz(float(n));
     float v;
     if(sec2==4){
      v=cel(f,age)*.82+cel(f*1.003,age)*.36;
     }else{
      v=(reed(f,age,float(k)*.7)+reed(f*1.004,age+.003,float(k)*.7))*.26;
      if(sec2==5)v+=cel(f*2.,age)*.12;
     }
     v*=.8+.2*ss(0.,.8,t);
     L+=v*.92;R+=v*1.06;mel+=v;
    }
   }
  }
 }
 // bass + kick on beats 1 and 4; chord stabs on the other eighths
 float g0=sat(1.-ss(85.,88.5,t));
 for(int j=0;j<6;j++){
  float a=lt-float(j)*.3;
  if(a>=0.&&a<1.){
   int lj=j;
   if(lj==0||lj==3){
    int br=root-12+(lj==3?7:0);
    float v=plk(hz(float(br)),a,act==4?3.2:4.2)*.42*g0;
    if(lj==0)v+=kick(a,44.)*.30*g0;
    L+=v;R+=v;
   }else if(act!=4){
    int nn=root+12+(lj==2?th:lj==5?th+12:0);
    float g=lj==2?.15:lj==5?.19:0.;
    if(act==0)g*=.8;
    float v=(plk(hz(float(nn)),a,7.)+plk(hz(float(root+19)),a,7.)*.8)*g*g0;
    float pan=(lj==2?-.25:.25)*(lj==1?-1.:lj==4?-1.:1.);
    L+=v*(1.-pan*.45);R+=v*(1.+pan*.45);pl+=v;
   }
  }
 }
 // tambourine / snare accents (except night)
 if(act!=4){
  for(int j=0;j<6;j++){
   float a=lt-float(j)*.3;
   if(a>=0.){
    float g=(j==2||j==5)?.11:j==1||j==4?.05:.03;
    float v=g*(vn(t*3200.+float(j)*7.)+vn(t*2100.)*.6)*exp(-a*42.)*g0;
    dm+=v;
   }
  }
 }
 // act boundary crash + roll on last bar
 int ib=bar%8;
 if(ib==7){
  float a16=fract(t/.075);
  float g=.035+.16*sat((lt-0.9)/.9);
  dm+=g*(vn(t*2400.)+vn(t*3900.)*.5)*exp(-a16*20.)*g0;
 }
 if(ib==0&&bar>0){
  float a=lt;
  dm+=.36*(vn(t*900.+float(bar)*3.)+vn(t*1400.)*.5)*exp(-a*5.)*g0;
  dm+=.26*kick(a,52.)*g0;
 }
 // pad (soft chord bed in all acts except maybe town)
 for(int k=0;k<3;k++){
  int n=root+12+(k==0?0:k==1?th:7);
  float f=hz(float(n));
  float e=(act==4?.095:act==0?.055:.065);
  float v=e*ss(0.,.15,lt)*exp(-lt*.5)*(sin(TAU*f*t+.3*sin(t*2.))+ .3*sin(TAU*2.*f*t));
  L+=v;R+=v;
 }
 // night: soft bell doubling on slots 0 and 3
 if(act==4){
  for(int j=0;j<2;j++){
   float a=lt-float(j)*.9;
   if(a>=0.&&a<2.5){
    int n=root+24+(j==0?0:th);
    float v=cel(hz(float(n)),a)*.10;
    L+=v*.8;R+=v;
   }
  }
 }
 // final D major chord ring at bar 47
 float fe=t-84.8;
 if(fe>0.&&fe<4.5){
  float e=ss(0.,.04,fe)*exp(-max(fe,0.)*.85);
  for(int k=0;k<4;k++){
   float f=hz(float(root+12+(k==0?0:k==1?4:k==2?7:12)));
   L+=e*.075*sin(TAU*f*fe);
   R+=e*.075*sin(TAU*f*fe+.4);
  }
  snd+=e*.06*(vn(fe*900.)+vn(fe*1300.)*.5);
 }
 L+=dm*.8;R+=dm*.8;
 float gate=ss(0.,.4,t)*(1.-ss(87.8,90.2,t));
 L*=1.0*gate;R*=1.0*gate;
 float send=(mel*.45+pl*.4+dm*.5+snd*.5)*.42*gate;
 O=vec4(L,R,send,send*.93);
}
