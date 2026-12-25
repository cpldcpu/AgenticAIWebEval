precision highp float;
precision highp int;
precision highp sampler2D;
uniform sampler2D B[6];
uniform vec4 R[13];
out vec4 O;
vec3 hash(vec3 p){
 uvec3 q=uvec3(ivec3(floor(p)))*uvec3(1597334673u,3812015801u,2798796415u);
 q=(q.x^q.y^q.z)*uvec3(1597334673u,3812015801u,2798796415u);
 return vec3(q>>8)/16777216.;
}
// gradient noise: x value, yz gradient. Pass 3 draws 64 cells of it, the others read them
vec3 noise(vec2 p){
#if PASS!=3
 return textureLod(B[3],p/64.,0.).xyz+vec3(.5,0,0);
#else
 vec2 f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.),v=30.*f*f*(f*(f-2.)+1.);
 vec3 s=vec3(.5,0,0);
 for(int i=0;i<4;i++){
  vec2 o=vec2(i&1,i>>1),w=mix(1.-u,u,o),g=1.4*hash(vec3(mod(p+o+64.,64.),0)).xy-.7;
  float a=dot(g,f-o);
  s+=vec3(a*w.x*w.y,g*w.x*w.y+a*(2.*o-1.)*v*w.yx);
 }
 return s;
