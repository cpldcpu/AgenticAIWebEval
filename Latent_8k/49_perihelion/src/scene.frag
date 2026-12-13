#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;

int Z,sh;
float t,shot,u,a,beat,ph,fly,dep,grd,heat,sep,spot,spc,dst,lit,rf,dist,zoom,roll;
vec3 cPos,shPos,mat,cam,fw,rt,rd,col;
const vec3 gold=vec3(.96,.42,.06),fire=vec3(1,.1,.02),bone=vec3(1,.86,.58),cyan=vec3(.1,.74,1),gun=vec3(.032,.038,.052),deep=vec3(.1,.24,.6);

float S(float a,float b,float x){return smoothstep(a,b,x);}
mat2 rot(float x){return mat2(cos(x),sin(x),-sin(x),cos(x));}
float hash(vec2 p){return fract(sin(dot(p,vec2(13,78)))*4e4);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p),e=vec2(1,0);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+e),f.x),mix(hash(i+e.yx),hash(i+1.),f.x),f.y);}
float fbm(vec2 p){float s=0.,w=.5;for(int i=0;i<5+Z;i++){s+=w*noise(p);p=rot(.64)*p*2.;w*=.52;}return s;}
float oct(vec2 p){p=abs(p);return max(max(p.x,p.y),(p.x+p.y)*.71);}

float gran(vec2 p){
 vec2 n=floor(p),f=fract(p);float m=8.;
 for(int k=0;k<9+Z;k++){
  vec2 g=vec2(k%3-1,k/3-1),r=g+.5+.4*sin(hash(n+g)*6.3+t*.85+vec2(0,1.6))-f;
  m=min(m,dot(r,r));
 }
 return sqrt(m);
}

void put(float d,vec3 m,float e,float k){if(d<dst){dst=d;mat=m;lit=e;rf=k;}}
void glw(vec3 p,vec3 c,float g){p-=cam;float f=S(1.,2.8,length(p));p-=rd*clamp(dot(p,rd),0.,dist);col+=c*(g*f)/(.002+dot(p,p));}

vec3 att(vec3 p){
 if(sh>2&&sh<14){p.xy=rot(.18*sin(ph*1.1))*p.xy;p.yz=rot(-.07*cos(ph*.8))*p.yz;}
 return p;
}

