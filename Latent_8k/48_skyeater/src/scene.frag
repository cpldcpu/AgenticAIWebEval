#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;
float t,phase,bite,day,beat,shot,alt,fly,storm;
vec3 pearl;
vec3 gold=vec3(1,.48,.082),jade=vec3(0),fire=vec3(1,.094,.018),bone=vec3(1,.84,.54);
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float hash(vec2 p){
 vec3 v=fract(p.xyx*vec3(.1031,.103,.0973));
 v+=dot(v,v.yzx+33.33);
 return fract((v.x+v.y)*v.z);
}
float noise(vec2 p){
 vec2 a=floor(p),f=fract(p);
 f=f*f*(3.-2.*f);
 return mix(mix(hash(a),hash(a+vec2(1,0)),f.x),mix(hash(a+vec2(0,1)),hash(a+1.),f.x),f.y);
}
float fbm(vec2 p){
 float a=.5,r=0.;
 for(int i=0;i<6;i++){
  r+=a*noise(p);
  p=mat2(1.7,1.2,-1.2,1.7)*p;
  a*=.52;
 }
 return r;
}
vec3 path(float z){
 float k=max(z,0.);
 return vec3((.82+2.42*smoothstep(0.,6.,k))*sin(k*.31-phase),(.54+1.6*smoothstep(0.,7.,k))*sin(k*.44-phase*1.35),z);
}
float dst,lit;
vec3 mat;
void put(float d,vec3 m,float e){
 if(d<dst){dst=d;mat=m;lit=e;}
}
void horn(vec3 p,vec3 a,vec3 b,float w,float h,vec3 m){
 vec3 v=b-a;
 float f=clamp(dot(p-a,v)/dot(v,v),0.,1.);
 put(length(p-a-f*v)-mix(w,h,f),m,0.);
}
float map(vec3 q){
 dst=100.;
 vec3 p=q-path(q.z);
 float z=q.z;
 if(shot>=2.){
 float r=length(p.xy),b=clamp(.85-.019*z,.008,.78);
 if(r<3.8&&z<44.&&z>-3.){
 // Imbricated rows on the spine
 float a=atan(p.x,p.y);
 vec2 s=vec2(3.81972*a,z*4.);
 s.x+=.5*floor(s.y);
 float h=fract(s.y)-.83*abs(fract(s.x)-.5);
 float sc=fract(h);
 sc=smoothstep(.04,.97,sc);
 put(max(r-b-.041*sc,-z),mix(jade*(.6+.4*sc),mix(gold,fire,day),step(.88,sc)*.72),day*.19);
 // ridge
 vec3 v=vec3(p.x,p.y-b,mod(z+.25,.5)-.25);
 if(z>0.&&z<41.)horn(v,vec3(0),vec3(0,.69,.21)*b,.16*b,.012,gold);
 if(z<4.){
 // Antlers, muzzle, jaw and brows
 p=q-path(0.);
 p.xy=rot(.129*sin(phase*1.6))*p.xy;
 p.x=abs(p.x);
 horn(p,vec3(0,0,.24),vec3(0,.02,-.56),.96,.79,jade);
 horn(p,vec3(0,.03,-.52),vec3(0,-.08,-1.85),.56,.36,jade);
 horn(p,vec3(.24,0,-1.85),vec3(.29,.06,-1.93),.27,.23,jade);
 put(length(p-vec3(.34,.17,-2.07))-.115,vec3(.008),0.);
 vec3 j=p;
 j.yz=rot(.06+.36*bite+.04*sin(phase*3.)+.026*cos(phase*8.))*j.yz;
 horn(j,vec3(0,-.36,0),vec3(0,-.52,-1.91),.49,.195,bone);
 horn(j,vec3(.28,-.43,-.35),vec3(.2,-.55,-1.8),.32,.16,jade);
 horn(p,vec3(.36,-.19,-1.33),vec3(.32,-.54,-1.25),.11,.006,bone);
 horn(p,vec3(.29,-.19,-1.72),vec3(.34,-.67,-1.64),.106,.004,bone);
 vec3 eye=p-vec3(.628,.174,-.91);
 eye.zy=rot(-.48)*eye.zy;
 put(length(eye*vec3(1,1.4,1))-.264,jade*.18,0.);
 vec3 iris=eye-vec3(.045,0,-.04);
 float slit=length(vec2(iris.z+.104-.02*sin(phase),iris.y*.31));
 iris.y*=1.+10.*(1.-smoothstep(20.52,20.8,t));
 put(length(iris*vec3(1,1.5,1))-.24,slit<.04?vec3(.002):mix(fire,gold,smoothstep(.03,.11,slit)),step(.04,slit)*4.*smoothstep(20.6,20.87,t));
 horn(p,vec3(.32,.21,-1.18),vec3(.99,.62,-.51),.124,.18,gold);
 horn(p,vec3(.99,.62,-.51),vec3(1.28,.97,.19),.18,0.,gold);
 horn(p,vec3(.48,.62,0),vec3(.81,1.45,.68),.236,.115,bone);
 horn(p,vec3(.81,1.45,.68),vec3(1.03,1.63,1.63),.115,.008,bone);
 horn(p,vec3(.81,1.42,.68),vec3(.72,2.,.84),.11,.008,bone);
 horn(p,vec3(.54,.89,.23),vec3(.36,1.34,.16),.14,.008,bone);
 for(int i=0;i<10;i++){
  float f=float(i),w=f*.267;
  vec3 u=vec3(sin(w),cos(w),0);
  horn(p,u*.79,u*(1.54+.25*sin(f*2.+phase*3.))+vec3(0,.27,1.76+.4*cos(f*3.)),.283,.003,mix(fire,gold,.33*mod(f,2.)));
 }
 // Cheek fins and crown
 horn(p,vec3(.6,-.23,-.49),vec3(1.48,-.38,.68),.236,.008,gold);
 horn(p,vec3(.11,.685,-.41),vec3(.02,1.23,.25),.19,.008,gold);
 horn(j,vec3(.12,-.64,-1.62),vec3(.05,-1.25,-.61),.155,.008,fire);
 float k=z+2.;
 vec2 whisk=vec2(.41,-.04)+vec2(.47*k+.34*sin(k*1.6),.32*sin(k*1.6-phase*3.)-.19+.052*sin(k*5.-phase*7.)*min(1.,k));
 put(max(length(p.xy-whisk)- .046+.008*k,-k),gold,.68);
 }
 }else dst=max(max((r-3.1)*.68,-z-2.5),z-43.);
 dst*=.58;
 }
 put(length(q-pearl)-.36-.04*beat,bone,7.+4.*beat);
 // Radiant gates. Different angular divisions counter-rotate.
 if(day>.5&&shot<14.){
  float j=mod(q.z-fly+4.,8.)-4.;
  float r=length(q.xy),a=atan(q.x,q.y);
  vec2 ring=vec2(r-6.,j);
  put(length(ring)-.078,gold,2.4+beat*3.);
  put(length(ring-vec2(.43,0))-.038,bone,1.);
  float h=mod(a*18.+phase*2.,6.283185)-3.14;
  put(length(vec3(r-6.21,j,h*.34))-.142,fire,3.);
  h=mod(a*9.-phase,6.283185)-3.14;
  put(max(abs(j)-.04,abs(abs(r-5.22)+abs(h*.57)-.69)-.052),gold,1.52);
 }
 // Lanterns and towers, in travelling coordinates
 p=q+vec3(0,alt,-fly);
 vec3 v=p;
 v.x=abs(v.x)-14.;
 vec2 id=max(floor(v.xz/16.+.5),vec2(0,-1000));
 float h=hash(id);
 v.xz=abs(v.xz-id*16.);
 v.y-=h*25.-10.;
 float f=floor(v.y/2.),y=mod(v.y,2.);
 float r=max(v.x,v.z)+.094*max(f,-7.);
 float e=min(v.x,v.z);
 float roof=.77-.18*(r-2.)+.045*e*e;
 float d=min(max(r-2.12,v.y),max(max(r-3.68,abs(y-roof)-.13),v.y-1.94));
 float window=step(r,2.2)*step(.96,y)*step(.38,fract(e*2.))*step(.52,h);
 put(d*.75,(r>3.54||abs(y-.26)<.04||window>.5)?gold:vec3(.045,.018,.032),window*(1.+beat)+step(3.6,r)*.26);
 put(max(length(v.xz)-.13,v.y-4.),gold,.1);
 v=p;
 v.y-=t*1.3;
 vec3 cell=floor(v/5.+.5);
 h=hash(cell.xz+cell.y*17.);
 v-=cell*5.+1.06*sin(h*84.+vec3(1,3,5)+vec3(.4,0,.33)*t);
 float l=length(v.xz);
 if((abs(cell.x)>1.&&day<.5||shot==0.&&abs(cell.x)>0.)&&h>.48&&abs(cell.y*5.+t*1.3)<18.){
 put(length(v*vec3(1,.74,1))-.255,mix(fire,gold,.5-.5*cos(v.y*52.)),3.);
 put(max(l-.136,abs(v.y)-.384),vec3(.08,.02,.01),0.);
 put(max(l-.024,abs(v.y)-.68),fire,.8);
 }
 return min(dst,1.21);
}
vec3 trace(vec2 pixel){
 t=R.z;
 shot=floor(t/6.4);
 float u=fract(t/6.4),a=t*2.5;
 day=step(64.,t);jade=mix(vec3(.026,.38,.32),gold,day);
 beat=exp(-5.*fract(a));
 storm=smoothstep(32.,43.,t)*(1.-day);
 phase=t*.9817477;
 fly=4.*t+max(t-25.6,0.)*4.+max(t-64.,0.)*4.;
 alt=sin(t*.72)*2.+smoothstep(42.,54.,t)*29.-smoothstep(82.,94.,t)*21.;
 bite=smoothstep(56.,62.6,t)*(1.-smoothstep(63.7,64.,t));
 vec3 head=path(0.);
 pearl=mix(head+vec3(1.24*sin(t*1.9),sin(t*2.),-6.-1.22*cos(t*2.)),head+vec3(0,-.7,-1.47),smoothstep(59.,64.,t));
 if(shot==9.)pearl=mix(head+vec3(.22,.6*cos(u*9.),-5.3),head+vec3(0,-.7,-1.47),smoothstep(.19,.97,u));
 if(day>.5)pearl=vec3(100.);
 vec3 look=head,cam=head;
 float zoom=1.6,roll=.09*sin(t)+.018*cos(phase*3.);
 if(shot==0.){cam=vec3(1,2,-25.+u*9.);look=vec3(0,6,1);pearl=vec3(100.);}
 else if(shot==1.){look=pearl;cam+=vec3(3.-6.*u,1.,-12.-u*2.);}
 else if(shot==2.){look=path(18.-u*15.);cam=look+vec3(1.+u*2.,1.8,1.3);}
 else if(shot==3.){look+=vec3(.6,.15,-.9);cam=look+vec3(1.+u*2.4,.32,-.86-u);}
 else if(shot==4.){cam+=vec3(5.*sin(u*4.-2.),1.-u*2.,-10.7+1.6*u);look.z-=.8;}
 else if(shot==5.){cam=vec3(8.,4.-u*7.,-7.+u*11.);look=vec3(0,0,.2);zoom=1.27;}
 else if(shot==6.){cam=vec3(.1,13.,14.-u*12.);look=cam+vec3(-1,-12,-4);roll=3.*u;}
 else if(shot==7.){cam+=vec3(-5.,-2.,-6.+u*4.);roll=-.3;}
 else if(shot==8.){look=vec3(0,0,14);cam=vec3(30.,-4.,18.-u*19.);zoom=1.1;}
 else if(shot==9.){look+=vec3(0,-.27,-1.65);look.z-=2.*(1.-u);cam=look+vec3(9.-5.*u,.62,-3.+u*3.);}
 else if(shot==10.){cam+=vec3(3.*cos(u*5.),sin(u*5.),-6.-u*5.);roll=u*6.28;zoom=1.21;}
 else if(shot==11.){cam=vec3(-3.85,1.53,18.*u-3.);look=path(18.*u);zoom=.81;roll=-.34;}
 else if(shot==12.){cam=vec3(26.-u*11.,5.,4.+u*15.);look=vec3(0,0,11);zoom=1.27;roll=.4-u;}
 else if(shot==13.){cam+=vec3(-4.+u*4.,-2.+u*3.,-4.-u*6.);zoom=1.32;}
 else {cam=vec3(1.,6.,47.+u*39.);look=vec3(0,0,5);}
 vec2 uv=rot(roll)*(pixel-.5*R.xy)/R.y;
 vec3 fw=normalize(look-cam),right=normalize(cross(vec3(0,1,0),fw)),rd=normalize(fw*zoom+uv.x*right+uv.y*cross(fw,right));
 float dist=.01;
 vec3 p;
 bool found=false;
 for(int i=0;i<130;i++){
  p=cam+rd*dist;
  float d=map(p);
  if(d<.00052*dist){found=true;break;}
  dist+=d;
  if(dist>100.)break;
 }
 // Sky
 vec2 st=rd.xz/(abs(rd.y)+.11);
 float n=fbm(st*1.72+vec2(t*.06,0.));
 vec3 haze=mix(mix(vec3(.092,.034,.092),vec3(.036,.16,.28),storm),vec3(.22,.32,.5),day);
 vec3 sky=mix(haze,mix(vec3(.001,.002,.014),vec3(.002,.024,.088),day),smoothstep(-.23,.56,rd.y+n*.46-.23));
 sky*=.28+1.6*n;
 // Foaming cloud deck
 if(rd.y<0.){
  vec3 clouds=vec3(0);
  for(int i=0;i<8;i++){
   float h=float(i)*.125;
   vec2 cloud=cam.xz+rd.xz*(-alt-cam.y-11.+h*9.)/rd.y-vec2(0,fly);
   float c=fbm(cloud*.046+fbm(.018*cloud));
   clouds=mix(clouds,vec3(.03,.04,.12)+vec3(.84,.34,.21)*h*h,smoothstep(.04,.31,c-h*.62));
  }
  sky+=clouds*smoothstep(0.,.24,-rd.y)*(.24+.81*storm+.47*day);
 }
 float sun=length(rd-normalize(shot==8.?vec3(-1,.18,.17):vec3(.32,.28,1.)));
 sky+=bone*(.003/(sun+.03)+(1.46-.84*n)*(1.-smoothstep(.142,.144,sun*(shot==8.?.53:1.))));
 // Forks discharging on the drum
 if(shot==7.){
  float w=floor(a*.5);
  for(int i=0;i<3;i++){
   float k=float(i);
   float q=rd.x+.6+.17*k+.31*fbm(vec2(rd.y*8.,w+k));
   sky+=vec3(.32,.64,1)*.008/(.001+abs(q))*exp(-5.*mod(a,2.));
  }
 }
 vec3 col=sky;
 if(found){
 vec3 color=mat;
 float glow=lit;
 vec3 normal=vec3(0);
 float oc=0.;
 for(int i=0;i<7;i++){
  float r=float(i-3)*.17;
  vec3 v=i<4?vec3(((i+3)/2)%2*2-1,i%2*2-1,i/2*2-1):normalize(normal+vec3(0,.0000001,0));
  float d=map(p+v*(i<4?.002:r));
  if(i<4)normal+=d*v;
  else oc+=max(0.,1.-d/r);
 }
 vec3 N=normalize(normal+vec3(0,.0000001,0)),L=normalize(vec3(.6,1,-.44));
 color*=.85+.28*noise((p.xy+p.z)*99.);
 // Reflections of the passing gates
 if(day>.5&&length(p.xy)<5.&&shot<14.){
  float j=mod(p.z-fly+4.,8.)-4.;
  color+=bone*.46*exp(-abs(j)*1.3);
 }
 float diff=max(0.,dot(N,L)),rim=pow(max(0.,1.-abs(dot(N,rd))),3.);
 vec3 V=pearl-p;
 col=color*(vec3(.075,.2,.3)+diff*bone*1.94+gold*6.*max(0.,dot(N,normalize(V)))/(1.+dot(V,V)))+bone*(rim*1.6+3.*pow(max(0.,dot(reflect(rd,N),L)),29.));
 col=col*exp(-oc*.48)+color*glow;
 col=mix(col,mix(haze,sky,.21),1.-exp(-dist*(.018+.046*(1.-smoothstep(-9.,2.,p.y+alt)))));
 }
 vec3 v=pearl-cam;
 col+=gold*.09/(.09+dot(v-rd*clamp(dot(v,rd),0.,dist),v-rd*clamp(dot(v,rd),0.,dist)));
 // Two spiral wakes recede from the pearl. Clip the light to the first surface.
 if(t>6.4&&day<.5){
  for(int i=1;i<37;i++){
   float k=float(i)/36.,w=k*11.-phase*5.+3.14159*float(i%2);
   vec3 s=v+vec3(cos(w)*.68,sin(w)*.68,3.8*k)*(1.-bite);
   s-=rd*clamp(dot(s,rd),0.,dist);
   col+=mix(gold,fire,k)*.003*(1.-k)*(1.-bite)/(.003+dot(s,s));
  }
 }
 return any(isnan(col))?vec3(0):clamp(col,0.,20.);
}
void main(){
 vec3 c=vec3(0);
 if(abs(gl_FragCoord.y/R.y-.5)<.44){
  for(int i=0;i<2;i++)c+=trace(gl_FragCoord.xy+vec2(.24,-.24)*(float(i)*2.-1.));
 }
 O=vec4(c*.5,1);
}
