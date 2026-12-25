precision highp float;
precision highp int;
precision highp sampler2D;
// 0 the room seen from the glass, 1 from the camera at the table, 2 that out of focus,
// 3 new samples, 4 old picture, 5 new picture, 6 the room, sharp
uniform sampler2D B[7];
// R0: width, height, frame, seconds. R1: camera position, zoom. R2 to R4: right, up, forward.
// R5: index of the glass, index of the liquid, blur of the background, mode
uniform vec4 R[6];
out vec4 O;
const float PI=3.14159265;
vec3 hash(vec3 p){
 uvec3 q=uvec3(ivec3(floor(p)))*uvec3(1597334673u,3812015801u,2798796415u);
 q.x^=q.y^q.z;
 q=(q.x^q.x>>15)*uvec3(1597334673u,3812015801u,2798796415u);
 return vec3(q>>8)/16777216.;
}
vec3 view(vec2 u){return normalize(R[2].xyz*u.x+R[3].xyz*u.y+R[4].xyz*R[1].w);}
vec2 globe(vec3 d){return vec2(atan(d.x,-d.z)/2./PI,asin(clamp(d.y,-1.,1.))/PI)+.5;}
vec3 globe(vec2 u){u=(u-.5)*PI;return vec3(sin(u.x*2.)*cos(u.y),sin(u.y),-cos(u.x*2.)*cos(u.y));}
// what comes on at second k goes out at second 120-k
float on(float k){return smoothstep(0.,.5,min(R[0].w,120.-R[0].w)-k);}
#if PASS==0
// the room, in metres. The glass stands at 0,0,0
float D;
int M;
vec3 N;
void add(float d,int m){if(d<D){D=d;M=m;}}
float box(vec2 p,vec2 b){p=abs(p)-b;return length(max(p,0.))+min(max(p.x,p.y),0.);}
// the line on which the chains hang
float K(float z,float k){return .95+.36*sin(z*3.1+k*1.3)+.16*sin(z*1.3+k);}
float map(vec3 p){
 D=min(min(p.x+2.4,2.7-p.x),min(p.z+8.,3.-p.z));M=0;
 add(min(2.1-p.y,p.y+.75),1);
 float z,a,r;
 vec3 q;
 // pale curtains in front of the windows
 z=mod(p.z,1.7)-.85;
 add(max(abs(p.x+2.15+.045*sin(p.z*42.+sin(p.z*9.)))*.45-.004,abs(z)-.3),2);
 // ducts with ribs, the rail of the spots
 q=vec3(p.x+.55,p.y-1.85,p.z);
 add(length(q.xy)-.17-.006*sin(p.z*150.)*smoothstep(3.,1.,-p.z),1);
 q=vec3(p.x-.02,p.y-1.92,mod(p.z-.05,.75)-.375);
 add(min(length(q.xy)-.012,max(length(q.xz-q.y*.4)-.035,abs(q.y)-.05)),1);
 // two chandeliers: eight arms fold into one
 for(float k=0.;k<2.;k++){
  q=p-vec3(-.8+.3*k,1.05+.15*k,-1.9-2.6*k);
  if(length(q)<1.4){
   for(float j=0.;j<2.;j++){
    a=atan(q.z,q.x)*4./PI+j*.5;a=(fract(a)-.5)*PI/4.;
    r=length(q.xz);
    vec3 e=vec3(r*cos(a),q.y+.4,r*sin(a));
    float w=.6-.27*j;
    add(max(length(vec2(length(e.xy-vec2(0,w-.1))-w,e.z))-.008,e.y-w+.1),3);
    if(j<1.)add(max(length(vec2(length(e.xy-vec2(w,1.25))-w,e.z))-.007,max(e.y-1.25,e.x-w)),3);
    e-=vec3(w,w-.02,0);
    add(length(e)-.085,4+int(k));
    add(box(vec2(length(e.xz),e.y+.085),vec2(.03,.012)),3);
   }
   add(min(length(q+vec3(0,.5,0))-.04,max(length(q.xz)-.018,abs(q.y-1.1)-.26)),3);
  }else add(length(q)-1.2,3);
 }
 // a screen of black ovals
 q=vec3(mod(p.x+.1,.7)-.35,p.y-.45,p.z+5.4);
 a=box(q.xy,vec2(.04,.45))-.22;
 add(max(max(length(vec2(a,q.z))-.02,-p.x-1.9),p.x-1.1),1);
 // a ring for candles
 q=p-vec3(1.75,.75,-4.6);
 add(length(vec2(length(q.xz)-.42,q.y))-.015,3);
 // the curtain of chains, in three tiers
 for(float k=0.;k<3.;k++){
  a=(K(p.z+.01,k)-K(p.z-.01,k))/.02;
  r=abs(p.x-K(p.z,k))/sqrt(1.+a*a);
  q=vec3(r*.8,abs(p.y-1.5+.42*k-.06*sin(p.z*2.))-.24,abs(p.z+3.4)-2.3);
  add(max(q.x-.003,max(q.y,q.z)),6+int(k));
 }
 return D;
}
// one loop finds the surface and then its normal
float march(vec3 o,vec3 d,float t){
 float e=0.,H=0.;
 vec3 q=vec3(0);
 int m=0,n=110;
 N=vec3(0,1e-9,0);
 for(int i=0;i<n;i++){
  float h=map(o+d*t+q);
  if(e>0.){
   N+=q*(h-H);
   if(q.z>0.){M=m;return t;}
   q=q.zxy;
  }else if(abs(h)<.0004*t+.0003){H=h;m=M;e=.0006*t+.0005;q.x=e;n=i+5;}
  else t+=h*.9;
 }
 return t;
}
vec3 room(vec3 o,vec3 d,float px){
 vec3 c=vec3(0),p,h,L,w=vec3(1),gold=vec3(1.,.56,.18);
 vec3 P=o,Q=d,W;
 float t=.02,l,far=0.;
 for(int b=0;b<7;b++){
  // the small lights see the way as it was up to the window
  if(far<90.)W=w;
  t=march(o,d,t);
  p=o+d*t;
  if(far<=0.)far=t;
  vec3 n=normalize(N),e=vec3(0),s=vec3(.012,.0115,.011);
  if(M==1)s=vec3(.018);
  if(M==2)s=vec3(.5,.41,.29);
  if(M==3)s=vec3(.28,.15,.05);
  if(M==0){
   if(p.x>2.6){
    // wallpaper, framed prints under spots
    vec2 q=vec2(mod(p.z,1.1)-.55,p.y-.95);
    float f=box(q,vec2(.24,.34)),y=fract(p.z*.909+.5)-.5;
    s=vec3(.05,.058,.075)*(1.+.5*sin(p.z*60.)*sin(p.y*60.));
    if(f<.02)s=vec3(.01);
    if(f<0.){s=vec3(.8,.68,.48);h=hash(vec3(q*40.,p.z/1.1));if(abs(q.x)<.13-.35*q.y&&abs(q.y)<.24)s*=.5+.5*step(.4,fract(q.y*13.+abs(q.x)*(3.+9.*abs(q.x)))+.3*h.x);}
    e=s*vec3(1.,.78,.52)*1.3*exp(-y*y*22.-abs(p.y-1.35)*1.8)*on(9.17);
   }else if(p.x<-2.3){
    // the dark windows mirror the room
    c+=w*vec3(.0004,.0005,.0010);w*=.03+.5*pow(1.+d.x,5.);
    if(b>4)break;
    o=p;d.x=-d.x;t=.03;far=99.;continue;
   }
  }
  if(M==4||M==5)e=vec3(1.,.83,.6)*(6.+5.*max(0.,-dot(n,d)))*on(M==4?6.67:5.83),s=vec3(0);
  // the chandeliers light the room
  vec3 g=vec3(0);
  for(float k=0.;k<2.;k++){
   L=vec3(-.8+.3*k,1.15+.15*k,-1.9-2.6*k)-p;l=dot(L,L);
   g+=vec3(1.,.8,.55)*on(6.67-.83*k)*(1.2*max(0.,dot(n,L)/sqrt(l))+.12)/(l+.3);
   // and shine in the metal
   if(M==3)e+=s*4.*on(6.67-.83*k)*pow(max(0.,dot(reflect(d,n),L)/sqrt(l)),6.);
  }
  if(M<6){c+=w*(e+s*g);break;}
  // chains: links in front of links, every link shines in its own direction
  float k=float(M-6),u=p.z*1.3/.013,v=p.y/.011+.5*floor(u),f=clamp(px*t/.006,0.,1.),a;
  h=hash(vec3(u,v,k));
  vec2 q=vec2(fract(u),fract(v))-.5;
  a=mix(smoothstep(.12,.04,abs(length(q*vec2(1.5,.9))-.3)),.62,f);
  n=normalize(n*sign(-dot(n,d))+(h-.5)*mix(1.1,.3,f));
  l=pow(max(0.,dot(reflect(d,n),normalize(vec3(-.5,.75,.45)))),mix(14.,3.,f));
  // spots from above in pools
  e=gold*(.035+.5*g+on(7.5)*(.1+.9*pow(.5+.5*sin(p.z*4.+k*2.),2.))*(.10+2.2*l));
  if(p.y>1.69-.42*k+.06*sin(p.z*2.))e=gold*.05,a=1.;
  c+=w*e*a*on(3.);w*=1.-a;
  if(w.x<.03)break;
  t+=.03;
  if(far<90.)far=-1.;
 }
 o=P;d=Q;
 // small lights
 for(int i=0;i<210;i++){
  h=hash(vec3(i,3,1));
  vec3 k=vec3(1.,.8,.55);
  float r=.02,s=1.67+.4167*float(i-34)/4.,j=float(i);
  if(i<10)p=vec3(.02,1.9,-.7-.75*j),s=7.92;
  else if(i<16)p=vec3(1.9,2.,1.5-1.1*(j-10.)),s=8.33;
  else if(i<34)p=vec3(1.75+.42*cos(j*.349),.8,-4.6+.42*sin(j*.349)),r=.012,s=5.;
  else if(i<186)r=.009,p=vec3(-2.38,-.3+h.x*2.2,-7.+floor(h.y*32.)*.28),k=h.z<.12?vec3(.5,.72,1.):vec3(1.,.76,.46);
  else p=vec3(-2.38,-.35+.8*h.x*h.x,-6.5+7.*h.y),r=.03,k=h.z<.7?vec3(.7,.012,.006):vec3(.15,.3,1.),s=4.17;
  if(i>33&&i<186)s=1.67+pow(h.z,.5)*7.;
  p-=o;l=length(p);
  if(l>far+.1)continue;
  float a=acos(min(1.,dot(p,d)/l));
  r/=l;l=max(r,px*1.3);
  c+=W*k*(i>185?40.:75.)*on(s)*r*r/l/l*exp(-a*a/l/l);
 }
 return c;
}
void main(){
 vec2 u=gl_FragCoord.xy;
 vec3 c=vec3(0);
 for(int i=0;i<2;i++){
  vec2 j=u+hash(vec3(u,float(i)+R[5].w*R[0].z)).xy-.5;
  if(R[5].w<2.)c+=room(vec3(0,.022,.15)*R[5].w,globe(j/R[0].xy),PI/R[0].y);
  else c+=room(R[1].xyz/100.,view((2.*j-R[0].xy)/R[0].y),2./R[0].y/R[1].w);
 }
 O=vec4(min(c/2.,60.),1);
}
#endif
#if PASS==1
// a round lens turns every light into an even disc
void main(){
 vec3 d=globe(gl_FragCoord.xy/R[0].xy),x=normalize(cross(d,vec3(.01,1,0))),c=vec3(0);
 for(float i=0.;i<300.;i++)
  c+=textureLod(B[1],globe(normalize(d+(x*cos(i*2.4)+cross(x,d)*sin(i*2.4))*sqrt((i+.5)/300.)*R[5].z)),R[5].z*20.).rgb;
 O=vec4(c/300.,1);
}
#endif
#if PASS==2
// the glass, in centimetres
const float H=8.,Wd=.2,Y=1.35,E=.075,L=2.9;
float outer(float y){return 1.95+.1*y;}
// the medium at a place
float med(vec3 p){
 float r=dot(p.xz,p.xz),a=outer(p.y),b=a-Wd;
 if(p.y<0.||p.y>H||r>a*a)return 1.;
 if(p.y>Y+E*r&&r<b*b)return p.y<L?R[5].y:1.;
 return R[5].x;
}
// every pixel starts elsewhere and then fills its gaps evenly
vec3 jit(float s,int i){return fract(hash(vec3(gl_FragCoord.xy,i))+s*vec3(.7549,.5698,.3247));}
vec3 trace(vec3 o,vec3 d,float s,float seed){
 vec3 So[6],Sd[6],Sw[6],c=vec3(0);
 int n=0,J=0;
 float w=1.,wid=0.;
 bool soft=true;
 for(int i=0;i<48;i++){
  float t=1e6,y=-1.,m=med(o+d*.002),T[9],a,b,A,Q,C,h;
  // two cones, the bowl, three planes. A surface is real where the medium changes
  for(int k=0;k<2;k++){
   a=1.95-Wd*float(k)+.1*o.y;b=.1*d.y;
   A=dot(d.xz,d.xz)-b*b;Q=dot(o.xz,d.xz)-b*a;C=dot(o.xz,o.xz)-a*a;h=Q*Q-A*C;
   if(h<0.)A=1e-9;
   h=sqrt(max(0.,h));
   T[k*2]=(-Q-h)/A;T[k*2+1]=(-Q+h)/A;
  }
  A=-E*dot(d.xz,d.xz);Q=d.y*.5-E*dot(o.xz,d.xz);C=o.y-Y-E*dot(o.xz,o.xz);h=Q*Q-A*C;
  T[4]=T[5]=-1.;
  if(h>0.){Q=-Q-(Q<0.?-1.:1.)*sqrt(h);T[4]=Q/min(A,-1e-7);T[5]=C/Q;}
  T[6]=-o.y/d.y;T[7]=(L-o.y)/d.y;T[8]=(H-o.y)/d.y;
  for(int k=0;k<9;k++){
   a=T[k];
   if(a>.002&&a<t&&med(o+d*(a-4e-4))!=med(o+d*(a+4e-4)))t=a,y=float(k);
  }
  a=(-.03-o.y)/d.y;
  bool table=a>.01&&a<t&&m==1.&&length((o+d*a).xz)<48.;
  if(table)t=a;
  if(t>1e5){
   vec2 u=globe(d);
   if(!soft)u+=(jit(seed,i).xy-.5)*vec2(.0015,.003);
   // out of focus, or bent by the glass
   // the lens is focused on the glass: what a flat face mirrors is as soft as the background,
   // what a curved face squeezes together is sharp
   c+=w*(R[5].w>2.&&soft&&i<1?texelFetch(B[6],ivec2(gl_FragCoord.xy),0).rgb:mix(textureLod(B[2],u,0.).rgb,textureLod(B[0],u,log2(max(s,1e-5)*65.)).rgb,soft?0.:smoothstep(.4,2.5,s*R[0].y)));
   w=0.;
  }else{
   vec3 p=o+d*t,N=vec3(0,1,0);
   float r=length(p.xz),k=0.;
   wid+=s*t;o=p;
   if(table){
    // dark lacquer
    c+=w*vec3(.017,.0120,.0062)*on(6.)*mix(1.,.2+.8*smoothstep(1.5,7.,r),min(1.,R[5].x*4.-4.));
    // the wet ring that the glass leaves behind
    a=smoothstep(.09,.0,abs(r-1.93-.05*sin(atan(p.x,p.z)*3.+p.x)))*on(6.);
    w*=.013+.05*a+.5*pow(1.+d.y,5.);
    s+=.03;
    d.y=-d.y;
    d=normalize(d+(jit(seed,i)-.5)*.012+a*.5*vec3(p.x,0,p.z)*(r-1.93)*9.);
   }else{
    soft=false;
    vec3 q=vec3(p.x,0,p.z)/max(r,1e-4);
    // round edges: the normal turns before the edge comes
    if(y<4.){
     N=q;N.y=-.1;k=1./r;
     if(y<2.&&p.y<.16)N.y-=1.-p.y/.16,k=25.;
     // a moon, etched into the front. It is the last light
     vec2 g=vec2(p.x,p.y-6.4);
     a=smoothstep(.02,.0,max(length(g)-.5,.42-length(g-vec2(.2,.1))))*(.6+.4*sin(g.y*99.));
     if(y<2.&&p.z>0.)c+=w*a*(R[5].x-1.)*(on(6.)*vec3(.35,.29,.22)+vec3(.8,.9,1.2)*smoothstep(112.,117.,R[0].w)*smoothstep(119.8,118.3,R[0].w)),w*=1.-.6*a*min(1.,R[5].x*4.-4.);
     if(y>1.&&p.y>L){
      // small drops on the inner wall
      g=vec2(atan(p.x,p.z)*9.,p.y*5.);
      vec3 j=hash(vec3(g,7));
      g=fract(g)-.3-.4*j.xy;
      if(length(g)<.7*j.z-.43-.04*p.y)N-=7.*(vec3(q.z,0,-q.x)*g.x+vec3(0,g.y,0)),k=15.;
     }
    }else if(y<6.)N-=2.*E*vec3(p.x,0,p.z),k=2.*E;
    else if(y<7.)a=smoothstep(1.78,1.95,r),N-=q*a,k=5.*a;
    else if(y<8.){
     // the edge of the liquid climbs the wall. Every knock on the table sends rings
     a=1.1*exp((r-outer(L)+Wd)/.09);
     N-=q*a;k=a/.09;
     float T=R[0].w-46.67,e=mod(T,3.3333);
     if(T>0.&&T<26.||T>40.&&T<43.3)N-=q*.16*sin(r*9.+e*7.)*exp(-e*.9)*smoothstep(0.,.3,e)*smoothstep(0.,.5,r);
    }else a=(r-outer(H)+Wd*.5)/Wd*2.,N=N*sqrt(max(.02,1.-a*a))+q*a,k=10.;
    N=normalize(N);
    if(dot(N,d)>0.)N=-N;
    float z=med(p+d*.002),e=m/z,F=1.;
    a=-dot(N,d);h=1.-e*e*(1.-a*a);
    vec3 l=reflect(d,N),f=d;
    if(h>0.){
     b=sqrt(h);
     A=(m*a-z*b)/(m*a+z*b);Q=(z*a-m*b)/(z*a+m*b);
     F=.5*(A*A+Q*Q);f=normalize(e*d+(e*a-b)*N);
    }
    // the stronger way goes on, the weaker one waits
    a=s+2.*k*wid;b=s*e+k*wid*abs(1.-e);
    bool g=F>.5;
    h=w*(g?1.-F:F);
    if(h>.006&&n<6)So[n]=p,Sd[n]=g?f:l,Sw[n++]=vec3(h,wid,g?b:a);
    w-=h;d=g?l:f;s=g?a:b;
   }
  }
  // a ray that is caught in the foot must not use up the time of those that wait
  if(w<.006||++J>9){
   J=2;
   if(n==0)break;
   o=So[--n];d=Sd[n];w=Sw[n].x;wid=Sw[n].y;s=Sw[n].z;
  }
 }
 return c;
}
void main(){
 vec3 c=vec3(0),e;
 const float S=5.;
 for(float i=0.;i<S;i++){
  vec2 j=fract(vec2(.7549,.5698)*(i+1.+R[0].z*S));
  // bright samples count less, or thin edges would sparkle
  e=trace(R[1].xyz,view((2.*(floor(gl_FragCoord.xy)+j)-R[0].xy)/R[0].y),2./R[0].y/R[1].w,i+S*R[0].z);
  c+=e/(1.+max(e.r,max(e.g,e.b)));
 }
 c/=S;
 O=vec4(c/(1.02-max(c.r,max(c.g,c.b))),1);
}
#endif
#if PASS==3
void main(){
 // two frames share their samples
 ivec2 u=ivec2(gl_FragCoord.xy);
 vec3 a=vec3(1e3),b=vec3(0),c=texelFetch(B[3],u,0).rgb;
 for(int j=0;j<9;j++){vec3 e=texelFetch(B[3],u+ivec2(j%3,j/3)-1,0).rgb;a=min(a,e);b=max(b,e);}
 O=vec4(mix(c,clamp(texelFetch(B[4],u,0).rgb,a,b),R[0].z<2.?0.:.75),1);
}
#endif
#if PASS==4
void main(){
 vec2 u=gl_FragCoord.xy/R[0].xy,p=u-.5;
 vec3 c=textureLod(B[5],u,0.).rgb;
 for(float i=1.;i<40.;i++)c+=textureLod(B[5],u+vec2(sin(i*2.4)*.5625,cos(i*2.4))*i*i*5e-5,log2(i)).rgb*.05/(i+3.);
 c*=1.6-dot(p,p);
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 O=vec4(pow(c,vec3(.4545))+(hash(vec3(gl_FragCoord.xy,R[0].z)).x-.5)*.012,1);
}
#endif
