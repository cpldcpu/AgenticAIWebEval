#version 300 es
// LATENT 60 SPECULAR -- GPU soundtrack, one pixel per stereo sample at 48 kHz.
// Original 150 BPM 4/4 minimal techno growing into breakbeat/schranz in A minor.
// beat = 0.4 s = 19200 samples, bar = 1.6 s = 76800, sixteenth = 0.1 s = 4800.
// 36 bars = 57.6 s + 2.4 s tail = 60 s = 2880000 samples; index = x + 3000*y (3000x960).
// Hard impacts at bars 4/12/20/28/35 (6.4/19.2/32/44.8/56 s). Picture cuts to black
// at 57.6 s; audio resolves to silence by ~59.2 s. O.xy = dry L/R, O.zw = reverb
// send L/R (main adds the FDN hall, tanh limiter and the post-hall ending fade).
precision highp float;
precision highp int;
out vec4 O;
const float TAU=6.283185;
float H(int x){uint u=uint(x)*747796405u;u^=u>>16;u*=2246822519u;u^=u>>13;return float(u)*4.66e-10-1.;}
float vn(float x){float i=floor(x),f=fract(x);f*=f*(3.-2.*f);return mix(H(int(i)*7+1),H(int(i)*7+8),f);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hz(float m){return 440.*exp2((m-69.)/12.);}
// A natural minor: degrees 0..6 = A B C D E F G, +7 per octave; tonic A2 = midi 45. d >= 0.
const int SC[7]=int[7](0,2,3,5,7,8,10);
int dg(int d){return 45+SC[d-7*(d/7)]+12*(d/7);}
// ---------- score tables ----------
const int PR[8]=int[8](0,0,3,2,0,0,5,4);              // bass root degree per bar: A A D C A A F E
const int K2[4]=int[4](1033,17417,1089,2313);     // breakbeat kick mask by bar%4 (bits = slots)
const int S2[4]=int[4](4112,4112,20496,36880);    // breakbeat snare mask by bar%4
const int AC[16]=int[16](0,99,12,0,99,7,10,99,0,99,3,12,99,10,7,5); // acid line, semitones from root, 99 = rest
const int LD[16]=int[16](7,99,6,99,4,99,6,99,5,99,4,99,2,99,0,99);  // metallic lead phrase, 2 bars of eighths
const int PD[5]=int[5](7,9,4,11,2);                   // ping scale degrees
const int P0[4]=int[4](64,2052,8224,16904);       // intro ping masks by bar
const int ST[5]=int[5](0,844800,1459200,1920000,2611200); // suction starts (0, 17.6, 30.4, 40, 54.4 s)
const int SD[5]=int[5](307200,76800,76800,230400,76800);  // suction lengths (6.4, 1.6, 1.6, 4.8, 1.6 s)
// ---------- instruments, all functions of onset age a (seconds) ----------
float kick(float a,float dr){           // pitch-dropping membrane + click; dr 0 = filtered
 float ph=TAU*(43.*a+115.*(1.-exp(-a*30.))/30.);
 float v=sin(ph)+(.08+.3*dr)*vn(a*2600.)*exp(-a*70.);
 return tanh((1.1+2.4*dr)*v)*exp(-a*(6.5+2.*dr))*ss(0.,.0015,a);
}
float sub(float f,float a,float du){    // gated sine bass
 float x=TAU*f*a;
 return (sin(x)+.18*sin(2.*x))*ss(0.,.006,a)*(1.-ss(du,du+.04,a));
}
float acid(float f,float a,float ac){   // squelching harmonic stack; ac = accent (< 0 = darker)
 float x=TAU*f*a;
 float b=exp(-a*(7.-4.*ac));
 float v=sin(x+1.6*b*sin(2.01*x))+.55*b*sin(2.*x)+.3*b*b*sin(3.02*x)+.16*b*b*b*sin(4.01*x);
 return tanh(1.7*v)*exp(-a*5.)*ss(0.,.003,a);
}
float hat(float a,float op){            // inharmonic metal + noise; op = open amount
 float x=TAU*7900.*a;
 float v=sin(x)+.65*sin(1.47*x+1.)+.45*sin(2.09*x+2.)+.55*vn(a*10500.);
 return v*exp(-a*(78.-64.*op))*ss(0.,.001,a)*.45;
}
float clap(float a){                    // three noise taps + body + tail
 float v=.3*sin(TAU*210.*a)*exp(-a*30.)+.45*vn(a*6500.)*exp(-a*14.);
 for(int j=0;j<3;j++){float aa=a-.011*float(j);if(aa>0.)v+=vn(aa*8200.+float(j)*13.)*exp(-aa*70.);}
 return v*ss(0.,.001,a)*.5;
}
float snare(float a){                   // noise crack + 188 Hz body
 float v=vn(a*7200.)+.55*vn(a*11500.+5.)+.45*sin(TAU*188.*a)*exp(-a*22.);
 return v*exp(-a*19.)*ss(0.,.0015,a)*.55;
}
float ping(float f,float a,float bd,float dc){ // inharmonic mirror bell; bd = downward pitch bend
 float x=TAU*f*(a+bd*(1.-exp(-a*8.))/8.);
 float v=sin(x)+.5*sin(2.76*x)*exp(-a*2.5)+.32*sin(5.4*x+1.)*exp(-a*4.)+.2*sin(8.93*x+2.)*exp(-a*6.5);
 return v*exp(-a*dc)*ss(0.,.002,a)*.55;
}
float boom(float a,float dc){           // structural impact: sub drop + crack + 29 Hz weight
 float ph=TAU*(36.*a+70.*(1.-exp(-a*16.))/16.);
 float v=tanh(1.6*sin(ph))+.45*vn(a*3500.)*exp(-a*26.)+.3*sin(TAU*29.*a)*exp(-a*1.5);
 return v*exp(-a*dc)*ss(0.,.002,a);
}
float suck(float a,float du,float sd){  // rising filtered noise, cuts hard at du
 float x=clamp(a/du,0.,1.);
 float e=x*x*(3.-2.*x);e*=e;
 float v=(mix(vn(a*700.+sd),vn(a*5200.+sd),x)+.4*vn(a*11000.*x+sd+3.))*e;
 return v*ss(0.,.01,a)*(1.-ss(du-.02,du,a))*.7;
}
float hum(float t){                     // mains hum + harmonics, slow wobble
 float v=sin(TAU*50.*t)+.45*sin(TAU*150.*t+1.)+.22*sin(TAU*250.*t+2.)+.12*sin(TAU*350.*t);
 return v*(.72+.28*sin(TAU*.31*t+1.3))*.55;
}
void main(){
 int i=int(gl_FragCoord.x)+3000*int(gl_FragCoord.y);
 O=vec4(0.);
 if(i>=2880000)return;
 float t=float(i)/48000.;
 int bar=i/76800,s16=i/4800,s=s16-16*bar,bl=i-76800*bar;
 float a=float(bl-4800*s)/48000.;       // age inside the current sixteenth slot
 int sec=bar<4?0:bar<12?1:bar<20?2:bar<28?3:bar<35?4:5;
 float L=0.,R=0.,sL=0.,sR=0.;
 // ---- kick ----
 for(int j=0;j<10;j++){
  int kk=s16-j;if(kk<0)continue;
  int kb=kk/16,ks=kk-16*kb,kc=kb<4?0:kb<12?1:kb<20?2:kb<28?3:kb<35?4:5;
  float age=a+.1*float(j),g=0.,dr=1.;
  if(kc==0){ if(kb<2){ if(ks==0||ks==8)g=.42; } else if(ks-4*(ks/4)==0)g=.5; dr=0.; }
  else if(kc==1){ if(ks-4*(ks/4)==0)g=.6; }
  else if(kc==2){ if(((K2[kb-4*(kb/4)]>>ks)&1)==1)g=.58; }
  else if(kc==3){
   if(kb<24){ if(ks==0||ks==10)g=.4; dr=0.; }
   else if(kb<26){ if(ks==0||ks==8)g=.46; dr=.3; }
   else if(ks-4*(ks/4)==0){ g=.55; dr=.6; }
  }
  else if(kc==4){
   if(kb<34){ if((ks&1)==0)g=(ks-4*(ks/4)==0)?.6:.42; }
   else if(ks==0||ks==4||ks==8)g=.6;
  }
  else if(kb==35&&ks==0)g=.3;
  if(g<=0.)continue;
  float v=kick(age,dr)*g;
  L+=v;R+=v;sL+=v*.1;sR+=v*.1;
 }
 // ---- snare / clap ----
 for(int j=0;j<8;j++){
  int kk=s16-j;if(kk<0)continue;
  int kb=kk/16,ks=kk-16*kb,kc=kb<4?0:kb<12?1:kb<20?2:kb<28?3:kb<35?4:5;
  float age=a+.1*float(j),g=0.;bool cp=false;
  if(kc==1){ if(ks==4||ks==12){ g=.12; cp=true; } }
  else if(kc==2){ if(((S2[kb-4*(kb/4)]>>ks)&1)==1)g=(ks>=14)?.07:.11; }
  else if(kc==3){
   if(kb<26){ if(ks==8)g=.1; }
   else if(kb==26){ if((ks&1)==0)g=.05+.0036*float(ks); }
   else if(kb==27)g=.05+.006*float(ks);
  }
  else if(kc==4){
   if(kb==31){ if(ks==4||ks==12)g=.12; else if(ks>=13)g=.09; }
   else if(kb==33){ if(ks==4||ks==12||ks>=14)g=.1; }
   else if(kb==34){ if(ks>=12&&ks<=14)g=.07+.03*float(ks-12); }
   else if(ks==4||ks==12){ g=.12; cp=true; }
  }
  if(g<=0.)continue;
  float v=(cp?clap(age):snare(age))*g;
  float pan=(ks==12)?.1:-.1;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.28;sR+=v*.28;
 }
 // ---- hats ----
 for(int j=0;j<6;j++){
  int kk=s16-j;if(kk<0)continue;
  int kb=kk/16,ks=kk-16*kb,kc=kb<4?0:kb<12?1:kb<20?2:kb<28?3:kb<35?4:5;
  float age=a+.1*float(j),g=0.,op=0.;
  bool off=(ks&1)==0&&(ks-4*(ks/4))!=0;  // offbeat eighths 2,6,10,14
  if(kc==0){ if(kb>=2&&off)g=.045; }
  else if(kc==1){ if(off){ g=.06; if(ks==6&&(kb&1)==1){ op=1.; g=.05; } } }
  else if(kc==2){ g=(ks&1)==0?.05:.03; if((ks==6||ks==14)&&(kb&1)==1){ op=1.; g=.045; } }
  else if(kc==3){
   if(kb<24){ if(off)g=.035; }
   else if(kb<26)g=.028+.008*float(kb-24);
   else g=.045+.003*float(ks);
  }
  else if(kc==4){
   if(kb>=31){ if(kb==34&&ks==15)g=0.; else g=(ks&1)==0?.05:.032; }
   else if(off){ g=.06; if((ks==2||ks==10)&&(kb&1)==0){ op=1.; g=.05; } }
  }
  if(g<=0.)continue;
  float v=hat(age,op)*g;
  float pan=((ks>>1)&1)==0?.16:-.16;
  if(kc==3&&kb<24)pan=(kb&1)==0?.3:-.3;  // desync: hat pan flips per bar
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.15;sR+=v*.15;
 }
 // ---- sub bass ----
 for(int j=0;j<16;j++){
  int kk=s16-j;if(kk<0)continue;
  int kb=kk/16,ks=kk-16*kb,kc=kb<4?0:kb<12?1:kb<20?2:kb<28?3:kb<35?4:5;
  float age=a+.1*float(j),g=0.,du=.16;
  int rd=PR[kb-8*(kb/8)];
  bool off=(ks&1)==0&&(ks-4*(ks/4))!=0;
  if(kc==0){ if(kb>=2&&ks==0){ g=.1; du=1.4; } }
  else if(kc==1){ if(off){ g=.15; du=.17; } }
  else if(kc==2){ if(((K2[kb-4*(kb/4)]>>ks)&1)==1){ g=.13; du=.14; } }
  else if(kc==3){
   if(kb<24){ if(ks==0){ g=.11; du=1.4; } }
   else if(kb<26){ if(ks==0){ g=.12; du=.7; } else if(ks==8){ g=.1; du=.5; } }
   else if(off){ g=.13; du=.16; }
  }
  else if(kc==4){
   if(kb<34){ if(off){ g=.15; du=.15; } else if(ks==0){ g=.12; du=.25; } }
   else if(ks==0){ g=.14; du=.5; } else if(ks==4||ks==8){ g=.12; du=.18; }
  }
  if(g<=0.)continue;
  int m=dg(rd)-12;
  if(kc==4&&ks==6)m=dg(rd+4)-12;        // fifth lift on one offbeat per peak bar
  float v=sub(hz(float(m)),age,du)*g;
  L+=v;R+=v;sL+=v*.06;sR+=v*.06;
 }
 // ---- acid line ----
 for(int j=0;j<12;j++){
  int kk=s16-j;if(kk<0)continue;
  int kb=kk/16,ks=kk-16*kb,kc=kb<4?0:kb<12?1:kb<20?2:kb<28?3:kb<35?4:5;
  if(kc==0||kc==5)continue;
  float age=a+.1*float(j),g=0.;
  if(kc==1){ if(kb>=8&&((17729>>ks)&1)==1)g=.075; }
  else if(kc==2)g=.1;
  else if(kc==3){
   if(kb<24){ if(((1089>>ks)&1)==1)g=.05; }
   else g=.06+.03*float(kb-24);
  }
  else if(kb<34)g=.11; else if(ks<12)g=.1;
  if(g<=0.)continue;
  int n=AC[ks];if(n>90)continue;
  float ac=(kc==3&&kb<24)?-.5:(((10565>>ks)&1)==1?1.:0.);
  int m=dg(PR[kb-8*(kb/8)])+n;
  float v=acid(hz(float(m)),age,ac)*g;
  float pan=(ks&1)==0?-.15:.15;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.22;sR+=v*.22;
 }
 // ---- metallic lead, peak section: 2-bar phrase on eighths ----
 if(sec==4){
  int ke=s16/2,e8=ke-8*bar;
  float ae=float(bl-9600*e8)/48000.;
  for(int j=0;j<6;j++){
   int kk=ke-j;if(kk<0)continue;
   int kb=kk/8,ks=kk-8*kb;
   if(kb<28||kb>34)continue;
   int n=LD[kk-16*(kk/16)];if(n>90)continue;
   if(kb==34&&ks>5)continue;            // bar 34: phrase start only, then space
   float age=ae+.2*float(j);
   float v=ping(hz(float(dg(n)+12)),age,0.,5.)*ss(0.,.004,age)*(1.-ss(.34,.46,age))*.085;
   float pan=(ks&1)==0?-.22:.22;
   L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.3;sR+=v*.3;
  }
 }
 // ---- mirror pings with reflection taps (each tap flips side) ----
 for(int j=0;j<16;j++){
  int kk=s16-j;if(kk<0)continue;
  int kb=kk/16,ks=kk-16*kb,kc=kb<4?0:kb<12?1:kb<20?2:kb<28?3:kb<35?4:5;
  float age=a+.1*float(j),g=0.,f=440.,bd=0.,dc=6.,pan=0.;
  if(kc==0){
   if(((P0[kb]>>ks)&1)==1){ g=.075; f=hz(float(dg(PD[(kb+ks)-5*((kb+ks)/5)])+24)); dc=4.5; pan=(ks&1)==0?-.5:.5; }
  }
  else if(kc==1){
   if((ks&1)==0&&(ks-4*(ks/4))!=0){ g=.05; f=hz(float(dg(PD[(kb+ks)-5*((kb+ks)/5)])+12)); dc=9.; pan=(((kk>>2)&1)==0)?-.55:.55; }
  }
  else if(kc==2){
   if(ks==0){ g=.07; f=hz(float(dg(PD[kb-5*(kb/5)])+12)); dc=8.; pan=(kb&1)==0?-.6:.6; }
   else if(ks==6||ks==14){ g=.04; f=hz(float(dg(PD[(kb+ks)-5*((kb+ks)/5)])+12)); dc=10.; pan=(ks==6)?.45:-.45; }
  }
  else if(kc==3){
   if(kb<24){
    if(kk-3*(kk/3)==0){ int qq=kk/3; g=.06; f=hz(float(dg(PD[qq-5*(qq/5)])+12))*(((qq&1)==0)?.994:1.006); bd=.05; dc=3.5; pan=((qq&1)==0)?-.6:.6; }
   }else if(ks==0||ks==8){ g=.05+.015*float(kb-24); f=hz(float(dg(PD[kb-5*(kb/5)])+12)); bd=.03; dc=4.; pan=(ks==0)?-.4:.4; }
  }
  else if(kc==4){
   if(kb<34&&(ks&1)==0&&(ks-4*(ks/4))!=0){ g=.035; f=hz(float(dg(PD[(kb+ks)-5*((kb+ks)/5)])+12)); dc=11.; pan=(((kk>>2)&1)==0)?-.5:.5; }
  }
  else if(kb==35&&ks==0){ g=.05; f=hz(float(dg(11)+24)); dc=3.; pan=0.; }
  if(g<=0.)continue;
  for(int q=0;q<3;q++){
   float aa=age-.1333*float(q);
   if(aa<0.)continue;
   float v=ping(f,aa,bd,dc)*g*(q==0?1.:q==1?.42:.18);
   float pq=(q&1)==0?pan:-pan;          // reflections flip stereo side
   L+=v*(1.-pq);R+=v*(1.+pq);sL+=v*.35;sR+=v*.35;
  }
 }
 // ---- structural impacts at bars 4, 12, 20, 28, 35 ----
 for(int j=0;j<5;j++){
  int ib=j==0?4:j==1?12:j==2?20:j==3?28:35;
  float age=float(i-76800*ib)/48000.;
  if(age<0.||age>4.)continue;
  float sz=j==0?.4:j==1?.45:j==2?.55:j==3?.75:1.;
  float v=boom(age,j==4?1.5:3.2)*sz*.28;
  float c=(vn(age*4000.+float(j)*7.)+.7*vn(age*9000.+float(j)*3.))*exp(-age*7.)*sz*.08;
  float pan=(j&1)==0?-.12:.12;
  L+=v*(1.-pan)+c;R+=v*(1.+pan)+c;
  sL+=(v+c)*.4;sR+=(v+c)*.4;
 }
 // ---- noise suctions / risers into the impacts ----
 for(int j=0;j<5;j++){
  float age=float(i-ST[j])/48000.,du=float(SD[j])/48000.;
  if(age<0.||age>du)continue;
  float g=j==0?.09:j==1?.06:j==2?.07:j==3?.1:.08;
  float vL=suck(age,du,0.)*g,vR=suck(age,du,17.)*g;
  L+=vL*.6;R+=vR*.6;sL+=vL*.7;sR+=vR*.7;
 }
 // ---- electrical hum ----
 {
  float hg=sec==0?.05:sec==5?.028:.015;
  float hf=(1.-ss(57.4,59.2,t))*hg;
  float vL=hum(t)*hf,vR=hum(t+.011)*hf;
  L+=vL;R+=vR;sL+=vL*.1;sR+=vR*.1;
 }
 // ---- edit ticks on the bar-line cuts, breakbeat section ----
 if(sec==2&&s==0){
  float v=vn(a*9000.)*exp(-a*80.)*.05;
  float pan=(bar&1)==0?-.5:.5;
  L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.3;sR+=v*.3;
 }
 // ---- final chord at bar 35 (56.0 s): A minor add9 ----
 {
  float age=float(i-2688000)/48000.;
  if(age>=0.&&age<3.5){
   float e=ss(0.,.012,age)*exp(-age*.8);
   for(int j=0;j<7;j++){
    float m=j==0?33.:j==1?45.:j==2?52.:j==3?57.:j==4?60.:j==5?64.:71.;
    float g=j==0?.5:j==1?.42:j==2?.3:j==3?.26:j==4?.2:j==5?.16:.11;
    float pan=j==0?0.:j==1?-.1:j==2?.12:j==3?-.2:j==4?.22:j==5?-.3:.3;
    float f=hz(m);
    float v=(sin(TAU*f*age+float(j)*1.7)+.28*sin(TAU*f*2.*age+1.)+.3*sin(TAU*f*1.004*age+2.3))*g*e*.1;
    L+=v*(1.-pan);R+=v*(1.+pan);sL+=v*.4;sR+=v*.4;
   }
  }
 }
 // ---- mix: global fades, send trim ----
 float gate=ss(0.,.04,t)*(1.-ss(58.6,59.2,t));
 O=vec4(L*gate,R*gate,sL*gate*.7,sR*gate*.7);
}
