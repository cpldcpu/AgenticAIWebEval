precision highp float;
uniform vec4 R;
uniform sampler2D A[2];
#ifdef VERTEX
layout(location=0) in vec3 point;
layout(location=1) in vec2 attr;
out vec3 pos,uv,local,normal;
flat out vec3 tag;
#else
in vec3 pos,uv,local,normal;
flat in vec3 tag;
out vec4 O;
#endif
float sat(float x){return clamp(x,0.,1.);}
mat3 turn(vec3 a,float t){
 float c=cos(t);
 return mat3(c)+(1.-c)*mat3(a*a.x,a*a.y,a*a.z)+sin(t)*mat3(0,a.z,-a.y,-a.z,0,a.x,a.y,-a.x,0);
}
vec3 up=vec3(0,1,0),pole=vec3(0,.391,.9204);
mat3 basis(vec3 d){
 vec3 f=normalize(d),x=normalize(cross(f,up));return mat3(x,cross(x,f),f);
}
vec3 eye,light;
float t,zoom,night;
mat3 view,solar,spin;
void cam(vec3 a,vec3 b,float z){
 eye=a;view=basis(b-a);zoom=z;
}
vec2 pad(vec2 id){return id*24.+sin(mat2(12,4,5,21)*id)*5.7+vec2(min(id.y,0.)*6.,0);}
float sizeOf(vec2 id){return id.y<-.5&&id.x<.5?.62:1.;}
float rnd(vec2 p){return texture(A[0],p/256.).x;}
float fb(vec2 p){
 float s=0.,a=.5;
 for(int i=0;i<7;i++){
  s+=a*rnd(p);a*=.54;p=mat2(1.6,1.3,-1.3,1.6)*p;
 }
 return s;
}
float hash(vec2 p){return textureLod(A[0],(p+.5)/256.,0.).x;}
vec2 ground(vec2 x){
 vec2 id=clamp(round(vec2(x.x-.25*min(x.y,0.),x.y)/24.),vec2(-3),vec2(2));
 float g=length(x-pad(id))/sizeOf(id);
 float a=x.x-.25*min(x.y,0.)+sin(x.y*.08)*1.6;
 float lane=abs(abs(a+12.)-24.);
 float track=min(lane+max(0.,abs(x.y+10.)-57.)*.53,abs(x.y+11.-3.*sin(x.x*.064)));
 return vec2(g,min(track,abs(length(x+vec2(12.,173.))-103.)));
}
void setup(){
 t=R.x;
 float u=(t-72.)*.023;
 spin=turn(pole,u);
 night=smoothstep(48.,61.,t);
 light=normalize(vec3(1,mix(.68,.07,smoothstep(24.,46.,t)),.28));
 solar=basis(-light);
 if(t<8.)cam(vec3(11,9.+t*.32,3),vec3(0,14.6-t*.39,0),2.5);
 else if(t<16.)cam(vec3(6,1.2,(t-16.)*.47-2.),vec3(0,7,0),.8);
 else if(t<28.)cam(vec3(t-20.,6.3,122),vec3(0,10.9,0),4.76);
 else if(t<40.)cam(vec3(62,36.+(t-28.)*5.7,117.-(t-28.)*6.),vec3(-12,3,-14),1.22);
 else if(t<48.)cam(vec3(-18,10,12.-.34*t),vec3(0,12,3),1.67);
 else if(t<60.)cam(vec3(66,2.4,10),vec3(0,10,0),1.1);
 else if(t<72.)cam(vec3(10.+(t-66.)*.72,1,-7),vec3(10.+(t-66.)*.72,14,1),.59);
 else if(t<96.){
  cam(vec3(9,1,-14),vec3(12,10,5),.69);
  float q=sat((t-82.)/6.);
  view=turn(pole,.023*(3.*q*q+max(0.,t-88.)))*view;
 }else {cam(vec3(11,9,3),vec3(0,14.4,0),2.5);view=turn(pole,.023*(t-96.))*view;}
}
#ifdef VERTEX
void main(){
 setup();
 if(R.w==2.||R.w==4.){
  gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,1,1);return;
 }
 if(R.w>=5.){
  vec2 q=vec2(gl_VertexID/2,gl_InstanceID+gl_VertexID%2)-768.;
  vec2 x=q*(.113+pow(abs(q)*.0013,vec2(8))*.26);
  x+=.092*vec2(hash(q),hash(q-41.));
  vec2 g=ground(x);
  float a=fb(x*.051),b=fb(x*.39),rock=rnd(x*4.);
  float z=min(g.x-4.,g.y-2.65);
  float y=smoothstep(.0,.99,z+.64*b)*(2.7*(a-.5)+.32*(b-.5)+.095*smoothstep(.72,.95,rock))+.018*(rock-.5);
  pos=vec3(x.x,y,x.y);
 }else{
 vec2 id=vec2(gl_InstanceID%6,gl_InstanceID/6)-3.;
 if(eye.x>0.)id.x=-1.-id.x;
 if(eye.z>0.)id.y=-1.-id.y;
 vec2 center=pad(id);
 vec3 p=point;
 if(R.w!=3.&&dot(id+.5,id+.5)>10.&&attr.x>=0.){gl_Position=vec4(2,2,2,1);return;}
 tag=vec3(attr,hash(round(center/24.)));uv=p;
 vec3 axis=normalize(mix(normalize(vec3(.64-.92*smoothstep(3.,25.,t),.68,.7)),turn(pole,(max(60.,t)-72.)*.023)*normalize(vec3(.52,1,.48)),smoothstep(48.,60.,t)));
 mat3 el=turn(vec3(1,0,0),acos(axis.y));
 normal=turn(up,atan(axis.x,axis.z))*el*vec3(-p.x/9.6,1,-p.z/9.6);
 if(tag.x>1.5)p=el*p+7.*up;
 if(tag.x>.5)p=turn(up,atan(axis.x,axis.z))*p;
 local=p-7.*up;
 p*=sizeOf(id);p.xz+=center;pos=p;
 }
 vec3 p=pos;
 if(R.w==3.)gl_Position=vec4(local*solar/10.,1);
 else if(R.w==1.||R.w==6.)gl_Position=vec4((p*solar)/vec3(96,96,150),1);
 else{
  p=(p-eye)*view;
  gl_Position=vec4(p.xy*zoom*vec2(1.125,2),p.z*1.0001-.15,p.z);
 }
}
#else
float shadow(vec3 p,vec3 n,bool ground){
 vec3 q=((ground?p:local)+n*(ground?.078:.008))*solar;
 if(ground&&max(abs(q.x),abs(q.y))>95.)return 1.;
 q=q/(ground?vec3(192,192,300):vec3(20))+.5;
 float shade=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
  vec3 b=q+vec3(i,j,0)*(ground?.00055:.00047);
  b.y=(b.y+(ground?0.:1.))*.5;
  shade+=texture(B,b);
 }
 return shade/9.;
}
vec3 stars(vec3 d){
 vec3 e=d*spin;
 // dust lanes are fixed in the rotating sky
 float stretch=smoothstep(72.,82.,t)*(1.-smoothstep(82.,88.,t));
 float m=dot(e,vec3(.96,-.09,.275));
 vec2 p=vec2(dot(e,vec3(0,.61,-.79)),m);
 p.x-=.09;
 float a=fb(p*6.),b=fb(p*24.+a),r=length(p*vec2(.72,1.55));
 float band=exp(-r*3.4),dust=smoothstep(.04,.44,abs(m+.28*a-.167)*2.1+b*.86+fb(p*124.)*.36-.52);
 float core=exp(-length(p*vec2(1.2,3.5))*7.);
 vec3 c=vec3(.008,.012,.021)+vec3(.05,.033,.016)*exp(-d.y*9.);
 vec3 glow=vec3(.103,.091,.128)*band+vec3(1,.484,.194)*core;
 c+=glow*mix(.13,1.36,dust)*(.48+fb(p*213.));
 for(float i=1.;i<5.;i++){
  vec2 sky=e.xz/(1.+e.y);
  float fleck=rnd(sky*619.*i+73.*i);
  c+=mix(vec3(.4,.61,1),vec3(1,.42,.3),rnd(sky*187.*i))*pow(fleck,16.)*(.037+2.32*band*dust+core);
 }
 vec3 w=e*basis(pole);
 vec2 l=vec2(atan(w.x,w.y)/6.2831853,acos(clamp(w.z,-1.,1.)));
 float len=.297*stretch;
 c=mix(c,vec3(.006,.009,.015)+vec3(.048,.038,.034)*band,.92*stretch);
 float px=.64/(zoom*R.z);
 for(float i=0.;i<12.;i++){
  float row=l.y*153.+i*.381;
  float y=floor(row)+i*31.;
  float x=l.x*6.+hash(vec2(y,41));
  vec2 k=vec2(mod(floor(x),6.)+i*14.,y);
  float q=hash(k);
  vec2 f=vec2((fract(x)-.5+.37*(hash(k+23.)-.5))*length(w.xy)*1.047198,(fract(row)-.5+.64*(hash(k-8.)-.5))/153.);
  float mag=pow(q,5.)*(.58+band*dust*3.4)+.006;
  float width=.00031+mag*.00059;
  f.x=max(0.,abs(f.x)-len*length(w.xy)*1.047198);
  float radius=width*width+px*px;
  float g=dot(f,f)/radius;
  c+=mix(.12,1.,smoothstep(.0,.09,length(w.xy)))*mix(vec3(.43,.64,1),vec3(1,.71,.44),hash(k+77.))*mag*(exp(-g)*3.+.16*exp(-g*.14))*width*width/radius/(1.+len*9.);
 }
 return c;
}
void main(){
 if(R.w==4.){
  vec2 u=gl_FragCoord.xy/R.yz;
  vec3 c=textureLod(A[1],u,0.).rgb;
  for(float i=2.;i<8.;i++)c+=textureLod(A[1],u,i).rgb*.022;
  c=max(c,vec3(0));
  c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
  c*=1.02-.47*dot(u-.5,u-.5);
  O=vec4(pow(c,vec3(.48))*sat(R.x)*sat(104.-R.x)+(hash(gl_FragCoord.xy)-.5)/125.,1);return;
 }
 if(R.w==6.||R.w==1.||R.w==3.)return;
 setup();
 vec3 d=normalize(view*vec3((gl_FragCoord.xy-R.yz*.5)/R.z,zoom));
 vec3 sun=vec3(1,.9,.79)*mix(vec3(1),vec3(1,.37,.11),smoothstep(28.,49.,t));
 float r=length(d-light);
 vec3 c,p=pos,n;
 bool floorhit=R.w>1.;
 if(R.w==2.&&d.y>-.021+.022*(fb(d.xz*14.)-.5)){
  c=mix(vec3(.26,.55,.99),vec3(.004,.023,.1),1.-exp(-4.7*max(0.,d.y)));
  c+=sun*(.024/(r*r+.002)+80.*(1.-smoothstep(.004,.006,r)));
  c=mix(c,vec3(1,.247,.057)*exp(-d.y*12.)+vec3(.023,.037,.18)+vec3(.25,.048,.095)*exp(-abs(d.y-.19)*18.),smoothstep(43.,52.,t));
  if(night<1.){
   vec2 v=d.xz/(max(.0,d.y)+.08);
   float cloud=fb(v*vec2(2.,6.)+t*.039);
   float haze=smoothstep(.59,.87,cloud)*smoothstep(.01,.08,d.y);
   c+=sun*haze*(.11+.28*smoothstep(35.,46.,t))*max(0.,1.-night);
   c+=sun*(.16/(r+.04))*smoothstep(36.,43.,t)*(1.-smoothstep(44.,50.,t));
  }
  if(night>0.)c=mix(c,stars(d),night);
  if(d.y<.26){
   vec2 hor=normalize(d.xz);
   for(float i=1.;i<=3.;i++){
    vec2 v=hor*6.+8.9*i;
    float u=dot(hor,vec2(cos(i*1.72),sin(i*1.72)));
    float ridge=fb(v*1.8);
    float high=exp(-abs(u)*6.);
    float mountain=(.134+.045*ridge)*high+(.053+ridge*.078)*(.91-i*.2)-.019*i;
    if(d.y<mountain){
     // steep gullies near the crest, softer bands on the lower slopes
     float y=mountain-d.y;
     vec2 st=vec2(u*19.-y*9.*tanh(u*23.),y*9.);
     float f=fb(st+ridge);
     float vein=fb(st*6.+f*4.);
     float rocks=fb(v*52.+d.y*207.);
     float cliff=.56*f+.36*vein+.26*rocks;
     vec3 dust=mix(vec3(.015,.01,.023),vec3(.205,.107,.079),smoothstep(.31,.9,cliff+.15*tanh(u*37.)));
     dust*=.45+.84*rocks;
     dust=mix(dust,vec3(.57,.48,.42),smoothstep(.145,.169,d.y+(cliff-.58)*.062)*(1.-smoothstep(27.,40.,t)));
     dust=mix(dust,vec3(.122,.07,.053)*(.49+fb(vec2(u*8.,d.y*156.))),1.-smoothstep(-.02,.04,d.y+f*.038-.035));
     c=mix(dust,c,.34-i*.094)*mix(1.,.04,night);
    }
   }
  }
 }else{
  float ao=1.,spec=0.,hot=0.;
  vec3 al=vec3(.86,.85,.82);
  if(floorhit){
   n=up;
   if(R.w==2.)p=eye-d*eye.y/d.y;
   else n=normalize(cross(dFdx(p),dFdy(p)));
   vec2 x=p.xz,g=ground(x);
   float grit=fb(x*3.1);
   float path=1.-smoothstep(1.7,3.2,min(g.x-3.,g.y)+1.4*(grit-.5));
   float gravel=textureLod(A[0],x*.17,log2(length(eye-p)*46./(R.z*zoom*sqrt(-d.y)))).x;
   n=normalize(n+vec3(gravel-.5,.46,grit-.5)*vec3(.44,.8,.39));
   al=mix(vec3(.29,.145,.089),vec3(.48,.31,.2),path)*(.34+fb(x*.086));
   al*=.26+.41*grit+.79*gravel;
   al*=1.-path*.35*(1.-smoothstep(.04,.17,abs(abs(g.y-1.)-.18)));
   al*=1.-.22*smoothstep(.02,.32,p.y)*(1.-path);
   al*=1.+path*.26*(rnd(vec2(g.y*9.,x.y*.44))-.5);
   al*=.94+.23*smoothstep(.58,.8,rnd(x*5.));
   ao=smoothstep(2.4,5.4,g.x);
  }else{
   n=normalize(cross(dFdx(pos),dFdy(pos)));
   al*=tag.y;
   float l=length(uv.xz);
   ao=(.42+.58*smoothstep(0.,6.,p.y))*(.76+.24*smoothstep(1.7,4.,length(local)));
   float k=max(0.,dot(reflect(d,n),light));
   spec=.19*pow(k,30.);
   if(tag.x>2.5){
    float row=l*1.5;
    vec2 h=vec2(row,atan(uv.x,uv.z)*max(1.,floor(row)+1.)*1.2732395);
    float panel=hash(floor(h));
    vec2 a=abs(fract(h)-.5);
    vec2 width=clamp(fwidth(h),.003,.4);
    vec2 seam=1.-smoothstep(vec2(0),width+.008,.5-a);
    float gap=max(seam.x*.009/width.x,seam.y*.009/width.y);
    n=normalize(normal);
    
    float pin=length(a-vec2(.4));
    float bolts=1.-smoothstep(.015,.021+length(width),pin);
    al*=1.-.86*bolts*(.02/(.02+length(width)));
    vec3 refl=reflect(d,n);
    float glint=max(0.,dot(refl,light));
    al*=max(.3,1.-gap*1.5)*(.63+.14*panel+.1*(fb(uv.xz*2.)-.55));
    al*=.56+.44*smoothstep(0.,6.,l);
    al*=mix(vec3(1,.84,.68),vec3(.83,.9,1),smoothstep(-.55,.65,refl.y));
    spec=(.8+.34*panel)*(.55*pow(glint,4.)+2.6*pow(glint,26.));
    al+=vec3(.072,.086,.102)*smoothstep(-.5,.9,refl.y)+.11*exp(-abs(refl.y-.33)*4.);
   }
   if(tag.x==2.&&l>5.9){
    float angle=atan(uv.x,uv.z)*7.6394;
    al*=.85+.22*hash(vec2(floor(angle),5));
    float dist=length(vec2(abs(fract(angle)-.5)-.38,abs(uv.y-3.46)-.22));
    al*=.66+.34*smoothstep(.01,.026,dist);
   }
   al*=.92+.08*rnd(uv.xz*8.+uv.y*5.);
   if(tag.x<1.5){
    vec3 u=abs(uv);
    if(tag.x<.5&&u.y<1.52&&u.x>2.&&u.z<.3)al*=.58+.35*smoothstep(.04,.07,abs(u.y-1.29));
    if(tag.x>.5&&abs(uv.z+2.51)<.019&&u.y>3.37&&u.y<4.8){
     al*=.42+.58*smoothstep(.008,.028,abs(fract(u.x/1.14)-.09));
     if(u.x<.68&&u.x>.42&&u.y<4.11&&u.y>3.95)al=vec3(.96,.43,.015);
    }
    if(tag.x>.5&&u.x>2.76&&u.y>3.32&&u.y<6.12){
     float panel=abs(fract((u.y-3.32)*.76)-.5);
     al*=.63+.37*smoothstep(.004,.012,min(abs(u.z-.54),.5-panel));
     if(u.z<.5&&abs(panel-.4)<.035)al*=.38+.62*smoothstep(.022,.035,abs(u.z-.46));
    }
    if(tag.x>.5&&abs(u.y-2.99)<.21)al*=.92+.08*smoothstep(.0,.04,abs(fract(atan(uv.x,uv.z)*5.093)-.5));
   }
   if(tag.y<0.)al=vec3(.84,.34,.018);
   if(tag.x<1.5){
    ao*=mix(.45,1.,smoothstep(1.7,3.8,length(local)));
    if(tag.x>.5&&abs(uv.x)>2.&&uv.y>3.3&&uv.y<6.2)al*=.67+.33*smoothstep(.01,.04,abs(abs(uv.z)-.61));
   }
   hot=length(local-vec3(.58,-2.3,-2.52));
   if(tag.x<1.5)hot=length(uv-vec3(.58,4.7,-2.52));
  }
  float shade=night<1.?shadow(p,n,floorhit||tag.x<0.):0.;
  vec3 fill=mix(vec3(.19,.11,.08),vec3(.22,.343,.55),n.y*.5+.5);
  if(!floorhit){
   float edge=smoothstep(tag.x==2.?1.9:1.75,tag.x==2.?6.:3.4,length(uv.xz));
   float rim=pow(1.-sat(dot(n,-d)),4.);
   if(tag.x<2.5){
    float back=1.-smoothstep(-.55,.07,n.y);
    fill=mix(fill,vec3(.31,.36,.48),back*edge*edge*.53);
    ao*=mix(1.,.34+.91*edge,back);
   }
   fill+=vec3(.14,.22,.35)*rim;
  }
  vec3 ambient=al*fill*ao*.56;
  c=ambient+sun*shade*(al*max(0.,dot(n,light))*1.13+spec);
  c=mix(c,vec3(.159,.102,.087),1.-exp(-.0017*length(p-eye)));
  c*=1.-.87*smoothstep(45.,54.,t-.34*p.y);
  vec3 lamp=vec3(1,.38,.095);
  if(!floorhit){
   float seed=tag.z;
   if(seed>.66)lamp=vec3(.08,.98,.46);
   if(seed<.34)lamp*=.14;
  }
  c=mix(c,ambient*.158+vec3(.001,.001,.002)+lamp*(hot>0.?.075/(.003+hot*hot):.0),night);
 }
 O=vec4(c,1);
}
#endif
