#version 300 es
precision highp float;
out vec4 O;
// D pentatonic, with suspended notes over Bb, F and C
float hz(float n){return 6.283185*36.7081*exp2(n/12.);}
float scale(int i){
 return float(int[5](0,3,5,7,10)[i%5]+i/5*12);
}
float env(float t,float l){
 return smoothstep(0.,.009,min(t,l-t));
}
void main(){
 float sm=floor(gl_FragCoord.x)+4096.*floor(gl_FragCoord.y);
 float t=sm/48000.,a=sm/19200.,u=mod(a,16.),beat=fract(a),x=beat*.4;
 int bar=int(a/4.),part=bar/4,k=int(mod(a,4.)*4.);
 bool drop=part>=4&&part<=7||part>=10&&part<14;
 float root=float(int[8](0,-4,3,-2,-4,5,0,-2)[bar%8]);
 if(bar>=56||bar<4)root=0.;
 vec3 rng=fract(gl_FragCoord.xyx*vec3(.1031,.103,.0973));
 rng+=dot(rng,rng.yzx+33.33);
 float random=fract((rng.x+rng.y)*rng.z)*2.-1.;
 vec2 dry=vec2(0),send=dry,wide=vec2(.997,1.003);
 // Detuned string bed
 float y=mod(a,4.)*.4;
 vec2 pad=vec2(0);
 for(int i=0;i<5;i++){
  float note=root+float(int[5](12,19,24,28,38)[i]);
  if(i==3&&(root==0.||root==5.))note--;
  vec2 p=y*hz(note)*wide;
  pad+=(sin(p)+.42*sin(p*2.013)+.3*sin(p*3.))*sin(float(i+1)*1.6+wide*132.+y*2.);
 }
 float fade=smoothstep(0.,.38,min(y,1.6-y));
 send+=pad*fade*(drop?.096:.071);
 // Plucked strings, with alternating cross echoes
 for(int i=0;i<7;i++){
  float j=floor(a*2.)-float(i),v=(a*2.-j)*.2;
  int b=int(mod(j,16.));
  int id=int[16](5,8,7,10,9,7,8,5,6,8,10,11,13,12,10,8)[b];
  if(int(j/8.)%4>=2)id+=1;
  if(j<0.||part==0&&b%4!=0||!drop&&b%2==1&&b<12)continue;
  vec2 p=hz(scale(id))*v*wide+.37*(1.-exp(-v*60.));
  send+=(sin(p+exp(-v*14.)*2.*sin(p*3.01))+.44*sin(2.003*p)+.26*sin(p*5.012)+.5*random*exp(-v*132.))*exp(-v*5.)*env(v,1.4)*(.22+.064*cos(wide*321.+j*3.))*(drop?.71:1.);
 }
 // Reed, scooping into each new phrase
 if(part==1||part==3||part==7||part==8||part>=10){
  int i=int(u*.5);
  float note=scale(int[16](13,12,10,8,9,10,12,15,14,13,12,10,8,9,8,7)[i+8*(part%2)])+12.;
  if(part==14)note=scale(int[8](13,12,10,8,7,5,5,5)[i])+12.;
  float v=mod(a,2.)*.4;
  vec2 p=hz(note)*v*vec2(.9996,1.0004)+1.2*exp(-v*34.)+.24*sin(v*37.)+.024*random;
  send+=.202*(sin(p+.42*sin(p))+.17*sin(3.*p)+.067*random)*smoothstep(0.,.077,min(v,.8-v))*(.8+.2*sin(v*10.));
 }
 // Bright unison, answering in fifths in the second flight
 if(part>=10&&part<14){
  int i=int(mod(a*2.,8.));
  float v=fract(a*2.)*.2;
  vec2 p=hz(root+float(int[8](24,19,24,31,24,36,31,19)[i]))*v*wide;
  send+=.108*env(v,.2)*tanh(2.*sin(p+sin(p)*.93))*exp(-v*6.);
 }
 // Bass and drums
 float gate=1.-smoothstep(62.8,63.7,t);
 if(t>=64.)gate=1.;
 if(part>=1&&part<14){
  float v=mod(a,2.)*.4;
  vec2 p=hz(root)*v*wide;
  float sw=1.+.8*cos(15.708*v);
  dry+=.183*env(v,.8)*(sin(p)+.45*sin(p*2.+sw*sin(p*2.))+ (drop?.56:.17)*tanh(3.*sin(p*4.+sin(p*6.)*sw)))*smoothstep(0.,.12,x);
 }
 if(part>=2&&part<14){
  int step8=k/2;
  float v=fract(a*2.)*.2;
  bool kick=step8==0||drop&&(step8==5||bar%2==1&&step8==3||part>=10&&step8==4);
  if(kick)dry+=.73*sin(300.*v-8.*exp(-v*44.))*exp(-v*12.)*env(v,.2);
  if(drop){
   v=fract(a*4.)*.1;
   dry+=random*.16*exp(-v*(k%4==2?38.:125.))*env(v,.1);
   if(step8==2||step8==6){
    send+=(random*.52+sin(1120.*x-4.*exp(-x*58.))*.53)*exp(-x*17.)*env(x,.2);
   }
  }
  // Festival drum rolls
  if(k%4==0||u>14.||part==9){
   float d=u>14.||part==9?.1:.4;
   v=mod(x,d);
   vec2 f=(540.+90.*mod(float(k),3.))*v*wide-5.*exp(-v*31.);
   send+=(sin(f)+.53*sin(f*1.52)+random*.31)*exp(-v*11.)*env(v,d)*(u>14.||part==9?.32:.18);
  }
 }
 send+=random*(.23*exp(-mod(a,16.)*1.72)+.21*smoothstep(12.,16.,u)*step(2.,float(part)));
 // A falling gong on both reveals, then one final low D
 float bell=mod(t-25.6,38.4);
 if(t>=89.6)bell=t-89.6;
 if(t>=25.6){
  vec2 p=hz(12.)*bell*wide-2.8*exp(-bell*14.);
  send+=env(bell,4.)*exp(-bell*1.22)*(.28*sin(p)+.16*sin(p*2.39)+.11*sin(p*3.93)+.096*sin(p*6.67));
 }
 // inhale, then strike
 if(part==9)send+=.115*(random+sin(170.*exp2(u*.24)*wide))*u/16.;
 float g=abs(t-20.8);
 send+=.18*exp(-3.*g)*(random+sin(g*hz(43.)*wide));
 if(t>89.6){
  float v=mod(t-89.6,.8);
  send+=exp(-v*10.)*env(v,.8)*(random*.34+.44*sin(308.*v-7.*exp(-v*56.)));
 }
 gate*=1.-.86*smoothstep(24.6,25.58,t)*(1.-step(25.6,t));
 vec2 outmix=(dry+send)*gate;
 O=vec4(outmix,send*gate)*(1.-smoothstep(90.,95.,t));
}
