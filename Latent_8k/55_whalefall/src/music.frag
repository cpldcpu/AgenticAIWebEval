#version 300 es
precision highp float;
precision highp int;
out vec4 O;
const float TAU=6.283185;
float H(int x){uint u=uint(x)*747796405u;u^=u>>16;u*=2246822519u;u^=u>>13;return float(u)*4.66e-10-1.;}
float vn(float x){float i=floor(x),f=fract(x);f*=f*(3.-2.*f);return mix(H(int(i)*7+1),H(int(i)*7+8),f);}
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
// D minor / F major / C, four voices per act (flattened: act*4+voice)
const float CH[24]=float[24](
 5.,12.,17.,24.,  5.,8.,12.,17.,  5.,8.,11.,17.,  5.,8.,12.,16.,  8.,12.,15.,19.,  3.,10.,15.,19.);
const float GA[6]=float[6](.85,.82,.78,.92,1.,1.1),DR[6]=float[6](.9,.95,1.,1.,.95,1.);
// Whale calls: bar, duration, f0, f1
const vec4 CA[16]=vec4[16](
 vec4(.4,2.8,220.,330.),vec4(2.1,2.4,330.,262.),vec4(3.7,2.4,262.,196.),
 vec4(6.4,3.2,294.,196.),vec4(8.9,2.8,196.,147.),vec4(10.7,2.4,165.,220.),
 vec4(12.5,2.6,196.,147.),vec4(14.05,2.,233.,165.),vec4(14.75,2.6,247.,130.),
 vec4(18.3,3.6,196.,220.),vec4(20.9,3.,262.,196.),
 vec4(24.6,2.6,220.,294.),vec4(26.3,2.4,294.,330.),vec4(27.9,2.8,330.,392.),
 vec4(30.3,3.,220.,441.),vec4(35.1,3.2,392.,440.));
// 16th-note bell patterns (semitone offsets from D4; 99=rest)
const int P3[16]=int[16](0,99,7,99,12,99,10,99, 7,99,3,99,5,99,7,99);
const int P4[16]=int[16](0,7,12,15,19,15,12,7, 5,12,17,19,17,15,12,7);
const int P5[16]=int[16](0,7,12,19,24,19,12,7, 5,12,17,24,26,24,19,12);

