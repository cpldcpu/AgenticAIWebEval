#version 300 es
precision highp float;
out vec4 O;
const float P=6.2831853;
const float M[32]=float[32](69.,0.,74.,72.,70.,0.,0.,65.,69.,0.,67.,65.,64.,0.,0.,0.,69.,0.,74.,76.,77.,0.,0.,74.,72.,0.,69.,72.,76.,0.,74.,0.);
const float R[5]=float[5](50.,46.,53.,48.,50.);
const float BR[6]=float[6](.2,.5,.8,.3,1.2,.5);
const float BA[6]=float[6](0.,1.,1.,.4,1.2,.7);
const float AR[6]=float[6](.5,1.,1.,.4,1.,.5);
const float TI[6]=float[6](1.,.3,.2,.8,.2,.5);
const float LG[6]=float[6](.5,.8,1.,.7,1.,.8);
const float G[6]=float[6](.7,.8,.9,.9,1.1,1.);
float h(float n){uint x=uint(n)*747796405u+2891336453u;x=((x>>((x>>28u)+4u))^x)*277803737u;return float((x>>22u)^x)/2147483648.-1.;}
float f(float m){return 391.1111*exp2((m-69.)/12.);}
float ld(float n,float u){
float p=P*f(n)*(u-.0017*(1.-exp(-u*21.))+.00036*sin(P*5.*u)*min(u,1.)),s=0.;
for(float k=1.;k<7.;k++)s+=sin(k*p)/(k*k*.7+.3)*(mod(k,2.)>0.?1.:.4);
return s*min(u*12.,1.)*(.6+.4*exp(-u));}
void main(){
float i=floor(gl_FragCoord.x)+4096.*floor(gl_FragCoord.y),t=i*1.125/48000.,b=t*2.,B=b/4.,s=floor(B/8.),N=(h(i)-h(i+1.))*.5,
D=(s==1.||s==2.||s==4.)?1.:s==5.?clamp((44.-B)/4.,0.,1.):0.,
c=mod(floor(B/2.),4.),tc=mod(t,4.),F=clamp((96.-t)/6.,0.,1.);
int S=min(int(s),5);
if(B>=44.){c=4.;tc=t-88.;}
float r=R[int(c)],q=c==0.||c>3.?3.:4.;
if(S==3){r=mod(c,2.)==0.?38.:39.;q=3.;}
float V[5]=float[5](7.,q+12.,14.,19.,q+24.);
float pe=min(tc/.3,1.)*(c>3.?exp(-tc*.3):min((4.-tc)*4.,1.)),
be=c>3.?exp(-tc*.3):min(tc*30.,1.)*min((4.-tc)*30.,1.),
tk=mod(t,s>=4.?1.:.5),du=1.-.33*D*exp(-tk*9.),g0=s==0.?.8+.2*B/8.:1.;
vec2 pd=vec2(0);
for(int v=0;v<5;v++){float fr=f(r+V[v]);for(int e=0;e<2;e++){float x=P*fr*tc*(1.003-.006*float(e));pd[e]+=sin(x+BR[S]*(1.+.5*sin(t*.7+float(v)))*sin(x));}}
float fb=f(r-12.),tb=mod(t,.25),
bs=sin(P*fb*tc+D*min(tb*240.,1.)*exp(-tb*8.)*sin(P*fb*tc))*BA[S]*(s==3.?.32:1.)*du*be,
k=floor(t*8.),ta=fract(t*8.)/8.,
fa=f(r+V[int(mod(k*3.,5.))]+12.*step(4.,mod(k,8.))),
ap=min(1.,(.125-ta)*180.)*sin(P*fa*ta+(1.+BR[S])*exp(-ta*25.)*sin(P*fa*ta*2.))*exp(-ta*(s==3.?7.:15.))*AR[S]*g0*g0,
pn=sin(k*2.1)*.5,
tick=sin(P*3170.*ta)*sin(P*1210.*ta)*exp(-ta*105.)*(.6+.4*h(k))*TI[S],
bx=P*f(r+V[1]+12.)*tc,
bl=(sin(bx)*.7+sin(2.76*bx)*.3*exp(-tc*3.))*exp(-tc*1.2)*g0,
kk=sin(P*(48.*tk+8.*(1.-exp(-tk*25.))))*exp(-tk*6.)*min(1.,(.5-min(.5,tk))*60.)*D,
th=mod(t-.25,.5),
hh=N*(exp(-th*45.)+(s==4.?.4*exp(-ta*90.):0.))*D,
tn=mod(t-.5,1.),
sn=(N*.8+.5*sin(P*165.*tn))*exp(-tn*15.)*((s==2.||s==4.)?1.:0.)
+((B>=15.&&B<16.)||(B>=31.&&B<32.)?N*exp(-ta*30.)*fract(B)*.8:0.),
ct=t-s*16.,
cr=N*exp(-ct*1.5)*((s==1.||s==2.||s==4.)?1.:0.),
rs=N*pow(fract(B/8.),4.)*((s==0.||s==3.)?1.:0.),
st=floor(b),j=mod(st,32.),n=M[int(j)],o=0.;
for(int z=0;z<3;z++)if(n==0.){j--;o++;n=M[int(j)];}
float u=(b-st+o)/2.,le=M[int(mod(st+1.,32.))]>0.?min((1.-fract(b))*8.,1.):1.;
if(c>3.){n=74.;u=tc;le=exp(-tc*.6);}
if(S==3){
 n=mod(floor(b/8.),2.)==0.?57.:58.;
 n+=mod(floor(b/4.),2.)*5.+12.*step(28.,B);
 u=mod(b,4.)*.5;le=min(1.,(2.-u)*6.);
}
float lo=s==4.||s==2.&&B>=20.?12.:0.,
L=(ld(n+lo,u)*(lo>0.?.53:1.)+(lo>0.?.76*ld(n,u):0.))*le*LG[S]*(s==0.?1.13:1.),
sw=.15*sin(t*.4);
// delayed answering phrase, bowed fifths below the melody
float answer=0.;
if(B>=12.&&B<44.&&S!=3){
 int m=int(mod(floor(b/2.),8.));
 float tone=float[8](53.,57.,60.,62.,60.,57.,55.,52.)[m];
 float v=fract(b/2.);
 answer=ld(tone,v)*sin(v*3.14159)*(.082+.035*cos(t*1.57));
}
// Felt mallets pick up fragments between the long lead notes.
vec2 keys=vec2(0.);
for(int j2=0;j2<3;j2++){
 float m=floor(b)-float(j2),v=(b-m)*.5;
 float key=float[16](62.,0.,0.,69.,65.,0.,62.,0.,58.,0.,65.,0.,0.,60.,62.,0.)[int(mod(m,16.))];
 if(m>=80.&&m<96.)key+=5.;
 if(m>=96.&&m<128.)key=mod(m,8.)==3.?53.+mod(floor(m/8.),2.):0.;
 if(m>=176.)key=float[8](50.,57.,64.,65.,69.,74.,0.,0.)[int(mod(m,8.))];
 if(key>20.&&m>=0.&&m<184.){
  float ph=P*f(key)*v;
  keys+=(sin(ph+.55*exp(-v*15.)*sin(ph*2.))+exp(-v*7.)*(.44*sin(2.003*ph)+.23*sin(3.015*ph)))*exp(-v*3.4)*min(1.,v*200.)*min(1.,(1.5-v)*8.)*(1.+.33*sin(vec2(1.,-1.)*m*4.))*(m>=160.?.21:.086);
 }
}
// Stereo bowed ensemble. The middle pairs the pedal with a minor ninth.
vec2 strings=vec2(0.);
for(int j3=0;j3<3;j3++){
 float m=float(j3);
 float note=r+(j3==0?0.:j3==1?7.:12.+q);
 if(S==3)note=j3==0?38.:j3==1?51.:57.+mod(c,2.);
 float ph=P*f(note)*tc+.28*sin(30.*t+m*2.)*smoothstep(0.,1.,tc);
 vec2 pair=ph*vec2(.997,1.003)+vec2(m,-m);
 for(float part=1.;part<8.;part++)
  strings+=sin(pair*part+.23*sin(pair*2.))/(part*sqrt(part));
}
strings*=pe*(.48+.52*sin(min(1.,tc*.25)*3.14159))*(.022+.032*smoothstep(8.,16.,B)+.024*step(32.,B));
vec2 W=vec2(1.-pn,1.+pn),
d=strings+keys+answer*vec2(.8,1.2)+pd*.067*G[S]*pe*du*g0+bs*.116+ap*.042*W+tick*.011+bl*.04*vec2(.82,1.18)+kk*.128+hh*.022+sn*.085+cr*.1+rs*.013+L*.162*vec2(1.+sw,1.-sw),
w=strings.yx*.88+keys.yx*.76+answer*.65+pd*.05*G[S]*pe*g0+ap*.06*W.yx+bl*.08+L*.1+tick*.06+sn*.12+cr*.05;
O=vec4(tanh(d*F*1.36),w*F*F);
}
