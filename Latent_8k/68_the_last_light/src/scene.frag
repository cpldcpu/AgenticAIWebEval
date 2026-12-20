#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;
float t;
vec3 gold=vec3(1,.51,.065),sky=vec3(.11,.35,.64);
float hash(vec2 p){
 vec3 v=fract(p.xyx*vec3(.1031,.103,.0973));
 v+=dot(v,v.yzx+33.33);
 return fract((v.x+v.y)*v.z);
}
float noise2(vec2 p){
 vec2 i=floor(p),u=fract(p);
 u=u*u*(3.-2.*u);
 return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+1.),u.x),u.y);
}
float clouds(vec2 p){
 float h=0.;
 for(int i=0;i<6;i++){
  h+=abs(noise2(p)-.5)*exp2(-float(i));
  p=mat2(1.7,-1.3,1.3,1.7)*p+5.;
 }
 return h;
}
float vapor(vec3 p){
 float h=fract(p.z);
 vec2 q=p.xy+floor(p.z)*vec2(13.,29.);
 return mix(noise2(q),noise2(q+vec2(13.,29.)),h*h*(3.-2.*h));
}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float call(float x){
 return x<0.||x>=1.875?0.:sin(mod(x,.625)*5.0265)*exp(-mod(x,.625)*2.);
}
float flap,walk,tilt,bob,reach,bodyX;
float rod(vec3 p,vec3 a,vec3 b){
 vec3 v=b-a;
 return length(p-a-v*clamp(dot(p-a,v)/dot(v,v),0.,1.));
}
vec2 hit;
void add(float d,float id){if(d<hit.x)hit=vec2(d,id);}
vec2 beetle(vec3 v){
 hit=vec2(4,0);
 vec3 p=v;
 p.z=abs(p.z);
 // Thorax, striped abdomen, head and eye
 add(length(p)-.29,1.);
 vec3 q=p+vec3(.39,.012,0);
 add((length(q*vec3(.56,1.,1.))-.227),q.x<-.09?2.:1.);
 q=p-vec3(.343,.067+.017*sin(t*3.),0);
 add(length(q)-.245,1.);
 float blink=exp(-abs(sin(t*.83+tilt))*16.);
 vec3 eye=q-vec3(.11,.037,.162);
 add(max(length(eye)-.125,abs(eye.y)-.135+.134*blink),3.);
 vec3 a=vec3(.457,.19,.075),b=vec3(.61+.075*reach,.395+.033*sin(t*4.)-.17*reach,.153);
 add(rod(p,a,b)-.014,1.);
 add(length(p-b)-.033,4.);
 // Hindwings unfurl under the harder wing cases
 if(flap>.08){
  vec3 w=p-vec3(.11,.155,.13);
  w.xy=rot(.36+flap*1.12)*w.xy;
  w.z-=.18*flap;
  add(length((w+vec3(.462,0,0))*vec3(.127,1.,.51))-.071,6.);
 }
 // Three pairs of jointed legs
 for(int i=-1;i<2;i++){
  // Front and rear legs move together, opposite the middle leg.
  float f=float(i),u=fract(walk+.5*(abs(f)+step(0.,v.z)));
  float swing=smoothstep(.5,1.,u);
  float raise=.086*sin(3.14159*swing);
  a=vec3(f*.2,-.12,.112);
  vec3 foot=vec3(.354*f,-.406,.333);
  if(t<17.5){
   // During stance the backward travel exactly cancels the projected stride.
   foot.x+=.18*(.25-u+swing);
   float toe=bodyX+.4*(cos(.37)*(foot.x+.04)-sin(.37)*sign(v.z)*foot.z);
   foot.y+=.275*(bodyX*bodyX-toe*toe)-bob+raise;
  }
  b=mix(a,foot,.48)+vec3(.032*f,.093,.076);
  add(min(rod(p,a,b),rod(p,b,foot))-.021,1.);
  add(rod(p,foot,foot+vec3(.072,-.01,0))-.019,1.);
 }
 // Shell opens around the shoulder
 q=p-vec3(.097,.154,.108);
 q.xy=rot(.05+flap)*q.xy;
 q.z-=.086*flap;
 add((length((q+vec3(.441,0,0))*vec3(.206,1.,.68))-.11),5.);
 return hit;
}
vec4 insect(vec2 uv,float power,float facing){
 vec3 p=vec3(uv,1.35);
 p.xz=rot(facing)*p.xz;
 vec3 ray=vec3(sin(facing),0,-cos(facing));
 vec2 h;
 for(int i=0;i<80;i++){
  h=beetle(p);
  if(h.x<.002)break;
  p+=ray*h.x;
  if(dot(p,p)>5.)break;
 }
 if(h.x>.002)return vec4(0);
 vec2 e=vec2(.002,0);
 vec3 n=normalize(vec3(beetle(p+e.xyy).x,beetle(p+e.yxy).x,beetle(p+e.yyx).x)-h.x);
 vec3 key=normalize(vec3(.35,.8,.42));
 float glint=max(0.,dot(reflect(ray,n),key));
 float rim=pow(1.-clamp(-dot(ray,n),0.,1.),3.);
 vec3 shell=h.y==5.?vec3(.035,.104,.099):h.y==3.?vec3(.004):vec3(.136,.048,.014);
 vec3 c=shell*(.19+max(0.,dot(n,key)))+sky*(.18+rim)*rim;
 c+=gold*power*max(0.,-n.x)*.18;
 if(h.y==2.)c=gold*(.27+power*4.)*(.74+.23*sin(p.x*54.));
 if(h.y==4.)c+=gold*.5;
 if(h.y==6.){
  float vein=abs(sin(29.*p.z+sin(p.x*53.)));
  c=sky*(.18+.36*vein)+rim*gold;
 }
 if(h.y==5.){
  float vein=abs(sin(p.x*27.+4.*sin(18.*p.z)));
  c*=.81+.19*smoothstep(.0,.27,vein);
  c+=sky*.18*pow(1.-abs(n.z),2.);
 }
 c+=pow(glint,66.)*(h.y==3.?4.:.7);
 return vec4(c,h.y==6.?.53:1.);
}
void main(){
 t=R.z;
 vec2 p=(gl_FragCoord.xy-.5*R.xy)/R.y;
 bool home=t>=125.,storm=t>=57.5&&t<77.5,lake=t>=37.5&&t<57.5;
 bool rest=t>=77.5&&t<94.;
 bool macro=t<17.5||rest||home;
 float push=smoothstep(77.5,91.4,t);
 if(rest)p=p*(1.09-.48*push)-vec2(.13,.079)*push;
 float dawn=smoothstep(125.,133.,t);
 float ascent=smoothstep(100.,124.,t);
 float roll=storm?.47*sin(t*.71):lake?.061*sin(t*.49):.035*sin(t*.49);
 vec2 q=rot(roll)*p;
 float drift=storm?t*.31:t*.041;
 if(t>94.&&!home){
  q*=.72+.65*ascent;
  q.x+=.16*(1.-ascent);
 }
 float horizon=-.11+.045*sin(t*.42);
 float water=lake?max(0.,horizon-q.y):0.;
 q.y+=water*(2.+.21*(noise2(q*vec2(36,420)+t*2.)-.5));
 if(water>0.){
  float rip=length((q-vec2(-.21,horizon))*vec2(1.,4.));
  float front=rip-.66*(t-50.);
  q.y+=.028*sin(front*64.)*exp(-abs(front)*6.)*smoothstep(49.8,50.4,t);
 }
 q.y+=.18*ascent;
 float strike=min(min(abs(t-60.75),abs(t-66.25)),min(abs(t-70.75),abs(t-74.25)));
 float flash=storm?exp(-strike*9.)*(.73+.27*cos(strike*51.)):0.;
 float cloud=clouds(q*vec2(2.4,4.7)+vec2(t*.038,0));
 vec2 sun=q-vec2(.39-.14*sin(t*.13),home?.14:.267);
 float r=length(sun);
 vec3 air=mix(sky,vec3(1,.43,.21),dawn);
 vec3 c=air*(.032+.21*exp(-abs(q.y)*7.)+.22*exp(-r*4.));
 vec2 stars=q*99.;
 c+=step(.976,hash(floor(stars)))*exp(-length(fract(stars)-.5)*18.);
 c+=mix(vec3(.48,.74,1),gold,dawn)*(exp(-r*15.)*.57+4.*(1.-smoothstep(.032,.033,r)));
 c*=exp(-cloud*(storm?4.:1.65));
 c+=air*flash;
 // Successive ridges, with haze and trees at each depth
 float wave=home?-1.:t-100.;
 for(int i=0;i<13;i++){
  float f=float(i)/12.,z=.26+f*f*2.;
  float x=q.x+drift*z;
  float hill=clouds(vec2(x*2.,float(i)*17.));
  float y=.105-.57*f+.29*abs(q.x)+.33*(hill-.46);
  if(storm)y+=.18*sin(t*.63);
  if(lake)y=max(horizon,y);
  float tree=x*32./z;
  float seed=hash(vec2(floor(tree),f));
  float tip=1.-abs(fract(tree)-.5)*2.;
  float forest=tip*(.012+.085*seed)*z*(.66+.34*noise2(q*190.));
  float depth=q.y-y;
  float mist=noise2(vec2(x*6.,q.y*24.)+t*.13);
  float light=smoothstep(0.,2.,wave-1.26*abs(float(i)-6.)-abs(q.x-.31)*6.);
  vec3 fog=air*(.019+.21*flash)*(1.-f)+gold*.095*light;
  c+=fog*mist*exp(-abs(depth)*9.);
  if(depth<forest&&(!lake||y>horizon)){
   float snow=smoothstep(.04,.16,y-.16*hill)*smoothstep(.4,.7,clouds(q*15.+x));
   c=air*(.11+.68*flash+.33*snow)*exp(-f*6.)*(.38+mist);
  }
  if(light>0.){
   vec2 v=vec2(x,q.y)*vec2(54.,43.)/z;
   vec2 cell=floor(v);
   float h=hash(cell+f);
   float dist=length(fract(v)-.5+.34*sin(h*61.+t*vec2(.87,1.4)));
   float g=light*exp(-abs(depth-.038-.033*sin(x*11.+f*13.))*18.)*smoothstep(.37,.96,h)*(.54+.46*cos(h*90.+t*3.));
   c+=mix(gold,vec3(.46,1,.41),h*h)*g*(7.*exp(-dist*31.)+.19*exp(-dist*4.)*(1.-smoothstep(.08,.16,dist)));
  }
 }
 if(water>0.)c*=vec3(.49,.67,.87);
 if(storm){
  float bolt=abs(q.x-.36+.33*q.y+.15*clouds(q.yy*12.+floor(t*1.94/6.283+.5)));
  c+=sky*flash*(4.*exp(-bolt*490.)+exp(-bolt*34.));
  c+=sky*(.087+flash)*smoothstep(.31,.71,clouds(q*3.+t*.67));
  vec2 v=rot(-.35)*p*vec2(160.,4.)+vec2(0,t*12.);
  c+=sky*(flash+.12)*exp(-abs(fract(v.x)-.5)*22.)*pow(hash(floor(v)),7.);
 }
 if(t>=94.&&t<101.){
  float k=length(p-vec2(.21,-.076));
  c*=smoothstep(96.,101.,t);
  c+=gold*(call(t-95.)*4.+.23*smoothstep(95.,96.,t))*(exp(-k*44.)+8.*exp(-k*390.));
 }
 // Integrate in-scattering through a sheared cloud layer
 if(storm||t>=96.&&!home||lake){
  float cover=storm?.42:.61;
  vec3 sum=vec3(0);
  float tr=1.;
  for(int j=0;j<21;j++){
   float z=(float(j)+hash(gl_FragCoord.xy))/21.;
   vec3 v=vec3(q*(1.+z*3.),z*3.)+vec3(t*(storm?.21:.041),0,t*.07);
   float n=vapor(v);
   n=.69*n+.22*vapor(v*3.1+n)+.09*vapor(v*9.);
   float mass=.047*smoothstep(cover-.06,cover+.18,n);
   float beam=noise2(vec2((q.x-.32)/(1.43-q.y)*14.+t*.29,2.1+z));
   vec3 lit=sky*(.024+flash+.15*beam+.24*exp(-r*3.));
   if(t>99.)lit+=gold*smoothstep(0.,8.,wave-6.*z)*(.066+.091*beam);
   sum+=tr*mass*lit;
   tr*=1.-mass;
  }
  c=c*tr+sum*(t>=96.?smoothstep(96.,102.,t):1.);
 }
 float focus=macro?3.5:0.;
 // Wind through deep grass. Foreground stems cross the moon at different speeds.

 bool woods=t>=17.5&&t<37.5;
 if(macro||woods){
  vec3 moss=mix(vec3(.006,.074,.059),vec3(.12,.205,.048),dawn);
  if(!rest){
   c=mix(c,moss*.31,.46);
   for(int j=0;j<7;j++){
    float z=float(j)/7.;
    vec2 v=p;
    v.x+=(woods?.32*t:.05)*(.21+z*z);
    float x=v.x+(.06+.13*z)*v.y*sin(z*57.);
    float seed=hash(vec2(floor(x*3.),z));
    float trunk=abs(fract(x*3.)-.5)-(.016+.112*seed+.044*z);
    float leaves=noise2(v*14.)+.23*noise2(v*230.);
    if(woods){
     if(trunk<.027*leaves)c=moss*.037*(.4+leaves);
     c+=moss*exp(-abs(trunk)*6.)*.42*(1.-z);
     c+=sky*.17*exp(-abs(fract((x-v.y*.36)*1.6)-.5)*16.)*leaves*(1.-z);
    }
    v.y+=.39+z*.073;
    v.x+=.056*sin(t*.77+z*13.)*v.y;
    float u=(v.x+.35*sin(42.*z)*v.y+z*13.)*2.;
    seed=hash(vec2(floor(u),z));
    float stem=abs(fract(u)-.5);
    float h=v.y/(.19+.57*seed);
    float leaf=abs(fract(h*15.-stem*2.7)-.5);
    if(h<1.&&stem<(.21-.21*h*h)*(.08+.92*smoothstep(.19,.42,leaf))){
     c=moss*(.29+.54*seed+.34*leaves)*(.5+leaf);
     focus=1.5+z*2.;
    }
   }
   for(float j=0.;j<4.;j++){
    vec2 v=p*(5.+j*3.)+t*vec2(woods?.83:.09,.075)+j*21.;
    float seed=hash(floor(v));
    float d=length(fract(v)-.5-.29*sin(seed*vec2(35.,73.)+t*.44));
    c+=mix(sky,gold,dawn)*smoothstep(.85,1.,seed)*(1.-smoothstep(.065,.14,d))*.54;
   }
  }else c=c*.35+sky*.037*exp(-abs(p.y)*5.);
 }
  float beat=call(mod(t,5.));
 float power=.13+beat*1.72;
 if(t>=77.5&&t<95.)power=.006+beat*1.03*(1.-smoothstep(91.,92.,t));
 if(home)power*=1.-dawn;
 if(lake)power+=.76*call(mod(t+2.5,5.))*smoothstep(45.,50.,t);

 float lift=t<17.5?smoothstep(13.,17.5,t):0.;
 float fly=macro?(t<17.5?lift:rest?.67*exp(-(t-77.5)*1.5):0.):1.;
 flap=fly*(.66+.48*sin(t*57.))+.03*sin(t*3.);
 // Three cycles, a listening pause, then five cycles towards the drop.
 walk=3.*smoothstep(.75,5.,t)+5.*smoothstep(6.,12.,t);
 bob=.025*pow(abs(sin(6.283185*walk)),2.);
 bodyX=-.34+.4*cos(.37)*.18*walk;
 reach=rest?.84-beat:smoothstep(10.,12.5,t)*(1.-smoothstep(12.5,14.,t));
 vec2 center=vec2(-.21+.068*cos(t),.077*sin(t*1.73));
 float sz=lake?.062+.059*smoothstep(42.,53.,t):.15+.055*sin(t*.71);
 if(woods)center+=vec2(.26*sin(t*.78),.15*cos(t*.81));
 if(macro){
  sz=home?.346:t<17.5?.4:.34;
  center=rest?vec2(-.16,-.113+.173*exp(5.*(77.5-t))+.024*beat):vec2(-.31,-.031);
  if(t<17.5)center=vec2(bodyX,-.022-.11*bodyX*bodyX+.4*bob+.45*lift);
  float blade=-.022-.43*sz-.11*p.x*p.x;
  float y=p.y-blade;
  vec3 leaf=vec3(.024,.102,.056);
  if(!rest&&y<0.&&y>-.14-.072*p.x){
   c=leaf*(.19+.28*noise2(p*168.)+.19*exp(y*18.)+.11*sin((y+abs(p.x)*.084)*232.));
   c*=1.-.86*exp(-abs(y)*18.-abs(abs(p.x)-abs(center.x))*6.);
   c+=vec3(.07,.12,.02)*exp(y*88.)*(.54+.46*sin(78.*p.x));

   c+=gold*power*.18*exp(-abs(p.x-center.x+.18)*6.);
   focus=0.;
  }
  float dew=length(p-vec2(.53,blade+.076));
  if(t<17.5&&dew<.078){
   c=vec3(.012,.036,.052)+sky*(.31+.3*sin(p.y*66.))+.57*exp(-abs(.078-dew)*214.);
   c+=exp(-length(p-vec2(.56,blade+.119))*90.)*4.;
   c+=gold*power*exp(-abs(dew-.067)*251.);
   focus=0.;
  }
 }else if(lake){
  center.x=-.21+.34*sin((t-50.)*.46);
  center.y=horizon+.16+.036*sin(t*1.2)-.112*exp(-abs(t-50.));
  center=rot(-roll)*center;
 }else if(storm){
  sz=.116+.065*cos(t*.9);
  center+=vec2(.38*sin(t*.97),.17*sin(t*2.7));
  center.y-=.71*smoothstep(75.,77.5,t);
 }
 for(int j=0;j<2;j++){
  if(j==1&&!home&&!lake)break;
  if(t>=94.&&t<125.)break;
  vec2 v=p-center;
  if(j==1){
   if(home){v.x=-p.x+.31;power=.1+1.6*call(mod(t+2.5,5.))*(1.-dawn);}
   else{v=rot(-roll)*(vec2(q.x,q.y)-rot(roll)*center);if(water==0.)break;power*=.48;}
  }
  v=rot((lake?.35:.12)*sin(t*2.)*fly+(rest?.24+.104*push-.21*beat:0.)+(home?.069*sin(2.51*t+3.14*float(j)):0.))*v/sz;
  if(length(v)<1.5){
   tilt=float(j)+.32;
   vec4 bug=insect(v,power,t<17.5?-.37:-.37+.17*sin(t*.71));
   if(bug.a>0.){c=mix(c,bug.rgb*(rest?.24+power:1.),bug.a);focus=0.;}
  }
  c+=gold*power*.39*exp(-length(v+vec2(.61,0))*4.);
 }
 if(home){
  float k=length(p-vec2(.05,-.51+ .84*dawn));
  c+=vec3(1.,.51,.21)*dawn*(exp(-k*6.)*.73+2.*exp(-k*47.));
 }
 if(rest){
  // Powder in front of the legs, cool backlight and a warm reflection.
  float h=clouds(p*vec2(4,17));
  float y=p.y+.237-.062*h-.026*sin(p.x*6.+3.);
  if(y<0.){
   float x=p.x-center.x;
   float grain=noise2(p*356.);
   c=sky*(.033+.21*exp(y*17.)+.13*h)*(.51+grain);
   c*=1.-.91*exp(-abs(x)*4.+y*4.);
   c+=gold*power*exp(-length(vec2(x+.19,y*2.))*8.)*(.5+grain);
   focus=smoothstep(.03,.18,-y)*3.;
  }
 }
 if(rest||storm){
  for(float j=0.;j<3.;j++){
   vec2 v=p*(12.+j*9.)+vec2(t*.54,t*1.43+j*14.);
   float age=t-77.64;
   float puff=0.;
   if(age>0.&&age<.76){
    vec2 a=p+vec2(.16,.18-age*(.86-.99*age));
    puff=sin(age*4.13)*exp(-length(a*vec2(4,11)));
    v.y+=puff*1.6;
   }
   float h=hash(floor(v));
   float r=length(fract(v)-.5-.34*sin(h*vec2(51.,29.)+t));
   c+=sky*step(.81-1.6*puff,h)*exp(-r*(storm?36.:16.+j*13.))*(.47+puff);
  }
 }
 if(rest)c*=1.-smoothstep(91.4,92.,t);
 // The near swarm rises past the lens as the valley awakens.
 if(wave>3.){
  for(float j=0.;j<5.;j++){
   vec2 v=p*(4.+j*3.)+vec2(.14*t+sin(p.y*3.+t*.62+j)*.31,-.42*t);
   float h=hash(floor(v)+j);
   float g=length(fract(v)-.5-.22*sin(h*vec2(15.,61.)+t*.86));
   float wake=smoothstep(4.,15.,wave-h*5.);
   c+=gold*wake*smoothstep(.79,.98,h)*(.56+.44*sin(t*4.+h*20.))*(.57*exp(-g*11.)+5.*exp(-g*52.))*(1.-smoothstep(.13,.28,g));
  }
 }
 // A final spark traces the path back towards the lens.
 if(t>112.&&t<125.){
  float u=(t-112.)/13.;
  vec2 v=p-vec2(.46*sin(u*7.)+.2*pow(u,8.),.19*cos(u*9.)+.143*pow(u,8.));
  float s=.006+.032*pow(u,7.);
  float r=length(v)/s;
  c+=gold*(1.-smoothstep(.76,1.,r)+1.4*exp(-r*.37))*smoothstep(0.,.21,u)*(.37+.54*beat);
  if(u>.3){
   float flight=smoothstep(.3,1.,u);
   vec2 local=vec2(-v.x,v.y)/(.004+.31*flight*flight)+vec2(-.61,0);
   if(length(local)<1.5){
    tilt=1.;
    vec4 companion=insect(local,.54+beat,-.39);
    c=mix(c,companion.rgb,companion.a);
   }
  }
 }
 c*=1.-smoothstep(132.,135.,t);
 O=vec4(c,focus);
}
