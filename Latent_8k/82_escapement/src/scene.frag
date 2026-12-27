precision highp float;
uniform vec4 R[8];
uniform sampler2D A;
const vec3 L1=vec3(.38,.82,-.42),L2=vec3(.78,.34,.52);

vec3 rotY(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(c*p.x-s*p.z,p.y,s*p.x+c*p.z);}
vec4 shProj(vec3 wp){
 return vec4(dot(wp,vec3(-.74,0,-.67))/22.5,dot(wp,vec3(-.55,.57,.61))/22.5,-dot(wp,L1)/26.,1.);
}

#ifdef VERTEX
layout(location=0)in vec4 a0;
layout(location=1)in vec4 a1;
out vec3 vW,vN,vL;
flat out int vMat;
out float vAo,vZ;

void main(){
 int mode=int(R[0].w+.5);
 if(mode==2){gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0,1);return;}
 vec3 p=a0.xyz,n=a1.xyz,lp=p;
 int pt=int(a0.w+.5);
 vMat=int(floor(a1.w));
 float sub=fract(a1.w);
 if(pt==1){
  p=rotY(p,R[6].x).yxz+vec3(18.8,1.8,2.28);n=rotY(n,R[6].x).yxz;
 }else if(pt>1){
  vec2 pv[10]=vec2[](vec2(9.78,2.28),vec2(5.4,-4.8),vec2(11.55,-3.65),vec2(5.4,-4.8),vec2(0),vec2(3.4,4.9),vec2(-1.6,7.6),vec2(-6.3,5.4),vec2(-6.3,1.4),vec2(-6.3,-4.6));
  float ag[10]=float[](R[5].z,R[5].y,R[5].w,R[5].x,R[4].w,R[4].z,R[4].y,R[4].x,R[3].w,R[3].z);
  int k=pt==12?9:pt-2;float ang=ag[k];
  if(pt==12){float u=sub;p.xz*=1.+.042*ang*sin(3.1416*u);ang*=(1.-u)*(1.-u*.35);sub=.95;}
  p=rotY(p,ang)+vec3(pv[k].x,0,pv[k].y);n=rotY(n,ang);
 }
 if(mode==1){gl_Position=shProj(p);return;}
 vec3 eye=R[1].xyz,f=normalize(R[2].xyz-eye),r=normalize(cross(f,vec3(0,1,0))),d=p-eye;
 float z=dot(d,f),tf=tan(R[1].w*.5);
 gl_Position=vec4(dot(d,r)/(tf*R[6].y/R[6].z),dot(d,cross(r,f))/tf,z*1.001-.2,z);
 vW=p;vN=normalize(n);vL=lp;vAo=sub;vZ=z;
}
#else
in vec3 vW,vN,vL;
flat in int vMat;
in float vAo,vZ;
out vec4 O;

float ign(vec2 p){return fract(52.98*fract(dot(p,vec2(.0671,.0058))));}
float h1(float x){return fract(sin(x*78.2)*4375.);}
float n1(float x){float i=floor(x),f=fract(x);return mix(h1(i),h1(i+1.),f*f*(3.-2.*f))-.5;}
float br(float x,float fw){return (n1(x)*.65+n1(x*2.7+5.)*.35)/(1.+fw*28.);}
vec2 vd(int i,float n,float a){float f=float(i)+.5,t=a+f*2.4;return vec2(cos(t),sin(t))*sqrt(f/n);}
float coc(float z){return clamp(abs(z-R[2].w)/max(z,2.)*R[3].x*R[6].z*.055,0.,R[6].z*.022);}

vec3 envLight(vec3 d,float lp){
 float ld=dot(d,L2);vec3 cw=vec3(.92,.96,1.08)*(1.-.45*lp);
 float fl=smoothstep(.08,.28,abs(d.x*.8+d.z*.6-.15))*smoothstep(.05,.2,abs(d.x*.6-d.z*.8+.3));
 float gr=mix(.16,1.05,smoothstep(-.5,.6,d.x*.8-d.z*.6));
 float sd=smoothstep(-.1,.1,d.y)*smoothstep(.35,.1,d.y)*smoothstep(.12,.38,abs(d.x+.1));
 return vec3(.012)
  +cw*(.22*smoothstep(.1,.85,d.y)*fl*gr
  +1.1*smoothstep(.74,.86,dot(d,vec3(-.4,.85,.35)))*fl
  +.62*smoothstep(.78,.94,dot(d,vec3(.7,.4,.6)))+.38*sd)
  +lp*(vec3(1.55,.72,.22)*smoothstep(.86,.97,ld)+vec3(.35,.15,.04)*pow(max(ld,0.),7.))
  +mix(vec3(.02,.024,.03),vec3(.05,.03,.015),lp)*smoothstep(.1,-.5,d.y);
}