float map(vec3 q){
 dst=1.35;
 vec3 p=att(q-cPos);
 float span=mix(.45,2.75,dep)+1.65*grd;
 if(length(p)<span+1.8){
  vec2 a2=abs(p.xy),q2=a2.x<a2.y?a2.yx:a2;
  float r=length(p.xy),oB=oct(a2),rib=step(.38,abs(fract(p.z*2.8)-.5));
  put(max(oB-.36+.05*clamp(p.z,-.8,1.5)+.006*sin(p.x*40.)*sin(p.z*40.),abs(p.z-.18)-1.32),mix(gun,gold,rib),0.,rib*.7+.2);
  put(max(oB-.32-(p.z+1.22)*.48,abs(p.z+1.18)-.16),mix(cyan,bone,.38),1.4+1.8*grd,.85);
  put(length(vec2(r-.27,p.z-1.52))-.06,gun,0.,.5);
  put(max(r-.21,abs(p.z-1.55)-.035),mix(bone,cyan,S(.05,.18,r)),5.+4.*beat,0.);

  for(int w=0;w<2;w++){
   float act=w<1?dep:grd,sp=w<1?span:span*.86;
   if(act<.02)continue;
   vec2 wp=w<1?vec2(a2.x+a2.y,abs(a2.x-a2.y))*.71:q2;
   float uD=clamp((wp.x-.36)/max(sp-.36,.2),0.,1.),zW=(w<1?-.18:-.12)+.36*sin(uD*2.6)*(.25+.75*act)+.12*wp.x;
   put(max(length(vec2(wp.y,p.z-zW+.02))-(w<1?.034-.012*uD:.026),max(.34-wp.x,wp.x-sp-.16)),w<1?mix(gun,gold,step(.32,abs(fract(wp.x*7.)-.5))):gold,w<1?0.:.25*grd,.75);
   float hr=abs(fract(wp.x*4.+abs(fract(wp.y*4.3)-.5)*1.2)-.5),sn=sin(pow(uD,.78)*2.6);
   float hw=(w<1?.14+.48*sn*(.85+.15*grd):.09+.34*sn)*act;
   float ed=max(wp.y-hw,max(.43-wp.x,wp.x-sp)),tm=S(-.05,-.007,ed);
   vec3 wc=w<1?mix(gold*(.45+1.15*hr),mix(cyan*.75,gold,hr),grd*.38*uD):mix(cyan*(.3+.8*hr),gold*(.6+.9*hr),.35+.35*sin(hr*10.));
   put(max(ed,abs(p.z-zW-hr*.08*(1.25-.45*act-.25*grd))-.014)*.82,mix(wc,bone,tm*.58),tm*(w<1?.35+.65*grd:.9),.78);
  }
 }

 if(sep<6.5){
  vec3 s=q-shPos;
  if(sep>0.){s.yz=rot(sep*2.5)*s.yz;s.xz=rot(sep*1.8)*s.xz;}else s=att(s);
  if(length(s)<2.6){
   float oR=oct(s.xy),dsh=s.z+.19*oR*oR,sr=length(s.xy);
   float grv=S(.08,.012,min(abs(fract(oR*3.8)-.5),abs(fract(atan(s.y,s.x)*2.55)-.5)));
   float rH=heat*(S(.5,1.1,oR)+grv*.48*S(.2,1.,oR));
   put(max(oR-1.15,abs(dsh)-.07+grv*.018)*.85,abs(oR-.25)<.035?gold:mix(gun,mix(fire,bone,min(rH*.62,1.)),min(rH,1.)),rH*2.4,.25);
   put(max(sr-.19+.07*(dsh+.12),abs(dsh+.11)-.1),sr<.08?cyan:gold,sr<.08?1.4:0.,.7);
   float arm=sh==10?(1.5+4.2*step(.5,fract(a*2.))):sep>0.?1.8*exp(-sep*1.8):.12;
   put(length(vec3(abs(s.xy)-.5,dsh+.05))-.05,mix(gold,cyan,min(arm*.4,1.)),arm,.5);
  }
 }

 if((sh>3&&sh<8)||(sh>9&&sh<13)){
  vec3 v=q;v.z-=fly;
  float cid=floor(v.z/12.+.5),h=hash(vec2(cid,7.3)),R0=5.8+3.2*h;
  v.z-=cid*12.;v.x-=(h-.5)*3.;v.xy=rot((fract(h*13.7)-.5)*.5)*v.xy;v.y+=3.1;
  if(abs(length(v.xy)-R0)<2.1&&abs(v.z)<2.2&&v.y>-3.8){
   vec2 ar=vec2(length(v.xy)-R0,v.z);
   float ang=atan(v.y,v.x),tw=atan(ar.y,ar.x),fl=sin(tw*3.+ang*11.-ph*4.5);
   vec3 lc=mix(fire,mix(gold,bone,.45+.45*fl),.42+.45*fl);
   if(sh==7||sh>10)lc=mix(lc,cyan,S(.55,.98,sin(tw*3.-ang*7.+t*5.))*.55);
   put(max((length(ar)-(.46+.17*fl+.05*sin(ang*23.+t*3.)))*.68,1.8-length(q-cam)),lc,1.9+1.3*max(fl,0.)+.8*beat,0.);
  }
 }

 if(sh==8||sh==9){
  vec3 v=q;v.z-=fly*.32;
  vec2 id=floor(v.xz/8.+.5);float h=hash(id+19.);
  v.xz-=id*8.+1.2*sin(h*31.+vec2(0,1.6));
  if(length(q.xz)>5.5&&h>.3&&length(v.xz)<1.8){
   bool iC=fract(h*8.)>.3;
   put(max(length(v.xz)-(.22+.2*h+.05*sin(atan(v.z,v.x)*8.+v.y*1.5-t*2.)),abs(v.y-1.)-9.5)*.75,iC?mix(cyan,bone,.22):mix(fire,gold,.4),iC?1.5+2.*beat*fract(h*5.+a*.25):1.,0.);
  }
 }

 if(sh>10&&sh<14){
  float j=mod(q.z-fly+5.,10.)-5.,r=length(q.xy),ang=atan(q.x,q.y);
  if(abs(r-6.3)<2.2&&abs(j)<1.5){
   put(length(vec2(abs(r-6.6)-.25,j))-.05,r>6.6?cyan:gold,2.4+2.*beat,0.);
   put(length(vec3(r-6.6,j,(mod(ang*16.+ph*2.4,6.28)-3.14)*.32))-.11,bone,2.8,0.);
   put(max(abs(j)-.04,abs(abs(r-5.6)+abs((mod(ang*8.-ph*1.5,6.28)-3.14)*.45)-.55)-.04),cyan,1.9,0.);
  }
 }
 return dst;
}

