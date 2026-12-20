#version 300 es
precision highp float;precision highp int;
out vec4 O;
const float P=6.2831853;
const float T=1./9.;
// Two bars per chord. Final pass resolves to Am(add9).
const ivec4 C[5]=ivec4[](ivec4(53,57,60,64),ivec4(48,55,62,64),ivec4(57,60,64,67),ivec4(55,59,62,67),ivec4(57,60,64,71));
const int bassRoots[5]=int[](29,36,33,31,33);
// Melody. Zero extends a note, one marks a rest.
const int M[32]=int[](69,0,76,0,0,74,76,0,79,0,0,77,76,0,72,0,74,0,76,0,0,72,67,0,72,0,0,0,0,1,74,72);
// Section gains for pad, brightness, bass, plucks, lead and bells.
const float G[36]=float[](.55,.5,.5,.7,.55,.7, .3,.45,.55,.4,.65,.4, .3,.42,.45,.3,.48,.35, .2,.18,.2,.22,.22,.18, 0.,0.,.28,0.,.3,.26, .3,.2,0.,.35,.12,.25);
float F(float n){return 440.*exp2((n-69.)/12.);}
float H(int n){uint x=uint(n)*747796405u+2891336453u;x=((x>>((x>>28)+4u))^x)*277803737u;return float((x>>22)^x)/4294967296.;}
float N(int s){return H(s)-H(s-1);}
int Ch(int Q){int c=(Q/32)%4;return Q/128==5?(c<1?0:c<2?3:4):c;}
vec3 Mo(int q,float r,int u,bool d){int p=q%(32*u),i=p/u,j=i,k=i+1;float l=float(p%u)*T+r,U=float(u)*T;
while(M[j]==0)j--;while(k<32&&M[k]==0)k++;
int n=M[j]+(d?(j==8?2:j==22?12:0):0);
return vec3(n==1?0.:float(n),float(i-j)*U+l,float(k-i)*U-l);}
float Ld(float n,float t,float e){if(n<1.)return 0.;float ph=P*F(n)*t+.6*sin(P*5.5*t)*smoothstep(.2,.8,t);
return(sin(ph+(.4+.6*exp(-4.*t))*sin(ph))+.15*sin(2.*ph))*smoothstep(0.,.015,t)*smoothstep(0.,.06,e)*(.6+.4*exp(-2.*t));}
float Bl(float n,float t,float d){float f=F(n);return sin(P*f*t+1.7*exp(-7.*t)*sin(P*2.5*f*t))*exp(-d*t)*smoothstep(0.,.003,t);}
void main(){
int s=int(gl_FragCoord.x)+4096*int(gl_FragCoord.y);
if(s>=4096000){O=vec4(0);return;}
int q=s*3/16000,m=q/128,st=q%16,c=Ch(q),h=(q/64)%2;
float r=float(s*3%16000)/144000.,tm=float(q%128)*T+r,tc=float(q%32)*T+r,kd=0.;
vec2 D=vec2(0),W=D;
// Four overlapping sixteenths of percussion and plucked glass.
for(int i=0;i<4;i++){int Q=q-i,a=Q/128,b=Q%16;if(Q<0)break;
 float t=float(i)*T+r,g=smoothstep(0.,.001,t)*smoothstep(0.,.05,4.*T-t);
 bool d=a==1||a==2||a==4||(a==5&&Q%128<64);
 if(d&&((a==4?5393:1345)>>b&1)>0){D+=.55*g*sin(P*(48.*t+5.*(1.-exp(-30.*t))))*exp(-5.*t);kd=max(kd,g*exp(-7.*t));}
 if(d&&b%8==4){vec2 x=(vec2(N(s),N(s+5000))*.6*exp(-13.*t)+sin(P*185.*t)*exp(-25.*t))*.25*g;D+=x;W+=x*.6;}
 if(d||(a==3&&Q%128>63)){vec2 x=vec2(N(s+1),N(s+9))*exp(-(b%4==2?14.:60.)*t)*(b%4==2?.07:.04)*g*(a==3?float(Q%128-64)/64.:1.);D+=x;W+=x*.2;}
 int A=a==0?4369:a==3?257:46811;
 if((A>>b&1)>0){float p=float(b%4)*.3-.45;vec2 x=Bl(float(C[Ch(Q)][b*3%4]+12+12*(b/8)),t,9.)*G[18+a]*g*vec2(1.-p,1.+p);D+=x;W+=x*.7;}
}
int B=m==0||m==3||m==5?1:18761,j=st,k=st+1;
while((B>>j&1)==0)j--;while(k<16&&(B>>k&1)==0)k++;
float bt=float(st-j)*T+r,w=P*F(float(bassRoots[c]))*bt;
D+=(sin(w+.4*sin(w)*exp(-6.*bt))+.3*sin(2.*w)*exp(-3.*bt))*smoothstep(0.,.008,bt)*smoothstep(0.,.03,float(k-st)*T-r)*G[12+m]*(1.-.5*kd)*float(m>0||h>0)*.8;
// Detuned stereo chord bed.
vec2 p=vec2(0);float br=G[6+m];
for(int i=0;i<4;i++){float v=F(float(C[c][i]));for(int z=1;z<6;z++){float a=pow(br,float(z-1))/float(z),y=P*v*float(z)*tc,e=float(i+z);
p+=a*vec2(sin(y*.997)+sin(y*1.004+e),sin(y*1.003+e*2.)+sin(y*.995+e*3.));}}
p*=smoothstep(0.,.15,tc)*smoothstep(0.,.15,32.*T-tc)*G[m]/8.*(1.-.35*kd);D+=p;W+=p*.6;
vec3 o=Mo(q,r,m==5?4:2,(m==2||m==4)&&h>0);
if(o.x>0.&&(m!=5||q%128<64)){float l=Ld(o.x,o.y,o.z)*G[24+m]+(m==4?.4*Ld(o.x+12.,o.y,o.z)*G[28]:0.)
 +Bl(o.x+12.,o.y,3.)*smoothstep(0.,.04,o.z)*G[30+m]*float(m>0||h>0);
 D+=l*vec2(.95,1.05);W+=l*.6;}
if(m==3&&tm>96.*T){float x=(tm-96.*T)/(32.*T);vec2 n=vec2(N(s+11),N(s+23))*x*x*x*.2*smoothstep(0.,.05,128.*T-tm);D+=n;W+=n;}
if(m==4){vec2 n=vec2(N(s+17),N(s+31))*.18*exp(-1.3*tm)*smoothstep(0.,.002,tm);D+=n;W+=n*.8;}
// Bowed reply under the lead. Hold the root over the final eclipse.
if(m==4||m==5){
 float n=m==4?float(int[8](57,60,55,59,60,64,62,59)[q%128/16]):float(C[c][0]);
 float u=m==4?float(st)*T+r:tc;
 float len=m==4?16.*T:32.*T;
 vec2 ph=P*F(n)*vec2(.998,1.002)*u+.17*sin(31.*u);
 vec2 bow=sin(ph+.48*sin(ph))+.21*sin(3.*ph+.22*sin(ph));
 vec2 x=bow*smoothstep(0.,.26,u)*smoothstep(0.,.32,len-u)*(.14-.05*kd);
 D+=x;W+=x*.84;
}
// A reversed chord announces the cuts. Let the final bell ring into the tail.
float remain=128.*T-tm;
if(m<5&&remain<1.6){
 vec2 x=vec2(0);
 for(int j=0;j<3;j++)
  x+=sin(P*F(float(C[0][j])+12.)*remain*vec2(.996,1.004));
 x*=.087*exp(-3.2*remain)*smoothstep(0.,.027,remain)*smoothstep(0.,.3,1.6-remain);
 W+=x;D+=x;
}
if(m==5&&q%128>=64){
 float u=tm-64.*T;
 vec2 bell=.42*vec2(Bl(81.,u,1.34),Bl(81.024,u,1.34));
 D+=bell;W+=bell;
}
float mf=.75*(m==0?smoothstep(0.,8.,tm):m==5?1.-smoothstep(7.,13.8,tm):1.);
O=vec4(tanh(D*mf),W*mf);}
