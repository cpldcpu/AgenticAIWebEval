#version 300 es
precision highp float;
precision highp int;
out vec4 O;
// A encodes bass accents, D drum hits, M and R chip notes, T the 8-bar arrangement.
const int A[48]=int[](3,0,0,23,0,0,3,0,0,23,0,0,3,0,0,23,1,3,15,23,16,3,13,15,33,3,15,3,15,3,16,15,1,3,15,0,1,3,3,0,0,3,0,0,3,0,1,13),D[16]=int[](3,5,6,3,4,7,3,6,5,6,3,6,4,7,3,6),M[32]=int[](-4,8,9,8,9,-6,6,8,-4,3,4,3,4,-3,1,3,-4,-4,3,-4,4,1,-4,3,-4,3,-4,-4,4,1,-4,3),R[12]=int[](8,10,11,11,10,8,8,10,11,11,13,15),T[14]=int[](0,5,5,5,21,37,53,69,21,90,106,89,105,89),V[4]=int[](0,0,1,-2);
float H(int x){uint u=uint(x)*747796405u;u^=u>>16;u*=2246822519u;u^=u>>13;return float(u)*4.66e-10-1.;}
float F(int n,float t){return t*8287.*exp2(float(n)/12.);}
// The tracker offsets jump into the decay of a resonant oscillator.
// Synthesize the sweep as a moving band of partials above a saw.
float B(int n,float t,float o){
 float p=floor(F(n,t))+o;
 if(p>=3500.)return 0.;
 float x=p*.03978;
 float a=3.2+32.*exp(-p/1320.);
 float l=sin(x)+.67*sin(2.*x)+.54*sin(3.*x)+.47*sin(4.*x);
 for(float k=-3.;k<5.;k++){
   float h=floor(a)+k;
   float r=(h-a)*.64;
   l+=1.08*sin(x*h+.00071*p*h)*exp(-r*r);
 }
 return tanh(l*.629)*(1.-smoothstep(3430.,3500.,p));
}
// A slightly detuned, free running loop. Three pitches, strong octaves.
float C(float p){
 float x=6.283185*floor(p)/1216.;
 vec3 k=x*vec3(23,27,34);
 return .446*(dot(sin(k)+.69*sin(2.*k),vec3(.49,.86,.61))
    +sin(69.*x)+.78*sin(137.*x)+.55*sin(273.*x)+.37*sin(206.*x)+.32*sin(278.*x)
    +.55*sin(55.*x)+.32*sin(93.*x)+.38*sin(35.*x)+.35*sin(205.*x)+.24*sin(186.*x));
}
// Last strike in a monophonic lane with a moving sample start offset
float W(int g,int m,int K,float u,float d){
 if(g<0)return 0.;
 for(int k=0;k<5;k++){
   int h=g-k,r=h&15,v=A[m*16+r];
   if(m==1&&r==0&&h%64>0)v=16;
   if(m>0&&h%64==63)v=18;
   if(v>0){
     float offset=m==1&&v<20?float(8-abs((h&31)-16)/2)*256.:0.;
     int note=v%20-3+K+(m<1&&r>=12?V[h>>4&3]:0);
     return(v>20?.25:1.)*B(note,u+float(k)*d,offset);
   }
 }
 return 0.;
}
// Chip voices. Stepped phase and alternating 32/16-sample periods.
float Y(int n,float t,int s){
 float a=floor(F(n,t)*1.022)*.19635*(s>0?2.:1.);
 return .67*sin(a)+.11*sin(a*3.)+.31*sin(a*5.)+(s>0?.46:.2)*cos(a*4.)+.24*cos(a*8.)+.13*cos(a*9.);
}
// Short mono drum samples sharing a single channel
float Q(int d,float t){
 float n=H(int(t*16400.));
 float k=6.283*t;
 if(d==5)return tanh(1.7*sin(k*61.+1.8*exp(-190.*t))+.46*n)*(1.-smoothstep(.013,.031,t));
 if(d==3)return tanh(1.37*sin(92.*k-2.8*exp(-155.*t))+.85*n*exp(-t*75.))*(1.-smoothstep(.012,.042,t));
 if(d==4)return tanh(1.14*n+1.21*sin(170.*k+.51*sin(k*48.)))*(1.-smoothstep(.028,.052,t));
 return (n-H(int(t*16400.)-1))*(d==6?.39:.35)*(1.-smoothstep(.007,.032,t));
}
void main(){
 // Integer clock. A sixteenth takes 4725 samples, or 4500 in the flyovers.
 int i=int(gl_FragCoord.x)+4096*int(gl_FragCoord.y),z=0,a=0,l=75600;
if(i>=3628800){z=3628800;a=48;l=72000;}
if(i>=4780800){z=4780800;a=64;l=75600;}
if(i>=7200000){z=7200000;a=96;l=72000;}
if(i>=7776000){z=7776000;a=104;l=75600;}
int u=i-z,b=a+u/l,q=u%l,P=l/16,r=q/P,g=b*16+r;
 int K=b<8||b>107?0:(b-8)/8%2*3,x=T[min(b,111)/8],e=x/16,m=x/4%4,f=x%4;
float t=float(q%P)/48e3,d=float(P)/48e3,h,v;vec2 s=vec2(0),w=s;
// Final low hit with the sampled chord ringing out
 if(b>109){
   t=float(u-6*l)/48e3;
   s=vec2(.6*B(0,t,0.)+.83*Q(3,t)+.35*max(0.,1.-t/4.)*exp(-t)*C(t*11084.));
   w=s*.5;
 }else{
   // One drum lane with short pickups and end-of-pattern fills
   if(f<2||b==87&&r>7){
     int y=f>0?D[r]:r%4<1?6:7;
     v=f>0?1.:r%4<1?.47:.25;
     if(b%4==1&&r==14)y=5;
     if(f>0&&b%4>2&&r>11)y=r==14?3:4;
     if((f<1&&b%8>6||b==47||b==87||b==95)&&r>7){
       y=4;v=float(r-6)/10.;
     }
     h=v*Q(y,t);s+=h*vec2(.16,.748);w+=h*(y==4?.089:.032);
   }
   // Minor stab: volume changes in six ticks; the carrier keeps playing.
   if(f>0){
     v=r%3>1?.25:max(0.,1.-.234*float((q%P)*6/P));
     int octave=b>23&&b<72&&(r==7||b%2>0&&r==12)?12:0;
     h=.45*v*C(F(5+K+octave,t+d*float(r)));
     s+=h*vec2(1.,.215);w+=h*.135;
   }
   if(f==2){
     // In the break, the two staggered bass channels become an echo cascade
     int j=(g&63)%32;
     float fade=exp2(-float(j/4)*1.6);
     h=0.;
     if(j%4!=3)h=fade*B(K+int[3](-2,0,12)[j%4],t,0.);
     if(j>=16)h=W(g,0,K,t,d);
     s+=h*vec2(.39,.085);
     if(j>=16)s+=.115*W(g-2,0,K,t,d)*vec2(.2,1.);
     if(j>1&&(j-2)%4!=3)s+=.092*fade*B(K+int[3](-2,0,12)[(j-2)%4],t,0.)*vec2(.2,1.);
   }else{
     h=(m==0?.356:.372)*W(g,m,K,t,d);s+=h*vec2(1.,.234);w+=h*.056;
   }
   if(e<1){
     h=.1*W(g-2,m,K,t,d);s+=h*vec2(.19,1.);w+=h*.13;
   }else{
     int n;
     if(e==3||e==4){
       n=R[b%4*3+r%3];v=exp2(-float(max(r-1,0)/3));
     }else{
       int j=((g>>1)-(g&1))&15;
       n=M[(e>4?16:0)+j];
       if((b&3)==3&&j>=13)n=int[6](-6,9,8,6,-4,3)[j-13+(e>4?3:0)];
       v=g%2>0?.25:1.;
     }
     h=(f==2?.21:.262)*v*Y(n+K,t,1-e%2);
     s+=h*vec2(.218,1.);w+=h*.25;
   }
   // Tiny ramps keep phase resets from clicking
   s*=smoothstep(0.,.00061,min(t,d-t));
 }
 O=vec4(s,w)*(1.-smoothstep(111.,112.,float(b)+float(q)/float(l)));
}