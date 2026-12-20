#version 300 es
precision highp float;precision highp int;
out vec4 O;
// 125 BPM, a sixteenth is 5760 samples. Root and four voices for nine chords in F minor.
const int H[]=int[](41,53,56,60,67, 37,53,56,60,63, 36,51,56,60,63, 39,51,55,58,65, 36,51,55,58,63, 34,53,56,60,61, 36,53,55,58,60, 36,52,55,58,60, 32,51,56,58,60),
// one chord a bar
B[]=int[](0,0,1,1,2,2,3,3, 0,0,1,1,2,2,3,3, 0,4,1,5,0,4,1,3, 1,3,4,0,1,3,6,7, 0,1,2,3,0,1,2,3, 1,3,0,2,1,3,8,8),
// the tune belongs to the chords, sixteen steps each
M[]=int[](72,0,0,72,0,0,75,0,79,0,0,0,77,0,75,0,
72,0,0,72,0,0,75,0,77,0,0,0,75,0,72,0,
75,0,0,75,0,0,77,0,80,0,0,0,79,0,75,0,
77,0,0,0,79,0,75,0,74,0,0,0,70,0,0,0,
75,0,0,75,0,0,74,0,70,0,0,0,67,0,70,0,
72,0,0,73,0,0,72,0,68,0,0,0,65,0,0,0,
77,0,0,0,0,0,0,0,75,0,0,0,72,0,0,0,
76,0,0,0,0,0,0,0,79,0,0,0,0,0,0,0,
75,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);
// per eight bars: pad, pad cutoff, arp, arp cutoff, bass, tune
const float G[]=float[](.5,700.,.5,1500.,.25,0., .45,1100.,.45,2600.,.6,.3, .4,1500.,.5,3600.,.75,0., .95,1400.,.2,1800.,.3,.55, .6,2600.,.42,5000.,.75,.8, .7,3000.,.42,5500.,.7,.8);
float N(int n){uint x=uint(n)*747796405u+2891336453u;x=((x>>((x>>28)+4u))^x)*277803737u;return float((x>>22)^x)/2147483648.-1.;}
vec2 hiss(int s){return vec2(N(s)-N(s-1),N(s+999)-N(s+998))*.5;}
// band-limited saw, rolled off around c Hz
float saw(float n,float t,float c){
 float f=440.*exp2((n-69.)/12.),o=0.;
 for(float i=1.;i<15.;i++){float x=f*i/c;o+=sin(6.2832*fract(f*i*t))/i/(1.+x*x*x);}
 return o;
}
float bell(float n,float t){
 float f=6.2832*440.*exp2((n-69.)/12.)*t;
 return(sin(f+1.5*exp(-t*6.)*sin(f*3.))+.3*sin(f*2.))*exp(-t*2.5);
}
void main(){
 int s=int(gl_FragCoord.x)+4096*int(gl_FragCoord.y),q=s/5760,m=q/16,w=min(m/8,5)*6,x=q%16;
 O=vec4(0);
 if(m>47)return;
 int c=B[m]*5;
 bool dr=(m>7&&m<24)||(m>31&&m<44);
 float up=m>39?2.:0.,t=float(s%23040)/48e3,r=float(s%5760)/48e3,T=float(s%92160)/48e3,kd=dr?exp(-t*7.):0.,z=float(s%737280)/737280.;
 vec2 D=vec2(0),W=D,v;
 // pads
 for(int i=1;i<5;i++)for(float j=0.;j<3.;j++)
  v=vec2(saw(float(H[c+i])+up+(j-1.)*.11,T+j*.37,G[w+1]),saw(float(H[c+i])+up+(1.-j)*.09,T+j*.23,G[w+1])),D+=v*G[w]*.05;
 D*=smoothstep(0.,.06,T)*smoothstep(1.92,1.88,T)*(1.-.75*kd);
 if(m<8)D*=.3+.7*z;
 if(m>43)D*=1.-.55*smoothstep(44.,48.,float(s)/92160.);
 W=D*.5;
 // arpeggio
 for(int i=0;i<7;i++){
  int Q=q-i,n=Q*3%8,C=B[Q<0?0:Q/16]*5;
  if(Q<0||m>43&&Q%2>0||(m<8||w==18)&&Q%2>0)continue;
  float a=float(i)*.12+r,y=float(H[C+1+n%4]+12+n/4*12)+(Q>639?2.:0.);
  a=(m<8||m>43?bell(y,a)*.8:saw(y,a,700.+G[w+3]*1.6*exp(-a*8.))*exp(-a*6.))*(Q%3==0?1.:.55)*smoothstep(0.,.002,a)*smoothstep(.84,.7,a)*G[w+2]*.5*(1.-.4*kd);
  v=a*(Q%2>0?vec2(1.3,.6):vec2(.6,1.3));
  D+=v;W+=v*.7;
 }
 // bass
 int e=w==6?x%4==2?1:0:w==12||w==24||w==30&&m<44?x%4>0?1:0:0;
 float n=float(H[c])+up,a;
 if(e>0)a=(saw(n+(x%8==7?12.:0.),r,250.+1500.*exp(-r*22.))+.6*sin(6.2832*440.*exp2((n-69.)/12.)*r))*smoothstep(0.,.003,r)*smoothstep(.12,.1,r);
 else if(!dr)a=sin(6.2832*440.*exp2((n-69.)/12.)*T)*smoothstep(0.,.05,T)*smoothstep(1.92,1.85,T)*1.3;
 D+=a*G[w+4]*(dr?.3:.22);
 // tune
 int j=x;
 while(M[B[m]*16+j]==0)j--;
 a=float(x-j)*.12+r;n=float(M[B[m]*16+j])+up;
 float k=0.;
 if(w==18||m>43)k=bell(n,a)*.4+bell(n+12.,a)*.13;
 else if(m>11)for(float i=-2.;i<3.;i++)k+=saw(n+i*.09+.12*sin(34.*a)*smoothstep(.2,.5,a),a+.1*i,w==6?700.+2500.*exp(-a*8.):7000.)*.18;
 // second half of the chorus doubles the tune an octave up
 if(m>35&&m<44)k+=saw(n+12.,a,5000.)*.3;
 k*=G[w+5]*smoothstep(0.,.006,a)*smoothstep(1.92,1.9,T)*(1.-.3*kd)*1.15;
 D+=k;W+=k*.6;
 // chord stabs give the city its own riff
 if(w==12){
  j=x>13?14:x>10?11:x>5?6:x>2?3:0;a=float(x-j)*.12+r;k=0.;
  for(int i=1;i<5;i++)k+=saw(float(H[c+i]+12),a,500.+5000.*exp(-a*14.));
  k*=exp(-a*9.)*smoothstep(0.,.003,a)*.16*(1.-.4*kd);D+=k*vec2(1.1,.9);W+=k*vec2(.6,1.);
 }
 // drums
 if(dr){
  D+=.62*sin(6.2832*(46.*t+8.*(1.-exp(-t*30.))))*exp(-t*5.)*smoothstep(.48,.4,t)+.3*hiss(s)*exp(-t*200.);
  a=mod(t+.24,.48);
  D+=hiss(s)*(.75*exp(-a*16.)+.5*exp(-r*60.)*(x%4==2?0.:1.));
  v=hiss(s/2)*.7+sin(6.2832*190.*t)*.25*exp(-t*20.);
  if(m>11&&x/4%2>0)v*=exp(-t*13.)*(1.-.6*exp(-abs(t-.012)*400.))*1.1,D+=v,W+=v*.5;
 }
 // rolls, risers and crashes
 if(m==15&&x>7||m==23&&x>11||m==30&&x%2<1||m==31||m==39&&x>7)v=hiss(s/2)*exp(-r*22.)*.45*fract(float(m*16+x+1)/32.+.001),D+=v,W+=v*.4;
 if(m==7||m==31||m==30||m==39)v=hiss(s)*.6*pow(z,9.),D+=v,W+=v;
 if(m>7&&m%8==0&&m!=24)v=hiss(s+7)*.5*exp(-T*2.2),D+=v,W+=v*.5;
 O=vec4(D,W)*(m<8?1.1:1.);
}