#endif
}
float fbm(vec2 p){
 float s=0.,a=.5;
 for(int i=0;i<5;i++){s+=a*noise(p).x;p=mat2(1.6,-1.2,1.2,1.6)*p+7.;a*=.5;}
 return s;
}
#if PASS%4==0
const vec3 warm=vec3(1.,.66,.33),lamp=vec3(1.,.76,.47);
float seed,T,D;
vec3 o,d;
int Z,M;
float rnd(){
 seed++;
 return fract(hash(vec3(gl_FragCoord.xy,seed)).x+R[0].w*(mod(seed,2.)<1.?.7549:.5698));
}
// the street bends
float C(float z){return 8.*sin(z*.019)+2.*sin(z*.047);}
float box(vec2 p,vec2 b){p=abs(p)-b;return length(max(p,0.))+min(max(p.x,p.y),0.);}
float box(vec3 p,vec3 b){p=abs(p)-b;return length(max(p,0.))+min(max(p.x,max(p.y,p.z)),0.);}
float rod(vec3 p,vec3 a,vec3 b){b-=a;p-=a;return length(p-b*clamp(dot(p,b)/dot(b,b),0.,1.));}
void add(float d,int m){if(d<D){D=d;M=m;}}
// brightness of note n, some seconds ago: the piano roll of the score
float note(float n,float ago){return textureLod(B[4],vec2((n+.5)/16.,(T-ago)/120.),0.).x;}
vec3 tree,rider;
float snow,show,tint;
// the lamps come on one after the other, and go out again
float power(float z){z=abs(z-o.z)/48.;return smoothstep(0.,.1,T-5.-z)*smoothstep(0.,.1,116.-z*2.-T);}
// 0 ground 1 stone 2 glass front 3 metal 4 tree 5 cloth 6 box 7 lamp
float map(vec3 p){
 float s=p.x-C(p.z),a=abs(s),i=floor(p.z/24.),z=p.z-i*24.-12.;
 vec3 h=hash(vec3(i,s>0.,7));
 float W=i==7.||i==8.?26.:9.5,H=12.+4.*floor(h.x*4.),x=a-W,b;
 D=p.y-.13*smoothstep(5.2,5.24,a);M=0;
 // houses
 vec3 q=vec3(fract(z/3.)*3.-1.5,fract(p.y/4.)*4.-2.,x);
 b=box(vec3(x-7.,p.y-H*.5,z),vec3(7,H*.5,12));
 if(b<1.){
  if(h.y>.6){
   // glass between fins
   b=max(b,-box(vec3(q.x,q.y+.15,x),vec3(9,1.75,.45)));
   b=min(b,box(vec2(fract(z)-.5,x),vec2(.05,.4))+max(0.,p.y-H-.6));
   add(b,2);
  }else{
   float w=box(q.xy-vec2(0,.1),vec2(.62,1.2));
   b=max(b,-max(w,abs(x)-.35));
   b=min(b,max(abs(w-.13)-.08,-x-.1));
   b=min(b,box(vec2(x,q.y+1.85),vec2(.16,.1)));
   b=min(b,box(vec2(x,p.y-H+.35),vec2(.55,.3)));
   // rustic stones on the ground floor
   if(p.y<4.){vec2 g=vec2(z/1.5+.5*floor(p.y*1.6),p.y*1.6);g=abs(fract(g)-.5);b+=.035*smoothstep(.44,.48,max(g.y,g.x*.5+.25));}
   add(b,1);
  }
 }else add(b,1);
 // slate roofs
 add(max(max(max(p.y-H-4.,.86*(.3-x)+.5*(p.y-H)),H-.1-p.y),abs(z)-12.),3);
 // the next house may be higher
 if(p.y>11.||W<20.)D=min(D,12.3-abs(z));
 // bollards
 q=vec3(a-5.8,p.y,mod(p.z,2.6)-1.3);
 add(rod(q,vec3(0),vec3(0,1,0))-.06,3);
 // the pole of the traffic light
 add(max(length(vec2(s-5.6,p.z-66.))-.06,p.y-3.2),3);
 // lamps on wires
 q=p-vec3(0,8.5,floor(p.z/30.)*30.+15.);
 q.x-=C(p.z-q.z);
 add(box(q,vec3(.75,.04,.13)),7);
 // the tree
 q=p-tree;
 b=length(q.xz);
 if(b<6.){
  float y=q.y-.4;
  z=atan(q.z,q.x);
  add(max(.4-q.y,(b-(14.-y)*(.24+.12*noise(vec2(z*3.,y*.9)).x+.13*noise(vec2(z*10.186,y*2.2)).x+.05*fract(-y*.7+noise(vec2(z*2.,y)).x)))*.45),4);
 }else add(b-5.5,4);
 // a car, always far away
 q=vec3(s+1.8,p.y,p.z-R[5].z);
 add(min(box(q-vec3(0,.6,0),vec3(.7,.2,2.)),box(q-vec3(0,1.1,.3),vec3(.5,.2,.9)))-.18,3);
 // people in long coats, alone or in pairs, walk away along the houses
 z=p.z-T*1.3;i=floor(z/13.);
 h=hash(vec3(i,s>0.,325));
 q=vec3(a-7.6-.4*h.x,p.y-.13,z-i*13.-2.-9.*h.y);
 b=length(q-vec3(0,.9,0))-1.2;
 if(b<.3&&h.z<.4){
  x=sign(q.x);
  h=hash(vec3(i,s>0.,x+5.));
  // the second one is not always there
  if(x>0.||h.y>.3){
   tint=h.z;
   q.x-=x*.37;
   q*=1.+.1*h.x;
   z=T*5.8+h.y*9.;
   vec3 w=q*vec3(1,1,1.35),v=vec3(abs(q.x),q.yz);
   float g=sin(z)*sign(q.x);
   add(max(rod(w,vec3(0,.5,0),vec3(0,1.24,0))-.27+.06*smoothstep(.5,1.1,q.y),.5-q.y)*.7,5);
   add(rod(q,vec3(0,1.38,0),vec3(0,1.52,.03))-.08,5);
   add(rod(q,vec3(0,1.6,.02),vec3(0,1.66,.03))-.095,9);
   add(rod(v,vec3(.15,1.34,0),vec3(.25,1.08,-.1*g))-.065,5);
   add(rod(v,vec3(.25,1.08,-.1*g),vec3(.24,.84,.06-.2*g))-.045,5);
   // the foot that swings forward leaves the ground
   v.y-=.09*max(0.,cos(z)*sign(q.x));
   add(rod(v,vec3(.09,.6,.1*g),vec3(.09,.08,.24*g))-.06,5);
   add(rod(v,vec3(.09,.04,.24*g),vec3(.1,.04,.24*g+.14))-.045,5);
  }
 }else add(max(b,.3),5);
 // the courier
 q=p-rider;
 b=length(q-vec3(0,1,0))-1.4;
 if(b<.3){
  vec3 w=q-vec3(0,.34,q.z>0.?.55:-.55);
  add(length(vec2(length(w.yz)-.31,w.x))-.03,3);
  w=vec3(abs(q.x),q.yz);
  // fork and handlebar, frame
  add(rod(w,vec3(.05,.35,.55),vec3(.03,1.,.4))-.016,3);
  add(rod(w,vec3(0,1.03,.38),vec3(.29,1.05,.36))-.016,3);
  add(rod(q,vec3(0,.8,.42),vec3(0,.33,-.03))-.024,3);
  add(rod(q,vec3(0,.33,-.03),vec3(0,.9,-.22))-.02,3);
  // jacket, neck, helmet
  add((rod(q*vec3(.75,1,1),vec3(0,1.02,-.2),vec3(0,1.42,.02))-.155)*.9,5);
  add(rod(q,vec3(0,1.5,.05),vec3(0,1.64,.12))-.075,5);
  add(length((q-vec3(0,1.73,.11))*vec3(1.15,1,.85))-.125,3);
  // the pedals turn as far as the bicycle rolls
  z=R[5].x*-1.4;
  vec2 f=.17*vec2(sin(z),cos(z))*sign(q.x);
  add(rod(w,vec3(.1,.95,-.18),vec3(.12,.7+f.x*.6,.2+.3*f.y))-.075,5);
  add(rod(w,vec3(.12,.7+f.x*.6,.2+.3*f.y),vec3(.11,.4+f.x,f.y-.06))-.05,5);
  add(rod(w,vec3(.11,.34+f.x,f.y-.06),vec3(.12,.34+f.x,f.y+.12))-.04,5);
  add(rod(w,vec3(.21,1.42,.03),vec3(.3,1.17,.13))-.065,5);
  add(rod(w,vec3(.3,1.17,.13),vec3(.27,1.07,.36))-.05,5);
  w=q-vec3(0,1.38,-.35);w.yz+=vec2(w.z,-w.y)*.2;
  add(box(w,vec3(.17,.19,.14))-.04,6);
 }else add(b,5);
 return D;
}
// one loop finds the surface and then its normal, so that map is compiled once
vec3 N;
float march(vec3 o,vec3 d,float t,float far,int n){
 float e=0.,H=0.;
 vec3 q=vec3(0);
 int m=0;
 N=vec3(0,1e-9,0);
 for(int i=Z;i<n;i++){
  float h=map(o+d*t+q);
  if(e>0.){
   N+=q*(h-H);
   if(q.z>0.){M=m;return t;}
   q=q.zxy;
  }else{
   if(t>=far)return far;
   if(abs(h)<.0004*t+.0005){H=h;m=M;e=.0007*t+.001;q.x=e;n=i+5;}
   else t=min(far,t+h*.85);
  }
 }
 return far;
}
// or in a wet mirror: k is the blur of the mirror, sideways and upwards
float far;
vec2 k;
float glint(vec3 L,float r){
 vec3 v=L-o,x=normalize(vec3(-d.z,0,d.x)),y=cross(x,d);
 float l=length(v);
 v/=l;
 if(l>far||dot(v,d)<0.)return 0.;
 vec2 s=sqrt(k*k+r*r/l/l+5e-7),q=vec2(dot(v,x),dot(v,y))/s;
 l=exp(-l*.012)/(l*l*s.x*s.y);
 return k.x>0.?l/pow(1.+dot(q,q),2.):l*exp(-dot(q,q));
}
// all lights that are smaller than a pixel or so
vec3 lights(){
 vec3 c=vec3(0);
 float g=dot(d.xz,d.xz);
 // strings of bulbs
 for(int i=Z;i<92;i++){
  vec2 n=vec2(i%4,floor(o.z/7.)+sign(d.z)*float(i/4-2));
  vec3 h=hash(vec3(n,3));
  vec2 v=vec2(n.x*3.2-6.+h.x*2.5,n.y*7.+h.y*6.);
  v.x+=C(v.y);
  v-=o.xz;
  float t=dot(v,d.xz)/g,w=dot(v,vec2(-d.z,d.x))/sqrt(g);
  if(t<0.||abs(w)>.1+t*(.01+k.x*6.))continue;
  float b=4.2+h.z*5.,y=max(0.,floor((o.y+d.y*t-b)/1.5+.5));
  if(k.x==0.&&t<far&&o.y+d.y*t>b)c+=warm*.05*exp(-t*.04-w*w/(2e-5+t*t*4e-7))/(1.+t*.2);
  for(float j=k.x>0.?max(0.,y-2.):y;j<=(k.x>0.?y+2.:y);j++){
   if(j>7.)break;
   // higher is higher, and the sound runs down the street
   float e=note(mod(j*2.+floor(h.x*9.),16.),abs(v.y)/60.);
   c+=warm*(.05*power(v.y+o.z)+(T<10.?3.:.45)*e)*glint(vec3(v+o.xz,b+j*1.5).xzy,.03);
  }
 }
 // lamps, only for mirrors
 if(k.x>0.)for(int i=Z;i<5;i++){
  float z=(floor(o.z/30.)+float(i)-1.)*30.+15.;
  c+=30.*power(z)*lamp*glint(vec3(C(z),8.4,z),.6);
 }
 c+=vec3(1.,.02,.01)*.5*glint(rider+vec3(0,.85,-.62),.04);
 // traffic light, headlights
 c+=(T<40.?vec3(1.,.02,.01):vec3(.03,1.,.6))*3.*glint(vec3(C(66.)+5.6,3.4,66),.1);
 for(float x=-.7;x<1.;x+=1.4)c+=vec3(.75,.88,1.)*max(0.,d.z)*6.*glint(vec3(C(R[5].z-2.3)-1.8+x,.68,R[5].z-2.3),.07);
 return c;
}
// glow of the lamps in the mist, up to distance t
vec3 mist(float t){
 vec3 c=vec3(.0075,.007,.0068)*(1.-exp(-t*.012))*(1.+fbm(d.xz*2.+T*.02));
 for(int i=Z;i<6;i++){
  float z=(floor(o.z/30.)+float(i)-1.)*30.+15.,b,h;
  vec3 v=vec3(C(z),8.3,z)-o;
  b=dot(v,d);h=sqrt(max(.02,dot(v,v)-b*b));
  c+=power(z)*lamp*.028*(atan((t-b)/h)+atan(b/h))/h*exp(-max(0.,b)*.014)*smoothstep(2.5,-3.,o.y+d.y*clamp(b,0.,t)-8.3);
 }
 return c;
}

