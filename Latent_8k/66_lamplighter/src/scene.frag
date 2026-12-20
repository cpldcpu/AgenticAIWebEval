#version 300 es
precision highp float;precision highp int;
uniform highp sampler2D A[4];
uniform vec4 R; // grid size, height (0: plan pass), seconds, width
out vec4 O;
// beat, lamp distance in plan, lamp height, cell seed, column top, plan size, kick, sunrise
float b,l,g,s,h,S=40.,K,W,P;
int k,n; // world, shot
vec2 D; // plan centre
vec3 C,Z,E=vec3(99); // lamp colour, spark, eye
// start bar, world, pitch, yaw and distance at both ends
const float V[]=float[](
 0.,0.,1.57,1.3,.3,-.1,8.,10.,
 4.,0.,1.57,1.57,0.,0.,21.,19.,
 8.,0.,1.57,.12,0.,.0,19.,8.,
 11.,0.,.07,.3,.05,-.5,7.,11.,
 14.,0.,.1,.06,3.2,3.1,9.,6.,
 16.,1.,.1,.2,.0,.06,8.,9.,
 18.,1.,.9,.6,.5,.9,17.,22.,
 20.,1.,.03,.06,3.2,3.1,8.,5.,
 22.,1.,1.4,.8,0.,-.9,22.,14.,
 24.,2.,.08,.05,1.57,1.1,10.,9.,
 28.,2.,.25,.1,-.6,1.2,11.,6.,
 32.,3.,.0,-.1,0.,.5,18.,18.,
 34.,3.,-.3,-.15,.4,-.4,10.8,10.8,
 36.,1.,.2,.1,.04,-.04,9.,7.,
 37.,2.,.1,.1,3.5,2.9,8.,8.,
 38.,0.,.6,.4,-.5,-.7,15.,12.,
 39.,3.,-.1,.05,1.,2.,10.8,10.8,
 40.,4.,.7,.4,0.,.8,24.,17.,
 42.,4.,.06,.16,.3,-.3,14.,14.,
 44.,4.,.2,1.57,-.3,0.,14.,21.,48.);
