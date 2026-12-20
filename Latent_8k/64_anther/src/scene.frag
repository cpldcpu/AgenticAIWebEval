#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;
float t,night;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float hash(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
float noise(vec2 p){
 vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float cloud(vec2 p){
 float s=0.,a=.5;
 for(int i=0;i<6;i++){s+=a*noise(p);p=rot(.7)*p*2.08;a*=.53;}
 return s;
}
vec3 paint;
float light;
// The same winding mechanism at landscape scale
float hill(vec2 p){
 return 1.4*sin(p.x*.31+p.y*.23)+1.2*sin(.42*p.y)+.65*cos(p.x*.6);
}
float valley(vec3 p){
 float g=p.y-hill(p.xz);
 // One mill on the near ridge, with uninterrupted hills behind it.
 vec2 land=p.xz;
 p.y-=hill(vec2(0));
 float y=p.y-5.;
 float r=length(p.xz);
 float d=max(r-.55+.055*p.y,y);
 paint=vec3(.39,.26,.13)*(.73+.24*sin(35.*p.y));
 light=night*step(.91,sin(7.*p.y))*step(.6,cos(8.*atan(p.z,p.x)));
 vec3 q=vec3(p.x,y,p.z-.7);
 float l=length(q.xy),a=atan(q.y,q.x)+t*.33;
 float u=mod(a+.7854,1.5708)-.7854;
 vec3 v=vec3(l*cos(u),l*sin(u),q.z);
 float b=min(length(q)-.36,max(abs(q.z)-.056,max(l-3.24,abs(v.y)-.07)));
 float cloth=max(abs(v.z+.23*v.y+.068)-.042,max(abs(v.x-2.)-1.17,abs(v.y-.28)-.24));
 if(min(b,cloth)<d){
  d=min(b,cloth);
  paint=b<cloth?vec3(.12,.06,.02):vec3(1.,.79,.4)*(.55+.4*smoothstep(-1.,-.64,cos(v.x*24.)));
  light=night*(b<cloth?.09:.52+.42*sin(v.x*5.-t*3.14));
 }
 if(g*.55<d){
  d=g*.55;
  paint=vec3(.23,.41,.026)*(.18+1.6*noise(land*.6));
  light=0.;
 }
 return d;
}
bool wide;
float map(vec3 p){
 if(wide)return valley(p);
 vec3 world=p;
 vec2 id=floor(p.xz/3.95+.5);
 float h=hash(id*71.);
 p.xz-=id*3.95;
 float ground=.34*sin(.31*world.x+.19*world.z);
 p.y-=ground;
 float floorD=p.y+1.85;
 vec3 q=p;
 
 q.y+=1.05*h;
 q.xz+=.51*sin(id*77.)+.085*sin(t*1.6+p.zx)*clamp(p.y+1.8,0.,2.);
 q.xy=rot(.115*sin(t+h*32.)+.12*sin(h*54.))*q.xy;
 float r=length(q.xz),a=atan(q.z,q.x)+h*42.;
 float grow=smoothstep(12.,32.,t-4.*h);
 float fire=smoothstep(63.6,65.,t-length(id)*.91-h*3.);
 float beat=exp(-4.*fract(t));
 float y=q.y;
 // brass ribbed calyx
 float ribs=cos(68.*y);
 float d=max(y-.08,r-.044-.014*ribs-.13*smoothstep(-.29,0.,y));
 paint=vec3(.39,.21,.045)*(.7+.3*ribs);
 light=0.;
 // seed head
 float b=length(vec2(r,y*1.25))-.187-.005*cos(24.*a)*sin(r*59.);
 if(b<d){d=b;paint=vec3(.09,.041,.016);light=fire*(1.+beat)*smoothstep(.2,.8,sin(24.*a)*sin(59.*r));}
 // two interleaved whorls, folded around their hinges
 for(int i=0;i<2;i++){
  float j=float(i);
  float angle=a+j*.55+.08*sin(t)+.46*night+smoothstep(48.,64.,t)*1.0472;
  float u=mod(angle+.5236,1.0472)-.5236;
  vec2 v=rot(-1.3+grow*(1.14-.35*j)+.085*sin(t*2.+angle-u))*vec2(r-.12,y+.065-.05*j);
  float l=v.x/(.77-.17*j);
  float w=r*sin(u);
  float vein=sin(angle*48.+l*3.)+.32*sin(angle*96.);
  float fold=v.y-.235*l*l-.77*w*w-.005*vein*l-.044*sin(6.*angle+2.)*l;
  float petal=max(abs(fold)-.018,.24*(length(vec2((l-.5)*2.,w/(.39-.09*j)))-1.));
  // Dew attached in petal coordinates
  vec2 grid=vec2(l*6.,mod(angle,6.283185)*7.6394);
  float seed=hash(floor(grid)*17.);
  vec2 bead=(fract(grid)-.5+.21*sin(seed*vec2(19.,34.)))*vec2(.13,.105);
  float drop=length(vec3(bead,fold))-.016-.021*seed;
  if(seed>.938&&l>.28&&l<.94&&drop<d&&petal<.06){
   d=drop;paint=vec3(.18,.29,.34);light=-1.;
  }
  if(petal<d){
   d=petal;
   paint=mix(vec3(.055,.007,.012),vec3(1.,.024+.22*h*h,.006),smoothstep(.17,.65,l))*(.8+.16*vein);
   light=(fire+.31*(1.-night)*smoothstep(3.,10.,t-5.*h))*(.4+beat*.31+1.9*pow(max(0.,1.-l),3.)+.22*vein+1.8*smoothstep(.88,1.,l));
  }
 }
 // curved lanceolate leaves
 q=p; q.xz=rot(h*7.)*q.xz;
 for(int i=0;i<2;i++){
  q.xz=rot(2.4)*q.xz;
  float u=abs(q.x),v=q.z;
  float z=q.y+1.54-.25*float(i)-u*(1.57+.18*sin(h*12.+float(i)*4.+t*.73)-.92*u)+.62*abs(v);
  float leaf=max(abs(z)-.021,.18*(length(vec2((u-.62)*1.7,v*4.))-1.));
  if(leaf<d){d=leaf;paint=vec3(.15,.31,.013)*(.74+.19*cos(80.*(u-abs(v)))+.55*exp(-80.*abs(v)));light=0.;}
 }
 // Grass tufts and moss
 float height=floorD;
 if(height<1.){
  vec2 lawn=world.xz*3.2;
  lawn+=.52*height*sin(world.zx*5.+t*.9)+height*vec2(.8,.3);float seed=hash(floor(lawn)*71.);
  vec2 blade=(fract(lawn)-.5)*.3125+.043*sin(seed*vec2(60.,136.));
  blade=rot(seed*23.)*blade;
  float grass=max(length(vec2(blade.x,blade.y*.38))-.036+.042*height,height-.13-.54*seed);
  if(grass<d){d=grass;paint=vec3(.11,.23,.012)*(.31+height)*(.55+seed);light=0.;}
 }
 if(floorD<d){d=floorD;paint=vec3(.039,.068,.015);light=0.;}
 // Split the stem into three independently articulated winding rails.
 float lift=smoothstep(42.,60.,t)*(1.-smoothstep(65.,76.,t));
 float twist=a+y*4.-t*.56;
 float arc=mod(twist+1.0472,2.0944)-1.0472;
 float radius=.075+lift*.36*sin(clamp(-y*1.95,0.,3.14159));
 vec2 seg=vec2(r*cos(arc)-radius,r*sin(arc));
 float band=cos(y*74.);
 float current=abs(arc-.32-.06*sin(42.*y+t*7.)-.04*sin(113.*y-t*12.));
 float spark=max(abs(r-radius)-.008,current*.25-.009);
 if(lift>.38&&spark<d&&y<-.18&&y> -1.32){
  d=spark;paint=vec3(.15,.26,1.);
  light=-2.;
 }
 float rail=max(length(seg)-.032-lift*(.026+.011*band),y+.08);
 if(rail<d){
  d=rail;paint=mix(vec3(.095,.064,.03),vec3(.74,.49,.21),smoothstep(-.5,.4,band));
  light=(lift*1.7)*smoothstep(.42,.91,-band)*pow(.5+.5*cos(y*7.-t*3.14159),8.);
 }
 return d;
}
void main(){
 vec2 uv=(gl_FragCoord.xy-.5*R.xy)/R.y;
 t=R.z*1.125;
 night=smoothstep(39.,53.,t);
 wide=t>=32.&&t<48.||t>=80.;
 float s=mod(t,16.)/16.;
 vec3 at=vec3(0,.28,0),eye;
 float az=.8-.84*s,dist=2.55-s*.77,el=.13+s*.15;
 if(t>=16.){az=-1.+s*1.5;dist=1.55+s*.82;el=.39+.66*s;}
 
 if(t>=48.){az=-2.+s*2.;el=.02+.21*s;dist=1.08;at.y=-.57+.36*s;}
 if(t>=64.){az=.17+s*.6;el=1.36-s*.99;dist=2.+s*6.;at.y=0.;}
 
 eye=at+dist*vec3(sin(az)*cos(el),sin(el),cos(az)*cos(el));
 if(wide){
  eye=vec3(-6.+s*10.,7.6-4.*s,9.5+s*4.);
  at=vec3(1.,5.2,-2.);
  if(t>=80.){eye=vec3(4.+s*5.,3.+s*7.,11.+s*9.);at=vec3(-2,4,0);}
 }
 vec3 f=normalize(at-eye),right=normalize(cross(f,vec3(0,1,0))),ray=normalize(f*1.35+right*uv.x+cross(right,f)*uv.y);
 vec3 sun=normalize(vec3(-.48,.5,-1));
 float l=max(dot(ray,sun),0.);
 float m=cloud(ray.xz/(abs(ray.y)+.16)+t*.017);
 vec3 sky=mix(vec3(.31,.61,.92),vec3(.016,.095,.24),night)*(.29+2.6*m*m*m)+pow(l,38.)*mix(vec3(2.,1.4,.6),vec3(.14,.28,.8),night);
 if(wide){
  float horizon=.16*cloud(ray.xz*5.)+.075;
  sky=mix(vec3(.038,.072,.089)*(1.-.84*night),sky,smoothstep(horizon,horizon+.007,ray.y));
  sky+=night*vec3(.025,.31,.52)*pow(cloud(ray.xy*vec2(3.,14.)+t*.031),3.);
  sky+=night*step(.996,hash(floor(ray.xy*420.)))*smoothstep(.15,.38,ray.y);
 }else if(ray.y<.33*cloud(ray.xz*4.)-.035)sky*=.12;
 float fog=wide?.00084:.009;
 vec3 col=sky,p;
 float z=.03;
 for(int i=0;i<188;i++){
  p=eye+ray*z;
  float d=map(p);
  if(d<.001+z*.00059){
   vec3 base=paint;float glow=light;
   vec2 e=vec2(.0016+z*.00029,0);
   vec3 n=normalize(vec3(map(p+e.xyy),map(p+e.yxy),map(p+e.yyx))-d);
   float occ=clamp(map(p+n*.13)*9.,.12,1.);
   // Stippled canopy shadow and short-range contact shadows
   float shade=1.;
   float march=.036;
   for(int j=0;j<8;j++){
    float gap=map(p+n*.012+sun*march);
    shade=min(shade,clamp(7.*gap/march,0.,1.));
    march+=max(.047,gap);
   }
   float canopy=smoothstep(.28,.65,cloud(p.xz-p.y*sun.xz*2.+t*.047));
   float tex=cloud(p.xz*9.+p.y*4.);
   float rim=pow(max(0.,1.-abs(dot(n,ray))),3.);
   float spec=pow(max(0.,dot(reflect(ray,n),sun)),28.)/(1.+.085*z*z);
   col=(base*(.16+.84*max(0.,dot(n,sun))+.42*rim+.3*abs(dot(n,sun)))+spec*.67)*mix(vec3(1.7,1.46,1.),vec3(.20,.36,.74),night)*occ*(.35+tex);
   col*=mix(.28,1.33,shade)*mix(.28,1.37,canopy);
   if(glow<0.){
    vec3 ref=reflect(ray,n);
    col=base*sky+vec3(1.,.112,.031)*(.66+night)+sky*rim+3.*pow(max(0.,dot(ref,sun)),12.);
    glow=0.;
   }
   if(base.b==1.)col=vec3(.54,.91,4.)*pow(.5+.5*cos(p.y*8.-t*3.14159),3.);
   if(!wide)col+=base*vec3(2.,.57,.14)*smoothstep(63.,67.,t-z*.5)*exp(-abs(p.y)*2.)*(.8+.2*cos(t*6.283-z*.76));
   col+=glow*(wide?vec3(.47,.59,1.7):vec3(2.46,.104+glow*.17,.063));
   if(wide){
    float mist=cloud(p.xz*.19+vec2(.07*t,0.));
    col+=mix(vec3(.96,.84,.59),vec3(.23,.41,.88),night)*smoothstep(.27,.75,mist)*exp(-abs(p.y-1.6)*.67)*min(z*.03,1.);
   }
   col=mix(col,sky,1.-exp(-fog*z*z));
   break;
  }
  // Shorter steps near folded petals and helical rails.
  z+=d*(wide?.83:.49);
  if(i==187)col=mix(vec3(.012,.026,.004)*(1.-night*.8),sky,1.-exp(-fog*z*z));
  if(z>(wide?55.:19.))break;
 }
 // shafts of light from behind the canopy
 float shaft=cloud(vec2((uv.x-.44*uv.y)*6.+t*.052,t*.081));
 col+=vec3(1.,.88,.5)*pow(shaft,5.)*max(0.,uv.y+.49)*min(z*.71,1.)*(1.-night);
 O=vec4(col,z);
}
