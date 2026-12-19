#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float hash(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float dust(vec3 p){
 vec3 q=fract(p*3.)-.5;
 return exp(-dot(q,q)*90.)*step(.96,hash(floor(p*3.)));
}
vec3 pal(float x){return .5+.5*cos(6.28318*(x+vec3(0.,.33,.67)));}
const vec3 PC[16]=vec3[16](
 vec3(.15,.55,1.),vec3(.1,1.,.85),vec3(.7,.2,1.),vec3(1.,.08,.55),
 vec3(1.,.22,.06),vec3(1.,.72,.08),vec3(.45,1.,.18),vec3(.05,1.,.65),
 vec3(.35,.85,1.),vec3(.65,.25,1.),vec3(1.,.15,.35),vec3(1.,.45,.05),
 vec3(.2,1.,.35),vec3(.05,.9,.75),vec3(.65,.45,1.),vec3(1.,.9,.65));
vec3 emitters(vec3 p,float t){
 vec3 c=vec3(0);
 for(int i=0;i<16;i++){
  float f=float(i);
  vec3 s=vec3(2.5*sin(f*2.1+t*.3),1.5*cos(f*1.7+t*.2),2.*sin(f*2.7+t*.1));
  float d=length(p-s);
  c+=PC[i]*exp(-d*d*40.);
 }
 return c;
}
vec3 field(vec3 p,float t){
 float open=ss(4.,20.,t),disp=ss(20.,38.,t),align=ss(38.,52.,t);
 float a=7.*open;
 p.y+=disp*.16*sin(p.z*2.+t);
 p.x+=disp*.12*cos(p.z*1.7-t);
 vec3 v=vec3(0);
 for(int i=0;i<8;i++){
  float f=float(i),on=sat(a-f+1.);
  vec3 k=normalize(vec3(sin(f*2.17+.4),cos(f*1.31-.2),sin(f*2.71+1.3)));
  k=normalize(mix(k,vec3(0.,0.,1.),align));
  float ph=dot(p,k)*(2.4+f*.55)-t*(1.1+f*.13)+f*1.71;
  if(i==0)ph=mix(length(p)*4.-t*2.5,ph,ss(3.,14.,t));
  ph=mix(ph,p.z*3.-t*2.,align);
  ph+=disp*.35*sin(p.y*2.+f+t*.7);
  vec3 c=PC[i];
  v+=on*c*sin(ph);
 }
 return v;
}
void main(){
 float T=abs(R.z),u=T/56.,align=ss(38.,52.,T),coh=ss(40.,50.,T);
 float seg=T<8.?0.:T<24.?1.:T<40.?2.:3.;
 float shot=(T>=24.&&T<40.)?floor((T-24.)*.5):0.;
 vec2 uv=(gl_FragCoord.xy-.5*R.xy)/R.y;
 vec3 ro=vec3(.7*sin(T*.11)+.45*sin(seg*2.3)+.12*sin(shot*2.3),.45*cos(T*.09)+.3*cos(seg*1.9)+.08*cos(shot*1.9),-5.+T*.055);
 vec3 rd=normalize(vec3(uv,1.35));
 rd.xy=rot(.18*sin(T*.07)+.35*u+.22*seg+.06*shot)*rd.xy;
 rd.xz=rot(.22*sin(T*.05)+.13*seg+.04*shot)*rd.xz;
 float j=hash(vec3(gl_FragCoord.xy,1.));
 vec3 col=vec3(.001,.002,.006),tr=vec3(1);
 float dt=.12;
 for(int n=0;n<64;n++){
  if(float(n)>=R.w)break;
  vec3 p=ro+rd*((float(n)+j)*dt);
  p.xy=rot(.12*sin(T*.1)+p.z*.07)*p.xy;
  vec3 v=field(p,T);
  float w=dot(v,vec3(.333));
  float ridge=exp(-abs(w)*18.),haze=exp(-abs(w)*2.);
  vec3 emission=v*v*ridge*.32+pal(w*.08+T*.015)*ridge*.08;
  col+=tr*emission*dt*(1.-coh);
  col+=tr*pal(p.z*.1+T*.02)*dust(p)*dt*.8*(1.-coh);
  col+=tr*vec3(.35,.65,1.)*dust(p*1.7+T*.01)*dt*.65*(1.-coh);
  tr*=exp(-(ridge*.55+haze*.002)*dt);
 }
 for(int layer=0;layer<4;layer++){
  float z=-2.+float(layer)*1.5,zz=(z-ro.z)/rd.z;
  if(zz>0.&&zz<30.){
   vec3 p=ro+rd*zz;
   p.xy=rot(.12*sin(T*.1)+p.z*.07)*p.xy;
   vec3 v=field(p*(1.8+float(layer)*.35),T);
   float w=dot(v,vec3(.333));
   float line=exp(-abs(w)*42.),core=exp(-abs(w)*90.),glow=exp(-abs(w)*7.);
   vec3 ink=mix(v*v,vec3(dot(v,v)),align);
   col+=(ink*(line+core*.8)*1.25+pal(w*.1+T*.02)*glow*.04)*(1.-coh)/(1.+float(layer));
   col+=emitters(p,T)*.015*(1.-coh)/(1.+float(layer));
  }
 }
 float r=length(uv*vec2(1.,1.15));
 float wave=sin(r*(22.+70.*coh)-T*5.);
 float filament=exp(-abs(wave)*28.)*(1.-ss(.2,.9,r))+1.2*exp(-abs(r)*(25.+120.*coh));
 col+=vec3(1.,.95,.85)*filament*coh*.65;
 float open=ss(4.,20.,T);
 for(int i=0;i<8;i++){
  float f=float(i),on=sat(7.*open-f+1.);
  vec3 sp=vec3(2.4*sin(f*2.1+T*.08),1.5*cos(f*1.7+T*.06),2.*sin(f*2.7));
  float d=length(cross(sp-ro,rd));
  col+=PC[i]*exp(-d*d*100.)*.055*on*(1.-coh);
 }
 float d=length(cross(-ro,rd));
 col+=mix(pal(T*.025),vec3(1.),align)*exp(-d*d*40.)*.05*ss(36.,52.,T)*(1.-coh);
 col*=1.-ss(52.,53.5,T);
 float g1=dot(field(ro+rd*3.,T-.06),vec3(.333)),g2=dot(field(ro+rd*5.,T-.12),vec3(.333));
 float ghost=exp(-abs(g1)*18.)*.6+exp(-abs(g2)*18.)*.4;
 O=vec4(col+vec3(.0005,.001,.003)*(1.-ss(52.,53.5,T)),ghost);
}
