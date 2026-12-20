#version 300 es
precision highp float;precision highp int;
uniform vec4 R; out vec4 O;
float t,bar,beat,dune,arch,curt,wave,drums,loom,fde;
vec3 sun,zen,hor; // sun dir, sky zenith, horizon
vec2 shXZ; float shY,yb1,yb2,yb3,sheetAmp,ys,ybk;
// camera shots: startBar, eye, target, fov
const float V[]=float[](
 0.,  0.,9.,26.,   0.,0.,0.,   1.15,
 8., 14.,6.,18.,   0.,2.,0.,   1.2,
11.,  0.,4.,28.,   0.,2.,-12., 1.25,
16., -26.,3.5,0.,  0.,3.,0.,   1.2,
20.,  -6.,3.,0.,  16.,3.,0.,   1.2,
24.,  2.,1.6,6.,   0.,0.,0.,   1.3,
28.,  6.,2.,-4.,   0.,0.,2.,   1.3,
32., 14.,4.,10.,   0.,2.,0.,   1.2,
36., 10.,3.,-12.,  0.,2.,4.,   1.2,
38., 1.,1.3,3.,   0.,.6,0.,   1.05,
40.,  0.,14.,24.,  0.,0.,0.,   1.1,
42., 0.,22.,2.,   0.,0.,0.,   1.0,
44.,  0.,4.,15.,   0.,2.,-4.,  1.2);
float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);
 return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+7.3;a*=.5;}return s;}
float H(vec2 p){
 float h=.05*sin(p.x*9.)*sin(p.y*9.);
 h+=dune*((fb(p*.07+vec2(0.,t*.05))-.5)*4.+(fb(p*.25)-.5)*1.6);
 h+=arch*2.8*exp(-pow(sin(p.y*.45+t*.05),2.)*6.);
 h+=curt*(p.x*.18+1.1*sin(p.y*1.1-t*2.2)+.5*sin(p.x*.8+t*1.4));
 h+=wave*.4*sin(p.x*.5+t*1.2)*sin(p.y*.42-t);
 return h*fde+.05*sin(p.x*9.)*sin(p.y*9.)*(1.-fde);
}
float sheetF(vec2 q){float env=sin(3.14159*clamp((q.y-1.)/6.2,0.,1.));
 return 2.+env*1.*sin(q.x*.65+t*1.2)*sin(q.y*.95-t*1.7)*sheetAmp;}