float pd(float f,float t,float ph){
 float x=TAU*f*t;
 return sin(x+.55*sin(x*.502+ph))+.42*sin(2.*x+ph)+.2*sin(3.*x+.4*sin(x*.333+ph));
}
float calls(float t,int i,out float pan){
 vec4 e=CA[i];
 float a=t-e.x*4.;
 pan=H(i*7+3)*.5;
 if(a<=0.||a>=e.y)return 0.;
 float env=ss(0.,.35,a)*(1.-ss(e.y-.55,e.y,a));
 float ph=TAU*(e.z*a+(e.w-e.z)*a*a/(2.*e.y));
 float w=.9*sin(TAU*4.3*a+.7*sin(a*.9));
 return env*.88*(sin(ph+w)+.4*sin(2.*ph+1.2*sin(TAU*5.1*a))+.16*sin(3.*ph+.5*w));
}
float bells(float t,out float pl){
 pl=0.;
 int sec=int(t/24.);
 if(sec<3||sec>5)return 0.;
 int k=int(t*4.);
 float acc=0.;
 for(int j=0;j<10;j++){
  int kk=k-j;
  if(kk<288)continue;
  int s=kk/96;if(s>5)s=5;
  int idx=kk%16,n;
  if(s==3)n=P3[idx];else if(s==4)n=P4[idx];else n=P5[idx];
  if(n>90)continue;
  float age=t-float(kk)*.25;
  float g=s==3?.19:s==4?.3*(.72+.42*sat((t-96.)/24.)):.37;
  float f=293.66*exp2(float(n)/12.);
  float env=exp(-age*3.1)*ss(0.,.008,age);
  float v=g*env*(sin(TAU*f*age)+.32*sin(TAU*f*2.76*age)*exp(-age*5.)+.16*sin(TAU*f*5.4*age)*exp(-age*9.)+.12*sin(TAU*f*4.1*age)*exp(-age*13.));
  acc+=v;
  if(j==0||j==1)pl+=(float(kk%2)*2.-1.)*v;
 }
 return acc;
}
float bass(float t,int sec,float lt,float bar){
 int i=int(lt*2.);
 float a=lt-float(i)*.5,n=0.,g=0.;
 if(sec==2&&bar<15.){n=float(int[8](0,0,12,0,0,10,0,12)[i]);g=.29*(.5+.5*sat((t-48.)/12.));}
 else if(sec==4){n=float(int[8](0,0,7,0,0,12,7,0)[i]);g=.2;}
 else if(sec==5){n=float(int[8](0,0,12,7,0,10,12,7)[i]);g=.26;}
 else return 0.;
 float f=55.*exp2((n-7.)/12.);
 return g*exp(-a*4.2)*ss(0.,.012,a)*(sin(TAU*f*a)+.5*sin(TAU*2.*f*a)+.22*sin(TAU*3.*f*a));
}
float kick(float a,float f0){
 float ph=TAU*(f0*a+55.*(1.-exp(-a*16.))/16.);
 return exp(-a*11.)*tanh(2.*sin(ph));
}
void main(){
 int i=int(gl_FragCoord.x)+4096*int(gl_FragCoord.y);
 float t=float(i)/48000.;
 if(t>147.){O=vec4(0);return;}
 float bar=t/4.;
 int sec=min(5,int(bar/6.));
 float lt=t-float(int(bar))*4.;
 float L=0.,R=0.;
 // ---- drone: D1 with octave, slow breathing ----
 float dr=(.25*sin(TAU*36.71*t+.6*sin(t*.43))+.13*sin(TAU*55.*t)+.07*sin(TAU*73.42*t+.3*sin(t*.31))+.05*sin(TAU*110.*t))*(1.+.26*sin(TAU*t/16.))*DR[sec];
 L+=dr;R+=dr;
 // ---- pad: six sections, panned per voice ----
 for(int k=0;k<6;k++){
  float st=float(k)*24.;
  float e=ss(st-2.5,st+8.,t)*(1.-ss(st+22.5,st+29.5,t))*GA[k];
  if(e>.001)for(int j=0;j<4;j++){
   float f=55.*exp2(CH[k*4+j]/12.);
   float v=e*pd(f,t,float(k*4+j)*1.7)*.054;
   float pan=sin(float(j*2+k))* .5;
   L+=v*(.75-pan*.6);R+=v*(.75+pan*.6);
  }
 }
 // ---- whale calls ----
 float cl=0.,pan;
 for(int k=0;k<16;k++){
  float v=calls(t,k,pan)*(sec==1?.88:1.)*1.0;
  L+=v*(.9-pan);R+=v*(.55+pan*.9);
  cl+=v;
 }
 // ---- bells + bass ----
 float bell=bells(t,pan)*1.9;
 L+=bell*(.8+pan*.6);R+=bell*(.8-pan*.6);
 float bs=bass(t,sec,lt,bar);
 L+=bs*.5;R+=bs*.5;
 // ---- drums ----
 float dm=0.;
 if(sec==0){
  float g=.14*ss(2.,4.5,bar);
  dm+=g*(kick(mod(lt,2.),42.)+.45*kick(mod(lt-.5,2.),42.));
 }else if(sec==1){
  float g=.3*ss(0.,1.,bar-6.);
  dm+=g*(kick(mod(lt,1.),40.)+.5*kick(mod(lt-.3,1.),40.));
 }else if(sec==2){
  if(bar<15.){
   int i8=int(lt*2.);float a=lt-float(i8)*.5;
   float g=.1+.58*sat((bar-12.)/3.);
   dm+=g*kick(a,40.);
   float sn=mod(lt,2.)-.5;if(sn>0.&&sn<.4)dm+=g*vn(t*700.)*exp(-sn*18.)*.28;
   float sn2=mod(lt+1.,2.)-.5;if(sn2>0.&&sn2<.4)dm+=g*vn(t*700.+30.)*exp(-sn2*18.)*.24;
  }else{
   float a=t-60.;
   if(a>0.&&a<10.){
    dm+=exp(-a*1.05)*1.02*(sin(TAU*(30.*a+62.*(1.-exp(-a*9.))/9.))+.35*sin(TAU*(45.*a+.4*sin(a*3.))));
    dm+=vn(a*180.)*exp(-a*2.4)*.5+vn(a*55.)*exp(-a*.35)*.45+vn(a*2300.)*exp(-a*5.)*.2;
   }
  }
 }else if(sec==3){
  for(int k=0;k<3;k++){
   float a=t-float(k)*8.-72.;
   if(a>0.&&a<8.)dm+=.3*exp(-a*1.6)*sin(TAU*(42.*a+40.*(1.-exp(-a*10.))/10.));
  }
  dm+=.055*(kick(mod(lt,2.),40.)+.4*kick(mod(lt-.45,2.),40.));
 }else if(sec==4){
  float g=.26;
  dm+=g*kick(mod(lt,1.),44.);
  float oa=mod(lt-.5,1.);
  dm+=.035*vn(t*900.)*exp(-oa*22.);
 }else{
  float g=.29*(1.-ss(142.,145.,t));
  dm+=g*.9*kick(mod(lt,1.),42.);
  for(int k=0;k<3;k++){
   float a=t-120.-float(k)*8.;
   if(a>0.&&a<9.)dm+=.42*exp(-a*2.)*sin(TAU*(36.*a+60.*(1.-exp(-a*8.))/8.));
  }
 }
 L+=dm;R+=dm;
 // ---- water wash ----
 float wg=(sec==0 ? .05 : sec==5 ? .055 : sec==1 ? .032 : .022)*(1.+.5*sin(TAU*t/8.+.7))*smoothstep(-.2,.9,sin(TAU*t/32.));
 L+=wg*vn(t*230.+5.);R+=wg*vn(t*230.+50.);
 // air: high shimmer in the bloom and ascent
 float air=sec<3 ? 0. : sec==3 ? .008 : sec==4 ? .016*(.35+.65*sat((t-96.)/24.)) : .022*(1.-ss(143.,146.,t));
 air*=vn(t*2600.+9.)+vn(t*4100.+31.)+vn(t*1700.+57.)*.6;
 L+=air;R+=air*(.6+.4*vn(t*900.+3.));
 // normalise
 float gate=ss(0.,.7,t)*(1.-ss(143.,146.,t));
 L*=.56*gate;R*=.56*gate;
 float send=(cl*.35+bell*.4+dr*.15+dm*.55+wg*.3)*.5*gate;
 O=vec4(L,R,send,send*.92);
}
