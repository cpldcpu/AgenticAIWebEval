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
float cel(float f,float a){float x=TAU*f*a;return exp(-a*3.2)*ss(0.,.006,a)*(sin(x)+.42*sin(2.76*x)*exp(-a*5.)+.18*sin(5.4*x)*exp(-a*10.)+.12*sin(4.1*x)*exp(-a*9.));}
float plk(float f,float a,float d){float x=TAU*f*a;float v=sin(x)+.5*sin(2.*x)*exp(-a*d*.6)+.33*sin(3.*x)*exp(-a*d)+.2*sin(4.*x)*exp(-a*d*1.5);return exp(-a*d)*ss(0.,.01,a)*v;}
float bas(float f,float a){float x=TAU*f*a;return exp(-a*2.8)*ss(0.,.015,a)*(sin(x)+.45*sin(2.*x)*exp(-a*2.)+.2*sin(3.*x)*exp(-a*4.));}
float kick(float a,float f0){float ph=TAU*(f0*a+55.*(1.-exp(-a*16.))/16.);return exp(-a*11.)*tanh(2.*sin(ph));}
const int CH[6]=int[6](55,58,60,63,65,67),Q[6]=int[6](3,4,3,4,4,4);
// melody: 48 bars x 3 beats (midi, 99 rest)
const int ML[144]=int[144](99,99,99,99,99,99,79,74,70,74,99,67,72,74,77,79,74,70,69,70,72,74,99,99,82,77,74,70,74,77,79,74,70,72,77,79,82,79,77,74,77,82,81,77,74,70,74,77,79,75,72,75,72,70,72,75,79,84,79,75,82,79,74,72,74,79,75,79,82,84,99,99,79,82,87,87,82,79,75,79,82,82,79,75,84,80,75,72,75,80,84,80,75,75,99,99,77,84,81,77,72,69,69,72,77,81,77,72,84,81,77,79,81,84,81,77,72,74,77,81,79,83,86,83,79,74,71,74,79,83,86,91,79,83,86,84,79,74,74,79,83,86,99,99);
// chimes: beat, midi, gain
const vec3 EV[8]=vec3[8](vec3(0.,79.,.5),vec3(48.,87.,.7),vec3(85.6,86.,.9),vec3(120.6,91.,.9),vec3(127.4,79.,.8),vec3(138.,91.,.7),vec3(141.,86.,.8),vec3(143.,91.,.7));
void main(){
 int i=int(gl_FragCoord.x)+4096*int(gl_FragCoord.y);
 float t=float(i)/48000.;
 O=vec4(0.);
 if(t>90.)return;
 float b=t/1.875;
 int act=min(5,int(b/8.));
 float bt=t/0.625;
 int bar=min(47,int(bt/3.));
 float lt=t-float(bar)*1.875;
 int ib=bar-act*8;
 int root=CH[act]+((act==3&&ib>=4)?5:0);
 int q=Q[act];
 float L=0.,R=0.,snd=0.,mel=0.,pl=0.;
 // ---- melody: celesta, look back 2 beats ----
 for(int j=-2;j<=2;j++){
  int k=bar*3+j;
  if(k>=0&&k<144){
   int n=ML[k];
   if(n<99){
    float age=t-float(k)*.625;
    if(age>=0.&&age<3.){
     float v=cel(hz(float(n)),age)*.42;
     v*=.75+.25*ss(30.,44.,b);
     L+=v*.9;R+=v*1.05;mel+=v;
    }
   }
  }
 }
 // ---- chord pad (3 tones, act envelopes) ----
 for(int k=0;k<4;k++){
  int n=root+(k==0?0:k==1?12:k==2?12+q:19);
  float f=hz(float(n));
  float st=float(act)*15.;
  float e=ss(st-1.5,st+3.,t)*(1.-ss(st+13.,st+16.2,t))*(act<1?.045:act<4?.062:.08)*(k==0?1.1:1.);
  float v=e*(sin(TAU*f*t+.4*sin(t*1.3))+ .3*sin(TAU*2.*f*t)+.12*sin(TAU*3.*f*t));
  float pan=float(k)*.33-0.5;
  L+=v*(1.-pan*.5);R+=v*(1.+pan*.5);
 }
 // sub drone
 {
  float f=hz(float(root-24));
  float sg=act==0?.07:.11;
  float v=sg*(1.+.25*sin(t*.8))*sin(TAU*f*t)*ss(0.,1.5,t)*(1.-ss(86.,89.5,t));
  L+=v;R+=v;
 }
 // ---- waltz bass + pah-pah ----
 for(int j=0;j<3;j++){
  float a=lt-float(j)*.625;
  if(a>=0.){
   if(j==0){
    float g=act==0?.36:act<4?.4:.48;
    float v=bas(hz(float(root-12)),a)*g;
    if(act==4)v+=bas(hz(float(root-24)),a)*.18;
    L+=v;R+=v;
   }else if(act>=1){
    float gd=act==4?8.:4.5;
    float g=act==1?.16:act==4?.2:.25;
    float v=0.;
    v+=plk(hz(float(root+12+q)),a,gd)*g;
    v+=plk(hz(float(root+19)),a,gd)*g*.85;
    if(act>=4)v+=plk(hz(float(root+24)),a,gd)*g*.5;
    float pan=j==1?-.25:.25;
    L+=v*(1.-pan*.5);R+=v*(1.+pan*.5);pl+=v;
   }
  }
 }
 // ---- eighth-note celesta arpeggio from act 1 ----
 if(act>=1){
  float g=act==1?.07:act==2?.09:act==3?.11:act==4?.09:.115;
  for(int j=0;j<6;j++){
   float a=lt-float(j)*.3125;
   if(a>=0.&&a<1.2){
    int idx=(bar*6+j)%4;
    int n=root+12+(idx==0?0:idx==1?q:idx==2?7:12);
    float v=cel(hz(float(n)),a)*g*ss(0.,.16,a);
    L+=v*.85;R+=v*1.1;pl+=v*.5;
   }
  }
 }
 // ---- chimes ----
 for(int k=0;k<8;k++){
  float age=t-EV[k].x*.625;
  if(age>=0.&&age<4.){
   float v=EV[k].z*.3*exp(-age*1.9)*ss(0.,.01,age)*(sin(TAU*hz(EV[k].y)*age)+.4*sin(TAU*hz(EV[k].y)*2.4*age)*exp(-age*3.));
   L+=v*.8;R+=v; snd+=v;
  }
 }
 // ---- press machine: act 4 ratchet and roller ----
 float dm=0.;
 if(act==4){
  float g=.08+.16*sat((t-61.)/8.);
  float a16=fract(t/.15625);
  dm+=g*(vn(t*2600.)+vn(t*1700.)*.6)*exp(-a16*16.)*ss(.0,.1,t-60.);
  dm+=g*.85*kick(mod(lt,.625),40.);
  float rr=ss(32.5,33.2,b)*(1.-ss(35.6,36.3,b));
  dm+=rr*.05*(vn(t*520.)+vn(t*880.)*.5)*(.6+.4*sin(t*31.));
 }
 if(act==5){
  float g=.12*(1.-ss(86.,89.,t));
  dm+=g*kick(mod(lt,1.875),40.);
  dm+=g*.6*kick(mod(lt-.625,1.875),42.);
 }
 // seal stamp and specimen stamp thumps
 float s1=t-53.531;if(s1>0.&&s1<1.5)dm+=.7*kick(s1,48.)+vn(s1*900.)*exp(-s1*18.)*.15;
 float s2=t-79.594;if(s2>0.&&s2<1.5)dm+=.85*kick(s2,44.)+vn(s2*800.)*exp(-s2*16.)*.2;
 L+=dm;R+=dm;
 // ---- air ----
 float air=(act==0?.012:act==5?.02:.008)*(.6+.4*sin(t*.7+float(act)));
 air*=vn(t*1500.+9.)+vn(t*2300.+41.)*.6;
 L+=air;R+=air*(.6+.4*vn(t*900.+3.));
 // ---- final chord swell at bar 47 ----
 float fe=t-87.5;
 if(fe>0.&&fe<2.5){
  float e=ss(0.,.05,fe)*exp(-max(fe,0.)*.9);
  for(int k=0;k<4;k++){
   float f=hz(float(root+12+(k==0?0:k==1?q:k==2?7:12)));
   L+=e*.07*sin(TAU*f*fe);R+=e*.07*sin(TAU*f*fe+.3);
  }
 }
 // ---- mix ----
 float gate=ss(0.,.5,t)*(1.-ss(88.3,90.,t));
 L*=1.0*gate;R*=1.0*gate;
 float send=(mel*.4+pl*.35+snd*.6+dm*.5)*.42*gate;
 O=vec4(L,R,send,send*.93);
}