vec3 anisoGGX(vec3 N,vec3 T,vec3 B,vec3 V,vec3 L,float ax,float ay,vec3 F0){
 float NoV=max(dot(N,V),.001),NoL=max(dot(N,L),0.);if(NoL<=0.)return vec3(0);
 vec3 H=normalize(V+L),v=vec3(ay*dot(H,T),ax*dot(H,B),ax*ay*max(dot(N,H),.001));
 float a2=ax*ay,w2=a2/max(dot(v,v),1e-6);
 float G=.5/max(NoL*length(vec3(ax*dot(V,T),ay*dot(V,B),NoV))+NoV*length(vec3(ax*dot(L,T),ay*dot(L,B),NoL)),1e-4);
 return (a2*w2*w2/3.1416)*G*(F0+(1.-F0)*pow(1.-max(dot(V,H),0.),5.))*NoL;
}

float sSh(vec3 wp,vec3 N){
 vec4 sp=shProj(wp+N*.03);if(max(abs(sp.x),abs(sp.y))>1.)return 1.;
 vec3 uvw=sp.xyz*.5+.5;float s=0.,a=ign(gl_FragCoord.xy)*6.283;
 for(int i=0;i<12;i++)s+=texture(B,vec3(uvw.xy+vd(i,12.,a)*3.6/4096.,uvw.z-.0006));
 return s/12.;
}

