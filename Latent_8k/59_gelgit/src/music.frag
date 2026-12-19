#version 300 es
// LATENT 59 GELGIT -- GPU soundtrack, one pixel per stereo sample at 48 kHz.
// Original 9/8 Turkish karsilama in D hicaz: eighth = 0.25 s, bar = 2.25 s,
// 36 bars = 81 s + tail to 84 s. Grouping 2+2+2+3, dum on slots 0,3,6, tek elsewhere.
// index = x + 4200*y (4200x960 = 4032000 samples = 84 s exactly).
// O.xy = dry L/R, O.zw = reverb send L/R (main adds the 8-line FDN hall + tanh limiter).
precision highp float;
precision highp int;
out vec4 O;
const float TAU=6.283185;
float H(int x){uint u=uint(x)*747796405u;u^=u>>16;u*=2246822519u;u^=u>>13;return float(u)*4.66e-10-1.;}
float vn(float x){float i=floor(x),f=fract(x);f*=f*(3.-2.*f);return mix(H(int(i)*7+1),H(int(i)*7+8),f);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hz(float m){return 440.*exp2((m-69.)/12.);}
// D hicaz: scale degrees 0..6 = D Eb F# G A Bb C, +7 per octave; tonic D4 = midi 62.
const int SC[7]=int[7](0,1,4,5,7,8,10);
int dg(int d){return 62+SC[d-7*(d/7)]+12*(d/7);}
// diatonic fifth above degree r, lowered to a fourth where the fifth is dim/aug
int fo(int r){return (r==2||r==4||r==5)?3:4;}
// ---------- instruments, all functions of onset age a (seconds) ----------
float dum(float a){ // darbuka dum: pitched membrane + pitch drop + slap noise
 float ph=TAU*(92.*a+80.*(1.-exp(-a*24.))/24.);
 float v=sin(ph)+.35*sin(2.07*ph)*exp(-a*6.)+.45*vn(a*2600.)*exp(-a*40.);
 return tanh(1.5*v)*exp(-a*8.5)*ss(0.,.004,a);
}
float tek(float a){ // darbuka tek: high crack
 float v=vn(a*5400.)+.6*vn(a*8600.+7.)+.35*sin(TAU*3200.*a);
 return v*exp(-a*52.)*ss(0.,.002,a);
}
float zil(float a){ // finger cymbal
 float x=TAU*5300.*a;
 float v=sin(x)+.7*sin(1.47*x+1.)+.45*sin(2.09*x+2.)+.5*vn(a*9500.);
 return v*exp(-a*34.)*ss(0.,.002,a);
}
float plk(float f,float a,float d){ // saz/oud pluck: decaying harmonic stack + pick noise
 float x=TAU*f*a;
 float v=sin(x)+.55*sin(2.*x)*exp(-a*d*.45)+.36*sin(3.*x)*exp(-a*d*.85)+.22*sin(4.*x)*exp(-a*d*1.4)+.13*sin(5.*x)*exp(-a*d*2.2);
 v+=.28*vn(a*7200.)*exp(-a*80.);
 return v*exp(-a*d)*ss(0.,.005,a);
}
float bas(float f,float a){ // plucked bass
 float x=TAU*f*a;
 return (sin(x)+.42*sin(2.*x)*exp(-a*2.5)+.16*sin(3.*x)*exp(-a*4.))*exp(-a*3.)*ss(0.,.008,a);
}
float bow(float f,float a,float du,float ph){ // bowed kemenche: harmonic stack, vibrato, breath
 float x=TAU*f*a+.005*f*sin(TAU*5.3*a+ph);
 float v=sin(x)+.52*sin(2.*x+.4)+.36*sin(3.*x+1.1)+.22*sin(4.*x+.7)+.12*sin(5.*x+2.);
 float env=ss(0.,.06,a)*(1.-ss(du,du+.13,a));
 float br=(vn(a*6500.+ph)+.5*vn(a*9800.))*env;
 return (v+br*.18)*env*exp(-a*.3);
}
float plop(float a,float f0){ // dye drop: rising bloop + tiny click
 float ph=TAU*(f0*a+f0*1.7*(1.-exp(-a*36.))/36.);
 float v=sin(ph)+.3*sin(2.03*ph)+.22*vn(a*8200.)*exp(-a*140.);
 return v*exp(-a*14.)*ss(0.,.003,a);
}
// ---------- score ----------
// Melody: 8 bars x 9 slots = 72. 0..14 = scale-degree onset, 98 = tie, 99 = rest.
const int ML[72]=int[72](
 4,98,99, 3,4,98, 5,4,3,
 2,98,99, 1,2,98, 4,3,2,
 1,98,99, 0,98,98, 99,1,2,
 4,98,99, 5,6,98, 5,4,3,
 7,98,99, 6,5,98, 4,98,99,
 5,98,99, 4,3,98, 2,98,1,
 0,98,99, 99,4,5, 98,6,5,
 4,98,3, 2,98,1, 0,98,98);
// Bass root degree per bar: 8-bar loop (D D G D Bb G D D), then final 6 bars (Bb G D D G D).
const int BR[8]=int[8](0,0,3,0,5,3,0,0);
const int BF[6]=int[6](5,3,0,0,3,0);
int broot(int b){return b>=30?(b<36?BF[b-30]:0):BR[b-8*(b/8)];}
void main(){
 int i=int(gl_FragCoord.x)+4200*int(gl_FragCoord.y);
 float t=float(i)/48000.;
 O=vec4(0.);
 if(i>=4032000)return;
 int k=i/12000;                       // global eighth slot (12000 samples = 0.25 s)
 int bar=k/9;
 float a=float(i-12000*k)/48000.;     // age inside current slot
 float lt=float(i-108000*bar)/48000.; // time inside current bar (108000 samples = 2.25 s)
 int act=bar/6; if(act>5)act=5;
 float L=0.,R=0.,sL=0.,sR=0.,mel=0.,pl=0.,bs=0.,pd=0.,dm=0.,tk=0.,snd=0.;
 // ---- melody, look back 6 slots; orchestration follows the note's own act ----
 for(int j=0;j<6;j++){
  int kk=k-j; if(kk<0)continue;
  int ti=kk-72*(kk/72);
  int n=ML[ti];
  if(n>97)continue;                   // tie or rest: no new onset
  int nb=kk/9, nsl=kk-9*nb;
  int ac=nb/6; if(ac>5)ac=5;
  float age=a+float(j)*.25;
  float f=hz(float(dg(n)));
  float v=0.,pan=0.;
  if(ac==2||ac==3||(ac==4&&nb<27)){   // bowed kemenche lead (Gelgit / Bulbul / Lift)
   int dl=1;
   for(int m=1;m<9;m++){int q=ti+m; if(ML[q-72*(q/72)]==98)dl++; else break;}
   float du=float(dl)*.25;
   if(age>du+.13)continue;
   if(ac==2)v=bow(f,age,du,float(kk)*.7)*.29;
   else if(ac==3){
    v=bow(f,age,du,float(kk)*.7)*.31;
    int dn=(n>=7)?n-7:n+7;            // pluck doubles an octave away
    float v2=plk(hz(float(dg(dn))),age,7.)*.17;
    L+=v2*.8; R+=v2*1.2; pl+=v2;
   }else{
    v=bow(hz(float(dg(n+7))),age,du,float(kk)*.7)*.29; // climax: lead octave up
    float v2=plk(f,age,6.5)*.24;
    L+=v2*1.2; R+=v2*.8; pl+=v2;
   }
   mel+=v;
  }else{                              // plucked saz/oud
   if(ac==0){if(nsl==0||nsl==3||nsl==6){v=plk(f,age,6.5)*.34; pan=-.15;}} // Battal: sparse
   else if(ac==1){v=plk(f,age,6.)*.42; pan=(nsl%2==0)?-.22:.22;}           // Tarakli: full
   else if(ac==4){if(nsl==0)v=plk(f,age,4.)*.16;}                          // stripped 27-29
   else if(ac==5&&nb<36){
    if(nb==35){if(nsl==0)v=plk(hz(float(dg(7))),age,3.)*.22;}              // final bar: D5
    else {v=plk(f,age,3.6)*.28; pan=.12;}                                  // warm print
   }
   pl+=v;
  }
  L+=v*(1.-pan*.5); R+=v*(1.+pan*.5);
 }
 // ---- plucked bass on the dum slots ----
 for(int j=0;j<4;j++){
  int kk=k-j; if(kk<0)continue;
  int nb=kk/9, nsl=kk-9*nb;
  if(nsl!=0&&nsl!=3&&nsl!=6)continue;
  int ac=nb/6; if(ac>5)ac=5;
  float age=a+float(j)*.25;
  int r=broot(nb);
  float g=0.;
  if(ac==0){if(nsl==0)g=.28;}
  else if(ac<4)g=(nsl==0)?.3:(nsl==3)?.24:.28;
  else if(ac==4){if(nb<27)g=(nsl==0)?.34:(nsl==3)?.26:.3;}
  else if(nsl==0)g=.24*(1.-ss(75.5,78.6,t));
  if(g<=0.)continue;
  int m=dg((nsl==6)?r+7:r)-24; if(m>52)m-=12;
  float v=bas(hz(float(m)),age)*g;
  L+=v; R+=v; bs+=v;
 }
 // ---- subtle pad: root, fifth, octave; one swell per bar ----
 {
  int r=broot(bar);
  float pg=(act==0?.022:act==1?.026:act==2?.032:act==3?.036:act==4?(bar<27?.04:.012):.03)*(1.-ss(81.5,83.8,t));
  float e=pg*ss(0.,.35,lt)*(1.-ss(1.6,2.25,lt));
  for(int j=0;j<3;j++){
   int dd=(j==0)?r:(j==1)?r+fo(r):r+7;
   float f=hz(float(dg(dd)-12));
   float v=e*(j==0?1.:j==1?.6:.7)*(sin(TAU*f*t+.3*sin(t*1.6+float(j)))+.28*sin(TAU*2.*f*t));
   float v2=e*.4*sin(TAU*f*1.004*t+1.3+float(j));
   float pan=(j==0)?0.:(j==1)?-.3:.3;
   L+=v*(1.-pan*.4)+v2*(1.+pan*.4);
   R+=v*(1.+pan*.4)+v2*(1.-pan*.4);
   pd+=v;
  }
 }
 // ---- darbuka (dum on 0,3,6; tek on the rest) + finger cymbals ----
 for(int j=0;j<3;j++){
  int kk=k-j; if(kk<0)continue;
  int nb=kk/9, nsl=kk-9*nb;
  int ac=nb/6; if(ac>5)ac=5;
  float age=a+float(j)*.25;
  if(nsl==0||nsl==3||nsl==6){
   float g=(ac==0)?.26:(ac==1)?.34:(ac==2)?.3:(ac==3)?.33:(ac==4)?((nb<27)?.36:0.):.24*(1.-ss(74.5,78.4,t));
   if(g>0.){
    float v=dum(age)*g;
    L+=v; R+=v; dm+=v;
   }
  }else if(j==0){
   float gt=(ac==0)?.04:(ac==1)?.12:(ac==2)?.09:(ac==3)?.13:(ac==4)?((nb<27)?.14:0.):.05*(1.-ss(74.5,78.4,t));
   if(gt>0.){
    float v=tek(a)*gt;
    float pan=(nsl%2==0)?.12:-.12;
    L+=v*(1.-pan); R+=v*(1.+pan); dm+=v;
   }
   float gz=(ac==1)?.04:(ac==3)?.07:(ac==4)?((nb<27)?.08:0.):(ac==5)?.04*(1.-ss(74.5,78.4,t)):0.;
   if(gz>0.){
    float v=zil(a)*gz;
    float pan=(nsl%2==0)?-.3:.3;
    L+=v*(1.-pan); R+=v*(1.+pan); dm+=v*.7;
   }
  }
 }
 // ---- rhythmic oud chords on tek slots 2,5,8 (Tarakli / Bulbul / Lift) ----
 for(int j=0;j<2;j++){
  int kk=k-j; if(kk<0)continue;
  int nb=kk/9, nsl=kk-9*nb;
  if(nsl!=2&&nsl!=5&&nsl!=8)continue;
  int ac=nb/6; if(ac>5)ac=5;
  if(ac!=1&&ac!=3&&!(ac==4&&nb<27))continue;
  float age=a+float(j)*.25;
  int r=broot(nb);
  float g=(ac==1)?.07:(ac==3)?.08:.09;
  for(int s=0;s<3;s++){
   float as=age-float(s)*.013;      // 13 ms strum spread
   if(as<0.)continue;
   int m=dg(r+7+(s==0?0:(s==1?fo(r):7)))-12; if(m>76)m-=12;
   float v=plk(hz(float(m)),as,8.)*g;
   float pan=(s==0)?-.3:(s==1)?.3:0.;
   L+=v*(1.-pan*.5); R+=v*(1.+pan*.5); pl+=v;
  }
 }
 // ---- spiral ticks: 16ths with rotating pan (Bulbul / Lift climax) ----
 if(act==3||(act==4&&bar<27)){
  int m=i/6000;
  float ta=float(i-6000*m)/48000.;
  float f=2300.+1400.*fract(float(m)*.371+.17);
  float v=sin(TAU*f*ta)*exp(-ta*85.)*ss(0.,.002,ta);
  float pan=sin(TAU*float(m)*.0625);
  v*=(act==3?.04:.055)*(.45+.55*lt/2.25);
  L+=v*(1.-pan*.6); R+=v*(1.+pan*.6); tk+=v;
 }
 // ---- dye-drop plops: 24 drops, drop i in bar i on slot (i%3)*3, pan = visual centre x ----
 if(t<54.5){
  for(int j=0;j<24;j++){
   float age=t-float(j*9+(j%3)*3)*.25;
   if(age>=0.&&age<.7){
    float pan=fract(float(j)*.618033+.13)*1.76-.88;
    float f0=500.+400.*fract(float(j)*.754+.31);
    float v=plop(age,f0)*.11;
    sL+=v*(1.-pan*.45); sR+=v*(1.+pan*.45); snd+=v;
   }
  }
 }
 // ---- comb/stylus swishes every 3 bars, bars 6..27 ----
 for(int j=0;j<8;j++){
  float age=t-float(6+3*j)*2.25;
  if(age>=0.&&age<.95){
   float pan=(j%2==0)?-.35:.35;
   float env=ss(0.,.12,age)*(1.-ss(.55,.95,age));
   float sweep=.55+.45*sin(TAU*(5.+16.*age)*age+float(j));
   float v=(vn(t*2700.+float(j)*13.)+.65*vn(t*5400.+float(j)*7.))*env*sweep*.07;
   sL+=v*(1.-pan*.5); sR+=v*(1.+pan*.5); snd+=v;
  }
 }
 // ---- paper tear at bar 27 (t = 60.75 s), ~2.5 s ----
 {
  float age=t-60.75;
  if(age>=0.&&age<2.6){
   float env=ss(0.,.04,age)*(1.-ss(2.15,2.55,age));
   float rip=(.6+.4*vn(age*70.))*(.75+.25*sin(TAU*2.3*age));
   float vL=(vn(age*9000.)+.7*vn(age*13000.+5.)+.5*vn(age*4000.+9.))*env*rip*.09;
   float vR=(vn(age*9000.+31.)+.7*vn(age*13000.+17.)+.5*vn(age*4000.+23.))*env*rip*.09;
   sL+=vL; sR+=vR; snd+=(vL+vR)*.5;
  }
 }
 // ---- final D-major chord at bar 35 (t = 78.75 s) + soft print thump ----
 {
  float age=t-78.75;
  if(age>=0.&&age<5.4){
   float e=ss(0.,.12,age)*exp(-age*.55);
   for(int j=0;j<6;j++){
    float m=(j==0)?50.:(j==1)?57.:(j==2)?62.:(j==3)?66.:(j==4)?69.:74.; // D3 A3 D4 F#4 A4 D5
    float g=(j==0)?.9:(j==1)?.5:(j==2)?.55:(j==3)?.45:(j==4)?.38:.26;
    float pan=(j==0)?0.:(j==1)?-.15:(j==2)?.1:(j==3)?-.35:(j==4)?.35:.15;
    float v=e*g*.07*(sin(TAU*hz(m)*age+float(j)*1.3)+.35*sin(TAU*hz(m)*1.003*age+2.));
    sL+=v*(1.-pan*.5); sR+=v*(1.+pan*.5); snd+=v*.6;
   }
   float v=dum(age)*.24; sL+=v; sR+=v; dm+=v;
   float lb=sin(TAU*hz(38.)*age)*e*.07; sL+=lb; sR+=lb; bs+=lb;
  }
 }
 // ---- mix: duck the music under the paper tear, global fades, reverb send ----
 float duck=1.-.75*ss(60.65,60.85,t)*(1.-ss(63.1,63.6,t));
 float gate=ss(0.,.06,t)*(1.-ss(82.4,83.9,t));
 L=(L*duck+sL)*gate; R=(R*duck+sR)*gate;
 float send=(mel*.5+pl*.38+bs*.25+pd*.4+dm*.3+tk*.35+snd*.55)*.4*gate;
 O=vec4(L,R,send,send*.93);
}
