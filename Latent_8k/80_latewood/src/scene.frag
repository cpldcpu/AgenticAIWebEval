precision highp float;
precision highp sampler2D;
uniform sampler2D B[12];
uniform highp sampler3D A;
uniform vec4 R[9];
// B: 0 noise, 1 tree, 2 waves, 3 colour, 4 normal and distance, 5 mirror image, 6 new frame, 7 history, 9 sun depth, 10 sky depth, 11 sky
// R: 0 time, width, height, frame | 1 camera, season per second | 2 view, zoom | 3 sun, cloud cover | 4 season, mist, aperture, exposure
//    5 6 camera and view of the previous frame | 7 mode | 8 what is drawn
float sat(float x){return clamp(x,0.,1.);}
vec2 cis(float a){return vec2(cos(a),sin(a));}
vec3 hash(vec3 p){
 uvec3 k=uvec3(1597334673u,3812015801u,2798796415u),q=uvec3(ivec3(p))*k;
 return vec3((q.x^q.y^q.z)*k>>8)/16777216.;
}
// four gradient noises around zero
vec4 noise(vec2 p){return textureLod(B[0],p/128.,0.);}
float fbm(vec2 p){
 float s=0.,a=1.;
 for(float i=0.;i<5.;i++){s+=a*noise(p).x;p=mat2(1.6,-1.2,1.2,1.6)*p+7.;a*=.5;}
 return s;
}
// height of the ground, the lake is where it is below zero
float land(vec2 p){
 float e=length((p-vec2(90,235))*vec2(.55,1))-225.+6.*noise(p*.07).x+smoothstep(9.,99.,length(p))*90.*noise(p*.006).x,d=max(0.,e-70.);
 return (e<0.?max(-4.,e*.16):1.6-1.6*exp(-e*.1))+.2*noise(p*.4).x+d*d/(d+700.)*max(0.,.1+.12*fbm(p*.0011+3.));
}
// snow on the ground

