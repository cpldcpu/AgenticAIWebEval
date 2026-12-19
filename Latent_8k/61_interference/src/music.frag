#version 300 es
precision highp float;
precision highp int;
out vec4 O;
const float TAU=6.283185;
float H(int x){uint u=uint(x)*747796405u;u^=u>>16;u*=2246822519u;u^=u>>13;return float(u)*4.66e-10-1.;}
float vn(float x){float i=floor(x),f=fract(x);f*=f*(3.-2.*f);return mix(H(int(i)*7+1),H(int(i)*7+8),f);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hz(float m){return 440.*exp2((m-69.)/12.);}
const int CH[5]=int[5](0,3,7,10,14);
const int MEL[16]=int[16](74,99,77,81,99,79,77,99,76,99,79,83,99,81,79,99);
const int MEL2[16]=int[16](81,99,84,88,99,86,84,99,83,99,86,89,99,88,86,99);
const int MEL3[16]=int[16](62,99,65,69,99,67,65,99,60,99,64,67,99,65,64,99);
const int BASS[16]=int[16](0,99,0,7,99,0,10,99,0,99,7,99,5,99,3,99);
const int STAB[16]=int[16](0,99,7,99,3,99,10,99,0,99,7,99,5,99,3,99);
const int MEL4[16]=int[16](69,99,72,76,99,74,72,99,67,99,72,74,99,76,74,99);
const int MEL5[32]=int[32](76,99,79,83,99,81,79,99,74,99,77,81,99,79,77,99,76,99,81,84,99,83,81,99,74,99,77,79,99,81,79,99);
const int MEL6[64]=int[64](62,99,65,69,99,67,65,99,60,99,64,67,99,65,64,99,62,99,65,69,99,72,69,99,67,99,65,64,99,60,62,99,65,99,69,72,99,70,69,99,67,99,64,67,99,65,64,99,62,99,65,69,99,67,65,99,60,99,64,67,99,65,64,99);
const int HAT[4]=int[4](43690,21845,52428,30840);
const int MEL7[64]=int[64](99,67,99,60,69,65,62,65,99,74,60,74,64,65,64,62,60,74,99,72,67,99,72,60,72,60,74,65,65,65,62,99,72,64,65,64,72,67,60,99,74,64,62,67,99,64,72,99,69,62,64,67,65,62,74,64,60,64,69,69,62,64,62,99);
const int PAN7[64]=int[64](4,-1,-4,-1,1,2,3,1,-4,1,-4,-2,-1,-2,4,4,-1,-4,2,1,-1,0,2,-2,-1,-1,-4,-3,4,-2,4,-3,-3,4,4,-3,1,1,0,0,-4,0,-4,-4,3,-3,1,3,3,-1,-1,0,4,0,-4,-1,-3,2,1,-4,2,3,3,-2);
const int VEL7[64]=int[64](7,8,2,4,2,1,5,5,2,5,1,3,4,1,2,5,6,7,8,4,3,1,2,1,4,2,6,6,1,8,6,6,3,3,7,7,1,3,5,8,6,3,7,5,2,1,5,8,6,5,2,1,7,1,7,4,8,8,7,6,8,1,6,7);
const int DET7[64]=int[64](-4,-2,-3,-3,4,2,1,-2,-3,3,-3,4,4,-3,2,-2,1,-1,4,-4,1,2,-4,-4,1,4,0,3,0,-3,-1,-2,1,-2,3,1,4,-1,1,-4,2,-1,-2,-1,-4,4,3,-3,4,0,4,-2,-2,2,2,-2,-2,-4,1,-2,-1,1,0,-1);
float bell(float f,float a){
 float x=TAU*f*a,b=exp(-a*3.);
 float v=sin(x+1.8*b*sin(2.01*x))+.38*b*sin(2.76*x)+.18*b*b*sin(5.4*x+1.);
 return v*exp(-a*3.2)*ss(0.,.003,a);
}
float kick(float a){
 float ph=TAU*(42.*a+105.*(1.-exp(-a*28.))/28.);
 return tanh(1.3*sin(ph)+.12*vn(a*2800.)*exp(-a*65.))*exp(-a*7.)*ss(0.,.002,a);
}
float boom(float a){
 float ph=TAU*(32.*a+90.*(1.-exp(-a*14.))/14.);
 return tanh(1.5*sin(ph)+.2*vn(a*3200.)*exp(-a*20.))*exp(-a*2.1)*ss(0.,.003,a);
}
float snare(float a){
 float v=vn(a*7200.)+.45*sin(TAU*188.*a)*exp(-a*22.);
 return v*exp(-a*19.)*ss(0.,.0015,a);
}
float pluck(float f,float a){
 float x=TAU*f*a;
 return (sin(x+2.5*exp(-a*8.)*sin(2.01*x))+.25*sin(3.01*x)*exp(-a*5.))*exp(-a*6.)*ss(0.,.002,a);
}
float glass(float f,float a){
 float x=TAU*f*a,e=exp(-a*4.);
 return (sin(x+1.2*e*sin(3.01*x))+.45*e*sin(2.76*x)+.22*e*e*sin(5.4*x+1.))*exp(-a*2.8)*ss(0.,.002,a);
}
float reed(float f,float a){
 float x=TAU*f*a,e=exp(-a*5.);
 return (sin(x+1.4*e*sin(2.01*x))+.35*sin(2.*x)*e+.18*sin(3.*x)*e*e)*exp(-a*4.)*ss(0.,.003,a);
}
float brass(float f,float a){
 float x=TAU*f*a,e=exp(-a*3.);
 return tanh((sin(x)+.5*sin(2.*x)+.25*sin(3.*x))*e)*exp(-a*3.)*ss(0.,.004,a);
}
void main(){
 int i=int(gl_FragCoord.x)+3000*int(gl_FragCoord.y);
 O=vec4(0);
 if(i>=2880000)return;
 float t=float(i)/48000.;
 int bar=i/96000,s16=i/6000,s=s16-16*bar,bl=i-96000*bar;
 float a=float(bl-6000*s)/48000.;
 int sec=bar<4?0:bar<12?1:bar<20?2:bar<26?3:4;
 float L=0.,R=0.,sL=0.,sR=0.;
 int root=bar<4?50:bar<8?46:bar<12?53:bar<16?48:bar<20?50:bar<24?46:50;
 // Five detuned harmonic voices: the slow stereo beats are the drone's interference.
 for(int j=0;j<5;j++){
  float f=hz(float(root+CH[j])),g=(sec==0?.018:.026)*(1.-.07*float(j));
  float pan=(float(j)-2.)*.12;
  float v=sin(TAU*f*t+float(j))+.32*sin(TAU*f*2.002*t+float(j)*1.3);
  float w=sin(TAU*f*1.003*t+float(j)*.7)+.25*sin(TAU*f*2.001*t+1.);
  L+=v*g*(1.-pan);R+=w*g*(1.+pan);sL+=v*g*.3;sR+=w*g*.3;
 }
 // An original two-bar glass-bell phrase, one eighth note per event.
 float ae=float(bl-12000*(s16/2-8*bar))/48000.;
 for(int j=0;j<8;j++){
  int kk=s16/2-j;if(kk<0)continue;
  int n=MEL[kk-16*(kk/16)];if(n>90)continue;
  float age=ae+.25*float(j),v=bell(hz(float(n)),age)*.075;
  float pan=(kk&1)==0?-.35:.35;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.4;sR+=v*.4;
 }
 // Offbeat chord stabs add a shorter harmonic answer.
 for(int j=0;j<8;j++){
  int kk=s16/2-j;if(kk<0)continue;
  int n=STAB[kk-16*(kk/16)];
  if(n>90||sec<1||sec>3)continue;
  float age=ae+.25*float(j);
  for(int k=0;k<4;k++){
   float f=hz(float(root+CH[k]+n+12)),v=pluck(f,age)*.012,pan=(float(k)-1.5)*.18;
   L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.25;sR+=v*.25;
  }
 }
 // A lower plucked voice answers the glass bells.
 for(int j=0;j<8;j++){
  int kk=s16/2-j;if(kk<0)continue;
  int n=MEL3[kk-16*(kk/16)];
  if(n>90||sec<1||sec>3)continue;
  float age=ae+.25*float(j),v=pluck(hz(float(n)),age)*.04;
  float pan=(kk&1)==0?-.3:.3;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.3;sR+=v*.3;
 }
 // A higher counter-melody enters only in the dense acts.
 for(int j=0;j<8;j++){
  int kk=s16/2-j;if(kk<0)continue;
  int n=MEL2[kk-16*(kk/16)];
  if(n>90||sec<2||sec>3)continue;
  float age=ae+.25*float(j),v=bell(hz(float(n)),age)*.035;
  float pan=(kk&1)==0?.45:-.45;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.4;sR+=v*.4;
 }
 // A detuned unison doubles the highest counter-line.
 for(int j=0;j<8;j++){
  int kk=s16/2-j;if(kk<0)continue;
  int n=MEL4[kk-16*(kk/16)];
  if(n>90||sec<2||sec>3)continue;
  float age=ae+.25*float(j),f=hz(float(n));
  float v=(bell(f,age)+.45*bell(f*1.006,age))*.022;
  float pan=(kk&1)==0?-.5:.5;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.35;sR+=v*.35;
 }
 // A 32-step glass arpeggio with detuned partials fills the dense acts.
 for(int j=0;j<16;j++){
  int kk=s16-j;if(kk<0)continue;
  int n=MEL5[kk-32*(kk/32)];
  if(n>90||sec<2||sec>3)continue;
  float age=a+.125*float(j),f=hz(float(n));
  float v=(glass(f,age)+.35*glass(f*1.004,age))*.014;
  float pan=(kk&1)==0?.65:-.65;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.45;sR+=v*.45;
 }
 // A 64-step reed counterpoint with a detuned second reed.
 for(int j=0;j<16;j++){
  int kk=s16-j;if(kk<0)continue;
  int n=MEL6[kk-64*(kk/64)];
  if(n>90||sec<1||sec>3)continue;
  float age=a+.125*float(j),f=hz(float(n));
  float v=(reed(f,age)+.3*reed(f*1.003,age))*.018;
  float pan=(kk&1)==0?-.4:.4;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.35;sR+=v*.35;
 }
 // A 64-step sequencer with independent pan, velocity and detune.
 for(int j=0;j<16;j++){
  int kk=s16-j;if(kk<0)continue;
  int q=kk-64*(kk/64),n=MEL7[q];
  if(n>90||sec<1||sec>3)continue;
  float age=a+.125*float(j),f=hz(float(n)),det=float(DET7[q])*.001;
  float v=(brass(f*(1.+det),age)+.3*brass(f*(1.-det),age))*float(VEL7[q])*.003;
  float pan=float(PAN7[q])*.1;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.3;sR+=v*.3;
 }
 // Bar-locked chord stabs make the harmony move with the camera edits.
 if(s==0&&sec>0&&sec<4){
  for(int j=0;j<5;j++){
   float f=hz(float(root+CH[j]+12)),v=bell(f,a)*.018,pan=(float(j)-2.)*.16;
   L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.35;sR+=v*.35;
  }
 }
 // A higher ping-pong sixteenth arpeggio answers the bell phrase.
 for(int j=0;j<8;j++){
  int kk=s16-j;if(kk<0)continue;
  int n=MEL[kk-16*(kk/16)];
  if(n>90||sec==0||sec==4)continue;
  float age=a+.125*float(j),v=bell(hz(float(n+12)),age)*.022;
  float pan=(kk&1)==0?.55:-.55;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.35;sR+=v*.35;
 }
 // Soft membrane pulse; the arrangement opens up rather than becoming a drum loop.
 float ka=float(bl-24000*(s16/4-4*bar))/48000.;
 for(int j=0;j<4;j++){
  int kk=s16/4-j;if(kk<0)continue;
  float g=sec==0?(bar>=2&&(kk&3)==0)?.04:0.:sec==4?.08:.12;
  if((kk&3)==2&&sec>=2)g*=.55;
  if(g<=0.)continue;
  float v=kick(ka+.5*float(j))*g;
  L+=v;R+=v;sL+=v*.08;sR+=v*.08;
 }
 // A short sub-bass answer gives each beat weight without another drum pattern.
 for(int j=0;j<4;j++){
  int kk=s16/4-j;if(kk<0||sec==0||sec==4)continue;
  float age=ka+.5*float(j),v=sin(TAU*hz(float(root-12))*age)*exp(-age*3.5)*ss(0.,.008,age)*.04;
  L+=v;R+=v;sL+=v*.05;sR+=v*.05;
 }
 // A low FM answer moves the bass between the membrane pulses.
 for(int j=0;j<4;j++){
  int kk=s16/2-j;if(kk<0||sec==0||sec==4)continue;
  int n=MEL[kk-16*(kk/16)];if(n>90)continue;
  float age=a+.25*float(j),f=hz(float(root-12+(n%12)));
  float v=sin(TAU*f*age+1.5*exp(-age*5.)*sin(2.01*TAU*f*age))*exp(-age*4.)*ss(0.,.005,age)*.025;
  float pan=(kk&1)==0?-.25:.25;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.1;sR+=v*.1;
 }
 // A syncopated plucked bass sequence gives the loom its own pulse.
 for(int j=0;j<8;j++){
  int kk=s16-j;if(kk<0)continue;
  int kb=kk/16,ks=kk-16*kb,n=BASS[ks];
  if(n>90||sec==0||sec==4)continue;
  float age=a+.125*float(j),v=pluck(hz(float(root-12+n)),age)*.045;
  float pan=(ks&1)==0?-.15:.15;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.08;sR+=v*.08;
 }
 // Inharmonic ticks and a dry noise answer on the backbeat.
 if(sec>0&&(s==4||s==12)){
  float v=vn(a*7200.)*exp(-a*24.)*.045,pan=s==12?.18:-.18;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.25;sR+=v*.25;
 }
 if(sec>0&&(s&3)==2){
  float v=vn(a*10500.)*exp(-a*75.)*.022,pan=(s&4)==0?.25:-.25;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.15;sR+=v*.15;
 }
 if(sec>0&&sec<4&&s==14){
  float v=vn(a*9000.)*exp(-a*35.)*.025,pan=s==14?.35:-.35;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.2;sR+=v*.2;
 }
 // A restrained glass snare marks the backbeat through the main acts.
 for(int j=0;j<8;j++){
  int kk=s16-j;if(kk<0)continue;
  int kb=kk/16,ks=kk-16*kb;
  if(sec<1||sec>3||(ks!=4&&ks!=12))continue;
  float age=a+.125*float(j),v=snare(age)*.03,pan=ks==12?.2:-.2;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.25;sR+=v*.25;
 }
 // Short noise percussion fills the offbeats without another stored pattern.
 for(int j=0;j<8;j++){
  int kk=s16-j;if(kk<0)continue;
  int ks=kk-16*(kk/16);
  if(sec==0||sec==4||(ks&3)!=3)continue;
  float age=a+.125*float(j),v=vn(age*11000.)*exp(-age*55.)*.018,pan=(ks&4)==0?.3:-.3;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.15;sR+=v*.15;
 }
 // A four-bar hat mask adds a longer rhythmic cycle.
 for(int j=0;j<8;j++){
  int kk=s16-j;if(kk<0)continue;
  int hm=HAT[(kk>>4)&3];
  if(sec==0||sec==4||((hm>>(kk&15))&1)==0)continue;
  float age=a+.125*float(j),v=vn(age*12000.)*exp(-age*70.)*.014,pan=(kk&1)==0?.35:-.35;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.15;sR+=v*.15;
 }
 // Four two-second noise risers lead into the structural impacts.
 for(int j=0;j<4;j++){
  int ib=j==0?4:j==1?12:j==2?20:26;
  float age=float(i-96000*(ib-2))/48000.;
  if(age<0.||age>=2.)continue;
  float x=age*.5,e=x*x*(3.-2.*x);
  float v=(vn(age*900.+float(j)*17.)+.5*vn(age*4200.))*e*e*.035;
  float w=(vn(age*1100.+float(j)*23.)+.5*vn(age*4700.))*e*e*.035;
  L+=v;R+=w;sL+=v*.5;sR+=w*.5;
 }
 // Low impacts lock the camera cuts at 8, 24 and 40 seconds to the score.
 for(int j=0;j<3;j++){
  int ib=j==0?4:j==1?12:20;
  float age=float(i-96000*ib)/48000.;
  if(age<0.||age>=2.)continue;
  float v=boom(age)*(.16+.04*float(j));
  L+=v;R+=v;sL+=v*.25;sR+=v*.25;
 }
 // Final D-minor/add9 impact and a long, fading chord.
 float age=float(i-2496000)/48000.;
 if(age>=0.&&age<4.){
  float ph=TAU*(38.*age+80.*(1.-exp(-age*12.))/12.);
  float v=tanh(1.4*sin(ph))*exp(-age*1.1)*.22;
  L+=v;R+=v;sL+=v*.2;sR+=v*.2;
  for(int j=0;j<5;j++){
   float f=hz(float(62+CH[j])),q=sin(TAU*f*age+float(j))*.06*exp(-age*.7)*ss(0.,.02,age);
   float pan=(float(j)-2.)*.14;
   L+=q*(1.-pan);R+=q*(1.+pan);sL+=q*.4;sR+=q*.4;
  }
 }
 float gate=ss(0.,.08,t)*(1.-ss(58.4,59.2,t));
 O=vec4(L*gate,R*gate,sL*gate*.7,sR*gate*.7);
}
