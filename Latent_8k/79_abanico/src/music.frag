#version 300 es
precision highp float;
precision highp int;
uniform highp sampler2D B;
out vec4 O;
int onset(int x){return int(texelFetch(B,ivec2(x,8),0).x);}
int tick(int n){
 int x=0;
 for(int k=512;k>0;k/=2)if(onset(x+k)<=n)x+=k;
 return x;
}
void main(){
 int n=int(gl_FragCoord.y)*4000+int(gl_FragCoord.x);
 vec2 d=vec2(0),w=d;
 uint u=uint(n)*747796405u;
 u=(u^(u>>16))*277803737u;
 float noise=float(u>>8)/8388608.-1.;
 int ix=tick(n);
 for(int lane=0;lane<9;lane++){
  bool low=lane==8;
  int i=low?0:lane;
  if(low&&(ix<640||ix>=768))continue;
  // Strum, bow latency and a slightly late offbeat on the wood.
  int clockN=n-(i==1?520:i>=3&&i<=5?(i-3)*436:i==7?304:0);
  int x=ix-(clockN<onset(ix)?1:0);
  for(int j=0;j<2&&x>=0;j++){
   vec4 a=texelFetch(B,ivec2(x,i),0);
   x=int(a.y)-1;
   int start=onset(int(a.y)),k=clockN-start;
   int endIndex=int(a.y+a.z);
   float t=float(k)/48e3,l=(mix(float(onset(endIndex)),float(onset(endIndex+1)),fract(a.z))-float(start))/48e3,v=a.w,m=a.x-(low?12.:0.);
   if(low&&(a.y==652.||a.y==676.||a.y==682.))continue;
   if(k<0||v==0.||t>l+.124)continue;
   float f=440.*exp2((m-69.)/12.),
    // One turn per 2^32. Unsigned multiplication wraps before conversion.
    p=6.2831853*(float((uint(k)*uint(f*(4294967296./48000.)+.5))>>8)/16777216.),y=0.,pan=0.,send=.4,
    env=smoothstep(0.,.003,t)*(1.-smoothstep(l,l+.119,t));
   if(i<2){
    bool bow=i==1;
    float breath=(.64+.36*exp(-t*12.)+.38*smoothstep(.15,.72,t)+.04*v*sin(29.*t))*v,
     vib=sin(t*(bow?35.:31.)+m)*smoothstep(.06,.32,t),
     bend=f*((bow?.00155:.00068)*vib+.0017*exp(-t*49.));
    // A short upward portamento into sustained violin attacks.
    if(bow&&l>.48)bend+=f*.019*exp(-t*38.);
    p+=bend;
    for(int h=1;h<=18;h++){
     float r=float(h),hz=f*r,
      body=(bow?.57:.84)+1.28*exp(-pow(abs(hz-(bow?2600.:1250.))/530.,2.)),
      gain=body*exp(-hz/(1900.+breath*3250.))/r;
     // Bridge hill and comb of the violin body vs paired free reeds.
     if(bow)gain*=1.+.29*cos(hz*.018)+.19*sin(hz*.009);
     else gain*=1.+.21*cos(r*3.141593);
     y+=gain*(sin(r*p)+(bow?.11:.43)*sin(r*(p+t*f*.007)+.6));
     if(!bow&&h<=8)y+=.28*gain*sin(2.*r*p+.31);
    }
    pan=bow?.61:low?.48:-.39;
    y=(y+noise*(bow?.048:.027)*(.5+sin(p))+.22*noise*exp(-t*56.))*breath*smoothstep(0.,bow?.072:.031,t)*
      (1.-smoothstep(l*.69,l+.04,t))*(bow?.29:low?.143:.23);
    send=.74;
   }else if(i==2){
    p+=.26*exp(-t*40.);
    y=.34*exp(-t*3.)*(sin(p)+.52*sin(2.*p+.9*exp(-t*13.)*sin(p))+.23*sin(3.*p)+.12*sin(5.*p));
    send=.17;
   }else if(i<6){
    pan=.49*float(i-4)+.29;
    float pick=exp(-t*14.);
    y=.177*exp(-t*3.4)*(sin(p+.85*v*pick*sin(2.*p))+.51*sin(2.*p)+.19*sin(4.*p)+pick*(.38*sin(5.*p)+.74*noise*exp(-t*68.))
       +.18*exp(-t*9.)*sin(8.*p+.43*sin(p)));
    for(int h=6;h<26;h++){
      float r=float(h);
      y+=.19*v*sin(r*p)*sin(r*.65)*exp(-t*(4.+.08*r*r))/r;
    }
    send=.52;

   }else if(i==6){
    y=.31*exp(-t*15.)*(sin(310.*t-7.*exp(-t*54.))+.4*noise*exp(-t*220.));
    send=.1;
   }else{
    // Two shells closing. Slightly different delay on alternate strikes.
    float clack=max(0.,t-.011-.002*sin(a.y));
    y=.27*(exp(-t*82.)+.66*smoothstep(0.,.001,clack)*exp(-clack*109.))*
      (1.22*noise+sin(13200.*t+.85*sin(16000.*t))+.6*sin(17200.*t));
    pan=-.69;
    if(m<60.)y=.38*exp(-t*36.)*(sin(1220.*t)+.64*sin(2160.*t)+noise*exp(-t*88.));
    send=.75;
   }
   vec2 z=env*y*v*vec2(1.-pan,1.+pan);
   d+=z;
   w+=z*send;
  }
 }
 O=vec4(d,w);
}