void main(){
 int mode=int(R[0].w+.5);if(mode==1)return;
 if(mode==2){
  vec2 res=R[6].yz,uv=gl_FragCoord.xy/res;vec4 ctr=texture(A,uv);
  float cC=coc(ctr.a);vec3 acc=ctr.rgb;
  if(cC>.4){
   acc=vec3(0);float wS=0.,a0=ign(gl_FragCoord.xy)*6.283,ld=clamp(log2(cC*.18),0.,1.5);
   for(int i=0;i<48;i++){
    vec2 o=vd(i,48.,a0)*cC,su=clamp(uv+o/res,vec2(.001),vec2(.999));
    float sz=textureLod(A,su,0.).a,sC=coc(sz);
    vec3 sr=textureLod(A,su,ld*step(abs(sz-ctr.a),.7)).rgb;
    float kw=(abs(sz-ctr.a)<.15?1.:smoothstep(0.,1.,sC/max(sz<ctr.a?length(o):cC,1.)))/(1.+.22*max(sr.r,max(sr.g,sr.b)));
    acc+=sr*kw;wS+=kw;
   }
   acc=mix(ctr.rgb,acc/max(wS,1e-4),smoothstep(.4,1.4,cC));
  }
  acc+=max(textureLod(A,uv,4.).rgb-1.35,0.)*.1;
  vec2 q=uv*2.-1.;acc*=(1.-.18*dot(q,q))*.84;
  acc=(acc*(2.51*acc+.03))/(acc*(2.43*acc+.59)+.14);
  O=vec4(pow(clamp(acc,0.,1.),vec3(.45))+(ign(gl_FragCoord.xy)-ign(gl_FragCoord.xy+17.3))/255.,1.);
  return;
 }

 vec3 N=normalize(vN),V=normalize(R[1].xyz-vW);if(dot(N,V)<0.)N=-N;
 float ao=clamp(vAo,.06,1.)*(vMat==9?1.:mix(.42,1.,smoothstep(-.2,3.6,vW.y))),lp=R[3].y,fw=length(fwidth(vW.xz)),NoV=max(dot(N,V),.001);
 vec3 T=normalize(cross(abs(N.y)<.92?vec3(0,1,0):vec3(1,0,0),N)),Bt=cross(N,T);
 vec3 alb=vec3(0),F0=vec3(.76);float met=1.,ax=.07+fw*.08,ay=.38+fw*.08;
 vec2 rad=vMat==8?vW.xz:vL.xz;
 bool sp=vMat==5&&abs(N.y)<.5;

 if(vMat==0){
  F0=vec3(.75,.73,.7);
  float sx=vW.x*.84+vW.z*.54,sz=-vW.x*.54+vW.z*.84,band=fract(sx/2.3)-.5,ang=.22+band*.85;
  T=cos(ang)*T+sin(ang)*Bt;
  F0*=(1.+br((sz+band*band*1.8)*30.,fw)*.16)*(1.-.3*smoothstep(.48,.5,abs(band)))*mix(.86,1.08,smoothstep(-.48,.48,band));
 }else if(vMat==2){
  F0=vec3(.72,.7,.67);
  vec2 gr=vW.xz/1.25,id=floor(gr),fr=fract(gr)-.5,bD=fr;float bR=1.;
  for(int k=0;k<9;k++){
   vec2 o=vec2(k%3-1,k/3-1),d=fr-(o+vec2(mod(id.y+o.y,2.)*.5-.25,0.));
   float r=length(d);if(r<.72){bR=r;bD=d;}
  }
  T=normalize(vec3(-bD.y,0,bD.x+1e-4));
  F0*=(1.+br(bR*32.,fw)*.16)*mix(.76,1.06,smoothstep(.72,.58,bR));
 }else if(vMat==3){
  F0=vec3(.74,.75,.78);float phi=atan(rad.y,rad.x)+length(rad)*.06;
  T=vec3(cos(phi),0,sin(phi));F0*=1.+br(phi*52.,fw)*.26;
 }else if(vMat==4||vMat==8){
  bool vw=vMat==8&&abs(N.y)<.5;
  F0=(vMat==4?vec3(.82,.54,.14):vec3(.74,.75,.78))*(1.+br(vw?vW.y*52.:length(rad)*38.,fw)*.18);
  T=normalize(vec3(-rad.y,0,rad.x+1e-4));ax=(vMat==4?.05:vw?.18:.11)+fw*.08;ay=.32+fw*.08;
 }else if(vMat==6||vMat==9){
  met=0.;F0=vMat==6?vec3(.08):vec3(.03);
  alb=vMat==6?vec3(.14,0.,.04):vec3(.014);
  ax=ay=vMat==6?.02:.45;
 }else{
  F0=vMat==1?vec3(.86,.86,.88):vMat==7?vec3(.88,.64,.22):sp?vec3(.32,.56,1.):vec3(.04,.1,.52);
  ax=ay=(vMat==1?.03:sp?.05:.045)+fw*.04;if(sp)ao=1.;
 }
 Bt=cross(N,T);

 float sh=sSh(vW,N);
 vec3 col=vec3(0),R0=reflect(-V,N);
 for(int li=0;li<2;li++){
  vec3 L=li==0?L1:L2,cL=li==0?vec3(.85,.9,1.)*(1.-.38*lp):vec3(1.15,.56,.16)*lp;
  float s=li==0?sh:mix(.22,1.,sh),nd=max(dot(N,L),0.);
  col+=((1.-met)*alb/3.1416*nd+anisoGGX(N,T,Bt,V,L,ax,ay,F0))*cL*s;
  if(vMat==6)col+=vec3(.98,.02,.26)*(.45+1.6*(1.-abs(N.y)))*(nd*nd*.65+pow(max(dot(R0,L),0.),10.)*.9)*(li==0?1.:lp)*mix(.2,1.,sh)*ao;
 }
 float anis=clamp(ay-ax,0.,.5),shEnv=mix(sp?.78:.38,1.,sh);
 vec3 Fenv=F0+(1.-F0)*pow(1.-NoV,5.)*max(1.-ay,0.),env=vec3(0);
 for(int k=-1;k<=1;k++)env+=envLight(reflect(-V,normalize(N+Bt*anis*.65*float(k))),lp)*(k==0?.4:.3);
 env*=mix(1.,.5,clamp(sqrt(ax*ay)*1.2,0.,1.));
 col+=Fenv*env*ao*shEnv+(1.-met)*alb*envLight(N,lp)*.22*ao*shEnv;
 if(vMat==9)col*=smoothstep(12.,22.,length(vW.xz))*smoothstep(120.,26.,length(vW.xz));
 O=vec4(max(col,vec3(0.)),vZ);
}
#endif
