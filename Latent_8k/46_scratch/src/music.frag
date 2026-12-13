#version 300 es
precision highp float;
out vec4 O;
float wave(float x){return sin(6.283185*x);}
float hz(float n){return 41.203*exp2(n/12.);}
float noise(float n){return fract(sin(n)*4351.814)*2.-1.;}
float env(float t,float rate){return min(1.,t*180.)*exp(-rate*t);}
const float roots[8]=float[8](0.,0.,3.,5.,-2.,-2.,0.,7.);
float root(float b){return roots[int(mod(floor(b*.25),8.))];}
void main(){
 float n=floor(gl_FragCoord.x)+4096.*floor(gl_FragCoord.y);
 float b=n/18000.,bar=mod(b,32.),m=mod(b,8.),r=root(b);
 bool drop=b>=96.&&b<192.||b>=224.,breakdown=b>=192.&&b<224.;
 float w=noise(n),h=w-noise(n-1.);
 vec2 dry=vec2(0),send=vec2(0);
 // Electric keys with two alternating voicings and a dotted echo.
 for(int i=0;i<4;i++){
  float t=b-float(i)*.75;
  if(t<0.)continue;
  float start=floor(t/4.)*4.+(mod(t,4.)>=2.75?2.75:0.);
  t-=start;
  float note=root(start);
  for(int j=0;j<5;j++){
   float x=t-.014*float(j);
   if(x<0.)continue;
   float f=hz(24.+note+float[5](0.,7.,10.,14.,15.)[j])*.375*x;
   float key=wave(f+.24*wave(2.003*f)*exp(-4.*x))+.22*wave(f*2.997);
   send+=key*env(x,drop?4.:1.7)*.145*exp(-float(i))*vec2(1.+.48*wave(float(j)*.37+t*.1),1.);
  }
 }
 float kick=0.;
 if(b>=16.&&b<248.){
  float t=mod(b,4.);
  float k=t-(t>=3.25&&m>=4.?3.25:t>=2.5?2.5:t>=1.75&&m<4.?1.75:0.);
  kick=.72*wave(19.*k-1.75*exp(-38.*k))*env(k,6.);
  float s=mod(b+1.,2.);
  if(bar>30.&&b>=56.)s=mod(b,bar>31.?.125:.25);
  float sn=(.49*wave(68.*s-.6*exp(-40.*s))+.32*w+.12*h)*env(s,11.);
  float t2=fract(b*4.)*.25;
  float hat=h*env(t2,mod(b,1.)>.5?16.:46.)*(mod(b,.5)<.25?.067:.15);
  // laid-back ghost notes and alternating open hats
  float off=mod(b+.216,2.);
  float ghost=env(off,22.)*(.12*w+.18*wave(off*81.));
  float drum=kick+sn+hat+(drop||b>=64.?ghost:0.);
  if(drop){
   float chop=mod(b+.5,2.);
   dry+=vec2(.21,.14)*h*env(chop,9.);
   if(bar>28.)drum*=.65+.35*wave(4.*b);
  }
  dry+=drum*(breakdown?.22:b<32.?.46:1.);
  send+=sn*.14;
  // high passing train
  if(b>124.&&b<160.)send+=w*.14*exp(-abs(b-128.)*.37);
 }
 if(b>=8.&&b<248.){
  float a=mod(b,4.),start=a>=3.5?3.5:a>=2.5?2.5:a>=1.75?1.75:a>=1.5?1.5:0.;
  float t=a-start;
  float f=t*.375*hz(r+(start==3.5?-2.:start==1.5?12.:0.));
  vec2 x=f*vec2(.996,1.004);
  vec2 reese=sin(6.283*x+sin(12.566*x)*(.49+.46*cos(7.*t)));
  dry+=(.214*wave(f)+.113*reese+.208*wave(2.*f)+.09*wave(3.*f))*env(t,1.12)*smoothstep(0.,.042,(a<1.5?1.5:a<1.75?1.75:a<2.5?2.5:a<3.5?3.5:4.)-a)*(1.-.7*abs(kick))*(breakdown?.32:1.);
 }
 // answer the snare with a bent reed call
 if(b>=32.&&b<248.){
  float t=mod(b, .5);
  int j=int(m*2.);
  float key=float[16](12.,-1.,10.,7.,-1.,5.,7.,10.,15.,14.,-1.,10.,7.,-1.,-1.,-1.)[j];
  if(m>=4.&&bar>=16.)key=float[8](19.,-1.,17.,15.,14.,10.,-1.,-1.)[j-8];
  if(key>=0.&&(!breakdown||bar>=16.)&&(drop||bar<8.||bar>=16.)){
   float f=hz(24.+key+(bar>=16.?-5.:0.))*.375*t+.68*exp(-14.*t)+.083*wave(t*3.);
   float v=wave(f+.33*wave(f))+.36*wave(2.*f)+.28*wave(3.*f);
   send+=v*env(t,5.)*(drop?.267:.19);
  }
  if(m>=6.&&b>=64.){
   float t=m-6.,x=t*1.31+.73*wave(t);
   float y=wave(x*31.+.85*wave(62.*x))+.54*wave(93.*x)+.27*noise(floor(x*1800.));
   dry+=y*.26*smoothstep(.04,.44,abs(cos(6.283*t)+.285))*smoothstep(0.,.07,min(t,2.-t));
  }
 }
 // A formant sweep for the call before each cut
 float mew=mod(b+2.,16.);
 if(b>=14.&&mew<1.58){
  float x=mew*(128.+(drop?16.:0.)-19.*mew)+2.4*exp(-19.*mew)+.17*wave(5.*mew);
  float mouth=smoothstep(.04,.44,mew);
  float voice=wave(x)+.5*wave(2.*x)+.32*wave(3.*x)+mix(wave(7.*x),wave(4.*x),mouth)*.48;
  send+=.195*voice*env(mew,1.34)*smoothstep(0.,.2,1.58-mew);
 }
 // Descending, ping-pong sixteenths in the avenue and the last chorus
 if(b>=80.&&b<244.&&(bar>=16.||b>=224.)){
  for(int i=0;i<3;i++){
   float delay=float(i)*.375,x=b-delay,t=mod(x,.25);
   float key=float[8](19.,15.,10.,14.,7.,10.,3.,5.)[int(mod(x*4.,8.))];
   float f=t*.375*hz(root(x)+36.+key);
   send+=vec2(.89+.64*wave(2.*x),.89-.64*wave(2.*x))*env(t,15.)*exp(-float(i))*.133*(wave(f)+.34*wave(2.*f));
  }
 }
 // Needle settling in the lead-in groove, then the runout
 if(b<16.||breakdown||b>244.){
  float dust=noise(floor(n/411.));
  dry+=.016*w+.23*step(.91,dust)*w*exp(-mod(n,411.)*.044);
  float tick=mod(b,4.8);
  dry+=.29*env(tick,41.)*(wave(31.*tick)+w);
 }
 // Pitch-diving rewind and a breath before the drops
 if(b>=64.&&bar>=28.&&b<224.){
  float v=bar-28.;
  float phase=132.*v-16.5*v*v;
  dry+=smoothstep(0.,2.,v)*.19*(wave(phase+wave(phase*3.))+wave(phase*1.5));
  if(b>208.||b<96.){
   float gate=1.-smoothstep(2.94,3.18,v);
   dry*=gate;
   send*=gate;
  }
 }
 // The crowd answers in stacked fifths
 if(b>=224.&&b<248.){
  float d=mod(b,2.);
  float t=d>=1.5?d-1.5:d;
  for(int i=0;i<3;i++){
   float note=hz(r+float[3](12.,19.,27.)[i]);
   vec2 f=vec2(.992,1.008)*(t+.004*exp(-25.*t))*note*2.35619;
   send+=.118*sin(f+sin(f)*1.44)*env(t,3.2);
  }
  dry+=.11*h*exp(-3.*mod(b,4.));
 }
 // tape hiss gathers into the next downbeat
 send+=vec2(w,h)*.068*exp(-1.27*(32.-bar));
 if(b>=248.){
  float t=b-248.;
  dry*=0.;
  send=vec2(0);
  for(int i=0;i<5;i++){
   float x=t-.09*float(i);
   if(x>0.){
    float f=x*.375*hz(float[5](12.,24.,31.,39.,50.)[i]);
    send+=.22*wave(f+.45*wave(2.*f)*exp(-x*3.))*env(x,.87);
   }
  }
  if(t>3.){
   float x=t-3.,f=154.*x-17.*x*x+1.6*exp(-16.*x);
   send+=.21*env(x,1.52)*(wave(f)+.53*wave(f*2.)+.54*wave(f*4.+wave(x)));
  }
 }
 float fade=smoothstep(0.,.2,b)*(1.-smoothstep(249.,254.,b));
 O=vec4(dry+send,send)*fade;
}
