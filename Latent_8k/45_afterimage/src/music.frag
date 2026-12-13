#version 300 es
precision highp float;
out vec4 O;
float wave(float x){return sin(6.283185*x);}
float hz(float n){return 36.708*exp2(n/12.);}
float noise(float n){return fract(sin(n)*4351.814)*2.-1.;}
float env(float t,float rate){return min(1.,t*180.)*exp(-rate*t);}
float root(float b){return float[8](0.,-4.,3.,-2.,0.,-4.,-2.,-2.)[int(mod(b/8.,8.))];}
void main(){
 float n=floor(gl_FragCoord.x)+4096.*floor(gl_FragCoord.y);
 float b=n/18000.,bar=mod(b,32.),r=root(b),m=mod(b,8.),w=noise(n);
 vec2 c=vec2(0),d=c;
 bool drums=b>=64.&&b<128.||b>=160.&&b<288.;
 // D minor / Bb / F / C, open fifths and suspended ninths
 for(int i=0;i<5;i++){
  float t=mod(b,8.),p=hz(r+float[5](12.,19.,24.,26.,31.)[i])*t;
  c+=(sin(vec2(1.002,.998)*p*6.283)+.28*wave(2.*p)+.12*wave(3.*p))*.052*
    min(1.,t*.74)*min(1.,8.-t)*smoothstep(8.,56.,b);
 }
 // music box with ping-pong repeats
 for(int i=0;i<4;i++){
  float h=b-float(i)*.75;
  if(h<0.)continue;
  float t=mod(h,.5),a=mod(h,8.);
  float q=float[16](12.,19.,26.,31.,24.,26.,19.,31.,12.,19.,24.,26.,31.,26.,24.,19.)[int(a*2.)];
  if(b<32.||b>=288.){
   t=fract(h);
   q=float[16](24.,31.,38.,36.,31.,26.,24.,19.,24.,31.,36.,34.,31.,26.,22.,19.)[int(mod(h,16.))];
  }
  float p=hz(root(h)+q+(b<32.||b>=288.?0.:12.))*t;
  c+=vec2(i==1?.25:1.,i==2?.25:1.)*(wave(p+.13*wave(p*2.01)*exp(-9.*t))+.25*wave(p*3.003))*env(t,5.)*exp(-float(i)*.64)*.16;
 }
 // sustained lead, two-bar call and response
 if(b>=96.&&b<128.||b>=192.&&b<288.){
  float t=mod(m,2.),a=floor(m/2.);
  if(a<1.&&t>=1.5){a=4.;t-=1.5;}
  float q=float[10](15.,14.,12.,7.,19.,7.,10.,12.,14.,12.)[int(a)+(mod(b,16.)>=8.?5:0)];
  float p=hz(24.+q)*t+.023*wave(t*2.1);
  vec2 lead=vec2(0);
  for(int i=1;i<=9;i++){
   float h=float(i);
   lead+=sin(vec2(.997,1.003)*p*h*6.283)/h;
  }
  c+=(lead+.4*wave(p*.5))*.157*env(t,.44)*min(1.,(a==0.?1.5:a==4.?.5:2.)*18.-t*18.);
 }
 if(b>=32.&&b<288.){
  float t=mod(b,2.),p=hz(r)*t;
  if(m>6.5){t=mod(b,.5);p=hz(r+12.)*t;}
  d+=(wave(p+.085*wave(p*2.))+.32*wave(p*2.003)+.17*wave(3.*p))*.4*env(t,.42)*min(1.,(m>=6.5?.5-mod(t,.5):2.-t)*50.);
  if(drums){
   float z=mod(b,.25),cut=exp(-z*13.);
   c+=sin(vec2(.995,1.005)*p*12.566+.69*sin(25.13*p)+cut*wave(p*4.))*.107*env(t,.71);
  }
 }
 // breakbeat, snare wire and ghost strokes
 float x=mod(b,.5),h=w-noise(n-1.);
 if(drums||b>48.&&b<64.){
  int i=int(m*2.);
  float t=fract(b);
  if(bar>30.||i==5||i==7||i==11)t=x;
  if(drums&&(i<=1||i==5||i==7||i==8||i==9||i==11||bar>31.))
    d+=sin(121.*t-6.*exp(-t*48.))*env(t,7.)*.9;
  float u=mod(b+1.,2.);
  if(i==9||i==12||i==15||bar>30.)u=mod(b,.25);
  c+=(sin(430.*u-3.*exp(-u*30.))+.52*wave(94.*u)+w*1.6)*env(u,12.)*(u<.25&&fract(b)!=u?.075:.28);
  d+=h*env(x,fract(b)>.5?17.:36.)*.105;
  c+=h*env(bar,2.)*.18;
 }
 // offbeat tambourine, kick ducking, pitched tom fill
 if(drums){
  float tap=mod(b+.5,1.);
  c*=.64+.36*smoothstep(0.,.31,fract(b));
  c+=vec2(h,w-noise(n-3.))*env(tap,10.)*.078;
  if(bar>28.){
   float x=mod(b,.25),t=floor((bar-28.)*4.);
   d+=sin((286.-t*9.)*x-3.*exp(-38.*x))*env(x,10.)*.31;
  }
 }
 // wide, slow answering part
 if(b>64.&&b<288.){
  float aa=mod(b,32.),t=mod(b,4.);
  float q=float[8](19.,26.,24.,22.,19.,15.,17.,14.)[int(aa/4.)];
  float p=hz(q+12.)*t+.068*wave(1.91*t);
  c+=sin(vec2(.998,1.002)*p*6.283+.41*wave(p*2.))*.128*min(1.,t*1.6)*min(1.,4.-t);
 }
 float y=mod(b,32.);
 c+=w*.14*smoothstep(27.,32.,y)*step(b,286.);
 // CRT flyback, tuning noise, and the final relay
 if(b<9.)c+=wave(3000.*b+223.*b*b)*.016*env(b,.21);
 if(b>306.){c*=(1.-smoothstep(306.,312.,b));d+=w*.093*step(b,313.6);}
 if(drums&&bar<4.){
   float m1=wave(y*1280.)*wave(y*1738.)+wave(y*753.)*wave(y*2215.);
   c+=(m1+h)*env(y,1.56)*.082;
 }
 if(b>=64.&&b<288.)d+=sin(107.*y-39.*exp(-y*6.))*env(y,1.9)*.36;
 float f=b-314.;
 if(f>0.)d+=(w+.6*wave(f*1600.))*env(f,18.)*.32;
 O=vec4(c+d,c)*smoothstep(0.,2.,320.-b);
}


