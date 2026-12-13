#version 300 es
precision highp float;
uniform sampler2D B;
out vec4 O;
float w(float x){return sin(6.283185*x);}
float hz(float n){return 41.2034*exp2(n/12.);}
float env(float t,float rate){return min(1.,t*180.)*exp(-rate*t);}
float root(float b){return float[8](0.,-4.,3.,-2.,0.,-4.,-2.,-2.)[int(mod(b/8.,8.))];}
float byteAt(float n){
 int i=int(mod(n,7168.));
 return texelFetch(B,ivec2(i%2048,i/2048),0).r;
}
void main(){
 float n=floor(gl_FragCoord.x)+4096.*floor(gl_FragCoord.y);
 float b=n/19200.,s=floor(b/32.),m=mod(b,8.),r=root(b),bar=mod(b,32.);
 float readHead=n+floor(n/7168.)*113.;
 float noise=byteAt(readHead)*2.-1.,hat=noise-2.*byteAt(readHead+1.)+1.;
 vec2 c=vec2(0),d=c;
 bool lonely=s==5.,run=s==2.||s==3.||s==6.||s==7.;
 // toy piano. At the end a second voice answers from the other side.
 for(int i=0;i<5;i++){
  float t=b-float(i)*.75;
  if(t<0.)continue;
  float x=mod(t,8.),k=floor(x);
  if(k==3.||k==6.)k-=1.;
  float a=x-k;
  float q=float[16](19.,26.,27.,27.,31.,26.,26.,24.,19.,26.,27.,27.,34.,31.,31.,27.)[int(mod(t,16.))];
  if(s<1.&&m>5.)continue;
  float p=a*hz(q+12.);
  vec2 gain=vec2(i%2==0?1.:.48,i%2==0?.48:1.)*.25*exp(-float(i)*.62);
  c+=gain*(w(p+.17*w(2.01*p)*exp(-a*10.))+.38*w(p*2.003)+.21*w(p*3.98))*env(a,2.9);
  if(s>=7.||s==4.&&bar>8.){
   p=a*hz(q+5.);
   if(s==4.)p*=1.-.73*smoothstep(16.,28.,bar);
   c+=gain.yx*(w(p)+.52*w(p*2.)+.19*w(p*3.))*env(a,2.1);
   if(s==4.)c*=1.-smoothstep(18.,28.,bar);
  }
 }
 if(!lonely){
  // bowed pads
  for(int i=0;i<4;i++){
   float t=m,p=t*hz(r+float[4](12.,19.,26.,36.)[i]);
   c+=(sin(vec2(1.004,.996)*6.283*p+.36*w(p*2.))+.15*w(p*3.))*.064*min(1.,t*.82)*min(1.,8.-t)*smoothstep(8.,36.,b);
  }
  if(s>0.&&s<8.){
   float t=mod(b,2.);
   if(m>=6.)t=mod(b,.5);
   float p=t*hz(r+(m>=7.?12.:0.));
   d+=(w(p+.08*w(p*2.))+.35*w(2.*p)+.16*w(3.*p))*.37*env(t,.63);
  }
 }
 // one byte picks a chord tone at each tracker step
 if(run||s==4.){
  float t=mod(b,.25),k=byteAt(floor(b*4.));
  float p=t*hz(r+float[5](24.,31.,36.,38.,43.)[int(k*4.99)]);
  c+=vec2(k,1.-k)*(w(p)+.47*w(2.*p))*.19*env(t,12.);
 }
 if(s==3.||s>=6.&&s<8.){
  float t=mod(b,2.),q=float[8](12.,15.,19.,22.,24.,19.,15.,14.)[int(mod(b/2.,8.))];
  float p=hz(q+12.)*t+.04*w(t*2.45);
  for(float i=1.;i<9.;i+=1.)c+=sin(vec2(.996,1.004)*6.283*p*i)*.144/i*env(t,.33)*min(1.,(2.-t)*8.);
 }
 if(run||s==1.){
  float x=mod(b,.5),a=fract(b),t=a;
  if(m>=2.5&&m<3.||m>=7.5)t=x;
  if(run||mod(b,2.)<1.)d+=sin(121.*t-7.*exp(-t*45.))*env(t,9.)*.8;
  t=mod(b+1.,2.);
  if(bar>30.)t=mod(b,.25);
  c+=(noise+.6*sin(487.*t-2.*exp(-t*33.)))*env(t,12.)*.37;
  d+=hat*env(x,22.)*(a>.5?.14:.05);
  c+=hat*env(bar,1.6)*.17;
 }
 // boot call and response, loss of sync and shutdown
 float signal=b-12.;
 if(s==4.)signal=bar-17.;
 if(s==6.)signal=bar-20.;
 if(s==7.)signal=bar-2.;
 if(signal>0.&&signal<4.){
  float t=mod(signal,.5),q=float[8](12.,19.,24.,26.,27.,26.,19.,24.)[int(signal*2.)];
  if(s==4.)q-=floor(signal)*9.;
  float p=t*hz(q+12.);
  c+=vec2(.61,1.)*(w(p)+.21*w(p*3.))*.19*env(t,8.);
 }
 if(s==4.&&bar>18.){
  float t=bar-18.;
  d+=(w(71.*t-2.*t*t)+.3*noise)*env(fract(t*2.),5.)*.18;
  c*=step(.27,fract(3.*t));
 }
 if(s==5.){c*=1.-smoothstep(0.,6.,bar);d+=w(79.*m)*env(fract(b),6.)*.11;}
 if(s==4.||s==5.)c+=noise*smoothstep(23.,32.,bar)*.105;
 // A final chord opens to stereo at the burst
 if(b>275.){
  float t=b-275.;
  for(int i=0;i<5;i++){
   float h=t-float(i)*.23;
   if(h>0.){
    float p=h*hz(float[5](0.,19.,27.,38.,48.)[i]);
    c+=sin(vec2(1.002,.998)*p*6.283+.15*w(3.*p))*.121*env(h,.56);
   }
  }
  d+=hat*env(t,2.)*.096;
 }
 if(b>278.){d*=0.;c*=1.-smoothstep(280.,286.,b);}
 O=vec4(c+d,c)*smoothstep(0.,8.,288.-b);
}
