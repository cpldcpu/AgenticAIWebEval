#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D B;
out vec4 O;
float t,s,u,b,run,beat,eye,fly;
vec3 orange=vec3(1,.34,.026),teal=vec3(.025,.73,.77),cream=vec3(1,.84,.59),ink=vec3(.012,.017,.041),mat;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float data(float x){
 int i=int(mod(x,7168.));
 return texelFetch(B,ivec2(i%2048,i/2048),0).r;
}
float box(vec3 p,vec3 size,float r){
 vec3 q=abs(p)-size;
 return length(max(q,0.))+min(0.,max(q.x,max(q.y,q.z)))-r;
}
float D;
void add(float d,vec3 m){if(d<D){D=d;mat=m;}}
float world(vec3 p){
 D=100.;
 bool pair=s==4.||s>=6.;
 float gap=s==4.?1.13:mix(1.42,.696,smoothstep(89.6,97.,t));
 bool friendBot=pair&&p.x>0.;
 float side=friendBot?1.:-1.;
 float size=friendBot?.76:1.;
 vec3 q=p;
 if(pair)q.x-=side*gap;
 q/=size;
 vec3 paint=friendBot?teal:orange;
 float stride=sin(b*3.14159)*run;
 float lift=abs(stride)*.21+.047*sin(t*4.);
 if(s==7.)lift+=.31*pow(max(0.,sin(b*1.571+side)),2.)*(1.-smoothstep(.42,.63,u));
 q.y-=lift+.022;
 if(fly>.0){
  q.y-=1.17;
  q.xy=rot(.36*sin(t*1.7))*q.xy;
  q.yz=rot(.41*cos(t))*q.yz;
  q.y+=1.17;
 }
 q.xz=rot(pair?-side*.21:run*.53+.21*sin(t))*q.xz;
 float hand=sign(q.x);
 vec3 v=q-vec3(0,1.58,0);
 v.xy=rot(.095*sin(t*2.)+.19*stride)*v.xy;
 v.yz=rot(.09*sin(t*1.3)+.21*fly)*v.yz;
 v.x=abs(v.x);
 // porcelain helmet and smoked glass visor
 add(box(v,vec3(.49,.276,.257),.246),cream);
 add(box(v-vec3(0,0,.343),vec3(.424,.216,.043),.184),ink);
 add(box(v-vec3(.727,0,0),vec3(.038,.121,.133),.061),paint);
 add(box(v-vec3(.821,0,0),vec3(.008,.066,.073),.026),ink);
 float blink=(s==5.?1.-.56*u:1.)*eye*smoothstep(.02,.13,abs(sin(t*1.05+side*.37)));
 add(box(v-vec3(.244,.019+.036*sin(t*3.)*run,.576),vec3(.046-.015*blink,.115*blink,.001),.014+.019*blink),mix(ink,friendBot?orange:teal,.56+blink*3.));
 if(s==0.||s==5.||s>=7.){
  float gleam=eye*(.56+.42*sin(4.*t));
  add(box(v-vec3(.389,-.103,.568),vec3(.046,.006,.003),.011),vec3(1,.1,.047)*gleam);
 }
 if(s>=7.){
  float smile=length(vec2(v.x,v.y+.027));
  if(v.y<-.073)add(box(vec3(smile-.104,0,v.z-.578),vec3(.006,0,0),.014),paint*3.);
 }
 if(friendBot){
  v.xy=rot(-.19-.11*sin(b*3.14))*(v.xy-vec2(.34,.73));
  add(box(v,vec3(.061,.26,.033),.08),paint);
  add(box(v-vec3(0,.065,.09),vec3(.023,.16,.008),.033),cream);
 }else{
  add(box(v-vec3(0,.64,0),vec3(.016,.14,.016),.02),ink);
  add(length(v-vec3(0,.845,0))-.106,orange*(2.+beat*5.));
 }
 q.x=abs(q.x);
 add(box(q-vec3(0,.731,0),vec3(.248,.218,.14),.163),paint);
 add(box(q-vec3(0,1.032,0),vec3(.315,.006,.187),.075),ink);
 add(box(q-vec3(.051,.762,.306),vec3(.064,.041,.006),.016),ink);
  if(q.y>.722&&q.y<.798&&q.x<.1&&q.x<.102*(s>=7.?1.:fract(t*.26)))
  add(box(q-vec3(.05,.76,.319),vec3(.05,.033,.004),.008),teal*2.);
 v=q-vec3(.428,.913,0);
 float reach=fly*1.54+((s==7.||s==8.)&&hand!=side?(friendBot?1.62:1.04):s==0.&&hand>0.?smoothstep(6.,7.,t)*(1.-smoothstep(10.,11.,t))*(1.97+.39*cos(11.*t)):0.);
 v.xy=rot(-.21-reach+.11*sin(t*3.))*v.xy;
 v.yz=rot(stride*hand)*v.yz;
 add(box(v+vec3(0,.133,0),vec3(.016,.14,.016),.082),ink);
 add(length(v+vec3(0,.363,0))-.136,cream);
 v=q-vec3(.207,.352,0);
 v.yz=rot(-stride*hand-fly*.42*hand)*v.yz;
 add(box(v,vec3(.036,.103,.057),.078),ink);
 add(box(v+vec3(0,.21,-.064),vec3(.087,.054,.143),.087),cream);
 D*=size;
 if(friendBot&&s<7.){
  float assemble=s==4.?smoothstep(.0,.48,u)*(1.-smoothstep(.64,.94,u)):smoothstep(.09,.87,u);
  D=max(D,p.y-assemble*2.65+.03);
  if(p.y>assemble*2.65-.073)mat=teal*6.;
 }
 return D;
}
float code(vec2 p){return textureLod(B,vec2(fract(p.x),.5+.5*fract(p.y)),.38).a;}
void main(){
 t=R.z;b=t/.4;s=floor(b/32.);u=fract(b/32.);
 beat=exp(-fract(b)*5.);
 eye=smoothstep(5.,5.2,t);
 run=s==1.||s==3.?1.:0.;
 fly=s==2.?1.:0.;
 vec2 p=(gl_FragCoord.xy-.5*R.xy)/R.y*2.;
 float az=.31*sin(t*.71),el=.13,dist=5.,focus=1.27;
 if(s==0.){dist=mix(2.46,5.6,smoothstep(.43,1.,u));focus=1.58;az=-.19+u*.44;}
 if(s==1.){az=.84-1.6*u;dist=6.9;focus=1.93;}
 if(fly>0.){az=sin(t*.72)*1.23;el=.65*sin(t);dist=5.34+1.08*cos(t);}
 if(s==3.){az=sin(t*.6)*.74;el=.14+.31*cos(t*.72);dist=6.4;}
 if(s==5.){dist=mix(4.5,2.52,u);az=.0;focus=1.62;}
 if(s>=4.&&s!=5.){dist=6.4;az=.24*sin(t);el=.18;focus=1.26;
  if(s==7.){dist=6.6-2.2*smoothstep(.15,.83,u);focus=1.54;el=.0;az=.4*sin(u*6.28);}}
 if(s==8.){az=3.14159;dist=6.85+3.*u;focus=2.1;}
 vec3 forward=vec3(-sin(az)*cos(el),-sin(el),-cos(az)*cos(el));
 vec3 right=vec3(cos(az),0,-sin(az)),up=cross(right,forward);
 vec3 o=vec3(0,focus,0)-forward*dist,d=normalize(forward*2.39+right*p.x+up*p.y);
 float h=0.,z=0.,a=atan(p.y,p.x),r=length(p);
 vec3 v;
 for(int i=0;i<78;i++){
  v=o+z*d;
  h=world(v);
  if(h<.001||z>15.)break;
  z+=h*.8;
 }
 vec3 c=ink;
 float day=s==1.||s>=7.?1.:0.;
 if(s==2.){
  float x=1./(.035+r);
  vec2 q=vec2(a*10.186+t+x*.6,x*5.+t*7.);
  float n=data(floor(q.x)+floor(q.y)*64.);
  vec2 f=abs(fract(q)-.5);
  c=mix(teal,orange,n)*step(f.x,.374)*step(f.y,n*.42)*n*n*(.26+r*.48);
  c+=teal*.018/(.013+abs(fract(x*.57+t*1.3)-.5));
  float scroll=code(vec2(a*.31831+.06*t,x*.12+t*.28));
  c+=vec3(.21,.89,1)*scroll*(.27+.54*beat);
  c+=orange*.19*pow(abs(sin(a*7.+t*.88+x)),24.);
 }else if(s>=6.){
  c=mix(ink,vec3(.124,.035,.16),exp(-abs(d.y)*5.));
  if(s>=7.)c+=mix(vec3(.39,.075,.09),vec3(.02,.18,.27),.5+.5*d.x)*exp(-abs(d.y)*9.);
 }else if(s!=5.||u<.72){
  vec3 horizon=mix(vec3(.036,.103,.31),vec3(1,.29,.15),day);
  c=mix(horizon,vec3(.024,.022,.11),smoothstep(-.1,.55,d.y));
  vec2 q=vec2(atan(d.x,abs(d.z)),d.y);
  float sun=length(q-vec2(.46*sin(t*.19),.015));
  c+=cream*day*(.07/(.056+sun)+1.4*step(sun,.13));
  vec2 g=q*109.;
  c+=step(.988,data(floor(g.x)+311.*floor(g.y)))*max(0.,1.-length(fract(g)-.5)*5.)*cream;
  for(float i=0.;i<6.;i++){
   float x=q.x*(9.+i*2.)+i+run*t*(1.+i*.24);
   float n=data(floor(x)+i*127.);
   float y=d.y+i*.033;
   if(y<n*.21){
    c=horizon*(.51-.085*i);
    if(fract(x)<.04)c*=.54;
    float lit=data(floor(x*6.)+floor(y*94.)*76.);
    if(fract(x*6.)<.46&&fract(y*94.)<.39&&lit>.61)c+=mix(teal,orange,lit)*n;
    if(abs(fract(x)-.5)<.065&&n*.21-y<.007)c+=orange*beat*3.;
   }
  }
  if(d.y<0.){
   vec3 floorP=o-d*o.y/d.y;
   float x=length(floorP.xz);
   vec2 tile=floorP.xz+vec2(run*t,0);
   vec2 f=abs(fract(tile)-.5);
   vec3 ground=mix(vec3(.046,.064,.13),vec3(.42,.14,.126),day);
   float line=code(vec2(tile.x*.11,tile.y*.087));
   ground+=teal*.29*line;
   ground+=.17*teal*step(.485,max(f.x,f.y));
   ground+=.23*orange*pow(max(0.,1.-abs(d.x-.46*sin(t*.19))),11.)*day;
   float n=data(floor(tile.x)+61.*floor(tile.y));
   ground+=mix(orange,teal,n)*.29*step(.87,n)*step(max(f.x,f.y),.37)*beat;
   vec2 groundP=floorP.xz;
   if(s==4.)groundP.x=abs(groundP.x)-1.13;
   ground*=1.-.91*exp(-2.*dot(groundP,groundP));
   c=mix(ground,c,smoothstep(6.,21.,x));
  }
 }
 if(s==3.){
  c*=.13;
  for(float i=0.;i<6.;i++){
   float y=p.y+.21*sin(p.x*3.+t+i*1.1)+.26*i-.66;
   if(abs(y)<.083){
    c+=smoothstep(.15,.43,u)*mix(orange,teal,i*.2)*code(vec2(p.x*.22-t*.21,i*.113+y*.15))*.48;
   }
  }
 }
 if(s==5.){
  vec2 id=floor(p*34.);
  float n=data(id.x+174.*id.y);
  float wipe=u*4.3-1.68+.46*p.y;
  if(u>=.72||wipe>n)c=ink*.17;
  else if(abs(wipe-n)<.044)c=orange*3.;
 }
 if(s==4.){
  vec2 scan=p-vec2(.42,-.49);
  float scanR=length(scan*vec2(1.,4.));
  c+=mix(teal,orange,smoothstep(.48,.63,u))*.008/(.008+abs(scanR-.42-.047*beat));
 }
 if(s==6.){
  vec2 q=vec2(r+.09*sin(a*5.+t),a);
  float mask=step(.45,fract(q.x*.74-t*.21));
  c+=teal*.44*mask*code(vec2(a*.31831+t*.17,q.x*.28));
 }
 if(s>=6.&&d.y<0.){
  vec3 l=o-d*o.y/d.y;
  vec2 f=vec2(abs(l.x)-mix(1.42,.747,smoothstep(89.6,97.,t)),l.z);
  c+=mix(teal,orange,step(0.,l.x))*.34*exp(-dot(f,f)*1.3);
  c+=.026*exp(-abs(l.x)*.9);
 }
 
 if(h>=.001&&d.y<-.01&&s!=2.&&s!=5.){
  vec3 l=o-d*o.y/d.y;
  if(length(l.xz)<4.){
   vec3 refl=vec3(d.x,-d.y,d.z);
   refl.x+=.018*sin(l.z*125.);
   float w=.017;
   for(int i=0;i<32;i++){
    float stepSize=world(l+refl*w);
    if(stepSize<.004){c=mix(c,mat*.55,.39*exp(-w*1.23));break;}
    if(w>3.)break;
    w+=stepSize;
   }
  }
 }
 if(h<.001){
  vec3 col=mat;
  vec3 n=vec3(0);
  for(int i=0;i<3;i++){
   vec3 e=vec3(i==0,i==1,i==2);
   n+=e*(world(v+.002*e)-h);
  }
  n=normalize(n);
  vec3 key=normalize(vec3(-.72,.92,.44)),ref=reflect(d,n);
  float rim=pow(clamp(1.+dot(n,d),0.,1.),3.);
  c=col*(vec3(.23,.24,.31)+cream*max(0.,dot(n,key))+.16*n.y);
  c+=vec3(.8,.33,.13)*rim+.47*teal*pow(max(0.,dot(ref,normalize(vec3(.84,.24,-.56)))),5.);
  c+=cream*pow(max(0.,dot(ref,key)),47.);
  if(col.b<.06&&col.r<.05){
   c+=.053*vec3(.63,.86,1)*smoothstep(.0,.034,ref.y+.42*ref.x-.17);
   c+=.042*orange*code(ref.xy*.16+t*.043);
  }
  float occ=world(v+.12*n);
  c*=.64+.36*clamp(occ*8.,0.,1.);
  if(max(col.r,col.g)>1.)c=col;
  if(s==4.&&v.x>.0)c*=.65+.55*step(.49,fract(v.y*36.-t*3.));
  if(s==5.)c=mix(c,col.g>1.?col:ink*.17,smoothstep(.51,.89,u));
  if(s==7.||s==8.)c+=teal*.14*rim;
 }
 O=vec4(c,h<.001?0.:1.);
}
