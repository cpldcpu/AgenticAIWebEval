#version 300 es
precision highp float;
uniform highp sampler2D A[4];
uniform vec4 R;
out vec4 O;
mat2 rot(float a){
 vec2 v=vec2(cos(a),sin(a));
 return mat2(v.x,v.y,-v.y,v.x);
}
float box(vec2 p,float x,float y){
 p=abs(p)-vec2(x,y);
 return max(p.x,p.y);
}
float hash(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
float fog(vec2 p){
 vec2 v=fract(p);
 p=floor(p);v=v*v*(3.-2.*v);
 return mix(mix(hash(p),hash(p+vec2(1,0)),v.x),mix(hash(p+vec2(0,1)),hash(p+1.),v.x),v.y);
}
// Advect a sheared cloud field around the moving lights.
float mist(vec2 p,float t){
 vec2 v=p*2.7+vec2(.042,-.013)*t;
 v+=1.46*vec2(fog(v+.024*t),fog(v.yx-vec2(.034*t,2)));
 float f=0.;
 for(int i=0;i<5;i++){
  f+=exp2(-float(i))*(.5-abs(fog(v)-.5));
  v=rot(.86)*v*2.13+vec2(.027*t,3.);
 }
 return smoothstep(.19,.81,f);
}
// Interpolate adjacent slices of a 3D noise lattice.
float cloud(vec3 p){
 float h=fract(p.z);
 vec2 q=p.xy+floor(p.z)*vec2(17.,31.);
 return mix(fog(q),fog(q+vec2(17.,31.)),h*h*(3.-2.*h));
}
void main(){
 bool finalPass=R.y>0.;
 vec2 uv=gl_FragCoord.xy/(finalPass?R.w:R.x);
 if(finalPass)uv.y=.5+(uv.y*R.w-.5*R.y)/R.w;
 vec2 p=(uv-.5)*2.;
 float t=R.z*2.25,b=mod(t,32.),a=b*.19635,h=exp(-fract(t)*6.),e=2.1/R.w;
 // Follow the syncopated kick pattern, including its pickup into the iris.
 int beat=int(t*4.)%16;
 float kick=0.;
 for(int i=0;i<5;i++){
  if((((t>=128.&&t<160.?5393:1345)>>((beat+16-i)%16))&1)>0){
   float age=fract(t*4.)+float(i);
   kick+=age*3.6*exp(-age*1.65);
  }
 }
 if(t<32.||t>=96.&&t<128.||t>=176.)kick=0.;
 h=.18*h+kick;
 float burst=smoothstep(129.,144.,t)*(1.-smoothstep(156.,160.,t));
 float zoom=1.+.045*cos(a)+.11*exp(-b*1.25);
 p*=zoom-.015*kick+.16*burst;
 float radius=length(p),angle=atan(p.y,p.x);
 vec2 fire=vec2(0);
 vec2 q=p;
 float dial=0.,size=.026;vec2 sun,moon;
 float d=2.,red=2.,blue=2.;
 if(t<32.){
  // The split
  float x=.22+.42*smoothstep(0.,27.,b);
  size=.078;
  sun=p+vec2(x,.08*sin(a));moon=2.*p-sun;
  d=length(p)-.29;
  dial=.29;
  q=rot(.36*sin(a))*p;
  d=min(d,box(vec2(abs(q.x)-.36,abs(q.y)-.49),.021,.33));
 }else if(t<64.){
  // Venetian blades
  q=rot(.28*sin(a))*p;
  sun=q-vec2(-.66,.28*sin(a));moon=q-vec2(.66,.28*cos(a));
  size=.014;
  float y=clamp(round(q.y/.142),-5.,5.);
  float wave=smoothstep(4.,18.,b);
  for(int i=-1;i<=1;i++){
   float z=clamp(y+float(i),-5.,5.);
   vec2 v=q-vec2(.254*wave*sin(z*.79+a*1.5),z*.142);
   d=min(d,min(length(v)-.024,box(rot(-atan(v.y-sun.y,sun.x-v.x)+.24*sin(a+z*.61)+.07*h)*v,.193,.011)));
  }
 }else if(t<96.){
  // Epicycle
  q=rot(a*.5)*p;
  sun=q-vec2(.4,0);moon=q+vec2(.4,0);
  size=.039;
  // Embers shed from each orbit, with the older sparks drifting outwards.
  for(int i=0;i<2;i++){
   vec2 v=i==0?q:-q;
   float u=mod(atan(v.y,v.x),6.283185);
   float path=.4+.041*sin(u*6.-t*.56)*u;
   float trail=abs(radius-path);
   float spark=length(vec2(trail,.048*(fract(u*4.-t*.39)-.5)));
   fire[i]=smoothstep(0.,6.,b)*exp(-1.35*u)*(exp(-trail*200.)*.58+exp(-spark*183.)*3.);
  }
  d=length(q)-.176;
  dial=.176;
  for(float i=0.;i<2.;i++){
   vec2 v=rot((1.-2.*i)*a*.75)*p;
   float r=.285+i*.23;
   d=min(d,max(abs(length(p)-r)-.013,abs(v.x)-r*.86));
   d=min(d,length(vec2(abs(v.x)-r,v.y))-.04);
  }
 }else if(t<128.){
  // Two independently geared lanterns
  vec2 center=vec2(.43+.047*cos(a),.13*sin(a));
  center=rot(1.570796*smoothstep(23.,32.,b))*center*(1.-.85*smoothstep(24.,32.,b));
  sun=p+center;moon=p-center;
  size=.021;
  for(float i=0.;i<2.;i++){
   vec2 v=i==0.?sun:moon;
   v/=1.-.78*smoothstep(23.,32.,b);
   float theta=atan(v.y,v.x);
   for(float j=0.;j<3.;j++){
    float angle=theta*(3.+j)+a*(i-.5)*(3.-j*2.4)+j*2.;
    d=min(d,max(abs(length(v)-.119-.086*j)-.014,.066*(abs(sin(angle))-.64)));
   }
  }
 }else if(t<160.){
  // Aperture
  q=rot(a*.25+burst*.42)*p;
  sun=q-vec2(.175*sin(a),.05*cos(a));moon=2.*q-sun;
  size=.031;
  // A pair of luminous guilloche ribbons woven through the blades.
  for(int i=0;i<2;i++){
   float signum=i==0?1.:-1.;
   float u=angle*6.+a*signum*2.;
   float path=.55+.23*burst*pow(abs(cos(angle)),6.)+(.14+.034*kick)*cos(u)+.032*sin(3.*u-a);
   float dist=abs(radius-path);
   float knots=length(vec2(dist,.093*sin(u*2.)));
   fire[i]=burst*(.26*exp(-dist*212.)+1.6*exp(-knots*114.));
  }
  float j=round(atan(q.y,q.x)/.523599);
  for(float i=-1.;i<=1.;i++){
   vec2 v=rot(-(j+i)*.523599)*q;
   d=min(d,box(rot(.8+.65*sin(2.*a)+h*.085)*(v-vec2(.39+.059*burst,0)),.148,.021));
  }
  float r=length(p);
  float arc=atan(p.y,p.x)*6.+a*2.;
  d=min(d,max(abs(r-.68)-.009,abs(sin(arc))-.84));

 }else{
  q=rot(.21*sin(a))*p;
  float x=.69-.55*smoothstep(2.,26.,b);
  sun=q+vec2(x,0);moon=q-vec2(x,0);
  size=.096;
  d=length(p)-.257;
  dial=.257;
 }
 // Six scalloped shutters meet at the centre on alternating cuts.
 float cut=mod(t,64.)-32.;
 float opening=smoothstep(.02,1.52,abs(cut)*(cut>0.?1.6:1.));
 float tooth=angle*6.+radius*3.-cut*1.7;
 float gateRadius=opening*(1.9+.235*cos(tooth))-.015;
 float shutter=gateRadius-radius;
 d=min(d,shutter);
 red=length(sun)-size;
 blue=length(moon)-size;
 // Last contact. The two rims feed a narrow annular source.
 float rim=t>=160.?smoothstep(175.,182.,t)*exp(-abs(length(p)-.262)*166.):0.;
 // Plasma lifted off the rim at last contact.
 if(t>160.){
  float f=smoothstep(161.,182.,t);
  vec2 dir=p/max(.001,radius);
  float loop=abs(radius-.264-.16*f*pow(fog(dir*5.+t*.08),3.));
  rim+=.28*f*exp(-loop*137.)*(.54+.39*sin(angle*11.+t));
 }
 float smoke=mist(rot(.75*burst*sin(5.*radius-a))*p,t);
 float w=finalPass?1./R.w:1./R.x;
 float air=smoothstep(-w,w,d),r=1.-smoothstep(-w,w,red),l=1.-smoothstep(-w,w,blue);
 vec3 hot=vec3(1.,.345,.071),cold=vec3(.11,.52,1.);
 float phase=smoothstep(.93,1.01,length(moon/size-rot(.4*sin(t*.14))*vec2(.54+.16*sin(.26*t),.16)));
 vec3 light=hot*r+cold*l*(.024+.976*phase);
 vec3 thread=fire.x*mix(hot,vec3(1.,.04,.23),burst)+fire.y*mix(cold,vec3(.025,1.,.7),burst);
 light+=thread*(t<96.?.048:.018);
 light+=rim*mix(hot,cold,smoothstep(-.2,.2,p.x))*.41;
 vec3 edge=mix(hot,cold,.5+.5*cos(tooth*.5))*exp(-abs(shutter)*93.);
 light+=edge*.022*size/.026;
 light*=1.+.17*h;
 if(!finalPass){
  O=vec4(air*light*.087/size,air*(1.-max(r,l))*(.999-.009*smoke*smoke));
  if(min(uv.x,uv.y)<1./R.x)O=vec4(0);
  return;
 }
 vec3 c=textureLod(A[0],uv,0.).rgb;
 vec3 glow=.24*textureLod(A[0],uv,4.).rgb+.19*textureLod(A[0],uv,6.).rgb;
 c+=glow;
 c*=(3.7-1.6*burst)*(.27+1.94*smoke*smoke)*(1.12-.43*dot(p,p));
 // March towards the light plane. Integrate in-scattered light front to back.
 vec3 scatter=vec3(0);
 float trans=1.;
 vec2 wind=vec2(sin(t*.12),cos(t*.085));
 float jitter=hash(gl_FragCoord.xy);
 float veil=smoothstep(32.,43.,t)*(1.-smoothstep(54.,64.,t))
           +smoothstep(96.,105.,t)*(1.-smoothstep(120.,128.,t));
 float pulse=mod(t,8.)/8.;
 float wavefront=smoothstep(63.,68.,t)*(1.-smoothstep(152.,160.,t));
 vec3 silver=vec3(0);
 // At totality a coronal loop rises clear of the dial.
 float eclipse=smoothstep(164.,180.,t);
 vec3 plasma=vec3(0);
 for(int layer=0;layer<18;layer++){
  float z=(float(layer)+jitter)/18.;
  vec2 pos=p*(.73+.27*z)+.115*wind*(1.-z);
  vec3 v=vec3(pos*3.5+vec2(.042,-.015)*t,2.4*z+.034*t);
  float n=cloud(v);
  n=.68*n+.32*cloud(v*3.15+n*1.72);
  // A thin folded sheet crosses the shafts. Its depth varies along each ray.
  float sheet=.5+.24*sin(pos.x*8.+t*.36+sin(pos.y*6.-t*.21)*1.6)+.36*(n-.5);
  float fold=exp(-abs(sheet-z)*25.)*veil;
  float front=length(pos)-1.21*pulse+.12*(n-.5);
  float crest=exp(-abs(front)*43.)*wavefront*sin(pulse*3.14159);
  float density=.09*smoothstep(.36,.78,n)*(.39+smoke)+.27*fold+.14*crest;
  vec2 st=.5+(uv-.5)*(.73+.27*z)+.0575*wind*(1.-z);
  vec3 beam=textureLod(A[0],st,3.8*(1.-z)).rgb;
  scatter+=trans*density*beam*(1.7+4.*z*z+fold*6.+crest*5.);
  silver+=trans*sqrt(beam)*(.081*fold+.15*crest);
  if(t>164.){
   vec3 loop=vec3(pos,z-.73);
   float az=atan(loop.y,loop.x);
   float tubes=cos(az*9.+t*.54+3.*n);
   float height=.13+.072*tubes+.05*sin(az*19.-t);
   vec2 crossSection=vec2(length(loop.xy)-.274,loop.z);
   float arc=length(crossSection)-height*eclipse;
   float filaments=pow(.5+.5*cos(az*63.+n*9.+z*8.),3.);
   float glow=exp(-abs(arc)*61.)*(.04+filaments);
   vec3 tint=mix(vec3(1.,.15,.027),vec3(.11,.42,1.),smoothstep(-.23,.23,pos.x));
   plasma+=tint*trans*glow*eclipse*(.62+1.6*n);
  }
  trans*=1.-density;
 }
 c=(c*trans+scatter+silver)*(1.-.67*eclipse)+plasma;
 // Dust close to the lens blooms briefly as a beam crosses it.
 for(float j=0.;j<3.;j++){
  vec2 v=rot(.27*j)*p*(6.+j*3.)+t*vec2(.064,.088)*(1.+j);
  float seed=hash(floor(v)+j);
  vec2 q=fract(v)-.5-.33*sin(vec2(25.,57.)*seed+t*.16);
  float glint=pow(max(0.,cos(seed*91.+t*1.6)),9.);
  float dist=length(q);
  float disc=1.-smoothstep(.021,.071,dist);
  float star=exp(-min(abs(q.x),abs(q.y))*197.-dist*18.);
  c+=smoothstep(.79,.98,seed)*sqrt(c)*glint*(disc*.79+star*3.)*(veil+burst);
 }
 // Motes in the light cones
 for(float i=0.;i<3.;i++){
  vec2 g=p*(11.+i*8.)+vec2(.037,.09)*t*(1.+i);
  float seed=hash(floor(g));
  float dust=length(fract(g)-.5-.38*cos(vec2(19.,31.)*seed+t*.05));
  c+=sqrt(c)*exp(-dust*58.)*seed*seed*1.3;
 }
 float theta=atan(sun.y,sun.x);
 vec2 ray=vec2(cos(theta),sin(theta));
 float corona=fog(ray*9.+t*.11)+.45*fog(ray*31.+t*.17);
 c+=hot*exp(-abs(red)*30.)*(.25+corona*exp(-abs(red)*21.));
 c+=cold*exp(-abs(blue)*42.)*(.055+.53*phase);
 c*=1.-max(r,l);
 c=air*(c+thread*(2.7+burst*4.)+light*(.7+1.6*fog(sun*88.+t*.09))+r*vec3(2.,1.45,.49)*(.9+.13/size)+l*phase*vec3(3.4,3.5,3.6)+.00045);
 // Diffraction at the smallest pin lights
 vec2 v=abs(moon);
 float spike=exp(-v.x*710.-v.y*21.)+exp(-v.y*710.-v.x*21.);
 c+=air*(1.-smoothstep(.014,.04,size))*spike*vec3(1.6,2.,2.8);
 c+=.22*glow;
 c=pow(1.-exp(-c),vec3(.53));
 vec3 brass=vec3(1.,.79,.52);
 float ink=.13*exp(-abs(d+.005)/e);
 if(dial>0.){
  float j=angle*19.0986+t*.43;
  float r0=radius-dial;
  ink+=.56*exp(-abs(r0+.021)/e)*.6+.24*exp(-abs(r0+.057)/e);
  ink+=.57*(1.-smoothstep(.01,.17,abs(fract(j+.5)-.5)))*step(abs(r0+.039),mod(round(j),5.)==0.?.014:.006);
  ink+=.42*exp(-abs(radius-.012)/e)*smoothstep(11.,14.,t)*(1.-smoothstep(174.,177.,t));
  // A pair of engraved hands follows the two clocks while the type is off.
  float show=smoothstep(12.,15.,t)*(1.-smoothstep(172.,177.,t));
  for(float i=0.;i<2.;i++){
   vec2 hand=rot((i==0.?.19634954:.785398)*t)*p;
   float len=(dial-.073)*(1.-.33*i);
   float tick=box(hand-vec2(0,len*.5),.00065,len*.5);
   ink+=show*(.55*exp(-max(0.,tick)/e)+.64*exp(-abs(length(hand-vec2(0,len))-.009)/e));
  }
  ink+=.61*exp(-length(p-rot(.085*t)*vec2(dial-.075,0))/.006);
 }
 c+=brass*ink*smoothstep(-.003,.003,shutter);
 c+=edge*.92;
 // Sparks peel away from the luminous strands on the last four bars.
 if(burst>0.){
  for(float i=0.;i<3.;i++){
   float lane=angle*7.957747+i*17.;
   float seed=hash(vec2(floor(lane),i));
   float life=fract(seed*8.+t*(.13+.09*seed));
   vec2 v=vec2(radius-.27-life*(.5+.45*seed),fract(lane)-.5);
   v.y*=.126*radius;
   float spark=exp(-length(v*vec2(.36,1.))*381.);
   c+=burst*air*mix(vec3(1.,.28,.45),vec3(.17,1.,.81),seed)*spark*sin(life*3.14159);
  }
 }
 // Tracking marks on the gate
 vec2 gate=abs(uv-.5)*2.;
 c+=brass*.63*step(abs(gate.x-.933),.017)*step(abs(gate.y-.501),.00094);
 c+=brass*.63*step(abs(gate.x-.933),.00094)*step(abs(gate.y-.501),.017);
 float j=t<160.?0.:1.;
 vec2 f=(uv-.5)*vec2(1.81,-7.24);
 float title=texture(A[3],vec2(.5,.16)+f).r*step(abs(f.y),.134);
 if(j==1.){
  f*=.96;
  title=texture(A[3],vec2(.5,.518)+f+vec2(0,.067)).r*step(abs(f.y+.067),.059)
       +texture(A[3],vec2(.5,.831)+f-vec2(0,.067)).r*step(abs(f.y-.067),.059);
 }
 c+=vec3(1.,.91,.73)*title*(1.-smoothstep(8.,13.,t)+smoothstep(177.,184.,t));
 c+=.058*(hash(gl_FragCoord.xy+floor(t*8.))-.5);
 O=vec4(c*smoothstep(0.,5.,t)*(1.-smoothstep(182.,191.,t)),1);
}
