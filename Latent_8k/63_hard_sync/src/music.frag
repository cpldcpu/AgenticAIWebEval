#version 300 es
precision highp float;
out vec4 O;
const float T=6.2832;
vec4 o;
float hz(float m){return 440.*exp2((m-69.)/12.);}
float hs(float p){p=fract(p*.1031);p*=p+33.33;return fract(p*(p+p))*2.-1.;}
float n1(float x){float i=floor(x),f=fract(x);return mix(hs(i),hs(i+1.),f*f*(3.-2.*f));}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
void X(float v,float p,float w){o+=vec4(v*(1.-p),v*p,v*w,v*w);}
// additive saw through analytic 2-pole resonant low-pass (TB-303 style)
float acid(float tn,float f,float cut,float q){
  float s=0.,qq=max(q,.7),cc=max(cut,80.);
  for(int n=1;n<40;n++){
    float h=float(n)*f;
    if(h>15e3)break;
    float x=h/cc,d=1.-x*x;
    s+=sin(T*h*tn)/(float(n)*sqrt(d*d+x*x/(qq*qq)));
  }
  return s;
}
// band-limited low-passed saw for rolling bass & stabs
float saw(float tn,float f,float cut){
  float s=0.,cc=max(cut,60.);
  for(int n=1;n<12;n++){
    float h=float(n)*f;
    if(h>15e3)break;
    s+=sin(T*h*tn)/(float(n)*(1.+h*h/(cc*cc)));
  }
  return s;
}
void main(){
  const int P0[16]=int[16](0,0,12,0,3,-1,0,7,0,12,10,0,3,5,0,12);
  const int P1[16]=int[16](0,12,0,15,0,12,10,7,0,12,3,0,7,12,10,3);
  const int HV[16]=int[16](6,4,9,5,7,4,10,5,6,4,9,6,8,5,10,7);
  const int RT[4]=int[4](29,29,37,39);
  int ix=int(gl_FragCoord.x)+int(gl_FragCoord.y)*4096;
  if(ix>=4416000){O=vec4(0);return;}
  o=vec4(0);
  float t=float(ix)/48e3,bt=t*2.5,br=t/1.6;
  float k=fract(bt)*.4,a16=fract(bt*4.)*.1;
  int b=int(br),bN=int(bt),s16=int(bt*4.),st=s16&15,s4=s16&3;
  float hn=hs(float(ix)*.7)-hs(float(ix-1)*.7);
  float kOn=float((b>=4&&b<24)||(b>=28&&b<54));
  float act=step(br,54.);
  float tail=1.-ss(89.6,91.8,t);
  float sc=kOn>.5?1.-.62*exp(-k*10.):1.;
  // rumble swell in intro (bars 0-4)
  if(b<4){
    float rm=ss(0.,6.4,t);
    float sub=sin(T*43.65*k)*exp(-k*4.5)+n1(t*180.)*.35;
    X(tanh(sub*1.4)*rm*.36,.5,.4);
  }
  // kick: punchy distorted 909-style hard techno kick
  if(kOn>.5){
    float phi=48.*k+5.*(1.-exp(-30.*k));
    float cl=(hn*exp(-k*300.)+sin(T*1400.*k)*exp(-k*260.))*.45;
    float kd=tanh((2.5*sin(T*phi)*exp(-k*5.)+cl)*ss(0.,.0012,k));
    X(kd*.62,.5,.05);
  }
  // rolling 16th bass on 1,2,3 (bars 8-24, 28-54)
  if(((b>=8&&b<24)||(b>=28&&b<54))&&s4!=0){
    float bf=hz(float(RT[b&3]));
    float bs=tanh(saw(a16,bf,320.+120.*float(s4==2))*2.2)*exp(-a16*18.)*ss(0.,.002,a16)*sc;
    X(bs*.36,.5,.08);
  }
  // 303 acid line (the star!)
  int drop=int(b>=28&&b<52);
  int stepN=drop>0?P1[st]:P0[st];
  int accMask=drop>0?43349:37449;
  bool acc=((accMask>>st)&1)!=0;
  float open=b<16?.22+.78*clamp(br/16.,0.,1.):b<24?.95:b<28?.42-.18*ss(24.,26.,br)+.7*ss(26.,28.,br):b<52?1.:max(0.,1.-(br-52.)/4.);
  if(stepN>=0&&tail>.01){
    float af=hz(float(41+stepN+(drop>0&&(b&3)==3?12:0)));
    float cut=220.+(450.+4600.*open)*exp(-a16*(acc?5.5:11.));
    float q=3.5+4.2*open;
    float drive=1.6+1.4*open+(acc?.7:0.);
    float ag=(b<4?.22+.18*ss(0.,6.4,t):b<24?.44:b<28?.28:.48)*(b>=52?max(0.,1.-(br-52.)/3.5):1.);
    float as=tanh(acid(a16,af,cut,q)*(1.4/q)*drive*2.5)*ss(0.,.002,a16)*(acc?1.22:.92);
    float pan=.5+.26*sin(float(s16)*.7);
    X(as*ag*sc,pan,.32*open);
  }
  // closed hats on 16ths
  float hOn=b<4?ss(0.,4.,br)*.55:b<24?.95:b<28?.3:b<52?1.15:0.;
  if(hOn>.01){
    float hv=float(HV[st])*.1;
    X(hn*exp(-a16*52.)*hv*hOn*.42,.55+.2*sin(float(s16)),.06);
  }
  // open hat on 16th 2 of each beat (offbeat 8th)
  if(((b>=4&&b<24)||(b>=28&&b<52))&&s4==2){
    float oh=(hn+n1(t*6800.)*.45)*exp(-a16*11.)*ss(0.,.002,a16);
    X(oh*.25,.42,.18);
  }
  // clap on beats 1 and 3
  if(((b>=8&&b<24)||(b>=28&&b<52))&&(bN&1)==1){
    float c1=exp(-max(0.,k)*190.)*step(0.,k);
    float c2=exp(-max(0.,k-.01)*190.)*step(.01,k);
    float c3=exp(-max(0.,k-.02)*190.)*step(.02,k);
    float ct=exp(-max(0.,k-.02)*24.)*step(.02,k)*.55;
    float clp=(hn*.7+n1(t*2400.)*.3)*(c1+c2+c3+ct)*.22;
    X(clp,.5,.42);
  }
  // minor stabs (Fm7) on offbeat 8ths + breakdown pad
  bool stabSec=(b>=16&&b<24)||(b>=28&&b<52);
  bool padSec=b>=24&&b<28;
  if(stabSec||padSec){
    float se=padSec?.22*ss(38.4,39.4,t)*(1.-ss(44.4,44.8,t)):(s4==2?exp(-a16*11.)*ss(0.,.002,a16)*.22*sc:0.);
    if(se>.002){
      float ct=padSec?750.+1800.*ss(24.,28.,br):1300.+3200.*exp(-a16*13.);
      float stL=0.,stR=0.;
      float tb=padSec?fract(t*.25)*4.:a16;
      for(int i=0;i<4;i++){
        float f=hz(float[4](53.,56.,60.,63.)[i]);
        float w=saw(tb,f*(1.-.004+float(i)*.0026),ct);
        stL+=w*(i<2?.6:.3);
        stR+=w*(i>1?.6:.3);
      }
      o+=vec4(stL*se,stR*se,stL*se*(padSec?1.3:.75),stR*se*(padSec?1.3:.75));
    }
  }
  // riser & accelerating snare roll (bars 26-28 and 50-52)
  float r0=b>=26&&b<28?41.6:b>=50&&b<52?80.:-1.;
  if(r0>=0.){
    float u=clamp((t-r0)/3.2,0.,1.);
    float rn=(n1(t*(800.+u*4000.))+hn*.4)*u*u*.28+sin(T*(180.+u*900.)*(t-r0))*u*u*.12;
    X(rn,.5,.5);
    float rate=u<.35?5.:u<.7?10.:20.;
    float sa=fract((t-r0)*rate)/rate;
    float sn=(hn*.6+sin(T*210.*sa)*exp(-sa*45.))*(exp(-sa*35.))*(.18+.3*u);
    X(sn,.5+.15*sin(t*30.),.32);
  }
  // crashes at bars 8, 28, 36
  for(int i=0;i<3;i++){
    float dt=t-float[3](12.8,44.8,57.6)[i];
    if(dt>=0.&&dt<4.)X((hn*.65+hs(float(ix)*.31)*.35)*exp(-dt*1.5)*.34,.5,.48);
  }
  // silence check & clamp
  O=clamp(o*mix(1.,tail,step(89.6,t)),-2.,2.);
  if(act<.5&&t>91.9)O=vec4(0);
}