vec3 render(vec2 px){
 vec2 uv=rot(roll)*(px-.5*R.xy)/R.y;
 rd=normalize(fw*zoom+uv.x*rt+uv.y*cross(fw,rt));

 dist=.02;vec3 p;bool hit=false;
 for(int i=0;i<104+Z;i++){
  p=cam+rd*dist;float d=map(p);
  if(d<6e-4*dist){hit=true;break;}
  dist+=d;if(dist>90.)break;
 }

 vec3 sky=deep*.04;
 vec2 st=(rd.xy+rd.z*.6)*250.,sf=fract(st)-.5;
 float shh=hash(floor(st)),sVis=sh<2||sh>13?1.:S(.2,.65,rd.y)*.5;
 if(shh>.993)sky+=mix(bone,cyan,fract(shh*19.))*exp(-dot(sf,sf)*90.)*sVis*1.4;
 sky+=deep*.2*fbm(rd.xy*2.5+rd.z*1.4)*sVis;

 if(sh<2){
  vec3 mD=normalize(sh<1?vec3(.06,.15,1):vec3(.34,.08,1)),sD=normalize(mD+vec3(sh<1?.004-.008*u:-.048-.05*u,sh==1?.03*u:0.,0));
  float dm=length(rd-mD),ds=length(rd-sD),cA=atan(rd.y-sD.y,rd.x-sD.x),mR=.19+.003*fbm(vec2(cA*9.,4)),occ=S(mR-.002,mR+.002,dm);
  vec3 cor=mix(deep*1.3,bone,exp(-max(ds-.16,0.)*8.))*(.5+.5*fbm(vec2(cA*6.5,log(max(ds,.02))*1.6-t*.12)))*(.028/(.011+ds*ds));
  cor+=fire*2.1*exp(-abs(ds-.186)*75.)*(.5+.5*sin(cA*46.+t*4.))+bone*8.*(1.-S(.18,.188,ds));
  sky=(sky+cor+bone*exp(-ds*14.)*(.1+1.3*S(.17,.2,ds)))*occ+deep*.3*exp(-abs(dm-mR)*60.);
 }else if(sh<14){
  float hor=.16-.08*spot+.1*step(11.,shot),ds=length(rd-normalize(vec3(.32,-.24,sh>10?.85:-1.)));
  sky+=mix(mix(fire*.65+gold*.5,deep*.6,spot),gold*.75+cyan*.28,grd)*exp(-max(rd.y-hor+.1,0.)*3.8)*(.55+.45*fbm(vec2(rd.x*3.+t*.08,rd.y*4.)));
  sky+=mix(bone,cyan,spot*.5)*(.032/(.035+ds*ds))*(1.-.55*spot);
  if(rd.y<hor){
   vec3 sea=vec3(0);float ry=min(rd.y-hor-.02,-.03);
   for(int i=0;i<6+Z;i++){
    float h=float(i)*.2;
    vec2 sp=cam.xz+rd.xz*(-6.2+h*2.6-cam.y*.32)/ry-vec2(0,fly);
    if(i<3){
     float ln=S(.52,.14,gran(sp*.3));
     vec3 cell=mix(fire*.06,mix(fire,bone,ln*.82)*(1.4+.35*beat),ln);
     if(spot>.01){
      vec2 vp=sp+vec2(0,fly*.68);float sr=length(vp*.075),pen=.5+.5*sin(atan(vp.y,vp.x)*38.+fbm(vp*.15)*5.);
      cell=mix(deep*.08+cyan*.09*pen,mix(cell,fire*1.35*pen+.18,S(.38,.65,sr)*(1.-S(.85,1.25,sr))),S(.45,1.05,sr));
     }
     sea=mix(sea,cell,.55);
    }else sea+=mix(spot>.5?cyan*.7:fire,gold,h)*1.25*S(.43,.78,fbm(sp*.09+vec2(0,-t*.35)+fbm(sp*.04)))*(.3-.04*float(i));
   }
   sky=mix(sky,sea,S(0.,.18,hor-rd.y));
  }
  if(sh==7)for(int i=-1;i<2;i++)sky+=cyan*.01/(.0014+abs(rd.x+.45*float(i)+.26*fbm(vec2(rd.y*7.5,floor(a)*4.+float(i)*9.))))*exp(-4.5*fract(a));
 }else{
  vec3 sD=normalize(sh==14?vec3(.34,.14,1):vec3(.42,.22,-1));
  float sR=sh==14?.28-.06*u:.055-.015*u,ds=length(rd-sD),ed=max(ds-sR*.82,0.),pr=fbm(vec2(atan(rd.y-sD.y,rd.x-sD.x)*8.,t*.25));
  sky+=(gold*.7+fire*.45)*(.016/(.008+ed*ed*6.5))*(.6+.7*pr)+fire*2.4*exp(-abs(ds-sR)*60.)*S(.3,.76,pr);
  if(ds<sR){
   float mu=sqrt(max(0.,1.-(ds*ds)/(sR*sR)));
   sky=mix(fire*.8,bone*2.15,(.35+.65*S(.56,.12,gran((rd.xy-sD.xy)/sR*24.+t*.2)))*(.28+.72*mu));
  }
 }

 col=sky;
 if(hit){
  vec3 alb=mat,nrm=vec3(0);float em=lit,rk=rf,ao=0.;
  for(int i=0;i<7+Z;i++){
   if(i==4)nrm=normalize(nrm+1e-6);
   float s0=float(i-3)*.15;
   vec3 v=i<4?vec3(((i+3)/2)%2*2-1,i%2*2-1,i/2*2-1):nrm;
   float d=map(p+v*(i<4?.0022:s0));
   if(i<4)nrm+=d*v;else ao+=max(0.,1.-d/s0);
  }
  vec3 sL=normalize(sh<2?vec3(-.3,.15,1):sh>13?vec3(.35,.2,1):vec3(.3,-.45,-.65)),Vi=cPos+vec3(0,0,1.58)-p;
  float df=max(0.,dot(nrm,sL)),fr=pow(max(0.,1.-abs(dot(nrm,rd))),3.5),sp2=min(1.15,pow(max(0.,dot(reflect(rd,nrm),sL)),mix(14.,44.,rk)));
  vec3 fT=mix(deep*.55,fire*.75+gold*.4,(-nrm.y*.5+.5)*(1.-spot)*(1.-spc));
  vec3 pT=mix(bone,mix(gold,cyan,.5+.5*sin(dot(nrm,rd)*10.+grd*2.)),rk*.75);
  col=(alb*(fT+df*mix(bone*1.65,cyan*1.3,spot*.65)+cyan*max(0.,dot(nrm,Vi))/(1.+dot(Vi,Vi))*2.6)+pT*(sp2*(.4+1.6*rk)+fr*(.35+.95*rk)))*exp(-ao*.46)+alb*em;
  float fd=1.-exp(-dist*(sh<2||sh>13?.004:.014));
  col=mix(col,mix(sky,gold*.35,fd*.2*(1.-spot)*(1.-spc)),fd*.72);
 }

 for(int i=1;i<19+Z;i++){
  float k=float(i)/18.,fi=float(i);
  if(sh>1){
   float w=k*10.-ph*7.+3.14*float(i%2),rw=.11+.18*k*(.5+.5*grd);
   glw(cPos+vec3(cos(w)*rw,sin(w)*rw,1.56+k*(3.8+2.6*grd)),mix(bone,cyan,.35+.65*k),.0025*(1.-k)*(1.+.7*beat));
  }
  if(heat>.15&&sep<5.){
   float ag=fract(fi*.62+t*(.75+.35*heat)),an=fi*2.4,rE=1.12+ag*(1.5+1.4*sep);
   glw(shPos+vec3(cos(an)*rE,sin(an)*rE,ag*ag*4.8),mix(bone,fire,ag),.002*heat*(1.-ag)*S(0.,.08,ag));
  }
 }
 if(sep>0.&&sep<1.2)glw(cPos+vec3(0,0,-1.2),mix(bone,cyan,.4),.08*exp(-sep*6.));
 return any(isnan(col))?vec3(0):clamp(col,0.,14.);
}