const vec3 Y[]=vec3[](vec3(1.,.36,.05),vec3(.16,.14,1.),vec3(1.,.04,.4),vec3(.03,.5,1.),vec3(.75,1.,.12),vec3(.05,.3,.9),vec3(1.,.16,.22),vec3(.06,.4,1.),vec3(1.,.35,.1),vec3(.3,.1,1.));
// integer hash: every inlined copy of the plan must agree on a cell to the last bit
float hash(vec2 p){
 uvec2 i=uvec2(ivec2(p))*uvec2(1597334673u,3812015801u);
 uint n=(i.x^i.y)*1597334673u;
 n=(n^n>>15)*2798796415u;
 return float(n>>8)/16777216.;
}
float noise(vec3 p){
 vec3 i=floor(p),f=p-i;f*=f*(3.-2.*f);
 vec2 u=i.xy+i.z*37.;
 vec4 v=vec4(hash(u),hash(u+vec2(1,0)),hash(u+vec2(0,1)),hash(u+1.));
 u+=37.;
 v=mix(v,vec4(hash(u),hash(u+vec2(1,0)),hash(u+vec2(0,1)),hash(u+1.)),f.z);
 v.xy=mix(v.xz,v.yw,f.x);
 return mix(v.x,v.y,f.y);
}
// nearest cell of concentric rings, radius of ring j is 4j+o; turn is the speed of the first ring
vec4 ring(vec2 p,float o,float turn){
 float r=length(p),j=clamp(round((r-o)/4.),0.,6.),m=j*6.+(o>0.?3.:0.),a=atan(p.y,p.x)+(mod(j,2.)-.5)*b*turn/(j+1.);
 if(m<1.)return vec4(9);
 float c=round(a*m/6.2832);
 a-=c*6.2832/m;
 return vec4(r-j*4.-o,a*r,j,mod(c,m));
}
// The floor plan. Everything that blocks or gives light lives here.
float plan(vec2 p){
 vec4 c=vec4(0);
 c.zw=round(p/4.);c.xy=p-c.zw*4.;
 float z=k==3?1.8:1.;
 if(k>2)c=ring(p/z,0.,.2);
 float e=hash(c.zw+float(k)*9.);
 s=e;
 float d,u;
 vec2 q=c.xy;
 if(k==2)c.xy+=.9*vec2(sin(e*40.),cos(e*40.));
 if(k==1){
  u=hash(c.wz+70.); // a second hash: D3D11 folded fract(e*7.) to 0 inside the march loop
  c.xy=abs(c.xy)-.7-.6*vec2(e,u);
  d=max(c.x,c.y);
  h=2.+12.*e*u;
 }else{
  d=length(c.xy)*z-(k==2?.15+.3*e:.45+.2*e+.025*cos(atan(c.y,c.x)*14.));
  h=k==0?3.+4.*e:k==4?(1.+8.*exp(-.35*c.z))*(.5+e)+.7*sin(c.z*1.4-b*1.5708):9.;
 }
 // whatever stands in the camera's way sinks into the ground
 if(k<3)h*=smoothstep(1.2,4.,length(p-q-E.xz));
 // the title stands in the first world, the credits in the last
 if(k%4==0){
  vec2 v=p/vec2(42,10.5);
  if(k==4)v=b<176.?vec2(1):p/vec2(36,9);
  if(max(abs(v.x),abs(v.y))<.5)d=min(abs(c.w)<2.&&k==0||k==4&&c.z<5.&&b>176.?9.:d,(.5-textureLod(A[3],vec2(v.x+.5,(k==0?.25:.75)-v.y*.5),0.).r)*.6),h=2.5;
 }
 if(k==0)h*=1.-exp(-.7*max(b-32.,0.))*cos(1.6*max(b-32.,0.));
 if(k==4)h*=smoothstep(188.,182.,b);
 // lamps hang between the columns
 c=vec4(0);
 c.zw=floor(p/4.);c.xy=p-c.zw*4.-2.;
 u=hash(c.zw+31.);
 if(k>2)c=ring(p/z,2.,-.3),u=hash(c.zw+31.);
 else if(k!=2)c.x+=sign(u-.5)*1.05;
 else c.xy+=1.3*vec2(sin(b*.3*u+u*40.),cos(b*.23+u*90.));
 l=length(c.xy)*z;
 g=1.3+.3*sin(b*.5+u*20.)+(k>2?1.:0.);
 float o=k==0?b-floor(u*64.)*.5:k==2?9.:k>2?b-128.-c.z*.5:(Z.z-c.w*4.-2.)/4.;
 if(k==0&&b>32.)o=(Z.z-c.w*4.-2.)/4.;
 // colour runs between two neighbours on the wheel, different in every world
 u=hash(c.wz+50.);
 C=mix(Y[k*2],Y[k*2+1],k==4?c.z/5.:step(k==3?.2:.35,u))*step(0.,o)*(k>2?(k==3?4.:7.)*exp(-mod(b-c.z,4.))+.6:.4+3.*exp(-max(o,0.)*1.5)+.4*K)*step(u,k==3?.4:k>1?.5:.7)*(1.-W);
 return d;
}
float world(vec3 p){
 if(k==2)p.x+=.25*sin(p.y*.6+p.z);
 float d=P=plan(p.xz);
 if(k==3)d-=4.6*pow(clamp(p.y/9.,0.,1.),4.);
 if(k==2)d+=p.y*.015;
 return max(d,p.y-h);
}
// distance to the spark, with a comet tail along the streets and a twin across the rings
float spark(vec3 p){
 if(k>2&&dot(p.xz,Z.xz)<0.)p.xz=-p.xz;
 p-=Z;
 if(n>2&&k<3&&p.z<0.)p.z*=.3;
 return length(p);
}
vec3 light(vec2 p,float m){
 p=(p-D)/S;
 return textureLod(A[0],p+.5,m).rgb*smoothstep(.5,.4,max(abs(p.x),abs(p.y)));
}
void main(){
 b=R.z/.48;
 while(V[n*8+8]*4.<=b&&n<19)n++;
 int i=n*8;
 k=int(V[i+1]);
 float x=(b/4.-V[i])/(V[i+8]-V[i]),f=1.3,pitch,yaw,dist;
 if(n==2||n==19)x=smoothstep(0.,.8,x);
 pitch=mix(V[i+2],V[i+3],x);yaw=mix(V[i+4],V[i+5],x);dist=mix(V[i+6],V[i+7],x);
 K=b<32.||b>96.&&b<128.||b>176.?0.:exp(-fract(b)*5.);
 W=smoothstep(166.,174.,b);
 // the spark
 float v=k==2?1.:4.;
 Z=vec3(2.+.8*sin(b*.785),1.3+.3*sin(b*1.3),b*v);
 vec3 ta=Z;
 if(n<3){
  Z=mix(vec3(-12.*cos(b*.196),1.3,5.*sin(b*.589)),Z-vec3(0,0,128),smoothstep(32.,40.,b));
  ta=mix(vec3(n<1?24.*x-12.:0.,0,0),Z,smoothstep(32.,42.,b));
 }else if(k==0)Z.z-=128.,ta=Z;
 if(k>2)Z=vec3(5.6*sin(b*.7854),1.5,5.6*cos(b*.7854)),ta=vec3(0,3,0);
 if(pitch>.5||k>2)S=n>18?64.:56.;
 D=floor((ta.xz+vec2(sin(yaw),cos(yaw))*max(0.,S*.36-dist)*cos(pitch))*R.x/S)*S/R.x;
 vec3 w=vec3(sin(yaw)*cos(pitch),-sin(pitch),cos(yaw)*cos(pitch));
 E=ta-w*dist;E.y=max(E.y,.4);
 vec3 gold=vec3(1.,.5,.16);
 if(R.y<1.){
  vec2 u=gl_FragCoord.xy/R.x,p=(u-.5)*S+D;
  float x=S/R.x,d=plan(p),a=smoothstep(-.5*x,.5*x,d),e=smoothstep(.2,.1,l),y=smoothstep(.3,.2,spark(vec3(p.x,Z.y,p.y)));
  O=vec4((C*e*5.+gold*y*(4.+4.*K)*(1.-W))*a+textureLod(A[0],u,0.).rgb*mix(.7,.006,a),a*mix(.983,.998,W)*(1.-.5*max(e,y)));
  if(min(min(u.x,u.y),min(1.-u.x,1.-u.y))<1.5/R.x)O=vec4(0);
  if(u.y>1.-1.5/R.x)O.rgb=vec3(1.,.45,.17)*W*11.*smoothstep(.3,.2,abs(u.x-.6));
  return;
 }
 vec3 col=vec3(0);
 for(int aa=0;aa<2;aa++){
  vec2 u=(2.*gl_FragCoord.xy+vec2(aa,1-aa)-.5-vec2(R.w,R.y))/R.y;
  vec3 r=vec3(cos(yaw),0,-sin(yaw)),v=cross(w,r),ro=E,rd=normalize(u.x*r+u.y*v+f*w);
  
  float j=hash(gl_FragCoord.xy+b*7.+float(aa)*50.),T=1.,X=99.,q=max(0.,(ro.y-15.)/max(.001,-rd.y))+j*.3;
  vec3 H=vec3(0,-1,0);
  for(int i=0;i<170;i++){
   vec3 p=ro+rd*q;
   if(p.y<0.){
    // wet floor
    ro=p=ro+rd*(ro.y/-rd.y);X=min(X,q);
    vec3 c=light(p.xz,1.);
    vec2 m=abs(fract(p.xz*.5)-.5);
    float N=noise(vec3(p.xz*1.7,1.));
    c*=(n<2?.8:n<3?mix(.8,.18,x):n>18?.35:.18)*(.7+.5*N)*(.4+.6*smoothstep(.0,.03,min(m.x,m.y)));
    col+=c*T;T*=(.06+.9*pow(1.+rd.y,4.))*smoothstep(.1,.6,N);
    rd.y=-rd.y;q=.05+j*.2;
    if(T<.01)break;
    continue;
   }
   float d=world(p);
   if(d<.003+q*.0004){
    X=min(X,q);H=p;break;
   }
   float z=length(vec2(l,p.y-g)),y=spark(p),
   a=min(min(d*.8,.3+q*.004),.08+.5*min(z,y));
   d=abs(p.y-1.3);
   float m=.02*exp(-.3*p.y)*(.1+1.8*noise(p*.7+vec3(0,-.1*b,.15*b)))*(n<2||n>18?.4:1.);
   col+=T*a*(m*light(p.xz,log2(1.+d*4.))*3./(1.+.1*d*d)+C*.014/(z*z*z+.003)+gold*(1.-W)*.016/(y*y*y+.001));
   col+=T*a*W*(n>18?.006:.02)*exp(-.25*p.y)*vec3(.9,.36,.2);
   T*=exp(-a*(m+W*.015));
   q+=a;
   if(q>70.||p.y>15.&&rd.y>0.)break;
  }
  if(H.y>=0.){
    vec3 n=vec3(0);
    for(int z=0;z<4;z++){vec3 o=.5773*(2.*vec3((((z+3)>>1)&1),((z>>1)&1),(z&1))-1.);n+=o*world(H+o*.01);}
    n=normalize(n);
    vec3 c=light(H.xz+n.xz*.3,clamp(log2(1.+abs(H.y-1.3)*3.),0.,4.))/(1.+.08*H.y*H.y);
    c*=.6*(.85+.3*noise(H*19.))*(1.-.95*max(n.y,0.));
    if(k==1){
     vec2 m=vec2(dot(H.zx,abs(n.xz)),H.y)*vec2(2.6,2.),f=abs(fract(m)-.5);
     c+=(1.-abs(n.y))*vec3(1.,.6,.25)*step(max(f.x*1.3,f.y),.33)*step(.62,hash(floor(m)+s*70.))*(H.z<Z.z+2.?1.:.12);
     c+=(n.y>.5?smoothstep(-.16,-.12,P):smoothstep(.1,.06,abs(h-H.y-.12)))*Y[s>.4?2:3]*(H.z<Z.z+2.?.6+3.*K:.1);
    }else c*=.5+.5*smoothstep(.0,.03,abs(fract(H.y/1.3)-.5));
    col+=c*T;T=0.;
  }
  // embers, lit by the light around them
  for(float i=1.;i<7.;i++)if(i*1.9<X){
   vec2 m=u*i*1.5+vec2(sin(b*.2+i)-yaw*i*2.,-b*.12+ta.z*.2*i),c=fract(m)-.5;
   float z=hash(floor(m)+i*9.);
   vec3 p=E+normalize(u.x*r+u.y*v+f*w)*i*1.9;
   c+=.35*vec2(sin(z*50.+b*.3),cos(z*80.+b*.2));
   if(p.y>0.)col+=light(p.xz,2.)*smoothstep(.04,.0,length(c))*pow(z,6.)*8.;
  }
  // a crescent for the night
  vec3 q1=rd-normalize(vec3(-.35,.3,1)),q2=rd-normalize(vec3(-.32,.32,1));
  col+=T*mix(vec3(.004,.007,.02)+smoothstep(.06,.057,length(q1))*smoothstep(.052,.06,length(q2))+.02*exp(-9.*length(q1)),vec3(.9,.35,.16)*exp(-abs(rd.y)*4.)+vec3(.05,.09,.2)+vec3(9.,4.,1.5)*exp(-90.*length(rd-normalize(vec3(.15,.06,1)))),W*.6);
 }
 col=pow(max(mix(vec3(dot(col,vec3(.3,.6,.1))),col,1.35),0.),vec3(1.35))*.75*(1.+.8*exp(-4.*(b-V[i]*4.)))*smoothstep(0.,3.,b)*smoothstep(192.,186.,b);
 col=col*(2.51*col+.03)/(col*(2.43*col+.59)+.14);
 O=vec4(pow(col,vec3(.4545))+(hash(gl_FragCoord.xy+b)-.5)*.03,1);
}
