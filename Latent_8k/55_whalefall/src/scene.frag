#version 300 es
precision highp float;
uniform vec4 R;
uniform highp sampler3D A;
out vec4 O;
float t,bar,T;
int S;
mat3 WM;
vec3 WO,sunD,SD,shCol;
float wOn,shaftG,snowG,bloomG,sedG,kd,fall,wDim;
const float YS=28.,pi=3.141593;
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
mat3 rx(float a){float c=cos(a),s=sin(a);return mat3(1,0,0,0,c,s,0,-s,c);}
mat3 ry(float a){float c=cos(a),s=sin(a);return mat3(c,0,-s,0,1,0,s,0,c);}
mat3 rz(float a){float c=cos(a),s=sin(a);return mat3(c,s,0,-s,c,0,0,0,1);}
float nz(vec3 p){return textureLod(A,p/128.,0.).r;}
float smin(float a,float b,float k){float h=sat(.5+.5*(b-a)/k);return mix(b,a,h)-k*h*(1.-h);}
float ell(vec3 p,vec3 r){return (length(p/r)-1.)*min(r.x,min(r.y,r.z));}
float cap(vec3 p,vec3 a,vec3 b,float r0,float r1){vec3 d=b-a;float h=sat(dot(p-a,d)/dot(d,d));return length(p-a-d*h)-mix(r0,r1,h);}
float whale(vec3 p){
 float d=ell(p-vec3(0,.12,.4),vec3(1.58,1.4,4.35));
 d=smin(d,ell(p-vec3(0,0,3.5),vec3(1.3,1.08,2.75)),.95);
 d=smin(d,cap(p,vec3(0,.12,-2.6),vec3(0,.06,-7.15),1.,.2),1.05);
 vec3 q=p-vec3(0,0,-7.);
 q.xz=rot(.42)*q.xz;
 d=smin(d,ell(vec3(abs(q.x)-1.32,q.y,q.z),vec3(1.5,.2,.95)),.55);
 q=vec3(abs(p.x),p.y,p.z)-vec3(1.2,-.42,2.1);
 q.xz=rot(.72)*q.xz;
 q.yz=rot(-.3)*q.yz;
 d=smin(d,ell(q,vec3(2.45,.14,.52)),.5);
 return d;
}
float spX(float z){return .95*sin(z*.3+.6);}
float spY(float z){return .62+.19*cos(z*.28+.3);}
float skel(vec3 p){
 float z=p.z,xs=spX(z),ys=spY(z);
 vec3 q=vec3(p.x-xs,p.y-ys,z-.6*round(z/.6));
 float v=max(ell(q,vec3(.32,.27,.21)),max(-7.4-z,z-4.2)),r=8.;
 for(int i=0;i<11;i++){
  float f=float(i),zi=-5.3+f*.76+.13*sin(f*1.9),xc=spX(zi),yc=spY(zi);
  float sc=pow(sin(pi*(f+.5)/11.),.62),a=.9+1.75*sc,H=(.85+2.3*sc)*(i==4 ? .52 : i==8 ? .72 : 1.);
  vec2 w=vec2((abs(p.x-xc-.09*(p.y-yc))-a)/a,(p.y-yc)/H);
  float gr=length(vec2(w.x/a,w.y/H)),L=length(w);
  r=min(r,length(vec2(abs(L-1.)*L/max(gr,1e-3)*.86,z-zi))-(.115+.03*sin(f*2.3+1.))*mix(1.35,.75,sat((p.y-yc)/H)));
 }
 float sx=spX(6.);
 float c=ell(p-vec3(sx+.1,1.22,5.95),vec3(1.05,.92,2.05));
 c=smin(c,ell(p-vec3(sx+.15,.95,7.9),vec3(.5,.32,1.75)),.55);
 c=max(c,-(length(vec3(abs(p.x)-sx-1.,p.y-1.42,p.z-6.45))-.34));
 vec3 m=vec3(abs(p.x-sx),p.y,p.z);
 c=min(c,cap(m,vec3(.82,.98,5.55),vec3(.72,.62,6.9),.16,.13));
 c=min(c,cap(m,vec3(.72,.62,6.9),vec3(.3,.52,8.9),.13,.075));
 return min(min(v,r),c);
}
vec3 wl(vec3 v){return vec3(dot(WM[0],v),dot(WM[1],v),dot(WM[2],v));}
float whaleAt(vec3 p){return whale(WM*(p-WO));}
float map(vec3 p){
 if(S<3)return wOn>0.?whaleAt(p):1e3;
 float d=min(p.y,skel(p));
 if(S==5&&wOn>0.)d=min(d,whaleAt(p));
 return d;
}
void cam(out vec3 ro,out vec3 tg,out float roll,out mat3 wm,out vec3 wo,out float on){
 float ab=bar-6.*float(S),u=ab/6.;
 ro=vec3(0,5,-10);tg=vec3(0,1.5,0);roll=0.;wm=mat3(1);wo=vec3(0);on=0.;
 if(S==0){
  wo=vec3(7.5-15.*u,21.8+.3*sin(u*9.),-1.3+1.3*sin(u*3.1));
  wm=ry(-1.5708+.22*sin(u*5.))*rx(.09*sin(u*4.+1.))*rz(.16*sin(u*7.));on=1.;
  ro=vec3(2.2*sin(u*2.)+wo.x*.35,14.1+.3*sin(u*4.5),-12.8+2.4*u);
  tg=vec3(wo.x*.85,20.5,.2+1.2*sin(u*2.));
  roll=.05*sin(u*3.);
 }else if(S==1){
  wo=vec3(-6.3+1.6*sin(u*3.),21.5-8.4*u,-.8+1.4*sin(u*2.6));
  wm=ry(-1.5708+.28*u)*rx(.18*u)*rz(.2+1.15*u);on=1.;
  float th=-.4+.5*u;
  ro=vec3(wo.x+3.8*sin(th+.2),wo.y+4.6-1.3*u,wo.z-17.+2.6*cos(th+.6));
  tg=wo+vec3(0,.15,0);
  roll=.09*sin(u*4.);
 }else if(S==2){
  float ef=sat(ab/3.),v=sat((ab-3.)/3.);
  ef*=ef;
  vec3 a=vec3(-6.3+1.6*sin(3.),13.1,-.8+1.4*sin(2.6));
  wo=mix(a,vec3(0.,1.22,.6),ef);
  wm=ry(mix(-.72,0.,ef))*rx(mix(.18,-.06,ef))*rz(mix(1.35,3.1416,ef));on=1.;
  ro=mix(vec3(a.x+1.1,a.y+3.3,a.z-15.2),vec3(6.3,5.2,-12.4),ss(0.,1.,ef));
  tg=mix(wo+vec3(0,.2,0),vec3(0,1.5,.4),ss(.55,1.,ef));
  ro=mix(ro,vec3(5.4,3.5,-11.3),ss(0.,1.,v))-vec3(v*.3,v*.7,0.);
  tg=mix(tg,vec3(0,1.25,.4),ss(0.,.55,v));
  roll=.12*sin(ab*2.)*(1.-v);
 }else if(S==3){
  float th=2.45-2.35*u,rad=11.6-1.9*u;
  ro=mix(vec3(rad*sin(th),4.1-1.7*u,.5-rad*cos(th*.92)),vec3(.3,2.15,-9.6),ss(.78,1.,u));
  tg=mix(vec3(0,1.5,.5),vec3(0,1.35,2.5),ss(.72,1.,u));
 }else if(S==4){
  float zz=mix(-11.8,-4.3,u);
  ro=vec3(spX(zz)+1.35+.25*sin(u*4.2+.4),2.08+.28*sin(u*6.)+.2*ss(.4,1.,u),zz);
  tg=vec3(spX(zz+8.)*.45,1.42+.5*ss(.35,1.,u),zz+9.4);
 }else{
  float p=u*u*(3.-2.*u),u2=sat((ab-.5)/5.);
  ro=vec3(mix(0.,2.3*sin(u*4.),ss(0.,.35,u)),mix(1.95,19.,p),mix(-10.,-4.5,u));
  tg=vec3(1.3*sin(u*2.5),ro.y+10.-4.5*(1.-p),ro.z+2.6);
  wo=vec3(7.5-14.*u2,25.2+.25*sin(u2*4.),1.2+1.*sin(u2*3.));
  wm=ry(-1.5708+.2*sin(u2*5.))*rx(.08*sin(u2*3.))*rz(.13*sin(u2*7.));
  on=ss(.7,1.4,ab);
 }
}
vec3 seaCol(vec3 rd,vec3 p){
 float w1=nz(vec3(p.x*.24+t*.09,5.,p.z*.42-t*.06))*2.-1.;
 float m=sat(dot(rd,sunD));
 float v1=abs(nz(vec3(p.x*.5+w1*.35+t*.08,3.,p.z*1.25-t*.16))*2.-1.);
 float ca=pow(sat(1.-v1),3.);
 vec3 sky=vec3(.25,.55,.72)*(.3+.5*ca)+vec3(.7,.9,1.)*.3*sat(m*1.5)+vec3(1.,.96,.85)*(pow(m,300.)*5.5+pow(m,22.)*.55);
 return mix(vec3(.0018,.0055,.011),sky,ss(.625,.7,rd.y+w1*.075));
}
float shadow(vec3 x,vec3 L){
 float sh=1.,h=.07;
 for(int i=0;i<16;i++){
  float d=map(x+L*h);
  sh=min(sh,5.*d/h);
  h+=clamp(d,.07,1.3);
  if(d<.002||h>17.)break;
 }
 return sat(sh);
}
vec3 nrm(vec3 p,float e){
 vec3 n=vec3(0),o;
 for(int i=0;i<4;i++){
  o=vec3(abs(float(i&1)-float(i>>1&1))*2.-1.,float(i>>1&1)*2.-1.,float(i&1)*2.-1.);
  n+=o*map(p+o*e);
 }
 return normalize(n);
}
float ao(vec3 p,vec3 N){
 float a=1.;
 for(int i=1;i<3;i++)a=min(a,clamp(map(p+N*.16*float(i))/(.16*float(i))*.85+.15,0.,1.));
 return a;
}
vec3 shade(vec3 p,vec3 N,vec3 rd){
 float dw=(S<3||S==5)?whaleAt(p):9.;
 if(dw<p.y-.01&&dw<.4){
  vec3 q=wl(p-WO),nl=wl(N);
  vec3 al=mix(vec3(.115,.13,.13),vec3(.025,.04,.06),ss(-.6,.3,q.y+.22*sin(q.z*.8)));
  float up=sat(dot(N,sunD));
  vec3 c=al*(vec3(.04,.075,.095)+vec3(.5,.66,.7)*(up*(.35+.65*wOn)))*wDim;
  return c+vec3(.2,.42,.5)*pow(1.-sat(dot(nl,-wl(rd))),3.5)*ss(-.3,.5,dot(N,sunD)+.35)*wDim*(.25+.75*up);
 }
 if(S<3)return vec3(.19,.17,.145)*(.5+.6*nz(p*2.))*(vec3(.03,.08,.1)+vec3(.34,.44,.47)*sat(sunD.y)*ss(18.,1.,p.y)*.7);
 float ml=ss(24.2,27.5,bar)*(1.-.65*ss(35.,36.6,bar));
 vec3 mc=mix(vec3(.82,.36,.1),vec3(.07,.5,.45),step(.48,nz(p*.9+13.)));
 if(skel(p)<p.y-.002){
  vec3 al=vec3(.8,.76,.64)*(.5+.55*(nz(p*1.7+3.)*.55+nz(p*5.3)*.3));
  float dl=sat(dot(N,SD));
  vec3 c=al*(vec3(.03,.062,.085)+vec3(1.,.92,.78)*dl*(dl>0.?shadow(p+N*.07,SD):0.)*1.7)*ao(p,N);
  return c+vec3(.07,.2,.24)*pow(1.-sat(dot(N,-rd)),3.)*.35;
 }
 vec3 al=vec3(.19,.165,.14)*(.5+.65*nz(p*2.6+5.));
 float mm=ss(.5,.85,nz(vec3(p.x*.3,2.,p.z*.3)+5.))*(.45+.55*nz(p*2.9+9.))*ml*ss(11.,4.,length(p.xz-vec2(0,.5)));
 al=mix(al,mc*.22,mm);
 vec3 c=al*(vec3(.025,.05,.07)+vec3(.95,.84,.66)*SD.y*shadow(p+vec3(0,.06,0),SD)*1.35);
 return c+mc*mm*(1.15+.45*sin(t*1.3+p.x*.7+p.z*.5));
}
vec3 vol(vec3 ro,vec3 rd,float tmax,out float tr){
 float V=min(tmax,30.),dt=V/26.;
 tr=1.;
 vec3 acc=vec3(0);
 for(int i=0;i<26;i++){
  vec3 p=ro+rd*((float(i)+.5)*dt),v=p-vec3(0.,1.6,.5);
  float la=exp(-max(YS-p.y,0.)*fall);
  float shaft=ss(.6,.79,nz(vec3(p.x*.14+t*.01,p.y*.04,p.z*.14-t*.008)));
  shaft=shaft*shaft+(S==3||S==4 ? exp(-pow((p.x-.6)/2.1,2.)-pow((p.z-.6)/1.8,2.))*1.35 : 0.);
  shaft*=la*shaftG;
  float sn=ss(.87,.95,nz(p*27.+vec3(0.,-t*.8,0.)))*snowG;
  float ex=S==2 ? ss(15.,18.,bar) : 0.,sr=5.5+5.5*ss(15.,17.8,bar);
  vec3 dq=(p-vec3(0.,1.3+.6*ex,.6))/vec3(sr,2.2+1.5*ex,sr);
  float sed=exp(-dot(dq,dq)*1.2)*sedG*(.7+.6*nz(p*1.7+t*.22));
  float bp=ss(.9,.97,nz(p*vec3(18.,10.,18.)+vec3(11.,t*.7,0.)))*2.2;
  vec3 bc=mix(vec3(1.,.42,.1),vec3(.1,.85,.78),ss(.4,.6,nz(p*.4+31.)));
  acc+=tr*(shCol*shaft*.15+vec3(.62,.78,.8)*sn*.08+vec3(.27,.3,.32)*sed*.24
          +bc*bp*exp(-dot(v,v)*.018)*bloomG*.62
          +vec3(.016,.05,.072)*(0.25+la*.75)*.07)*dt;
  tr*=exp(-kd*dt);
 }
 tr*=exp(-kd*max(tmax-V,0.));
 return acc;
}
void main(){
 T=abs(R.z);
 bar=T/4.;
 S=min(5,int(bar/6.));
 t=T;
 float ab=bar-6.*float(S),u=ab/6.;
 sunD=normalize(vec3(.22,.77,.42));
 SD=normalize(vec3(.22,.9,.34));
 vec3 ro,tg;
 float roll,on;
 mat3 wm;
 vec3 wo;
 vec2 uv=(gl_FragCoord.xy-.5*R.xy)/R.y;
 cam(ro,tg,roll,wm,wo,on);
 ro+=vec3(sin(t*47.),sin(t*61.),0.)*.11*ss(14.9,15.02,bar)*exp(-max(bar-15.,0.)*3.5);
 WM=wm;WO=wo;wOn=on;
 vec3 f=normalize(tg-ro),rt=normalize(cross(f,vec3(sin(roll),cos(roll),0.))),up=cross(rt,f);
 vec3 rd=normalize(f*1.28+rt*uv.x+up*uv.y);
 const float SG[6]=float[6](1.25,.62,.4,1.15,1.,.45),SN[6]=float[6](.55,.8,.9,.85,.95,.95),
             BG[6]=float[6](0.,0.,0.,.55,1.65,.75),KD[6]=float[6](.03,.042,.05,.048,.044,.044),
             FL[6]=float[6](.012,.021,.03,.045,.045,.045);
 shaftG=SG[S];snowG=SN[S];bloomG=BG[S];kd=KD[S];fall=FL[S];wDim=S==1 ? .82 : S==2 ? .32 : 1.;
 sedG=S==2 ? ss(14.98,15.22,bar)*exp(-max(bar-15.,0.)*.82)*1.05 : 0.;
 shCol=S<3||S==5 ? vec3(.45,.76,.92) : vec3(.36,.66,.78);
 if(S==5){
  shaftG=.45+1.05*u;
  kd=mix(.044,.02,u);
  fall=mix(.045,.012,u);
  bloomG=.75*(1.-.5*u);
 }
 float maxT=S>=3?46.:52.,tt=.25,d=1e4;
 vec3 p=ro;
 for(int i=0;i<84;i++){
  p=ro+rd*tt;
  d=map(p);
  if(d<.0016+.0009*tt)break;
  tt+=max(d*.72,.035);
  if(tt>maxT)break;
 }
 vec3 col;
 float tHit=maxT+4.;
 if(tt<maxT&&d<.0016+.0009*tt){
  col=shade(p,nrm(p,.004+.0012*tt),rd);
  tHit=tt;
 }else{
  bool got=false;
  if(S<3&&rd.y<-.01){
   float tf=-ro.y/rd.y;
   if(tf>0.&&tf<maxT){
    p=ro+rd*tf;
    col=vec3(.19,.17,.145)*(.5+.6*nz(p*2.))*(vec3(.03,.08,.1)+vec3(.34,.44,.47)*sat(sunD.y)*ss(18.,1.,p.y)*.7);
    tHit=tf;got=true;
   }
  }
  if(!got&&rd.y>.005){
   float ts=(YS-ro.y)/rd.y;
   if(ts>0.&&ts<maxT+20.){
    col=seaCol(rd,ro+rd*ts);
    tHit=ts;got=true;
   }
  }
  if(!got)col=vec3(.0018,.0055,.011)+vec3(.006,.023,.036)*exp(-(YS-ro.y)*fall)*sat(rd.y*2.5+.15);
 }
 float tr;
 vec3 ac=vol(ro,rd,min(tHit,maxT),tr);
 col=col*tr+ac;
 O=vec4(col,1.);
}
