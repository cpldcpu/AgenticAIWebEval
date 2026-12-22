precision highp float;
precision highp int;
precision highp sampler2D;
uniform sampler2D B[6];
uniform vec4 R[11];
out vec4 O;
const float pi=3.14159265;
float sat(float x){return clamp(x,0.,1.);}
vec3 hash(vec3 p){
 uvec3 q=uvec3(ivec3(floor(p)))*uvec3(1597334673u,3812015801u,2798796415u);
 q=(q.x^q.y^q.z)*uvec3(1597334673u,3812015801u,2798796415u);
 return vec3(q>>8)/16777216.;
}
// gradient noise with derivatives: x value, yz gradient. Pass 5 draws 128 cells of it, later passes read them
vec3 noise(vec2 p){
#if PASS%5>0
 return textureLod(B[5],p/128.,0.).xyz+vec3(.5,0,0);
#else
 vec2 f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.),v=30.*f*f*(f*(f-2.)+1.);
 vec3 s=vec3(.5,0,0);
 for(int i=0;i<4;i++){
  vec2 o=vec2(i&1,i>>1),w=mix(1.-u,u,o),g=1.4*hash(vec3(mod(p+o+64.,128.)-64.,0)).xy-.7;
  float a=dot(g,f-o);
  s+=vec3(a*w.x*w.y,g*w.x*w.y+a*(2.*o-1.)*v*w.yx);
 }
 return s;
