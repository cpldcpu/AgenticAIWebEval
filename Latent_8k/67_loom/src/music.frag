#version 300 es
precision highp float; precision highp int;
out vec4 O;
// 128 BPM, 48 bars = 90 s. D Dorian. Chord tones, one chord a bar.
const int CH[]=int[](50,53,57,62, 46,50,53,58, 45,49,52,57, 48,52,55,60,
 53,57,60,65, 52,55,59,64, 43,47,50,55, 45,48,52,57, 54,57,61,66, 50,53,57,64),
B[]=int[](0,0,1,1,2,2,3,3, 0,4,1,5,0,4,1,3, 2,3,4,0,2,3,4,1,
 5,5,8,8,7,7,5,5, 0,1,2,3,0,1,2,3, 0,0,1,1,2,2,3,3),
M[]=int[](62,0,0,62,0,0,65,0,69,0,0,0,67,0,65,0,
 58,0,0,58,0,0,62,0,65,0,0,0,62,0,58,0,
 57,0,0,57,0,0,61,0,64,0,0,0,61,0,57,0,
 60,0,0,60,0,0,64,0,67,0,0,0,64,0,60,0,
 65,0,0,65,0,0,69,0,72,0,0,0,69,0,65,0,
 64,0,0,64,0,0,67,0,71,0,0,0,67,0,64,0,
 55,0,0,55,0,0,59,0,62,0,0,0,59,0,55,0,
 57,0,0,57,0,0,60,0,64,0,0,0,60,0,57,0,
 66,0,0,66,0,0,70,0,73,0,0,0,70,0,66,0,
 62,0,0,64,0,0,69,0,67,0,0,0,65,0,62,0);
float hz(float n){return 440.*exp2((n-69.)/12.);}
float N(int n){uint x=uint(n)*747796405u+2891336453u;x=((x>>((x>>28)+4u))^x)*277803737u;return float((x>>22)^x)/2147483648.-1.;}
float pluck(float n,float a){
 float f=hz(n),s=0.;
 for(int k=1;k<=6;k++){float kk=float(k);s+=sin(6.2832*f*kk*a*(1.+.0004*kk*kk))*exp(-a*(2.5+kk*1.8))/pow(kk,1.4);}
 return s;
}
float saw(float n,float a,float cut){
 float f=hz(n),s=0.;
 for(int k=1;k<=10;k++){float kk=float(k);s+=sin(6.2832*f*kk*a)/kk/(1.+pow(f*kk/cut,2.));}
 return s;
}
void main(){
 int ix=int(gl_FragCoord.x)+int(gl_FragCoord.y)*4096;
 if(ix>=4320000){O=vec4(0);return;}
 float t=float(ix)/48e3,bf=t*128./60.,bar=bf/4.,step=floor(bf*4.);
 int b=int(bar),st=int(mod(step,16.));
 float a16=fract(bf*4.)*.1171875,beat=fract(bf)*.46875,T=fract(bar)*1.875;
 int ci=B[b]*4; bool drum=b>=8&&b<40;
 vec2 D=vec2(0),W=D;
 float padG=(b<8||b>=40)?.55:.28;
 // pad: detuned saws on the chord
 float tr=(b>=24&&b<40)?12.:0.;
 for(int i=1;i<4;i++){
  float f=hz(float(CH[ci+i]));
  D+=(vec2(saw(float(CH[ci+i])+tr-.08,T,2500.),saw(float(CH[ci+i])+tr+.08,T,2500.))*vec2(.5,.5))*padG*.04;
 D+=vec2(saw(float(CH[ci])+tr+.08,T,2500.))*padG*.02;
 }
 D*=smoothstep(0.,.06,T)*smoothstep(1.875,1.83,T);
 if(b>=46)D*=.6+.4*exp(-T*1.2);
 // bass: held note in the calm, patterned in the drum sections
 float root=hz(float(CH[ci]));
 if(drum&&(st==0||st==3||st==6||st==10||st==12)){
  D+=vec2(sin(6.2832*root*a16)+.4*sin(6.2832*root*2.*a16)+.5*sin(6.2832*root*.5*a16)+.35*sin(6.2832*root*4.*a16)*float(st==6&&b>=16&&b<24))*.28*exp(-a16*9.)*smoothstep(0.,.004,a16);
 }else if(!drum){
  D+=vec2(sin(6.2832*root*T)+.3*sin(6.2832*root*2.*T)+.4*sin(6.2832*root*.5*T))*.18*smoothstep(0.,.05,T)*smoothstep(1.875,1.83,T);
 }
 // lead: plucked string, pattern belongs to the chord
 float ln,age; int a1=st&3; if(b>=24&&b<40){ln=float(CH[ci+(a1==0?1:a1==1?3:a1==2?2:1)])+float((st>>2)&1)*12.;age=a16;}else{int j=st;while(M[B[b]*16+j]==0)j--;ln=float(M[B[b]*16+j]);age=float(st-j)*.1171875+a16;}
 float lead=(pluck(ln,age)+pluck(ln+12.,age)*.35)*(b>=32&&b<40?1.15:.9);
 lead*=smoothstep(0.,.006,age)*smoothstep(1.875,1.85,T);
 vec2 pan=(st&4)!=0?vec2(.7,1.3):vec2(1.3,.7);
 D+=lead*.28*pan; W+=lead*.18*pan;
 if(!drum&&st==0)D+=vec2(sin(6.2832*hz(float(CH[ci+3])+12.)*T)*.07*exp(-T*2.5));
 if(b>=32&&st==0)D+=vec2(pluck(float(CH[ci+1]),a16)*.12+pluck(float(CH[ci+2]),a16)*.10+pluck(float(CH[ci+3]),a16)*.10);
 // frame drum + loom clack on the beats, shaker on off-eighths
 if(drum){
  D+=sin(6.2832*(110.*exp(-beat*3.)+55.)*beat)*exp(-beat*4.)*.44;
  if(st%4==0)D+=vec2(1.,.9)*(N(ix)-N(ix-1))*.32*exp(-a16*60.)+vec2(.8,1.)*sin(6.2832*1800.*a16)*.11*exp(-a16*45.);
  if(st%2==1)D+=vec2(.7,1.3)*(N(ix)-N(ix-1))*.09*exp(-a16*35.);
  if(st==4||st==12)D+=vec2(.9,1.)*(N(ix)-N(ix-1))*.20*exp(-a16*55.)+vec2(.85,.95)*sin(6.2832*190.*a16)*.16*exp(-a16*28.);
  if(b>=32&&((st&1)!=0))D+=vec2(.8,1.2)*(N(ix)-N(ix-1))*.07*exp(-a16*90.)+vec2(1.,.8)*sin(6.2832*1400.*a16)*.045*exp(-a16*70.);
 }
 // risers into each new mood
 if((b==7||b==15||b==23||b==31||b==39)&&st>=12)D+=(N(ix)-N(ix-1))*(.3+.12*exp(-a16*40.))*smoothstep(12.,15.,float(st));
 if(b==47&&st>=8)D*=.5;
 O=vec4(D,W);
}