vec3 pos,nor,alb,emit;
float rough,F;
// what the ray has hit at pos, coming along d
void surface(){
 float s=pos.x-C(pos.z),a=abs(s),t=length(pos-o);
 int m=M;
 emit=vec3(0);F=0.;rough=.3;
 alb=vec3(.02);
 if(m==0){
  // slabs of many sizes, laid at an angle
  vec2 g=mat2(.88,.47,-.47,.88)*vec2(s,pos.z)*(a>5.24?2.:1.3);
  float r=floor(g.y/.7),l=1.+.5*hash(vec3(r,1,1)).x;
  g.x=g.x/l+hash(vec3(r,2,1)).y*9.;
  vec3 h=hash(vec3(floor(g.x),r,4));
  vec2 e=(.5-abs(vec2(fract(g.x),fract(g.y/.7))-.5))*vec2(l,.7);
  float j=smoothstep(.004,.014+t*.001,min(e.x,e.y)),n=fbm(pos.xz*.5),wet=smoothstep(.5,.62,n+.12*(h.z-.5));
  if(a>4.75&&a<5.2)wet=j=1.;
  if(a>5.19&&a<5.5){j=1.;h=vec3(.7);}
  alb=vec3(.2,.16,.12)*(.35+.6*h.x)*(.6+.8*fbm(pos.xz*7.))*(.4+.6*j)*(1.-.5*wet);
  rough=mix(.09+.1*h.y+.1*fbm(pos.xz*3.),.025,wet*.8);
  nor=normalize(nor+vec3(h.x-.5,0,h.y-.5)*.035+(noise(pos.xz*25.).yxz*vec3(1,0,1)*.02+noise(pos.xz*4.).yxz*vec3(1,0,1)*.01)*(1.2-wet));
  F=.03;
 }
 if(m==1||m==2){
  float i=floor(pos.z/24.),W=i==7.||i==8.?26.:9.5,x=a-W;
  vec3 h=hash(vec3(i,s>0.,7)),q=hash(vec3(floor(vec2(pos.z/3.,pos.y/4.)),s>0.));
  vec2 f=vec2(fract(pos.z/3.)*3.-1.5,fract(pos.y/4.)*4.-2.);
  alb=vec3(.33,.27,.21)*(.55+.7*fbm(vec2(pos.z,pos.y)*vec2(1.,.35)))*(.85+.3*fbm(pos.zy*9.));
  if(m==2)alb=vec3(.12,.12,.11);
  if(x>.3&&x<.6){
   alb=vec3(.01);F=.04;rough=.004;
   if(m==1){
    // rooms behind curtains
    float c=min(abs(f.x),abs(f.y-.5));
    emit=warm*(step(.82,q.x)*(.2+.4*q.y)*power(pos.z)+note(floor(q.z*16.),0.)*show)*(.7+.3*sin(f.x*9.))*smoothstep(.03,.05,c);
    alb+=.2*step(c,.04);
   }else{
    // offices: the ceiling and its lamps in perspective
    float y=(1.6-f.y)/max(.02,d.y);
    vec2 e=pos.zx+d.zx*y;
    emit=vec3(.75,.95,1.)*max(step(.6,q.x)*power(pos.z),step(floor(pos.y/4.)/6.,note(mod(floor(pos.z/3.)*3.,16.),0.)*1.2-.1)*show)*(.02+.03*q.y+.03*f.y+exp(-y*.12)*1.2*step(fract(e.x*.7),.6)*step(fract(e.y*.45),.14));
   }
  }
 }
 // the last light
 if(vec3(floor(pos.zy/vec2(3,4)),s>0.)==vec3(67,1,0))emit+=warm*F*30.*step(117.,T);
 if(m==4){
  vec3 q=pos-tree;
  alb=vec3(.02,.03,.012);
  vec2 g=vec2(atan(q.z,q.x)*14.,q.y*4.),i=floor(g);
  vec3 h=hash(vec3(i,8));
  g=(fract(g)-.1-.8*h.xy)*vec2(max(.3,length(q.xz))/14.,.25);
  float r=.0012+t*t*1.5e-6;
  emit=warm*step(.3,fract(h.z*7.))*(.15*power(200.)+1.6*note(floor(h.z*16.),q.y/20.))*.012/r*exp(-dot(g,g)/r)+warm*.02;
 }
 if(m==5)alb=vec3(.035,.035,.04);
 if(m==6)alb=vec3(.04,.17,.16);
 // grey hair, dark hair, hats
 if(m==9)alb=vec3(.2,.18,.16)*tint*tint;
 // snow stays where it lands
 float l=snow*smoothstep(.45,.75,nor.y+.3*fbm(pos.xz*3.)-.15)*(m==4?.4:m==0?smoothstep(.0,.3,snow*1.6-fbm(pos.xz*.6))*(1.-.5*step(abs(s-R[5].y),.03)*step(pos.z,R[5].x)):1.);
 alb=mix(alb,vec3(.36,.41,.5),l);
 F*=1.-l;emit*=1.-.7*l;
 if(m==7&&k.x<.02)emit=lamp*10.*power(pos.z);
}
void init(vec2 x){
 T=R[0].x;Z=int(min(T,0.));snow=smoothstep(82.,112.,T);show=step(50.,T)*step(T,80.);
 tree=vec3(C(200.)-13.,0,200);
 rider=vec3(C(R[5].x)+R[5].y,0,R[5].x);
 mat3 m=mat3(R[2].xyz,R[3].xyz,R[4].xyz);
 o=R[1].xyz;d=normalize(m*vec3((2.*x-R[0].yz)/R[0].z,R[2].w));
 k=vec2(0);
}
#endif
#if PASS==0
void main(){
 init(floor(gl_FragCoord.xy)+fract(R[0].w*vec2(.7549,.5698)));
 vec3 c=vec3(0),w=vec3(1),dif=c,amb=c,mir,md,mw=c,sky=vec3(.02,.016,.013);
 float depth=1e3,L=0.;
 // 0 eye, 1 towards a lamp, 2 surroundings, 3 mirror
 for(int b=Z;b<4;b++){
  if(b==3){
   if(mw.g<.001)break;
   w=mw;o=mir;d=md+rough*rough*(vec3(rnd(),rnd(),rnd())-.5);
   d.y=nor.y>.5?abs(d.y):d.y;
   d=normalize(d);
  }
  far=b==1?L:b==2?3.:b==3?120.:260.;
  float t=march(o,d,.02,far,b==0?170:b==3?90:40);
  if(b==1){
   if(t>=far)c+=dif;
   float u=rnd()*2.-1.,f=rnd()*6.28;
   d=normalize(nor+vec3(sqrt(1.-u*u)*vec2(cos(f),sin(f)),u)*.99);
   continue;
  }
  if(b==2){
   c+=amb*min(1.,.1+t/far);
   continue;
  }
  bool hit=t<far;
  far=t;
  if(b==3)d=md;
  c+=w*mist(t);
  // what the eye sees of the lights is drawn later, at full resolution
  if(b>0)c+=w*lights();
  w*=exp(-t*.012);
  if(!hit)break;
  pos=o+d*t;nor=normalize(N);
  surface();
  if(b==0)depth=t;
  c+=w*emit;
  // two lamps, only the nearer one casts shadows
  float z=0.;
  vec3 l;
  for(int i=Z;i<2;i++){
   z=floor(pos.z/30.)*30.+15.+(i<1?sign(fract(pos.z/30.)-.5)*30.:0.);
   l=vec3(C(z)+rnd()-.5,8.4,z)-pos;
   L=length(l);l/=L;
   dif=power(z)*w*alb*lamp*39.*max(0.,dot(nor,l))*max(0.,l.y*1.2+.1)/(L*L);
   if(i<1)c+=dif*.7;
  }
  amb=w*alb*sky*(.4+.6*power(pos.z))*(1.+.5*nor.y)*3.14;
  // the tail light
  vec3 e=rider+vec3(0,.85,-.7)-pos;
  z=dot(e,e);
  c+=w*alb*vec3(1.,.02,.01)*smoothstep(-.2,.6,e.z)*max(0.,dot(nor,e/sqrt(z)))/(z+.05);
  if(b==3){c+=dif+amb;break;}
  F=F>0.?F+(1.-F)*pow(1.-max(0.,-dot(d,nor)),5.):0.;
  mw=w*F;
  md=reflect(d,nor);
  if(nor.y>.5)md.y=abs(md.y);
  mir=pos+normalize(N)*.02;
  k=rough*vec2(2.*max(.03,abs(md.y)),2.);
  o=mir;d=l;L-=.3;
 }
 if(any(isnan(c)))c=vec3(0);
 O=vec4(min(c,40.),depth);
}
#endif
#if PASS==4
// everything small and bright, on top of the rebuilt picture
void main(){
 init(gl_FragCoord.xy);
 vec4 s=texelFetch(B[2],ivec2(gl_FragCoord.xy),0);
 far=s.w;
 vec3 c=s.rgb+lights();
 // falling snow, sheet behind sheet
 for(int i=Z;i<22;i++){
  float t=1.2*exp2(float(i)*.22),z,l;
  if(t>far||T<80.)break;
  vec3 p=o+d*t;
  z=floor(p.z/30.)*30.+15.;
  l=length(p-vec3(C(z),8.4,z));
  p.y+=T*1.1;p.xz+=.3*sin(p.y*.7+vec2(T*.5+float(i),T*.7));
  p*=1.7;
  vec3 h=hash(p+float(i)*37.)*.7+.15,q=fract(p)-h;
  q-=d*dot(q,d);
  float r=.014+.0012*t;
  c+=vec3(1.,.85,.68)*smoothstep(80.,95.,T)*(.03+5.*power(z)/(l*l+6.))*exp(-t*.02)*.00022/(r*r)*smoothstep(r,r*.3,length(q)/1.7);
 }
 O=vec4(c,1);
}
#endif
#if PASS==1
void main(){
 // gather the samples of many frames: each one is taken at another place inside its pixel
 vec2 q;
 vec3 a=vec3(0),b=a,c;
 vec4 s=texelFetch(B[0],ivec2(gl_FragCoord.xy),0);
 float n=s.w;
 for(int j=0;j<9;j++){
  vec4 e=texelFetch(B[0],ivec2(gl_FragCoord.xy)+ivec2(j%3,j/3)-1,0);
  c=e.rgb/(1.+e.g);
  a+=c/9.;b+=c*c/9.;n=min(n,e.w);
 }
 b=sqrt(max(b-a*a,0.));
 vec3 p=(R[1].xyz-R[6].xyz+n*normalize(mat3(R[2].xyz,R[3].xyz,R[4].xyz)*vec3((2.*gl_FragCoord.xy-R[0].yz)/R[0].z,R[2].w)))*mat3(R[7].xyz,R[8].xyz,R[9].xyz);
 q=.5+.5*p.xy/p.z*R[7].w*vec2(R[0].z/R[0].y,1);
 vec4 h=textureLod(B[1],q,0.);
 c=clamp(h.rgb/(1.+h.g),a-1.3*b,a+1.3*b);
 c=R[0].w<2.||max(abs(q.x-.5),abs(q.y-.5))>.5?a:mix(c,s.rgb/(1.+s.g),abs(h.w-n)>.2+.15*n?.3:.08);
 O=vec4(c/(1.-c.g),s.w);
}
#endif
#if PASS==2
void main(){
 vec2 uv=gl_FragCoord.xy/R[0].yz,p=uv-.5;
 vec3 c=textureLod(B[5],uv,0.).rgb;
 for(float i=1.;i<48.;i++)c+=textureLod(B[5],uv+vec2(sin(i*2.4),1.78*cos(i*2.4))*i*i*5e-5,log2(i)+1.).rgb*.07/(i+3.);
 // a fingerprint on the lens draws every light out into a slanted ray
 for(int i=-30;i<31;i++){
  float x=float(i)+hash(vec3(gl_FragCoord.xy,R[0].w)).y-.5;
  vec3 e=min(textureLod(B[5],uv+vec2(.6,-.6)*x/45.,4.4).rgb,4.);
  c+=max(e-.6,0.)*.007*exp(-abs(x)*.07);
 }
 c*=2.*(1.-.7*dot(p,p));
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 c=pow(c,vec3(.4545));
 O=vec4(mix(c,c*c*(3.-2.*c),.35)+(hash(vec3(gl_FragCoord.xy,R[0].w)).x-.5)*.015,1);
}
#endif
#if PASS==3
void main(){O=vec4(noise(gl_FragCoord.xy/16.)-vec3(.5,0,0),1);}
#endif