mat3 basis(vec3 d){
 vec3 x=normalize(cross(d,vec3(.1,.03,1)));
 return mat3(x,cross(d,x),d);
}
mat3 look(vec3 z){
 z=normalize(z);
 vec3 x=normalize(vec3(z.z,0,-z.x));
 return mat3(x,cross(z,x),z);
}
// the place of the sample inside its pixel
vec2 jit(){return fract(R[0].w*vec2(.7549,.5698));}
// 36 directions spread over the sky
vec3 dome(float k){
 k+=.5;
 return vec3(sqrt(1.-k*k/1296.)*cis(k*2.39996),k/36.).xzy;
}
#if PASS<0
out vec3 P,N;
out vec4 C,U;
vec4 node(int i){return texelFetch(B[1],ivec2(i/4%1024,i/4096),0);}
// a shoot on one of the thin branches: root and tip
void twig(int i,out vec3 a,out vec3 b){
 int m=int(node(i%int(R[8].z)*4+262144).z);
 vec3 h=hash(vec3(i,8,7)),q=node(m).xyz,e=node(int(node(m+262144).x)).xyz;
 a=mix(e,q,h.x);
 b=a+normalize(normalize(q-e)*.4+h-.5)*(.05+.15*h.y);
}
// leaves: spring, summer, autumn
vec3 tint(vec3 h){
 return mix(mix(vec3(.12,.2,.03),vec3(.04,.08,.02),smoothstep(.6,1.2,R[4].x-.2*h.y)),mix(vec3(.4,.2,.02),vec3(.3,.07,.02),h.z*h.x)*(.6+.6*h.y),smoothstep(2.,2.4,R[4].x-.3*h.z));
}
void main(){
 int i=gl_InstanceID,v=gl_VertexID,K=int(R[8].x),n=int(R[8].w);
 // every shape is a grid of quads
 vec2 u=vec2(v/6%n+(50>>v%6&1),v/6/n+(44>>v%6&1));
 vec3 h=hash(vec3(i,K,7)),p,X,Y=vec3(0,1,0),Z,k=hash(vec3(i,2,7));
 float s=R[4].x,T=R[0].x,w,g,a;
 U=vec4(u,0,0);C=vec4(.12,.1,.08,0);
 if(K==0){
  // a piece of a branch
  i=i*4+4;
  vec4 q=node(i),d=node(i+262144),e=node(int(d.x)),f=node(int(d.x)+262144),b=node(int(f.x));
  if(R[8].y>1.){twig(i,e.xyz,q.xyz);b=e;q.w=.0014;e.w=.003;}
  Y=normalize(q.xyz-e.xyz);Z=normalize(e.xyz-b.xyz+1e-4);
  if(q.w<e.w*.5){e.w=q.w;Z=Y;}
  a=u.x/float(n)*6.2832;
  // both ends share one frame, or a tube along the axis of the frame is wrung
  N=basis(Y)*vec3(cis(a),0);
  if(u.y<.5){q=e;N=normalize(N-Z*dot(N,Z));d.y=f.y;}
  // the foot spreads into roots
  q.w*=1.+exp(4.6-max(1.3,q.y)*3.6)*(.8+.6*sin(a*4.));
  p=q.xyz+N*q.w;
  U=vec4(a,d.y,q.w,h.x);
 }
 if(K==1){
  // a leaf
  vec3 q,e;
  twig(i%60000,e,q);
  h=hash(vec3(i,1,7));
  Y=normalize(q-e);
  X=basis(Y)*vec3(cis(h.x*6.3),0);
  p=mix(q,e,h.y*h.y);
  w=(.07+.07*k.x)*smoothstep(.1,.7,s-.2*h.z)*R[8].y;
  Y=normalize(Y*.5+X);
  Z=normalize(vec3(-.5,.6,-.5)+k+X*.4);
  C=vec4(tint(k),1);
  // it flutters down and stays on the ground or on the water
  a=max(0.,(s-2.4-.15*(h.z<.2?h.y*4.:floor(h.y*4.)))/R[1].w+1.);
  e=vec3(.9,-1.1,.5);
  g=a-1.+exp(-a);
  a=p.y-max(0.,land((p+e*p.y*.8).xz));
  g=min(g,a/1.1);
  a=smoothstep(0.,.5,a-g*1.1);
  if(g>0.){
   C.a+=step(.01,a);
   q=vec3(sin(g*2.6+h.x*9.),.1,cos(g*2.+h.z*9.))*min(1.,g);
   p+=e*g+q*.25;
   p.y=max(p.y,max(0.,land(p.xz))+.05*k.x+.01);
   Y=normalize(mix(h-.5,Y+q,a));
   Z=normalize(mix(k-vec3(.5,-1,.5),Z+q.zyx,a));
  }
  X=normalize(cross(Y,Z));Z=cross(X,Y);
  u=u/vec2(2,3)-vec2(.5,0);
  p+=w*smoothstep(.4,1.2,distance(p,R[1].xyz)+R[7].x)*(Y*u.y+X*u.x*.7+Z*(.3*abs(u.x)-.2*u.y*u.y*k.y));
  N=normalize(Z-X*u.x*.8+Y*.5*u.y*k.y);
  U=vec4(u.x*2.,u.y,k.xy);
 }
 if(K==2){
  // a blade of grass on a grid that follows the camera
  g=R[8].y;
  vec2 q=vec2(i%600,i/600);
  q+=floor((R[1].xz/g+normalize(R[2].xz)*240.-q)/600.+.5)*600.;
  h=hash(vec3(q,R[8].z));
  k=hash(vec3(q,9.+R[8].z));
  q=(q+h.xy*1.6)*g;
  float y=land(q),r=length(q-R[1].xz)/g;
  vec4 c=noise(q*.35);
  // tall in drifts, short in the shade of the tree
  w=(.1+.2*h.z+.4*smoothstep(-.1,.6,c.x))*smoothstep(-3.,14.,length(q))*smoothstep(-.9,1.2,s)*smoothstep(4.6,2.,s)*smoothstep(0.,.1,y);
  w*=smoothstep(290.,230.,r)*smoothstep(74.,93.,r);
  X=vec3(cis(h.x*6.3),0).xzy;
  u.y/=5.;
  // slow gusts travel over the land
  c.yz=vec2(.2,.1)*(1.+2.*noise(q*.1-T*vec2(.2,.1)).x);
  Z=(cross(X,Y)*(k.x*.7+.1)+vec3(c.y,0,c.z))*u.y;
  p=vec3(q.x,y-.01,q.y)+X*(u.x-.5)*.26*(1.+k.y)*g*(1.-u.y*u.y)+w*u.y*(Y*(1.-.3*u.y*k.x)+Z);
  N=normalize(cross(X,Y+Z*2.)+X*(u.x-.5)*1.2);
  C.rgb=mix(vec3(.05,.07,.02),vec3(.2,.15,.07),k.z*k.z*(.4+c.w));
  C=vec4(mix(C.rgb,vec3(.2,.15,.07),smoothstep(1.9,2.8,s)*.8+smoothstep(.6,.0,s)*.7-.2*h.x)*(.3+.7*u.y)*(.7+.6*k.y),.8);
 }
 if(K==3){
  // the ground, finer towards the camera
  g=u.y/700.;
  g=exp(g*g*2.+g*8.2)*.15;
  p.xz=R[1].xz+g*cis(u.x/float(n)*6.2832);
  a=land(p.xz);
  w=.02+g*.004;
  p.y=a;
  N=normalize(vec3(a-land(p.xz+vec2(w,0)),w,a-land(p.xz+vec2(0,w))));
  p.y+=max(0.,s-3.1)*.25;
  U.z=g;
 }
 if(K==4){
  // a wood of spruces made of cards
  int m=i%n,j=i/n+int(R[8].z);
  h=hash(vec3(j,3,7));
  k=hash(vec3(m,j,5));
  u.x=float(50>>v%6&1);
  g=70.*exp(float(j)/8e3)*(1.+.1*h.z);
  vec2 q=g*cis(h.x*6.3);
  p=vec3(q.x,land(q),q.y);
  a=(4.+15.*h.y)*(1.+noise(q*.03).x)*step(.4,p.y);
  g=pow(k.x,.7);
  w=a*(.21-.21*g)*(.6+.5*k.z)+.1;
  g=(.05+.95*g)*a;
  X=vec3(cis(k.y*6.3),0).xzy;
  Y=X*w+vec3(0,.1-w*.45,0);
  N=normalize(Y+vec3(0,w*1.3,0));
  X=X.zyx*vec3(-1,0,1)*w*.55*R[8].y;
  C.rgb=vec3(.02,.04,.02)*(.3+.8*k.z);
  U.w=1.;
  if(m<1){
   // the trunk
   Y=vec3(0,a*.85,0);N=normalize(R[1].xyz-p);X=normalize(cross(Y,N))*.026*a*(1.-u.y*.8);
   g=U.w=0.;
  }
  p+=X*(u.x-.5)+Y*u.y;p.y+=g;
  C.rgb*=.3+.7*sat((p.y-land(q))/a);
 }
 if(K==5){
  // snow in the air
  p=fract(h+T*vec3(.05,-.11,.03)*(.7+.6*h.yzx)-R[1].xyz/14.)-.5;
  p=R[1].xyz+p*14.+look(R[2].xyz)*vec3(u-.5,0)*min(.05*length(p),.02)*step(k.x,(s-3.1)*3.)*step(.7,R[3].w);
  C=vec4(1.4,1.4,1.4,-.1);
  N=Y;
 }
 // the tree sways a little
 if(K<2)p.xz+=.008*max(0.,p.y-2.)*noise(T*.4+p.xz*.3+p.y*.2).yz;
 P=p;
 if(R[7].x<2.){
  p=(p-R[1].xyz)*look(R[2].xyz);
  gl_Position=vec4((p.xy*R[2].w+p.z*2./R[0].z*(jit()-.5))*vec2(.5625,1),p.z-.1,p.z);
 }else{
  p=(p-vec3(0,8,0))*basis(R[7].x<3.?R[3].xyz:dome(R[7].x-3.));
  gl_Position=vec4(p.xy/(R[7].x<3.?20.:11.),p.z/-40.,1);
 }
}
#else
#if PASS==0
in vec3 P,N;
in vec4 C,U;
layout(location=0)out vec4 O;
layout(location=1)out vec4 S;
void main(){
 int K=int(R[8].x);
 vec3 n=normalize(N),c=C.rgb;
 float a,b,k=C.a;
 vec2 u=U.xy;
 if(K==0){
  c*=.8;
  if(U.z>.03){
   // bark: rows of long plates, every row shifted, broken by cross cracks
   vec2 q=vec2(u.x*2.228,u.y*3.);
   q.x+=1.2*noise(q*vec2(1,.4)).x+.25*noise(q*1.7).x;
   a=fract(q.x)-.5;
   b=smoothstep(.5,.27,abs(a));
   c*=.5+(.8+.6*fbm(q*vec2(3,1)))*b;
   // the sides of a plate face the crack
   n=normalize(n-cross(n,vec3(0,1,0))*a*2.+.25*vec3(noise(q*4.).yz,0));
   // moss
   c=mix(c,vec3(.04,.06,.02)*(.5+b),.8*smoothstep(.0,.6,fbm(q*.4)+.9*n.y+exp(1.8-P.y*1.2)-.35));
  }
 }
 if(K==1){
  // a lobed leaf on its stalk
  a=(u.y-.14)/.86;
  b=abs(u.x);
  if(b>max(pow(sin(3.1416*pow(sat(a),1.35)),.8)*(.6+.4*sqrt(abs(sin((a-b*.2)*14.5+.3))))+.05,.03))discard;
  // veins
  c*=1.-.25*smoothstep(.05,.0,b);
  n=normalize(n+.12*noise(u*4.+U.w*50.).xyz);
 }
 if(K==3){
  b=smoothstep(250.,300.,U.z);
  c=mix(vec3(.05,.04,.02),vec3(.07,.08,.03),sat(.5+fbm(P.xz*mix(2.,.03,b))))*(1.-.4*b);
 }
 if(K>3){
  if(K>4?length(u-.5)>.5:U.w>0.&&abs(u.x-.5)>(.5-.45*u.y)*(.5+.5*abs(fract(u.y*6.-abs(u.x-.5)*3.)*2.-1.)))discard;
 }
 if(max(P.y,R[1].y)<0.)discard;
 // snow lies on what faces up
 b=step(0.,P.y)*smoothstep(.15,.5,(K==3?1.:K>3?.35:K>0?abs(n.y):n.y)+.3*fbm(P.xz*3.)+1.4*smoothstep(3.1,3.45,R[4].x)-1.4);
  O=vec4(mix(c,vec3(.85),b),k*(1.-min(b,.99)));
 S=vec4(n,distance(P,R[1].xyz));
}
#else
out vec4 O;
float seed;
float rnd(){
 seed++;
 return fract(hash(vec3(gl_FragCoord.xy,seed)).x+R[0].w*(mod(seed,2.)<1.?.7549:.5698));
}
#if PASS==1||PASS==2
// single scattering, the amount of air towards the sun in closed form: x air, y haze
vec2 dens(vec3 p){return vec2(exp(-p.y/8e3),(1.5+60.*R[4].y)*exp(-p.y/9e2));}
const vec3 blue=vec3(6,14,33)*1e-6;
vec3 ext(vec2 q){return exp(-q.x*vec3(7,17,33)*1e-6-q.y*4e-6);}
vec2 path(vec3 p){return dens(p)*vec2(8e3,9e2)/(R[3].y+.01);}
// heaped clouds between 1300 and 2200 metres, after Higher Still (Latent 51): cells, sheared and eroded
float cloud(vec3 p){
 float h=p.y/900.-1.44,d;
 p/=435.;
 p.x+=R[0].x*.03+.29*h+.78*h*h;
 d=textureLod(A,p*.113,0.).x+.6*noise(p.xz*.4).x+.9*noise(p.xz*.13).w+R[3].w-.6-.34*h-.54*exp(-h*14.)-.36*h*h*h;
 if(d<0.||h<0.)return 0.;
 d+=.3*textureLod(A,p*.52,0.).y+.08*textureLod(A,p.yzx*2.3,0.).y-.24;
 return sat(3.*d)*sat(9.-9.*h);
}
vec3 sky(vec3 d,float z){
 vec3 c=vec3(0),o,p;
 vec2 q=c.xy,e;
 d.y=max(d.y,.004);
 float mu=dot(d,R[3].xyz),x=0.,k=z,s,a,r,l;
 for(float i=1.;i<15.;i++){
  z=i/14.;
  z*=z*3e4/(d.y+.1);
  s=z-x;
  p=d*(x+s*.5);
  e=dens(p);
  q+=e*s;x=z;
  c+=s*12.*(ext(q+path(p))*(e.x*blue*.08*(1.+mu*mu)+e.y*4e-6*(.05/pow(1.6-1.5*mu,1.5)+.03))+ext(q)*e.x*blue*.013);
 }
 o=ext(q);
 vec3 l0=ext(path(d*9e3))*12.;
 // high streaks of ice
 q=d.xz/(d.y+.1)*2.;
 q+=R[0].x*.01+.6*noise(q*.4).zw;
 c+=l0*o*max(0.,fbm(q*vec2(.6,1.9))+.1)*(.02+.012/(1.1-mu))*sat(d.y*9.);
 x=1.;
 z=k;
 o=c;
 c*=0.;
 for(float i=0.;i<24.&&x>.02;i++){
  p=d/(d.y+.01)*(1300.+(i+z)*37.);
  a=cloud(p);l=0.;r=16.;
  if(a>0.){
   // light that went straight, light that turned a few times, light that wandered
   for(int j=0;j<7;j++){l+=cloud(p+R[3].xyz*r)*r*.02;r*=1.9;}
   a=exp(-a*1.11/(d.y+.03));
   c+=mix(o,l0*.35*dot(vec3(.1/pow(1.6-1.5*mu,1.5),.3/(1.2-.8*mu),.16),exp(-l*vec3(1,.3,.06)))+vec3(.15,.25,.4)*(p.y/900.-1.2),exp(-length(p)*4e-5))*x*(1.-a);
   x*=a;
  }
 }
 return c+o*x;
}
#endif
#if PASS==1
void main(){
 // the whole sky, an equal-area disc
 vec2 u=gl_FragCoord.xy/256.-1.;
 float r=min(1.,dot(u,u));
 O=vec4(sky(vec3(u*sqrt(2.-r),1.-r).xzy,.5),1);
}
#endif
#if PASS==2
vec3 heaven(vec3 d,float l){d.y=max(d.y,0.);return textureLod(B[11],.5+.5*d.xz/sqrt(1.+d.y),l).rgb;}
// how much of the sun reaches p: blockers seen across the disc of the sun
float shade(vec3 p,float n){
 p=(p-vec3(0,8,0))*basis(R[3].xyz);
 float s=0.,j=rnd()*6.3,b,z=min(1.,.5-p.z/80.);
 if(max(abs(p.x),abs(p.y))>19.8)return 1.;
 for(float i=0.;i<n;i++){
  vec2 o=sqrt((i+rnd())/n)*cis(i*2.4+j);
  // step one: how far away is the blocker; step two: the disc at that distance
  b=max(0.,z-texture(B[9],.5+(p.xy+o*.06)/40.).x);
  s+=step(z-texture(B[9],.5+(p.xy+o*(.004+b*.5))/40.).x,.0004);
 }
 return s/n;
}
void main(){
 vec2 x=gl_FragCoord.xy;
 vec4 g=texelFetch(B[3],ivec2(x),0),h=texelFetch(B[4],ivec2(x),0);
 vec3 o=R[1].xyz,d=normalize(look(R[2].xyz)*vec3((2.*(x-jit()+.5)-R[0].yz)/R[0].z,R[2].w)),c,p,n=h.xyz,light=ext(path(vec3(0)))*12.,wb=pow(light.g/light,vec3(.35,1,.2)),up=heaven(vec3(0,1,0),6.),q,e=vec3(0),v;
 float t=h.w,dep,pl=-o.y/d.y,k=sat(g.a),nl=dot(n,R[3].xyz),s,a,b,y,z,l,mu=dot(d,R[3].xyz);
 p=o+d*t;
 light*=smoothstep(.6,.4,R[3].w);
 if(t<=0.){t=1e5;c=sky(d,rnd());}
 else{
  s=shade(p+R[3].xyz*.015,8.)*smoothstep(.05,.1,R[3].y);
  // a leaf has two sides
  if(k>.7&&dot(n,d)>0.){n=-n;nl=-nl;}
  vec3 al=g.rgb,tr=al*vec3(1.5,1.5,.8)*k;
  // sun: reflected, or shining through a leaf
  c=light*s*((al*max(nl,0.)+tr*max(-nl,0.))/3.1416);
  // the sky, seen between the leaves
  for(float i=0.;i<9.;i++){
   a=floor(mod(rnd()*4.+i*4.,36.));
   v=dome(a);
   q=(p+v*.03-vec3(0,8,0))*basis(v);
   b=max(abs(q.x),abs(q.y))<10.9?step(.5-q.z/80.-texture(B[10],(vec2(mod(a,6.),floor(a/6.))+.5+q.xy/22.)/6.).x,.0012):1.;
   nl=dot(n,v);
   e+=(al*max(nl,0.)+tr*max(-nl,0.))*mix(al*.7,vec3(1),b)*heaven(v,3.);
  }
  // and light from the ground
  c+=e*.22+al*(.5-.5*n.y+k*.3)*vec3(.09,.1,.04)*(up+light*R[3].y*.16);
 }
 // fast things in the air are marked for the next pass
 dep=abs(g.a-.5)>.5?-t:t;
 if(o.y>0.&&d.y<0.&&pl<t){
  // water
  p=o+d*pl;
  l=log2(pl*.03);
  a=.14+.55*smoothstep(-.1,.35,fbm(p.xz*.03+R[0].x*.02));
  n=normalize(vec3(0,1,0)-a*(textureLod(B[2],p.xz/23.,l+1.)+.6*textureLod(B[2],p.zx/7.,l+2.8)).yxz*vec3(1,0,1));
  c*=exp((pl-t)*vec3(1.3,.8,1));
  c+=up*vec3(.006,.01,.007);
  // what the bent mirror shows
  v=reflect(d,n);v.y=-max(v.y,.01);
  q=(d*pl+v*40.)*look(R[2].xyz);
  c=mix(c,textureLod(B[5],clamp(.5+.5*q.xy/q.z*R[2].w*vec2(.5625,-1)+vec2(0,rnd()*.02-.01),.001,.999),1.).rgb,.02+.98*pow(1.-max(0.,-dot(d,n)),5.));
  t=dep=pl;
 }
 // haze and far mist, then mist that the tree shades
 q=heaven(d,2.);
  y=0.;a=rnd();b=1.;
 e*=0.;p=o+d*t;p.y=max(p.y,0.);
 if(t<9e4)c=mix(q,c,exp(-t*(1e-4+.12*R[4].y*exp(-p.y/25.))));
 for(float i=0.;i<20.;i++){
  z=(i+a)/20.;
  z*=z*min(t,120.);
  p=o+d*z;
  l=R[4].y*exp(-max(0.,p.y)/3.)*(.4+1.6*sat(.5+fbm(p.xz*.05+vec2(p.y*.2-R[0].x*.05,0))))*(z-y);
  e+=b*l*(light*(.02/pow(1.2-1.1*mu,1.5)+.01)*shade(p,1.)+up*.6);
  b*=exp(-l);y=z;
 }
 c=c*b+e;
 // the camera balances half of the colour of the light
 O=vec4(clamp(c*wb,0.,300.),dep);
}
#endif
#if PASS==3
void main(){
 // rebuild the full resolution from samples whose place inside their pixel moves every frame
 vec2 x=gl_FragCoord.xy/1.5,q;
 vec4 s=texelFetch(B[6],ivec2(x),0),h,e;
 vec3 a=vec3(9),b=a-a,c,p,v=b;
 float n=1e9,m=n;
 for(int j=0;j<9;j++){
  e=textureLod(B[6],(x+vec2(j%3,j/3)-1.)*1.5/R[0].yz,0.);
  c=e.rgb/(1.+e.g);
  a=min(a,c);b=max(b,c);v+=c/9.;m=min(m,e.w);n=min(n,abs(e.w));
 }
 p=(R[1].xyz-R[5].xyz+n*normalize(look(R[2].xyz)*vec3((2.*gl_FragCoord.xy-R[0].yz)/R[0].z,R[2].w)))*look(R[6].xyz);
 q=.5+.5*p.xy/p.z*R[6].w*vec2(.5625,1);
 h=textureLod(B[7],q,0.);
 if(max(abs(q.x-.5),abs(q.y-.5))>.5)m=-1.;
 x=fract(x)-1.+jit();
 c=mix(clamp(h.rgb/(1.+h.g),a,b),m<0.?v:s.rgb/(1.+s.g),R[0].w<2.?1.:m<0.?.6:.1*exp(-4.*dot(x,x)));
 O=vec4(c/(1.-c.g),max(h.w*.9,1./max(n,1.)));
}
#endif
#if PASS==4
void main(){
 vec2 u=gl_FragCoord.xy/R[0].yz;
 vec4 s=textureLod(B[7],u,0.),e;
 // a lens: the blur of every neighbour decides whether it reaches this pixel
 float m=9.+6e3*R[4].z,g=R[4].z*R[4].z/m+1e-9,w=0.,j=hash(vec3(gl_FragCoord.xy,R[0].w)).x,r,z;
 vec3 c=vec3(0);
 for(float i=0.;i<m;i++){
  r=sqrt(i/m)*R[4].z;
  e=textureLod(B[7],u+r*cis(i*2.39996+j*6.3)*vec2(.5625,1),0.);
  z=abs(1.-length(R[2].xyz)*max(e.w,s.w))*R[4].z;
  z=smoothstep(r-1.5/R[0].z,r+1.5/R[0].z,z)/max(z*z,g);
  c+=e.rgb*z;w+=z;
 }
 c/=w;
 for(float i=2.;i<9.;i++)c+=textureLod(B[7],u,i).rgb*.006;
 c*=R[4].w;
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 O=vec4(pow(mix(c.ggg,c,.9),vec3(.4545))+(j-.5)*.012,1);
}
#endif
#if PASS==5
void main(){
 // 128 cells of noise
 vec2 p=gl_FragCoord.xy/16.,f=fract(p),u=f*f*(3.-2.*f),o,w;
 O=vec4(0);
 for(int i=0;i<4;i++){
  o=vec2(i&1,i>>1);
  w=mix(1.-u,u,o);
  vec3 h=hash(mod(vec3(p+o,0),128.))*2.8-1.4;
  o=f-o;
  O+=w.x*w.y*vec4(dot(h.xy,o),dot(h.yz,o),dot(h.zx,o),h.y*o.x-h.x*o.y);
 }
}
#endif
#if PASS==6
void main(){
 // a tile of water with whole numbers of waves: x height, yz gradient
 O=vec4(0);
 for(float i=0.;i<99.;i++){
  vec3 h=hash(vec3(i,3,5));
  vec2 d=round(3.*exp2(h.x*6.)*cis(h.y*4.-1.4));
  O.yz+=normalize(d)*h.z*.03*cos(h.z*7.+R[0].x*sqrt(2.68*length(d))+dot(gl_FragCoord.xy,d)/163.);
 }
}
#endif
#if PASS==7
// a cube of cells that tiles, f cells to the side: near the centre of a cell it is 1
float cell(float f){
 vec3 p=vec3(gl_FragCoord.xy,R[8].x+.5)/128.*f,i;
 float d=1.;
 for(int k=0;k<27;k++){
  i=floor(p)+vec3(k%3,k/3%3,k/9)-1.;
  d=min(d,distance(p,i+hash(mod(i+f,f))));
 }
 return 1.-d;
}
void main(){O=vec4(cell(5.)*.7+cell(10.)*.3,cell(12.),0,1);}
#endif
#endif
#endif
