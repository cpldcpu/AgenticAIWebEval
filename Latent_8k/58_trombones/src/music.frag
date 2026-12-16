#version 300 es
precision highp float;
out vec4 O;
vec3 riff(float beat){
  int bar=int(beat/4.);
  float t=mod(beat+(bar>=4&&bar<20?16.:0.),32.);
  int k=int(t);
  int j=k*2;
  bool late=fract(t)>=.64;
  int melody[64]=int[64](
    7,10,12,-2,-1,7,10,12, 14,-2,11,7,5,-2,-1,2,
    3,7,12,15,14,12,10,7, 4,-2,0,-1,-1,4,7,10,
    8,-2,12,-2,15,12,8,7, 6,-2,8,12,18,-2,12,-1,
    17,15,14,12,11,14,17,14, 12,-2,-1,7,11,10,8,7);
  int solo[32]=int[32](
    19,-2,17,15,17,15,12,-1, 14,17,20,19,17,-2,14,11,
    12,7,10,12,15,-2,-1,12, 16,19,22,19,16,12,10,7);
  if(bar>=24&&bar<32&&k<16)
    for(int i=0;i<32;i++)melody[i]=solo[i];
  int a=melody[j],c=melody[j+1];
  float age=fract(t),dur=c==-2?.96:.61;
  if(late&&c!=-2){a=c;age-=.64;dur=.35;}
  if(bar<4||bar>=20&&bar<24||bar>=44){
    a=int[8](0,3,7,6,5,7,10,11)[k%8];
    age=fract(t);
    dur=bar<4?.32:.56;
    if(bar<4&&k<8||bar>=20&&bar<24&&k%4!=0||bar>=44&&k>16)a=-1;
    if(bar>=44){
      a=int[16](12,15,12,7,12,-1,-1,-1,-1,-1,-1,-1,0,12,-1,-1)[k-16];
      dur=k==20?.99:.45;
    }
  }
  return vec3(float(a),age,dur);
}
float phase(float n,float t){return 821.92*exp2(n/12.)*t;}
float env(float t,float d){return smoothstep(0.,.012,t)*(1.-smoothstep(.72*d,d,t));}
float horn(float p,float v){return .67*sin(p)/(1.08-v*cos(p))+.28*sin(3.*p+v*sin(2.*p))+.105*v*sin(5.*p+2.*sin(p));}
void main(){
 float sm=floor(gl_FragCoord.x)+4000.*floor(gl_FragCoord.y);
 float beat=sm/20000., age=fract(beat), t=age/2.4;
 int k=int(beat),bar=k/4,j=(bar+(bar>=4&&bar<20?4:0))%8;
 bool rest=bar>=20&&bar<24,chorus=bar>=12&&bar<20||bar>=32;
 float shift=bar>=32?2.:0.;
 float root=float(int[8](0,-5,0,0,5,-4,2,0)[j]);
 if(j>=6&&k%4>=2)root=-5.;
 float noise=fract(sin(mod(sm,65536.)*1.871)*4375.21)*2.-1.;
 vec3 m=riff(beat);
 float a=m.y/2.4,d=m.z/2.4,gain=env(a,d)*step(0.,m.x)*(.75+.25*cos(float(k)*3.14159));
 float pos=a-.0027*(1.-exp(-56.*a))+.00018*sin(a*37.);
 float p=phase(m.x+shift,pos);
 float pressure=.72+.20*exp(-9.*a);
 if(bar>=24&&bar<32)pressure+=.095*sin(30.*a);
 if(k==180)p*=1.-.57*a;
 vec2 music=gain*vec2(.56,.48)*(horn(p,pressure)+.038*noise);
 if(chorus)music+=gain*vec2(.25,.36)*(horn(p*.501,.64)+.7*horn(p*1.497,.68));
 // bass
 float third=root==-5.||j==3||j==5?4.:3.;
 float walk=float(k%4==0?0:k%4==1?int(third):k%4==2?7:9);
 if(j>=6)walk=float(k%2)*7.;
 float bass=phase(root-12.+walk+shift,t);
 if(!rest||k%4==0)
 music+=.48*env(t,.41)*exp(-4.2*t)*(sin(bass+.55*sin(bass))+.37*sin(2.*bass)+noise*.16*exp(-50.*t));
 // chord jabs
 float off=age-(k%2==0?.64:0.);
 for(int i=0;i<3;i++){
   float note=i==0?third:i==1?7.:10.;
   float x=phase(root+note+shift+12.,off/2.4);
   if(!rest&&bar>=2)music+=vec2(.16,.27)*env(off,k%2==0?.35:.86)*exp(-4.*abs(off))*(sin(x+sin(x)*.63)+.3*sin(x*2.013));
 }
 // swung ride, kick, snare
 float h=age;
 if(k%2==1&&h>.64)h-=.64;
 float cym=exp(-h*12.)*(noise+.27*sin(15094.*h)*sin(24917.*h));
 float snare=(noise+.61*sin(1280.*t))*exp(-23.*t);
 if(bar>=2)music+=vec2(.19,.13)*cym+vec2(.37,.33)*snare*float(k%2)+.43*exp(-15.*t)*sin(332.*t+6.*(1.-exp(-71.*t)));
 if(k%16==15||rest)music+=.21*(noise+sin(692.*t))*exp(-fract(age*3.)*6.);
 // Rim clicks for the feet, a breaking-glass piano run and the last slide
 if(rest||bar<2){
   float tick=mod(beat*3.,1.);
   music+=vec2(.53,.44)*exp(-tick*13.)*(.46*noise+sin(867.*tick)*sin(289.*tick))*(rest?.81:.39);
 }
 if(bar>=36&&bar<40||bar>=16&&bar<20){
   float tr=fract(beat*3.);
   float key=float(int[6](0,3,7,10,12,15)[int(beat*3.)%6]);
   float x=phase(root+shift+key+24.,tr/7.2);
   music+=vec2(.13,.27)*env(tr,.93)*exp(-2.2*tr)*(sin(x)+.59*sin(2.005*x)+.22*sin(4.01*x));
 }
 if(bar>=44){
   music=gain*vec2(.56,.71)*(horn(p,.82)+horn(p*.5,.61))+.33*noise*exp(-mod(beat,16.)*4.);
   if(k<181)music+=.4*snare+.45*exp(-9.*t)*sin(456.*t);
   if(k>=181&&k<184)music+=.11*noise*exp(-(beat-181.));
 }
 
 O=vec4(music, music.yx*.9);
}
