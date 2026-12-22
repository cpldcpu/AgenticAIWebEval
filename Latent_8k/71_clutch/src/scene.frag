#version 300 es
precision highp float;
// R[0..120] one vec4 per grid cell: click glow, shell state, hop, heading.
// Shell state: -1 no egg, 0..1 cracking, 1 hatched
uniform vec4 R[128];
out vec4 O;
const float P=22.;
vec4 s;vec2 c;vec3 l,q;float m,T,G;
float h(vec2 p){vec3 v=fract(p.xyx*.1031);v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}
float N(vec3 p){
 vec3 i=floor(p),f=p-i;f*=f*(3.-2.*f);
 vec2 a=i.xy+i.z*37.,b=a+37.;
 return mix(mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+1.),f.x),f.y),mix(mix(h(b),h(b+vec2(1,0)),f.x),mix(h(b+vec2(0,1)),h(b+1.),f.x),f.y),f.z);
}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float ell(vec3 p,vec3 r){float k=length(p/r);return k*(k-1.)/length(p/r/r);}
float sm(float a,float b,float k){float x=max(k-abs(a-b),0.)/k;return min(a,b)-x*x*k*.25;}
float egg(vec3 p){p.y-=.92;p.xz*=1.+.2*p.y;return length(p*vec3(1,.8,1))-.73;}
// jagged edge of a broken shell
float zig(vec3 p){float a=atan(p.x,p.z)*2.07;return abs(fract(a)-.5)*.2+abs(fract(a*1.618)-.5)*.13;}
void U(float d,float i,inout float o){if(d<o){o=d;m=i;}}
float map(vec3 p){
 vec3 v=p;v.y+=P;if(v.y<0.)v.y*=.8;
 float d=length(v)-P,a=atan(length(v.xz),v.y)*P,b,e,o;
 m=0.;G=d;
 if(d>3.4)return d-2.8;
 vec2 g=normalize(v.xz+1e-5)*a;
 q=vec3(g.x,d,g.y);
 c=floor(g/2.4+.5);g-=c*2.4;
 b=max(1.34-max(abs(g.x),abs(g.y)),.06);
 if(max(abs(c.x),abs(c.y))>5.)return a>16.?d:min(d,b);
 s=R[int(c.x+5.+11.*(c.y+5.))];
 if(s.y<0.)return min(d,b);
 if(c!=vec2(0))g-=vec2(h(c),h(c+9.))*.4-.2;
 e=length(vec3(g.x,d-1.-clamp(d-1.,0.,max(s.z,0.)),g.y))-1.25;
 if(e>.25)return min(d,min(b,e));
 l=vec3(g.x,d,g.y);
 l.xz*=rot(-s.w);
 o=d;
 if(s.y<1.){
  l.xy*=rot(s.x*.09*sin(T*50.+h(c)*6.)+(h(c+5.)-.5)*.3);
  U(egg(l),1.,o);G=o;
  return min(o,b);
 }
 // the cup it stood in
 float z=zig(l),w=h(c+3.);
 vec3 u=l;u.y+=R[127].x;
 U(max(abs(egg(u)-.03)-.018,u.y-.42-z),1.,o);
 // the chick
 u=l;u.y-=max(s.z,0.)+.03;
 float k=1.+min(s.z,0.);
 u.y/=k;u.xz*=sqrt(k);
 u.xy*=rot(.12*sin(T*6.49+w*6.));
 vec3 y=vec3(abs(u.x),u.yz);
 e=sm(ell(u-vec3(0,.58,0),vec3(.56,.52,.56)),length(u-vec3(0,1.17,.04))-.43,.22);
 e=sm(e,length(u-vec3(0,.62,-.56))-.1,.25);
 vec3 f=y-vec3(.5,.78,0);f.xy*=rot(-.35-1.5*clamp(s.z*1.8,0.,1.));
 e=sm(e,ell(f-vec3(.06,-.16,0),vec3(.1,.27,.22)),.07);
 // tuft
 f=u-vec3(0,1.62,0);f.z+=f.y*f.y*2.;
 e=sm(e,ell(f,vec3(.05,.17,.05)),.1);
 if(e<.12)e-=.025*N(u*vec3(30,11,30))+.025*N(u*vec3(70,24,70))-.02;
 U(e,2.,o);
 // beak opens with the voice
 f=u-vec3(0,1.13,.47);f.y=abs(f.y)-s.x*.09;
 U(ell(f,vec3(.13,.055,.17)),3.,o);
 f=y-vec3(.2,.05,.12);
 U(ell(f,vec3(.12,.06,.2)),3.,o);
 U(length(y-vec3(.21,1.27,.385))-.085,4.,o);
 // top of the shell, worn as a hat
 if(w>.35||c==vec2(0)){
  f=u-vec3(0,.62,-.03);f.yz*=rot(.16);f.xy*=rot(w-.65);f/=.8;
  U(max(abs(egg(f))-.02,1.02+z-f.y)*.8,1.,o);
  if(m==1.)l=f;
 }
 G=o;return min(o,b);
}
vec3 pal(float x){return mix(mix(vec3(.93,.84,.7),vec3(.42,.66,.66),step(.3,x)),mix(vec3(.75,.55,.4),vec3(.62,.68,.5),step(.8,x)),step(.55,x));}
vec3 sky(vec3 r){
 float y=r.y*.5+.5;
 vec3 o=mix(R[126].xyz,R[125].xyz,smoothstep(.35,.8,y));
 o+=R[126].xyz*pow(max(dot(r,R[124].xyz),0.),6.)*.6;
 vec3 g=floor(r*90.);float x=h(g.xy+g.z*17.);
 o+=R[126].w*step(.995,x)*smoothstep(.5,.1,length(fract(r*90.)-.5))*(x-.99)*200.;
 return o;
}
// light through a shell with something curled up inside
vec3 candle(vec3 L,vec3 v,float x){
 float D=0.;
 for(int j=1;j<9;j++){
  vec3 u=L+v*float(j)*.17;
  u.xz*=rot(x*6.);u.y+=.03*sin(T*3.);
  D+=.05+smoothstep(.12,-.12,sm(length(u-vec3(.05,.62,0))-.36,length(u-vec3(.2,1.12,.1))-.22,.15))*.75;
 }
 D+=.9*smoothstep(.05,.0,abs(N(L*3.2+x*20.+N(L*7.)*.8)-.5))*smoothstep(1.7,.4,L.y);
 return exp(-D*vec3(.55,1.5,3.6))*vec3(1.9,1.15,.6);
}
vec3 amber=vec3(1.,.36,.07);
void main(){
 T=R[121].x;
 int Z=int(min(T,0.)); // always 0, but the compiler cannot know and leaves the loops rolled up
 vec3 C=R[122].xyz,F=normalize(R[123].xyz-C),X=normalize(cross(F,vec3(0,1,0))),S=R[124].xyz,o=vec3(0);
 float dep=0.;
 for(int n=Z;n<2;n++){
 vec2 w=(2.*(gl_FragCoord.xy+vec2(n,n)*.5-.25)-R[121].yz)/R[121].z;
 vec3 r=normalize(w.x*X+w.y*cross(X,F)+R[122].w*F),p,k,a,i;
 float t=0.,d=1.,x,y,z;
 for(int j=Z;j<130;j++){d=map(C+r*t);if(d<.0015*max(1.,t*.3)||t>120.)break;t+=d*.85;}
 k=sky(r);
 if(t<120.){
  p=C+r*t;map(p);
  float M=m;vec4 st=s;vec2 ce=c;vec3 L=l,Q=q;
  vec3 n=vec3(0),e;
  for(int j=Z;j<4;j++)e=vec3(j%2,j/2,(j+1)/2%2)-.5,n+=e*map(p+e*.004*max(1.,t*.2));
  n=normalize(n);
  vec3 up=normalize(p+vec3(0,P,0));
  i=vec3(0);a=vec3(.02);
  x=h(ce+2.);z=0.;
  if(M==0.){
   // the ground is a robin's egg too
   a=vec3(.2,.55,.56)*(.85+.3*N(Q*.6));
   a=mix(a,vec3(.17,.08,.05),smoothstep(.66,.7,N(Q*2.3)*.75+N(Q*9.)*.25)*.8);
   a=mix(a,vec3(.25,.14,.1),smoothstep(.8,.84,N(Q*8.))*.7);
   // light from the shells around
   for(int j=0;j<9;j++){
    vec2 g=floor(Q.xz/2.4+.5)+vec2(j%3,j/3)-1.;
    if(max(abs(g.x),abs(g.y))<5.5){vec4 v=R[int(g.x+5.+11.*(g.y+5.))];
    if(v.y>=0.){g=g*2.4-Q.xz;i+=v.x*amber*.4*max(1./(dot(g,g)+.25)-.17,0.)*a;}}
   }
   // and in the end it is an egg
   y=length(Q.xz);
   d=abs(fract(atan(Q.x,Q.z)*.7958+N(vec3(y*.7,3,1))*.7+N(vec3(y*2.5,1,8))*.2)-.5)*y*1.25;
   y=smoothstep(R[125].w,R[125].w-3.,y);
   i+=R[120].z*candle((p+vec3(0,P,0))/P*.72+vec3(0,.85,0),normalize(r-n*.3),.4)*(.4+a);
   i+=y*amber*(smoothstep(.16*y,.0,d)*20.+.25/(d*d*4.+.15))*step(.01,R[125].w);
  }
  if(M==1.){
   a=ce==vec2(0)?vec3(.95,.9,.84):pal(x);
   y=N(L*vec3(7)+x*50.)*.7+N(L*19.+x*9.)*.3;
   if(ce!=vec2(0))a=mix(a,vec3(.2,.1,.06),smoothstep(.62,.66,y+.12*sin(x*40.))),
   a=mix(a,vec3(.16,.08,.05),smoothstep(.02,.0,abs(N(L*3.+N(L*5.)+x*30.)-.5))*step(.6,fract(x*7.)));
   if(st.y<1.){
    vec3 v=normalize(r-n*.35);
    v.xz*=rot(-st.w);
    i=candle(L,v,x)*st.x*(.5+.5*a);a*=1.-.85*st.x;
    // cracks
    y=abs(L.y-.95-zig(L)+.12);
    d=abs(fract(atan(L.x,L.z)*1.2+N(L*6.)*.5)-.5);
    y=min(y,d*.8+.0*L.y);
    y=smoothstep(.028,.0,y)*step(N(L*2.5+x*8.),st.y*.95)*step(.01,st.y);
    a*=1.-y;i+=y*vec3(3.,1.7,.7)*(.15+st.x);
   }else i+=st.x*amber*a*R[127].z;
   z=.25;
  }
  if(M==2.){
   a=ce==vec2(0)?vec3(.95,.27,.09):mix(mix(vec3(1.,.66,.07),vec3(1.,.8,.35),step(.5,x)),vec3(.75,.36,.12),step(.85,x));
   a*=.7+.55*N(L*vec3(70,24,70));
   i+=st.x*a*R[127].z*.12;
  }
  if(M==3.)a=vec3(1.,.3,.04),z=.15;
  if(M==4.)a=vec3(.012,.008,.008),z=1.;
  // light
  float A=1.,H=1.;
  for(int j=Z+1;j<5;j++){y=float(j)*.13;map(p+n*y);A-=max(0.,y-G)*.1/y;}
  A=clamp(A,.12,1.);
  y=.05;
  for(int j=Z;j<44;j++){d=map(p+n*.03+S*y);H=min(H,16.*G/y);y+=clamp(d*.8,.03,.7);if(d<.002||y>14.)break;}
  H=clamp(H*1.2-.2,0.,1.);
  d=dot(n,S);
  y=1.-max(dot(n,-r),0.);
  vec3 sun=R[126].xyz*R[124].w;
  if(M==2.)d=d*.6+.4,H=mix(H,1.,.15);
  vec3 am=mix(R[126].xyz*vec3(.5,.55,.6),R[125].xyz,.35+.35*dot(n,up))+.004;
  k=a*(sun*max(d,0.)*H*2.+am*A)+i;
  if(M==2.)k+=a*pow(y,2.5)*(am+sun*.6)*A;
  // bounce from the blue ground
  k+=a*vec3(.25,.3,.32)*max(-dot(n,up),0.)*A*R[124].w*.7;
  vec3 re=reflect(r,n);
  k+=z*(pow(max(dot(re,S),0.),60.)*sun*H*3.+sky(re)*(.04+.6*pow(y,5.))*A);
  if(M==4.)k+=smoothstep(.93,.96,dot(re,normalize(up-r*.6+X*.5)))*(.25+R[124].w);
 }
 o+=k*.5;dep+=min(t,120.)*.5;
 }
 O=vec4(o,dep);
}