#endif
}
float fbm(vec2 p,int n){
 float s=0.,a=.5;
 for(int i=0;i<n;i++){s+=a*noise(p).x;p=mat2(1.6,-1.2,1.2,1.6)*p+7.;a*=.5;}
 return s;
}
#if PASS==0
// stripes along dir, blended over jittered cells: x height, yz gradient
vec3 gully(vec2 p,vec2 dir){
 vec3 s=vec3(0);
 float w=0.;
 for(int i=0;i<16;i++){
  vec2 o=vec2(i%4,i/4)-1.,v=fract(p)-o-.5*hash(vec3(floor(p)+o,1)).xy;
  float g=exp(-2.*dot(v,v)),m=dot(v,dir)*2.*pi;
  w+=g;
  s+=g*vec3(cos(m),-sin(m)*dir);
 }
 return s/w;
}
void main(){
 vec2 p=gl_FragCoord.xy/128.;
 vec3 n=vec3(0),h=n;
 float a=1.,f=.17;
 mat2 m=mat2(1);
 for(int i=0;i<3;i++){
  vec3 v=noise(m*p*f+7.);
  // sharp crests
  float s=v.x-.5,q=sqrt(s*s+.0008);
  n+=a*vec3(1.-3.*q,-3.*s/q*v.yz*m*f);
  m*=mat2(.8,.6,-.6,.8);
  a*=.42;f*=2.1;
 }
 a=.5;f=1.3;
 vec2 dir=n.zy*vec2(1,-1);
 dir/=.35+length(dir);
 for(int i=0;i<6;i++){
  h+=gully(p*f,dir+h.zy*vec2(1,-1)*.13)*a*vec3(1,f,f);
  a*=.48;f*=2.;
 }
 float base=n.x-1.05,y=base*2300.+h.x*700.*length(dir)*smoothstep(-.1,.3,base);
 // hard and soft strata: cliffs and ledges
 y+=9.*(noise(vec2(y*.017+p.x*.5,p.y*.6)).x-.5);
 // glaciers fill the valleys
 float ice=90.+170.*fbm(p*.21,3),k=70.;
 float e=max(k-abs(y-ice),0.)/k;
 O=vec4(max(y,ice)+e*e*k*.25,h.x,smoothstep(-20.,60.,y-ice),y-170.);
}
#endif
#if PASS==1
float seed;
// a different offset per pixel, a low-discrepancy sequence over frames
float rnd(){
 seed++;
 return fract(hash(vec3(gl_FragCoord.xy,seed)).x+R[0].w*(mod(seed,2.)<1.?.7549:.5698));
}
vec3 sun,T,light;
float J,time;
float rim,D;
int Z,Q;
// distance to the nearest and second nearest of jittered cell centres, and a hash
vec3 cells(vec3 p,int n){
 vec3 s=vec3(9);
 for(int i=Z;i<n;i++){
  vec3 o=floor(p)+vec3(i%3-1,i/3%3-1,(i/9+1)%3-1),h=hash(o);
  float d=length(o+h-p);
  if(d<s.x)s=vec3(d,s.x,h.x);else s.y=min(s.y,d);
 }
 return s;
}
vec4 land(vec2 p){return textureLod(B[0],p/32768.,0.);}
// the sea, seen from distance t: two sizes of the wave tile, turned against each other
// x height, yz gradient, w the roughness of the waves too small to be seen
vec4 sea(vec2 p,float t){
 const mat2 m=mat2(.8,.6,-.6,.8);
 // currents bend the crests, gusts roughen the water in patches
 float l=log2(t*.02),g=.3+1.4*smoothstep(.36,.62,fbm(p*.03+time*.04,3));
 vec4 a=J==2.?vec4(0):textureLod(B[4],(p+6.*noise(p*.02).yz)/64.,l),
 // the long waves carry the short ones
 b=textureLod(B[4],m*(p-a.yz)/9.,l+2.8);
 a.w-=dot(a.yz,a.yz);
 b.w-=dot(b.yz,b.yz);
 a+=g*vec4(b.x*.14,b.yz*m,b.w*g);
 // crests are sharper than troughs
 a.yz*=1.+.8*a.x;
 return a;
}
// distance from the ground, or from the ice of the cave
float map(vec3 p,float t){
 if(J==2.){
  vec2 q=p.xy-vec2(3.*sin(p.z*.11),2.6+.8*sin(p.z*.17));
  float r=length(q*vec2(.62,1.))-3.2-.9*sin(p.z*.23+q.x*.3),a,b=p.y+.85-.16*abs(q.x)-.8*fbm(p.xz*.4,3);
  if(b<.4||r>-.8){
   // gravel below, scallops all around
   vec3 k=p+.35*sin(p.yzx*1.7);
   bool f=b<-r;
   a=cells(f?p*4.:k*vec3(.9,1.1,.5),27).x;
   a=1.-a*a;
   if(f){b-=.16*a+.05*fbm(p.xz*13.,3);rim=-1.;}
   else{
    r-=.38*a;
    rim=1.-a;
    if(t<30.&&Q>9){a=cells(k*vec3(2.3,2.5,1.3)+7.,27).x;a*=a;r-=.11*(1.-a);rim+=a*.6;}
   }
  }
  return min(-r,b);
 }
 vec4 c=land(p.xz);
 float h=J<1.?c.x:c.w;
 if(c.z>0.&&t<4e3&&p.y-h<30.)h+=c.z*(24.*(fbm(p.xz/43.,t<9e2?7:4)-.5)+2.*noise(vec2(p.y*.17,dot(p.xz,vec2(.02)))).x-1.);
 if(R[1].w<1.&&t<9e2&&p.y-h<4.){
  // sastrugi: the wind cuts layers of old snow into tongues
  vec2 q=p.xz*mat2(.8,.6,-.6,.8)*vec2(.13,.4);
  q.x+=1.7*noise(q*.4).x;
  float a=noise(q).x,b=noise(q*2.3+a*2.).x,e=noise(q*vec2(5.,7.)+b*3.).x;
  h+=(1.-c.z)*(.5*noise(q*.17).x+.24*smoothstep(.45,.62,a)+.13*smoothstep(.44,.6,b)*a+.035*smoothstep(.4,.7,e)+.012*fbm(p.xz*9.,3));
 }
 if(J<1.&&R[1].w>0.&&p.y-h<4.){
  vec2 q=p.xz*mat2(.8,.6,-.6,.8)/vec2(160,26);
  q+=.5*fbm(q*vec2(2.,.7),4);
  vec3 v=cells(vec3(q,1.5),9);
  h-=(1.-c.z)*28.*smoothstep(.0,.13,fbm(p.xz*.0011,3)-.47)*smoothstep(.16,.0,v.y-v.x)*step(.3,v.z);
 }
 if(J>0.)if(p.y>2.)h=max(h,1.);else{
  float f;
  if(J==3.)f=.12*(fbm(p.xz*vec2(.5,.13),6)-.66);
  else{
   // the floes drift
   vec2 x=p.xz+vec2(.3,.12)*(mod(time,12.)-6.),q=x/(J<2.?37.:9.);
   q+=.25*fbm(q*3.,5)+1.3*noise(q*.35).x;
   vec3 v=cells(vec3(q,1.5),9);
   float g=J<2.?.02+.8*smoothstep(.4,.55,fbm(x*.007,4)):.55+smoothstep(.38,.52,fbm(x*.03,3));
   f=min((v.y-v.x-g)*4.,.35+.3*v.z);
   v=cells(vec3(x/(J<2.?6.:2.1)+fbm(x,3)*.4,3.5),9);
   f=max(f,min((v.y-v.x-.35-.4*step(.6,v.z)-g*.4)*2.,.2));
   // ice floats: a clear step out of the water, then pressure ridges and wind crust
   if(f>0.)f+=smoothstep(0.,.06,f)*(.22+max(0.,fbm(x,3)-.3)*1.6*smoothstep(.08,.0,abs(noise(x*.021).x-.5))+.4*fbm(x*mat2(.3,-.2,.15,.4)+3.*fbm(x*.2,3),4));
   // and it rides on the long waves
   f+=textureLod(B[4],(p.xz+6.*noise(p.xz*.02).yz)/64.,5.).x/(1.+t*t*.0004)-.25;
  }
  h=max(h,f);
 }
 return p.y-h;
}
// one loop finds the surface and then its normal, so that map is compiled once
vec3 N;
float H;
// precision follows the length of the whole path, D is the part before this ray
float march(vec3 o,vec3 d,float t,float far,int n){
 float e=0.;
 vec3 q=vec3(0);
 N=vec3(0,1e-9,0);H=0.;
 for(int i=Z;i<n;i++){
  vec3 p=o+d*t;
  float h=map(p+q,t+D);
  if(e>0.){
   N+=q*(h-H);
   if(q.z>0.)return t;
   q=q.zxy;
  }else{
   if(t>=far||h<.0004*(t+D)){
    H=h;
    if(t>=far)return far;
    e=max(J==2.?.02:.03,(t+D)*.0012);
    q.x=e;n=i+5;
   }else{
    if(p.y>1900.&&d.y>0.)return far;
    t=min(far,t+h*.6+(n<99?.012:n<200?.05:.001)*t);
   }
  }
 }
 return n<200&&J!=2.?far:t;
}
// single scattering through a curved atmosphere (a parabola), up to s metres
float top(float y,float dy){return 6.4e6*(sqrt(dy*dy+max(0.,6e4-y)/3.2e6)-dy);}
vec3 dens(vec3 p){
 float y=p.y+dot(p.xz,p.xz)/1.27e7;
 return vec3(exp(-y/8e3),R[3].w*exp(-y/9e2),max(0.,1.-abs(y-25e3)/15e3));
}
vec3 ext(vec3 q){return exp(-q.x*vec3(5.8,13.5,33.1)*1e-6-q.y*4.4e-6-q.z*vec3(.65,1.88,.085)*1e-6);}
vec3 path(vec3 p){
 vec3 v=vec3(0);
 float m=top(p.y,sun.y+dot(p.xz,sun.xz)/6.4e6)/8.;
 for(int j=0;j<8;j++)v+=m*dens(p+sun*m*(float(j)+.5));
 return v;
}
vec3 atm(vec3 o,vec3 d,float s){
 vec3 q=vec3(0),c=q;
 float l=min(s,top(o.y,d.y)),mu=dot(d,sun),x=0.;
 for(int i=Z;i<Q;i++){
  float z=(float(i)+1.)/float(Q);
  z*=z*l;
  float ds=z-x;
  vec3 p=o+d*(x+ds*.5),e=dens(p),v=q+e*ds*.5+path(p);
  c+=ds*ext(v)*(e.x*vec3(5.8,13.5,33.1)*.06*(1.+mu*mu)+e.y*4.*(.048/pow(1.58-1.52*mu,1.5)+.03));
  c+=ds*ext(q)*e.x*vec3(4,12,33)*.012*exp(-6.*max(0.,.1-sun.y));
  q+=e*ds;x=z;
 }
 T=ext(q);
 return c*1e-6*R[5].w;
}
vec3 sky(vec3 o,vec3 d,vec3 c){
 d.y=abs(d.y)+.01;
 if(J==4.){
  // light along the field lines between 95 and 260 km
  float j=rnd();
  for(int i=Z;i<Q*3;i++){
   float h=(float(i)+j)/float(Q*3);
   vec2 q=d.xz*(1.+h*1.7)/d.y;
   q+=.5*noise(q*.7+time*.02).yz;
   vec3 n=noise(q*.45+vec2(3.3,time*.013));
   float a=exp(-abs(n.x-.5)*26.)*(.3+noise(q*7.+time*.1).x*noise(q*19.).x*2.5);
   c+=T*a*mix(vec3(.34,.95,.2)*exp(-h*7.)+vec3(.6,.1,.4)*exp(-h*50.),vec3(.35,.05,.3)*exp(-h*3.)*.25,smoothstep(.1,.5,h))*smoothstep(0.,.05,h)*3./float(Q*3);
  }
 }
 // cirrus, seven kilometres up
 float l=7e3/d.y;
 vec3 p=o+d*l;
 vec2 q=p.xz*vec2(.00006,.00016)+time*.002;
 q+=.5*noise(q*2.).x;
 float a=smoothstep(.42,.9,fbm(q*1.7,7))*exp(-l/9e4);
 float mu=dot(d,sun);
 return mix(c,ext(path(p))*R[5].w*(.05+.02/(1.1-mu))+c,a*.8);
}
// light coming out of clear ice: p on the surface, r the refracted ray
vec3 inside(vec3 p,vec3 r){
 vec3 c=vec3(0),amb=light*max(sun.y,.03)*.25+vec3(.10,.17,.26)*R[5].w*.02;
 float j=rnd(),k=.1+smoothstep(.35,.7,noise(p.xz*.6).x);
 for(int i=Z;i<18;i++){
  float z=i>0?(float(i)+j)/18.:0.;
  z*=z*3.;
  vec3 q=p+r*z;
  vec3 v=cells(q*vec3(.45,.8,.3)+.2*fbm(q.xz*1.3,5),27);
  vec3 u=cells(q*vec3(1.7,1.2,1.7)+9.,27);
  float s=i>0?smoothstep(.03,.0,v.y-v.x)*v.z+.6*smoothstep(.03,.0,u.y-u.x)*step(.8,u.z):2.*smoothstep(.02*k,.0,v.y-v.x);
  // methane, frozen as it rose
  v=cells(vec3(q.xz*2.3,.5),9);
  z=v.z*9.-q.y*6.;
  s+=1.6*smoothstep(.0,.05,(.12+.35*v.z)*(.4+.8*hash(vec3(z,v.z*99.,3)).x)-v.x+.2*noise(q.xz*9.).x-.1)*step(.55,fract(z))*step(.52,noise(q.xz*.4).x);
  c+=amb*(s*.5+.012)*exp((q.y-p.y)*vec3(2.,.6,.45));
 }
 return c;
}
void main(){
 float j=R[1].w;
 J=floor(j/2.);sun=R[5].xyz;time=R[0].x;
 mat3 m=mat3(R[2].xyz,R[3].xyz,R[4].xyz);
 vec2 v=(2.*(floor(gl_FragCoord.xy)+fract(R[0].w*vec2(.7549,.5698)))-R[0].yz)/R[0].z;
 vec3 o=R[1].xyz,d=normalize(m*vec3(v,R[2].w)),c=vec3(0),w=vec3(1);
 float depth=1e6;
 Z=int(min(time,0.));D=0.;
 light=ext(path(o))*R[5].w;
 vec3 next=vec3(0),lit=next;
 bool shade=false;
 int n1=220;
 for(int b=Z;b<5&&w.g>.02;b++){
  // full care for what is seen directly or in a mirror
  bool see=n1>99;
  Q=see?14:6;
  float far=see?6e4:7e3,pl=1e9,t;
  if(J>0.&&d.y<0.){
   pl=max(0.,o.y)/-d.y;
   // the surface moves up and down
   if(b<1&&J!=3.)for(int i=Z;i<4;i++)pl=max(0.,o.y-sea(o.xz+d.xz*pl,1.).x/(1.+pl*pl*.0004))/-d.y;
  }
  t=march(o,d,b<1?.05:.02,min(far,pl),n1);
  bool miss=t>=far||J==2.&&o.z+d.z*t>60.;
  if(shade){
   // a ray towards the sun has ended: go on with the bounce
   if(miss)c+=lit;
   shade=false;
   d=next;
   continue;
  }
  if(b<1&&!miss)depth=t;
   if(b<1&&J!=2.){
   // spindrift on the snow, fog in the valleys and on the water: R[4].w is its height
   float f=R[4].w,l=min(t,390.*f),x=0.,mu=dot(d,sun),j=rnd();
   for(int i=Z;i<16;i++){
    float z=(float(i)+j)/16.;
    z*=z*l;
    vec3 p=o+d*z;
    vec4 g=land(p.xz);
    vec2 q=(p.xz*mat2(.8,.6,-.6,.8)+vec2(time*7.,0))/f;
    float a=(p.y-max(0.,J<1.?g.x:g.w))/f,e=exp(-max(0.,a-.5))*smoothstep(.4,.74,fbm(vec2(q.x*.08,q.y*.22+a*.4),4))*.04/f*(z-x);
    c+=w*e*(light*.05/pow(1.58-1.52*mu,1.5)+R[5].w*vec3(.01,.016,.02));
    w*=exp(-e);
    x=z;
   }
  }
  if(see&&J!=2.||miss){
   vec3 a=atm(o,d,miss?1e7:t);
   if(miss)a=sky(o,d,a);
   c+=w*a;w*=T;
   if(miss&&see)c+=w*(b<1?12.*smoothstep(.99995,.99999,dot(d,sun)):R[5].w*5.*exp(1e3*(dot(d,sun)-1.)));
  }
  if(miss)break;
  D+=t;
  vec3 p=o+d*t,n;
  vec4 W=vec4(0);
  // the black ice has broken up: sheets with open water between them
  float lead=J==3.?R[1].w<7.?smoothstep(.483,.485,fbm(p.xz*.045+3.,6)):0.:1.;
  float F;
  n=normalize(N);
  if(t>=pl&&H>0.){
   // the sea, or its frozen skin
   if(b<1&&lead>.5)depth=-t;
   W=lead*sea(p.xz,D);
   n=normalize(vec3(-W.y,1,-W.z)+(.008+sqrt(W.w))*(vec3(rnd(),.5,rnd())-.5));
  }
  F=.02+.98*pow(1.-max(0.,-dot(d,n)),5.);
  if(t>=pl&&H>0.||J==2.&&rim>=0.){
   vec3 r=refract(d,n,.76),a=J==2.?exp(-4.*H)*noise(p.xz*4.).x*vec3(.02,.08,.1):light*vec3(.0005,.003,.0045)+R[5].w*(J==3.?.1:exp(-10.*H)+1.3*max(0.,W.x+.1))*vec3(0,.006,.007);
   if(lead<1.&&b<1)a=mix(inside(p,r),a,lead);
   if(t<pl){
    // glacier ice: the light that filters down through it, seen through the lens of each scallop
    vec3 q=p+r*1.9;
    float l=.045*(60.-q.z)-1.+4.*fbm(q.zx*.17+q.y*.1,4)-.3*q.y;
    a=.8*exp(-(.35+.5*l+.5*sqrt(l*l+.5))*vec3(2.4,.6,.42))
     *(.45+.6*fbm(vec2(q.y*2.+q.z*.3,q.z*.1),5))*(.35+.75*rim*rim)*max(.35,.55+.6*dot(n,vec3(.2,-.3,.93)));
   }
   c+=w*(1.-F)*a;
   w*=F;
   d=reflect(d,n);
   if(t<pl)d=normalize(d+.15*(vec3(rnd(),rnd(),rnd())-.5));
   if(t>=pl)d.y=abs(d.y);
   o=p+n*.01;
   n1=J==2.?60:199;
   continue;
  }
  vec4 g=land(p.xz);
  float z=max(8.,t*.002);
  vec2 k=vec2(z,0);
  float steep=normalize(vec3(g.w-land(p.xz+k).w,z,g.w-land(p.xz+k.yx).w)).y;
  float snow=smoothstep(.6,.74,steep+.5*(fbm(p.xz/31.,6)-.5)+.13*(fbm(vec2(p.y/7.,p.x/200.),4)-.5)-.22*g.y);
  if(J<1.)snow=max(snow,1.-g.z);
  if(J==2.)snow=.1+.6*noise(p.xz*4.).x;
  vec3 alb=mix(vec3(.047)*(.6+fbm(vec2(p.y/9.,p.x/90.),4)),vec3(.87),snow);
  // blue ice down in the crevasses
  // floes: blue flanks under white snow
  if((J==1.||J>2.)&&p.y<1.5)alb=mix(vec3(.4,.6,.7),vec3(.87),smoothstep(0.,.3,n.y));
  if(J<1.){float a=(1.-g.z)*sat((g.x-p.y)/14.-.1);alb*=mix(vec3(1),vec3(.2,.6,.8),a);c+=w*a*(1.1-a)*R[5].w*vec3(.001,.008,.012);}
  o=p+n*.004*(1.+t*.3);
  // a step may have ended a little inside
  o.y+=clamp(-H,0.,b<1||J<1.?.3+t*.004:1e3);
  w*=alb;
  // one bounce direction, and first a look at the sun
  float ph=rnd()*2.*pi,u=rnd()*2.-1.;
  next=normalize(n+vec3(sqrt(1.-u*u)*vec2(cos(ph),sin(ph)),u).xzy*.999);
  d=normalize(sun+.006*(vec3(rnd(),rnd(),rnd())-.5));
  lit=w*light*max(0.,dot(n,d))/pi;
  shade=J!=2.;
  n1=70;
  if(!shade)d=next;
 }
 O=vec4(min(c,vec3(J==2.?1.3:60.)),depth);
 if(any(isnan(O)))O=vec4(0,0,0,1);
}
#endif
#if PASS==2
void main(){
 // rebuild the full resolution from samples whose place inside their pixel moves every frame
 vec2 x=gl_FragCoord.xy/R[0].yz*vec2(textureSize(B[1],0)),q;
 ivec2 i=ivec2(x);
 vec3 a=vec3(0),b=a,c;
 vec4 s=texelFetch(B[1],i,0);
 float n=abs(s.w);
 for(int j=0;j<9;j++){
  vec4 e=texelFetch(B[1],clamp(i+ivec2(j%3,j/3)-1,ivec2(0),textureSize(B[1],0)-1),0);
  c=e.rgb/(1.+e.g);
  a+=c/9.;b+=c*c/9.;n=min(n,abs(e.w));
 }
 b=sqrt(max(b-a*a,0.));
 vec3 p=(R[1].xyz-R[6].xyz+n*normalize(mat3(R[2].xyz,R[3].xyz,R[4].xyz)*vec3((2.*gl_FragCoord.xy-R[0].yz)/R[0].z,R[2].w)))*mat3(R[7].xyz,R[8].xyz,R[9].xyz);
 q=.5+.5*p.xy/p.z*R[7].w*vec2(R[0].z/R[0].y,1);
 vec4 h=textureLod(B[2],q,0.);
 c=clamp(h.rgb/(1.+h.g),a-1.7*b,a+1.7*b);
 x=fract(x)-fract(R[0].w*vec2(.7549,.5698));
 // moving water: more of the new frame, smoothed over its neighbours
 bool w=s.w<0.;
 s.rgb/=1.+s.g;
 c=mix(c,w?a:s.rgb,R[0].w<2.||max(abs(q.x-.5),abs(q.y-.5))>.501?1.:w?.16:.08*exp(-5.*dot(x,x)));
 O=vec4(c/(1.-c.g),s.w);
}
#endif
#if PASS==3
void main(){
 vec2 uv=gl_FragCoord.xy/R[0].yz,p=uv-.5;
 vec3 c=textureLod(B[3],uv,0.).rgb;
 for(int i=2;i<9;i++)c+=textureLod(B[3],uv,float(i)).rgb*.012;
 c*=1.-.5*dot(p,p);
 if(R[1].w>7.)c*=vec3(1.,1.35,1.8);
 // a skein of birds crosses the glacier
 float t=R[0].x;
 if(R[1].w==1.)for(int i=0;i<15;i++){
  float z=float(i),d;
  vec2 q=(p*vec2(1.78,1)-vec2(3.5+.03*abs(z-6.)-.19*t,.03*t-.75+.014*z)-.01*sin(z*z))*120.;
  d=abs(q.x);
  c*=1.-.8*smoothstep(.25,.13,abs(q.y-d*(.4+.6*sin(t*9.+z*z)-.4*d))+.16*d);
 }
 c*=smoothstep(0.,3.,R[0].x)*smoothstep(120.,116.,R[0].x);
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 O=vec4(pow(c,vec3(.4545))+(hash(vec3(gl_FragCoord.xy,R[0].w)).x-.5)*.012,1);
}
#endif
#if PASS==4
// a tile of sea, 64 m wide, with whole numbers of waves: long ones run faster than short ones
// x height, yz gradient, w gradient squared
void main(){
 vec2 p=gl_FragCoord.xy/1024.;
 vec4 s=vec4(0);
 for(int i=0;i<99;i++){
  // length, heading, phase
  vec3 h=hash(vec3(i,3,5));
  float b=h.y*4.-1.4,e=.045*hash(vec3(i,9,5)).x;
  vec2 d=round(3.*exp2(h.x*6.)*vec2(cos(b),sin(b)));
  float k=length(d)*2.*pi/64.;
  b=h.z*7.+R[0].x*sqrt(9.8*k)+dot(p,d)*2.*pi;
  s+=vec4(e/k*sin(b),d/length(d)*e*cos(b),0);
 }
 s.w=dot(s.yz,s.yz);
 O=s;
}
#endif
#if PASS==5
void main(){O=vec4(noise(gl_FragCoord.xy/16.)-vec3(.5,0,0),1);}
#endif
