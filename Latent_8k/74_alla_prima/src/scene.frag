// MODE 0 bakes the height maps, 1 is the motif (colour, signed distance), 2 and 3 are the brush.
// Painting coordinates: x right, y up, z into the picture. The lake is y=0.
uniform vec4 R;
uniform sampler2D A,B;
const float LEN=19.2,RATE=13e3;
int S;            // scene
float T,F;        // time, focal length
float K,           // distance along a swan
 U;                // speed of the thing that was hit
vec3 ro,P,D;      // eye, point that was hit, direction of the brush there
mat3 m;

// number of the shot: the first and the last picture are one shot each
float shot(float t){float q=floor(t/9.6);return q<2.?0.:q>9.?10.:q;}
float hash(vec2 p){return fract(sin(dot(mod(p,289.),vec2(12.99,78.23)))*4375.5);}
float noise(vec2 p){
 vec2 i=floor(p),f=p-i;f*=f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
#if MODE==0
out vec4 O;
void main(){
 vec2 p=gl_FragCoord.xy/2048.*24.-vec2(12,0),q=p*.55;
 float a=.5,f=0.,r=0.,n;
 for(int i=0;i<8;i++){
  n=noise(q);f+=a*n;r+=a*(1.-abs(2.*n-1.));
  q=mat2(1.6,1.2,-1.2,1.6)*q+7.;a*=.5;
 }
 // the skyline of the Stockhorn range, read off the painting every 30 pixels
 int k[]=int[](22,26,30,31,33,35,36,36,41,42,42,44,45,45,44,42,44,44,42,42,43,40,37,38,39,41,47,42,38,36,34,35,36,37,37,37,37,35,33,33,33,32,32,32,32,31,32,30,28,27,24,22);
 float x=clamp(p.x*4.05+25.7,0.,50.);int i=int(x);
 float s=mix(float(k[i]),float(k[i+1]),fract(x))*.081-max(0.,abs(p.x)-5.4)*.45+(r-.6)*smoothstep(4.,7.,abs(p.x));
 O.r=s*smoothstep(8.7,10.3,p.y+r*1.6-.8)*smoothstep(17.,10.5,p.y)+(r-.6)*.6*smoothstep(10.,8.,p.y);
 // the flat hill in front of it, and the shore
 O.r=max(O.r,1.65+.4*r-max(abs(p.x-.1)*.9-.5,0.)-abs(p.y-7.8)*1.6);
 O.r=max(O.r,1.35+.4*r-max(abs(p.x-2.9)*.7-.7,0.)-abs(p.y-7.6)*1.6);
 O.r=mix(-.3,O.r,smoothstep(5.8,6.8,p.y))+smoothstep(5.6,6.3,p.y)*(.2+.9*f*smoothstep(4.,0.,abs(p.x-.3)));
 // the Niesen, a pyramid
 vec2 v=abs(mat2(.8,.6,-.6,.8)*(p-vec2(.6,11)));
 O.g=max(4.5-.72*(max(v.x,v.y)+.35*min(v.x,v.y))+(r-.6)*1.1,r*2.1-.7)*smoothstep(5.8,7.6,p.y+f)-.1;
 // high Alps
 n=1.-abs(2.*noise(p*.36+3.)-1.);O.b=n*n*4.6+(r-.6)*1.5-.5-7.*smoothstep(14.,19.,p.y+n);
 O.a=f;
}
#else
vec4 tex(vec2 p){return textureLod(B,p/24.+vec2(.5,0),0.);}
float fog(vec2 p){return S==3?.75+.9*tex(p*.8+T*vec2(.12,.05)).a+.16*tex(p*3.+T*.1).a:-9.;}
float land(vec2 p){vec4 h=tex(p);return S==2?h.g:S==3?h.b-4.*smoothstep(1.6,.2,abs(p.x+3.2-.44*p.y)):S==4?h.b+.5-6.*smoothstep(8.,5.,p.y):h.r;}
float G(vec2 v){return max(land(v),fog(v));}
// seven swans at night, one sail at dusk
float thing(vec3 p){
 if(S==4){
  p-=vec3(.1*T-9.,0,2.6);float i=clamp(round(p.x/.42),-3.,3.);
  p.x-=i*.42;p.z-=.1*sin(i*2.);
  K=p.x;float n=length(vec2(length(p.xy-vec2(.075,.1))-.045,p.z))-.014;
  if(p.x>.078&&p.y<.11)n=1.;
  return min(min(length(p*vec3(.55,1.05,1)-vec3(-.01,.028,0))-.048,n),length((p-vec3(.115,.115,0))*vec3(.6,1,1))-.014);
 }
 if(S==2){
  p-=vec3(3.6-.13*(T-38.4),0,4.4);
  float h=max(abs(p.y-.03)-.04,length(vec2(p.x*.24,p.z))-.07-.3*p.y);
  p.y-=.12;p.x=abs(p.x)-.015;
  return min(h,max(max(p.x*.9+p.y*.45-.26+.1*p.y*p.y,-p.x),max(-p.y,abs(p.z)-.012)));
 }
 return 9.;
}
// eye, focal length and orientation for scene S at time T
void cam(){
 float u=T-LEN*float(S);
 vec3 a=vec3(.1,.58,10);
 ro=vec3(.5-.03*u,.6,-.7+.03*u);F=2.;
 if(S==1)ro=vec3(-4.6+.3*u,3.1+.05*u,3.2+.16*u),a=vec3(.1+.08*u,2.9,10),F=1.7;
 if(S==2)ro=vec3(-1.6+.07*u,.42+.02*u,.6),a=vec3(.2,1.15,8),F=1.9;
 if(S==3)ro=vec3(-3.+.16*u,2.75+.15*sin(u*.3),.5+.36*u),a=ro+vec3(.4*sin(u*.16),-.1,1),F=1.5;
 if(S==4)ro=vec3(.02*u,.36,.4),a=vec3(0,.95,8),F=1.9;
 // each picture but the first and the last has a second motif
 if(u>9.6){
  if(S==1)ro=vec3(3.6-.12*u,1.5+.03*u,4.4),a=vec3(.3,2.7,10),F=1.6;
  if(S==2)ro=vec3(4.3-.15*u,.2,2.6),a=vec3(3.4-.13*u,.42,4.4),F=1.7;
  if(S==3)ro=vec3(-3.+.16*u,4.3+.06*u,.5+.36*u),a=ro+vec3(-.1,-.3,1);
  if(S==4)ro=vec3(.1*T-9.9,.17,1.75),a=vec3(.1*T-8.6,.3,3.2),F=1.6;
 }
 vec3 z=normalize(a-ro),x=normalize(vec3(z.z,0,-z.x));
 m=mat3(x,cross(z,x),z);
}
// six colours per scene: high sky, low sky, shadow, light, low ground, accent
vec3 pal(int i){
 int s=S>4?0:S;
 return vec3[](
  vec3(.92,.83,.5),vec3(.97,.92,.7),vec3(.15,.2,.5),vec3(.56,.62,.8),vec3(.9,.77,.67),vec3(.93,.66,.5),
  vec3(.3,.56,.75),vec3(.78,.88,.82),vec3(.16,.27,.5),vec3(.93,.87,.7),vec3(.42,.56,.3),vec3(.97,.96,.9),
  vec3(.42,.5,.7),vec3(.98,.66,.36),vec3(.25,.17,.42),vec3(.86,.38,.27),vec3(.32,.3,.42),vec3(.99,.8,.5),
  vec3(.55,.72,.8),vec3(.96,.85,.76),vec3(.3,.36,.62),vec3(.98,.8,.7),vec3(.8,.83,.9),vec3(.98,.95,.9),
  vec3(.07,.1,.27),vec3(.2,.36,.5),vec3(.05,.07,.2),vec3(.42,.58,.68),vec3(.08,.16,.27),vec3(.96,.9,.62)
 )[s*6+i];
}
// colour and signed distance (water is negative, sky is 90) along a ray
vec4 look(vec3 e,vec3 d){
 float t,w=1.,z=0.,y,n,k;U=0.;vec3 c,p,q=vec3(0),N;
 for(int j=0;j<2;j++){
  t=.05;
  bool o=false;
  for(int i=0;i<250&&t<26.;i++){
   p=e+d*t;
   n=thing(p);y=min(p.y-G(p.xz),n);
   if(y<.0015*t){o=n<=y;break;}
   if(d.y<0.&&S!=3&&S!=1&&p.y<0.)break;
   t+=max(y*.35,.0015*t);
  }
  if(t>26.||y>.02*t&&!(d.y<0.&&p.y<.05))t=90.;
  k=-e.y/d.y;
  if(j<1&&d.y<0.&&t>=k&&S!=3&&S!=1){
   // water: turn the ray round and look again
   e+=d*k;z=-k;P=e;D=m[0];
   n=tex(e.xz*vec2(2,9)+T*.3).a-.5;
   d.y=-d.y*(1.+n*.55);d.x+=n*.04;w=0.;
   continue;
  }
  break;
 }
 p=e+d*t;
 if(t>80.){
  // sky: parallel bands
  p=e+d*90.;
  y=max(d.y,0.);
  n=tex(vec2(d.x*7.+T*.02,y*26.)+4.).a;
  c=mix(pal(1),pal(0),smoothstep(0.,.42,y+n*.3-.12));
  N=vec3(1,.35*sin(d.x*9.+n*9.),0);
  if(S==1||S==3)c=mix(c,pal(5),smoothstep(.5,.62,tex(vec2(d.x*8.+T*.05,y*19.)+9.).a));
  if(S==2){
   // Hodler's clouds repeat the outline of the mountain
   vec2 v=d.xy/d.z-vec2(.22,.3);y=length(v*vec2(1,1.35));
   c=mix(c,pal(5),smoothstep(.35,.8,sin(y*34.-T*.25+n*5.))*smoothstep(.75,.25,y));
   N=vec3(v.y*1.3,-v.x,0);
  }
  if(S==4){
   vec2 v=d.xy/d.z-vec2(.3,.37);y=length(v);
   c+=vec3(.3,.3,.2)*exp(-y*6.)*(.7+.5*sin(y*60.-T*.5));
   if(y<.05)c=pal(5);
   N=vec3(v.y,-v.x,0);
  }
 }else if(thing(p)<.02){
  if(w>0.)U=S==4?.1:-.13;
  c=S==4?K>.129?vec3(.9,.42,.12):vec3(.85,.9,.95):p.y>.1?vec3(.97,.88,.7):vec3(.45,.12,.1);N=vec3(.4,1,0);
 }else{
  vec2 h=vec2(.03,0);
  bool f=fog(p.xz)>land(p.xz);
  N=normalize(vec3(G(p.xz-h)-G(p.xz+h),.06,G(p.xz-h.yx)-G(p.xz+h.yx)));
  n=tex(p.xz*3.+p.y).a-.5;
  k=dot(N,normalize(S==4?vec3(.4,.5,.3):vec3(-.7,.55,-.3)))+n*.5;
  c=mix(pal(2),pal(3),smoothstep(S==1?.1:-.1,.75,k));
  if(f)c=mix(pal(4),pal(5),smoothstep(.1,.9,k));
  else{
   // haze fills the valley, so the tops are the darkest blue
   if(S==0||S>4)c=mix(mix(c,vec3(.6,.62,.75),.45),mix(c,vec3(.17,.27,.66),.55),smoothstep(1.2,3.2,p.y+n));
   if((S<1||S>4)&&p.z<8.4)c=mix(c,vec3(.38,.41,.55),.6);
   y=smoothstep(S==1?1.9:.75,S==1?1.2:.35,p.y+n*.6);
   c=mix(c,mix(pal(4),pal(5),smoothstep(-.2,.3,n+N.x*.5)*.8),y);
   if(S==1||S==3||S==4)c=mix(c,pal(S==4?3:5),smoothstep(.35,.6,N.y+n*.4)*smoothstep(1.8,2.9,p.y+n));
   // thin bars of cloud in front of the wall
   k=.8*smoothstep(.55,.62,tex(vec2(p.x*.7+T*.03,p.y*7.)+5.).a)*smoothstep(.8,1.3,p.y)*smoothstep(3.4,2.6,p.y);
   if(S==1||S==3)k=0.;
   c=mix(c,pal(S==4?3:5),k);
  }
  N=mix(vec3(0,1,0)-N*N.y+vec3(n*.7,0,0),m[0],f?.8:smoothstep(.2,.6,k));
 }
 if(w>0.){P=p;D=N;return vec4(c,t);}
 // the lake keeps more of the light towards the far shore
 c=mix(c,mix(pal(1),pal(3),.45),.12+.4*smoothstep(1.5,7.,-z));
 if((S<1||S>4)&&P.z-ro.z<1.25+.1*tex(P.xz*4.).a)c=vec3(.5,.23,.16);
 return vec4(c,z);
}
#if MODE==1
out vec4 O;
void main(){
 T=R.z;S=int(T/LEN);cam();
 O=look(ro,m*normalize(vec3((gl_FragCoord.xy*2.-R.xy)/R.y,F)));
}
#endif
#if MODE==2
out vec2 V;
flat out vec4 C;
flat out vec2 E;
void main(){
 int k=int(R.z*RATE)+900-int(R.w)+gl_InstanceID;
 gl_Position=vec4(9);
 if(k<0)return;
 uint u=uint(k),x=u*747796405u+2891336453u;
 x=(x^x>>15)*2246822519u;x^=x>>13;
 vec4 h=vec4(uvec4(3242174889u,2447445414u,2654435769u,1103515245u)*u)/4294967296.,
  // random numbers for the hand
  r=vec4(x*uvec4(1,277803737,662803737,1597334677)>>uvec4(4,3,2,1)&65535u)/65535.;
 float now=R.z,b=float(k)/RATE,g,a=R.x/R.y,l;
 // the brush lands on the beat
 b-=.06*sin(b*11.781);
 T=b;S=int(b/LEN);
 if(b>now)return;
 cam();
 vec2 q=((h.xy+r.wx*.07)*2.-1.07)*1.12*vec2(a,1);
 C=look(ro,m*normalize(vec3(q,F)));
 float s=b-shot(b)*9.6,z=C.a;
 // the first picture is laid in one part at a time: sky, mountains, lake
 if(S==0&&(b<(z>80.?4.8:z>0.?8.:11.2)+3.*r.x))return;
 E=vec2(r.y,shot(b)==shot(now));
 // block in with a large brush, then refine
 l=mix(.035,.1,r.z*r.z)*(1.+2.*exp(-s*1.3));
 l*=z>80.?1.5:z<0.?1.1:.8;
 if(U!=0.)l*=.4;
 g=length(P-ro);
 P.x+=U*(now-b);
 // small differences of pigment
 C.rgb+=(r.w-.5)*.13+(r.x-.5)*vec3(.1,0,-.12);
 if(r.y>.92)C.rgb=mix(C.rgb,pal(int(r.x*6.)),.25);
 T=now;cam();
 // clouds and water drift under the paint
 vec3 v=(P-ro)*m,w=(P+normalize(D)*.02*g-ro)*m;
 if(v.z<.1)return;
 l*=clamp(g/length(P-ro),.4,2.5);
 C.a=length(P-ro)*sign(z);
 vec2 c=v.xy/v.z*F,d=normalize(w.xy/w.z*F-c+1e-5);
 g=(r.w-.5)*(z<0.?.12:.7);d=mat2(cos(g),sin(g),-sin(g),cos(g))*d;
 if(r.x>.5)d=-d;
 V=vec2(gl_VertexID&1,gl_VertexID/2*2-1);
 g=smoothstep(0.,.35,now-b);
 V.x*=g;
 c+=d*(V.x-.5)*l*2.+vec2(-d.y,d.x)*V.y*l*(z<0.?.13:.19);
 gl_Position=vec4(c/vec2(a,1),0,1);
}
#endif
#if MODE==3
in vec2 V;
flat in vec4 C;
flat in vec2 E;
out vec4 O;
void main(){
 float z=texture(A,gl_FragCoord.xy/R.xy).a,
  // bristles
  b=texture(B,vec2(V.y*.006+E.x*7.,V.x*.004+E.x)).a,
  e=texture(B,vec2(V.y*.001+E.x*3.,V.x*.006+E.x)).a,
  a=smoothstep(0.,.3,1.-abs(V.y)-max(0.,e-.4))*smoothstep(0.,.05,V.x-b*.2)*smoothstep(0.,.25,1.-V.x-V.y*V.y*.12-(b-.3)*.9);
 // stay inside the drawing
 if(E.y>.5&&(z*C.a<0.||abs(log(z/C.a))>.16+.1*e))discard;
 O=vec4(C.rgb*(.72+.56*b)+V.y*.02,1)*a*(.7+.3*smoothstep(.3,.5,b));
}
#endif
#endif