vec2 shuttlePos(){float z=mod(beat*2.,48.)-24.,x=4.*sin(beat*.3);return vec2(x,z);}
vec2 map(vec3 p){
 float d=p.y-H(p.xz),id=0.;
 if(sheetAmp>.001){vec2 sq=clamp(p.xy,vec2(-8.,1.),vec2(8.,7.2));
  float ds=max(length(p.xy-sq),abs(p.z-sheetF(sq))-.08)*.9;
  if(ds<d){d=ds;id=4.;}}
 // shuttle: capsule along z, glowing tip
 shXZ=shuttlePos(); shY=H(shXZ)+.9+.35*sin(3.14159*fract(beat/24.));
 vec3 a=vec3(shXZ.x,shY,shXZ.y-.8),b=vec3(shXZ.x,shY,shXZ.y+.8);
 vec3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);
 float ds=length(pa-ba*h)-.26;
 if(ds<d){d=ds;id=1.;}
 float tip=length(p-b)-.4; if(tip<d){d=tip;id=1.;}
 // warp frame: two posts + top beam
 float post=min(length(p.xz-vec2(-8.,2.))-.35,length(p.xz-vec2(8.,2.))-.35);
 post=max(post,abs(p.y-3.5)-3.5);
 vec3 q=abs(p-vec3(0.,7.2,2.))-vec3(8.,.3,.4);
 float beam=length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);
 vec3 q2=abs(p-vec3(0.,.6,2.))-vec3(8.,.25,.35);
 float str=length(max(q2,0.))+min(max(q2.x,max(q2.y,q2.z)),0.);
 float df=min(min(post,beam),str); if(df<d){d=df;id=2.;}
 // yarn balls resting on the cloth
 float yb=min(length(p-vec3(-6.,yb1,-6.))-1.,min(length(p-vec3(7.,yb2,9.))-.75,length(p-vec3(-11.,yb3,16.))-1.15));
 if(yb<d){d=yb;id=3.;}
 float prop=min(max(length(p.xz-vec2(-5.5,7.))-.5,abs(p.y-(ys+.4))-.4),
  max(length(p.xz-vec2(6.5,-8.))-1.1+.44*(p.y-ybk),abs(p.y-(ybk+.4))-.4));
 if(prop<d){d=prop;id=5.;}
 return vec2(d,id);
}
vec3 norm(vec3 p,float e){
 vec3 o=vec3(.5773),n=vec3(0);
 n+=o*vec3(1.,1.,1.)*(map(p+o*e).x-map(p-o*e).x);
 n+=o*vec3(-1.,1.,-1.)*(map(p+vec3(-o.x,o.y,-o.z)*e).x-map(p-vec3(-o.x,o.y,-o.z)*e).x);
 n+=o*vec3(1.,-1.,-1.)*(map(p+vec3(o.x,-o.y,-o.z)*e).x-map(p-vec3(o.x,-o.y,-o.z)*e).x);
 n+=o*vec3(-1.,-1.,1.)*(map(p+vec3(-o.x,-o.y,o.x)*e).x-map(p-vec3(-o.x,-o.y,o.x)*e).x);
 return normalize(n);
}
const vec3 PAL[]=vec3[](vec3(.10,.16,.42),vec3(.78,.23,.16),vec3(.88,.63,.18),vec3(.93,.87,.72),vec3(.16,.62,.58),vec3(.45,.20,.38));
void main(){
 t=R.z; bar=t/1.875; beat=t*2.1333333;
 dune=smoothstep(8.,12.,bar)*(1.-smoothstep(31.,35.,bar));
 arch=smoothstep(16.,18.,bar)*(1.-smoothstep(23.,25.,bar));
 curt=smoothstep(32.,34.,bar)*(1.-smoothstep(42.,44.,bar));
 wave=.35+.65*smoothstep(8.,12.,bar);
 drums=smoothstep(8.,9.,bar)*(1.-smoothstep(40.,41.,bar));
 loom=smoothstep(32.,34.,bar);
 fde=1.-smoothstep(46.,48.,bar);
 sheetAmp=smoothstep(32.,35.,bar)*(1.-smoothstep(44.,46.,bar));
 // five moods: fde / dunes / macro dusk / loom lantern / fde again
 float m1=smoothstep(8.,12.,bar),m2=smoothstep(24.,27.,bar),m3=smoothstep(32.,35.,bar),m4=smoothstep(44.,47.,bar);
 sun=mix(vec3(.55,.35,.7),vec3(-.4,.55,.55),m1);
 sun=mix(sun,vec3(-.5,.25,.8),m2);
 sun=mix(sun,vec3(.4,.45,.75),m3);
 sun=mix(sun,vec3(.55,.35,.7),m4); sun=normalize(sun);
 zen=mix(vec3(.03,.05,.18),vec3(.12,.22,.45),m1);
 zen=mix(zen,vec3(.02,.02,.08),m2);
 zen=mix(zen,vec3(.08,.05,.16),m3);
 zen=mix(zen,vec3(.03,.05,.18),m4);
 hor=mix(vec3(.35,.18,.09),vec3(.50,.32,.16),m1);
 hor=mix(hor,vec3(.15,.10,.17),m2);
 hor=mix(hor,vec3(.40,.20,.10),m3);
 hor=mix(hor,vec3(.35,.18,.09),m4);
 // camera
 int n=0; while(n<11&&V[(n+1)*8]<bar)n++;
 int q=min(n+1,11);
 float x=(bar-V[n*8])/max(.001,V[q*8]-V[n*8]); x=smoothstep(0.,1.,clamp(x,0.,1.));
 vec3 eye=mix(vec3(V[n*8+1],V[n*8+2],V[n*8+3]),vec3(V[q*8+1],V[q*8+2],V[q*8+3]),x);
 vec3 tgt=mix(vec3(V[n*8+4],V[n*8+5],V[n*8+6]),vec3(V[q*8+4],V[q*8+5],V[q*8+6]),x);
 eye.y+=.06*drums*exp(-fract(beat)*6.)+.12*sin(t*.5);
 eye+=vec3(.015*sin(t*13.7),.012*sin(t*9.3),.015*sin(t*11.1));
 vec3 fw=normalize(tgt-eye),rt=normalize(cross(fw,vec3(0.,1.,0.))),up=cross(rt,fw);
 vec2 uv=(gl_FragCoord.xy-.5*R.xy)/R.y;
 float ca=cos(.025*sin(beat*1.57)),sa=sin(.025*sin(beat*1.57)); uv=mat2(ca,-sa,sa,ca)*uv;
 vec3 rd=normalize(uv.x*rt+uv.y*up+tan((V[n*8+7]+.05*drums*exp(-fract(beat)*5.))*.5)*fw);
 yb1=H(vec2(-6.,-6.))+1.; yb2=H(vec2(7.,9.))+.75; yb3=H(vec2(-11.,16.))+1.15;
 ys=H(vec2(-5.5,7.)); ybk=H(vec2(6.5,-8.));
 vec3 ro=eye; float dist=.05,j=.5773,hit=-1.; vec3 p=ro;
 for(int i=0;i<110;i++){
  p=ro+rd*dist; vec2 m=map(p);
  if(m.x<.002+dist*.0004){hit=m.y;break;}
  dist+=clamp(m.x*.7,.04,.5);
  if(dist>90.)break;
 }
 vec3 col;
 if(hit<0.){
  col=mix(hor,zen,clamp(rd.y*1.5+.25,0.,1.));
  col+=vec3(1.,.6,.3)*exp(-abs(rd.y)*7.)*.25;
  float sd=dot(rd,sun);
  col+=vec3(1.,.8,.5)*smoothstep(.9995,.99995,sd)*6.+vec3(1.,.65,.35)*exp(-max(0.,sd)*28.)*.5;
  if(rd.y>.03){vec2 cf=rd.xz/rd.y*.8+vec2(t*.012,0.);col=mix(col,mix(hor,vec3(1.),.55),smoothstep(.55,.78,fb(cf))*.4*(1.-m2)*clamp(rd.y*3.,0.,1.));}
  vec3 moon=normalize(vec3(-.5,.35,.6)); float md=dot(rd,moon);
  col+=vec3(.85,.9,1.)*smoothstep(.9997,.99995,md)*3.*m2+vec3(.7,.8,1.)*exp(-max(0.,md)*18.)*.12*m2;
  if(m2>.5&&rd.y>.05){vec2 g=floor(rd.xz/max(.02,rd.y)*40.);col+=vec3(.8)*step(.997,hs(g))*m2*rd.y*(.7+.3*sin(t*3.+hs(g)*20.));}
 if(rd.y<.14&&rd.y>0.){float mm=fb(vec2(rd.x/max(.02,rd.y)*1.3,4.7));col=mix(col,hor*.4,smoothstep(.5,.72,mm)*(.14-rd.y)/.14);}
 }else{
  float e=.02+dist*.0015; vec3 nn=norm(p,e);
  float shd=1.;
  if(hit==0.||hit==4.){vec3 sp=p+nn*.06;float sd=.15,sm=1.;
   for(int i=0;i<32;i++){vec3 q=sp+sun*sd;float d=map(q).x;if(d<.008){sm=0.;break;}sm=min(sm,d/(sd*4.)+.1);sd+=d*.7;if(sd>30.)break;}
   shd=clamp(sm,0.,1.);}
  vec3 amb=zen*.15+.04;
  if(hit==0.){
   // plain weave: warp over weft alternately, kilim thread colours
   vec2 cell=floor(p.xz/.7),phv=vec2(fract(p.x/.7),fract(p.z/.7));
   bool over=mod(cell.x+cell.y,2.)<.5;
   float prof=sin(3.14159*(over?phv.x:phv.y));
   nn=normalize(nn+vec3(cos(3.14159*phv.x)*.22*(over?1.:0.),0.,cos(3.14159*phv.y)*.22*(over?0.:1.)));
   vec3 base=PAL[int(mod(hs(cell)*6.,6.))]*(.35+.45*prof);
   base*=.92+.16*vn(p.xz*22.);
   float r=max(abs(p.x),abs(p.z));
   base*=1.-.35*smoothstep(18.5,26.,r);
   base=mix(base,vec3(.6,.12,.1)*(.55+.45*sin(r*4.)),smoothstep(17.,18.,r)*.85);
   base*=1.-.3*max(exp(-length(p.xz-vec2(-6.,-6.))*1.3),max(exp(-length(p.xz-vec2(7.,9.))*1.7),exp(-length(p.xz-vec2(-11.,16.))*1.1)));
   base*=1.-.16*smoothstep(.5,.8,fb(p.xz*.05+vec2(t*.01,0.)))*(1.-m2);
   float pulse=exp(-pow(fract(p.x*.125-beat*.25)-.5,2.)*6.)*drums;
   base+=vec3(1.,.65,.3)*pulse*.4;
   float gl=exp(-length(p.xz-shXZ)*.9)*.9;
   for(int k=0;k<3;k++){vec2 g=vec2(4.*sin((beat-.5-float(k)*.5)*.3),mod((beat-.5-float(k)*.5)*2.,48.)-24.);gl+=exp(-length(p.xz-g)*1.4)*.35;}
   base+=vec3(1.,.7,.3)*gl;
   float dif=max(dot(nn,sun),0.)*shd,spc=pow(max(dot(reflect(-rd,nn),sun),0.),60.)*(.4+.6*prof);
   col=base*(amb+dif*1.2*vec3(1.,.85,.65))+vec3(1.,.8,.55)*spc*1.3;
   col+=vec3(.9,.8,.6)*pow(1.-max(dot(nn,rd),0.),3.)*.18*(.4+.6*prof);
   col=mix(col,vec3(.16,.11,.08),.25*loom*(1.-prof)); // warp threads darken in the loom room
  }else if(hit==4.){
   vec2 cell=floor(p.xy/.7),phv=vec2(fract(p.x/.7),fract(p.y/.7));
   bool over=mod(cell.x+cell.y,2.)<.5;
   float prof=sin(3.14159*(over?phv.x:phv.y));
   nn=normalize(nn+vec3(cos(3.14159*phv.x)*.22*(over?1.:0.),cos(3.14159*phv.y)*.22*(over?0.:1.),0.));
   vec3 base=PAL[int(mod(hs(cell)*6.,6.))]*(.3+.55*prof);
   base*=.92+.16*vn(p.xy*22.);
   float dif=max(dot(nn,sun),0.)*shd;
   col=base*(amb+dif*1.2*vec3(1.,.85,.65))+vec3(1.,.8,.55)*pow(max(dot(reflect(-rd,nn),sun),0.),50.)*.5;
   col+=vec3(.9,.8,.6)*pow(1.-max(dot(nn,rd),0.),3.)*.15;
   col=mix(col,vec3(.16,.11,.08),.2*loom*(1.-prof));
  }else if(hit==1.){
   col=vec3(1.,.62,.18)*(amb*2.+max(dot(nn,sun),0.)*1.2+.35)+vec3(1.,.8,.4)*pow(max(dot(reflect(-rd,nn),sun),0.),40.)*2.;
   col+=vec3(1.,.8,.45)*exp(-max(shXZ.y+.8-p.z,0.)*1.2)*1.2;
  }else if(hit==2.){
   col=vec3(.22,.15,.10)*(amb*1.5+max(dot(nn,sun),0.))*(.92+.16*sin(p.y*20.+p.x*6.));
   col+=vec3(.95,.85,.6)*step(abs(fract(p.x)-.5),.03)*step(abs(p.y-7.2),.3)*.3;
  }else if(hit==5.){
   col=vec3(.55,.35,.2)*(amb*1.5+max(dot(nn,sun),0.)*shd+.1)*(.9+.2*vn(p.xz*20.+p.y*10.));
  }else{
   float yn=.5+.5*sin((p.x+p.z)*9.+p.y*17.+vn(p.xz*7.+p.y*.37)*4.);
   vec3 yc=mix(PAL[2],PAL[4],step(.5,fract(p.x*1.1+p.y*2.3+p.z*1.1+vn(p.xz*3.+p.y*.53)*.6)));
   col=yc*(amb*1.5+max(dot(nn,sun),0.)*1.1+.15)*(.55+.5*yn)*(.9+.2*vn(p.xz*18.+p.y*2.))+vec3(1.,.8,.5)*pow(max(dot(reflect(-rd,nn),sun),0.),30.)*.5;
  }
  col=mix(col,hor,1.-exp(-dist*.016));
 }
 float luma=dot(col,vec3(.3,.59,.11));
 O=vec4(col*1.2,clamp(luma*1.8-.5,0.,1.));
}