void main(){
 Z=min(int(R.w),0);t=R.z;a=t*2.4;shot=floor(t*.15);sh=min(int(shot),15);u=fract(t*.15);beat=exp(-5.2*fract(a));ph=t*1.05;
 dep=.08+.92*S(13.3,19.5,t);
 grd=S(73.35,75.8,t);sep=max(0.,t-73.333);
 spot=S(52.8,54.4,t)*(1.-S(72.3,73.35,t));
 spc=S(93.1,94.4,t);
 heat=sh<8?S(26.7,43.,t)*.88:sh<10?.4:sh<11?.5+.75*u:exp(-sep*.5);
 fly=3.5*t+max(t-26.67,0.)*6.5+max(t-73.33,0.)*5.5;
 cPos=(sh<3||sh>13)?vec3(0):vec3(.48*sin(ph*.9),.3*cos(ph*1.15),0);
 shPos=cPos+vec3(-2.35*sep,1.2*sep,-1.25-1.15*sep+.35*sep*sep);

 cam=cPos;vec3 lk=cPos;zoom=1.2;roll=.05*sin(t*.9);
 if(sh<1){cam+=vec3(2.2,-.5,-5.4+u);lk+=vec3(-.3,.2,2.);}
 else if(sh<2){cam+=vec3(1.4-u*.4,.3,-3.1+u*.3);lk+=vec3(.3,0,-.2);}
 else if(sh<3){cam+=vec3(2.+u,1.3-u*.3,1.6+u*.6);lk+=vec3(.7+u*.4,.1,-.15);}
 else if(sh<4){cam+=vec3(-4.4+u*1.2,2.1-u*.6,-4.8+u*1.6);lk.y-=.25;roll=-.2-.3*u;}
 else if(sh<5){cam+=vec3(1.4*sin(u*3.),1.9-u*.4,6.8-u*1.2);lk.yz-=vec2(.4,4.5);}
 else if(sh<6){cam+=vec3(-4.2+u*1.8,-1.5+u*.4,3.4-u*3.2);lk+=vec3(.3,.9,-1.8);roll=.4-.45*u;zoom=1.1;}
 else if(sh<7){cam+=vec3(2.1-u*.4,.35-u*.4,-2.9+u*.8);lk.z-=1.;zoom=1.4;}
 else if(sh<8){cam+=vec3(4.2*cos(u*4.+1.),2.1*sin(u*4.+1.)+.9,6.4-u);lk.yz-=vec2(.2,2.5);roll=u*6.28;zoom=1.1;}
 else if(sh<9){cam+=vec3(8.6-u*2.2,4.4-u,7.2-u*2.4);lk.yz-=vec2(1.1,2.2);roll=-.12;}
 else if(sh<10)cam+=vec3(-4.1*cos(u*2.4),.9-u*.4,4.2*sin(u*2.4));
 else if(sh<11){cam+=vec3(1.5-u*.4,-.3+u*.2,-2.5+u*.3)+.03*u*sin(t*vec3(49,57,0));lk.z-=1.1;zoom=1.4;}
 else if(sh<12){cam+=vec3(-5.2+u*1.3,2.1+u*.5,-6.6-u*1.4);lk+=vec3(-.7,.3,-.4);roll=.25-.4*u;zoom=1.05;}
 else if(sh<13){cam+=vec3(3.8*cos(u*3.6+.5),1.6-u*1.8,7.8-u*1.6);lk.z-=2.4;roll=.28*sin(u*5.);zoom=1.1;}
 else if(sh<14){cam+=vec3(4.2-u*.9,.8+u*.3,1.8-u*2.1);lk-=vec3(.35,.15,.3);roll=-.24;zoom=1.;}
 else if(sh<15){cam+=vec3(-5.2-u*2.,2.2+u*.8,-8.4-u*3.);lk+=vec3(1.3,.2,5.5);roll=.14;}
 else{cam+=vec3(2.4,1.6,11.+u*10.);lk-=vec3(1.1,.2,5.);}
 fw=normalize(lk-cam);rt=normalize(cross(vec3(0,1,0),fw));

 vec3 c=vec3(0);
 if(abs(gl_FragCoord.y/R.y-.5)<.43)for(int s=0;s<2+Z;s++)c+=render(gl_FragCoord.xy+vec2(.25,-.25)*(float(s)*2.-1.))*.5;
 O=vec4(c,1);
}
