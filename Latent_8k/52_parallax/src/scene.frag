#version 300 es
precision highp float;
uniform vec4 R;
uniform highp sampler3D A;
out vec4 O;
mat2 rot(float a){
 float c=cos(a),s=sin(a);
 return mat2(c,s,-s,c);
}
vec3 noise3(vec3 p){
 return textureLod(A,p/128.,0.).xyz-.5;
}
float fb(vec3 p){
 float v=0.,w=1.;
 for(int i=0;i<6;i++){
  v+=noise3(p).x*w;
  p=p.yzx*2.08+7.;
  w*=.54;
 }
 return v;
}
// Multiscale star field. Vary colour temperature and luminosity.
vec3 stars(vec2 p,float width){
 vec3 c=vec3(0);
 for(int i=0;i<3;i++){
  vec3 h=noise3(vec3(floor(p),float(i))+.5);
  vec2 q=fract(p)-.5-h.xy*.84;
  float d=dot(q,q)/width/width;
  c+=mix(vec3(.4,.68,1),vec3(1,.7,.42),h.x+.4)*pow(max(0.,h.z*2.),9.)*(exp(-d)*9.+.18/(1.+d));
  width*=1.7;
  p=rot(.7)*p*2.4;
 }
 return c;
}
vec3 sky(vec3 d){
 vec2 p=d.xy;
 float a=fb(d*5.),v=fb(d*47.);
 return mix(stars(d.zy*26.,.019),stars(p*26.,.019),smoothstep(.41,.78,abs(d.z)))*(.06+.7*abs(a))+
 (.6+v)*exp(-4.*abs(d.y+.35*d.x+.15*a))*(.013+.23*a*a)*vec3(.34,.78,1);
}
vec3 galaxy(vec2 uv,float b){
 // Look down the disc, level out and disappear into the dust
 float z=7.*exp(-.094*b)-.158;
 float tilt=.78-.37*sin(b*.138);
 vec3 d=normalize(vec3(rot(.3-.019*b)*uv,-1.23));
 d.yz=rot(tilt)*d.yz;
 vec3 eye=vec3(.33-.117*z,-z*tan(tilt),z);
 vec3 c=vec3(0);
 float tr=1.,j=noise3(vec3(gl_FragCoord.xy,3)).x;
 float dt=.47/80.;
 for(int i=0;i<80;i++){
  float t=max(0.,(z-.235)/max(.18,-d.z))+(float(i)+.5+j)*dt/max(.27,-d.z);
  vec3 p=eye+t*d;
  float r=length(p.xy);
  if(r>1.45)continue;
  vec3 q=p;
  q.xy=rot(3.2*log(.1+r)-.05*b)*p.xy;
  float a=fb(q*9.),v=fb(p*58.);
  float arm= .5+.5*cos(2.*atan(q.y,q.x)+a*4.+v);
  float h=exp(-abs(p.z)*27.-r*2.7)*(1.-smoothstep(.85,1.45,r));
  float gas=h*(.043+arm*arm*arm*2.2)*exp(4.*a+4.8*v);
  float dust=gas*exp(9.*fb(p*vec3(19,19,43)+6.))*exp(-abs(p.z)*6.);
  vec3 light=mix(vec3(1,.46,.17),vec3(.25,.57,1.3),smoothstep(.34,1.,r+.43*v));
  c+=tr*dt*(gas*light*(20.+12000.*pow(max(0.,noise3(p*530.).z*2.),42.))+
   vec3(1,.78,.42)*170.*exp(-length(p*vec3(1,1,1.8))*13.));
  tr*=exp(-dt*(dust*165.+gas*3.));
 }
 c+=tr*sky(d);
 // Companion galaxies in the foreground
 if(b<21.){
  for(int i=1;i<=9;i++){
   float w=float(i);
   vec2 offset=vec2(.61,.26)*cos(vec2(w*14.,w*27.));
   vec2 x=rot(w*3.47)*(uv*(1.31-.062*b)-offset)*vec2(7.+w,16.+w*3.);
   float h=length(x);
   if(h<2.){
    x=rot((1.+.21*w)*log(h+.1))*x;
    float n=fb(vec3(x*5.,w));
    c+=(1.-smoothstep(17.,21.,b))*mix(vec3(.26,.65,1.2),vec3(1,.79,.53),.5+.5*sin(w*5.))*
       exp(-h*(4.+1.8*cos(w))+n*1.9)*(.78+.46*sin(w)+.39*cos(atan(x.y,x.x)*2.));
   }
  }
 }
 for(int i=0;i<8;i++){
  float id=float(i)-8.*floor((float(i)-b*.42)/8.),l=(id-b*.42)/8.;
  c+=stars(uv*(1.3+24.*l)+id*7.,.029)*smoothstep(0.,.21,l)*(1.-l)*.162;
 }
 vec2 star=uv-vec2(.17,-.045)*(40.-b)*.26;
 float bloom=exp(1.48*(b-34.));
 c+=vec3(1,.75,.41)*bloom*.000045/(dot(star,star)+.00003);
 c+=vec3(.4,.6,1)*min(3.,bloom*.082)*exp(-103.*abs(star.y)-3.*abs(star.x));
 return c;
}
// Differential rotation and vortex advection on a sphere
vec3 belts(vec3 n,float b){
 n.xz=rot((b-84.)*.045+.46)*n.xz;
 vec3 p=n+.018*noise3(n*32.+b*.083)+.006*noise3(n*104.);
 vec2 v=(p.xy+vec2(0,.32))*vec2(5.,10.);
 float r=length(v)+max(0.,-n.z)*10.;
 v=rot(-5.*exp(-r*r*.74))*v;
 p.xy=v/vec2(5.,10.)-vec2(0,.32);
 // White ovals along the southern jet
 float y=p.y;
 float oval=2.;
 for(int i=0;i<6;i++){
  vec3 q=p;
  q.xz=rot((float(i)-3.)*.25+.1*sin(float(i)*9.)+.012*b)*q.xz;
  if(q.z>.4){
   vec2 v=(q.xy+vec2(0,.52+.03*cos(float(i)*7.)))*vec2(26.,38.);
   oval=min(oval,length(v));
   q.xy+=(rot(2.5*exp(-dot(v,v)*.58))*v-v)/vec2(26.,38.);
   q.xz=rot(-(float(i)-3.)*.25-.1*sin(float(i)*9.)-.012*b)*q.xz;
   p=q;
  }
 }
 p.xz=rot(.037*sin(y*34.)+.023*sin(y*63.+.06*b))*p.xz;
 float w=.034;
 for(int i=0;i<8;i++){
  p+=w*noise3(p*(.85/w)+b*.074);
  w*=.54;
 }
 float f=fb(p*59.);
 y=p.y+.005*f;
 float k=noise3(vec3(y*44.)).r+.36*noise3(vec3(y*181.)).r+
   .24*cos(52.*y)+.09*cos(168.*y)+f*.34;
 k+=.28+.69*smoothstep(.049,.096,abs(abs(y)-.24))-.47*abs(y);
 vec3 col=mix(vec3(.23,.047,.009),vec3(1,.83,.57),smoothstep(.05,1.,k));
 col=mix(col,vec3(1,.98,.89),smoothstep(.97,1.47,k));
 col=mix(col,vec3(1,.98,.89),1.-smoothstep(.36,.94,oval));
 r+=f*.061;
 col=mix(col,vec3(1,.86,.61),1.-smoothstep(.79,1.26,r));
 col=mix(col,vec3(.85,.165,.045)*(.84+.76*f+.13*sin(r*27.)),1.-smoothstep(.63,.91,r));
 float fine=fb(p*212.)+.56*fb(n*810.);
 return col*(.92+.39*f+.24*fine);
}
float hit(vec3 p,vec3 d,float r){
 float a=dot(p,d),h=a*a-dot(p,p)+r*r;
 return h>0.&&a<0.?-a-sqrt(h):1e3;
}
void main(){
 float b=R.z*13./24.;
 vec2 uv=(gl_FragCoord.xy-.5*R.xy)/R.y;
 if(b<40.){O=vec4(galaxy(uv,b),1);return;}
 // Azimuth, elevation, range, roll
 float u=fract(b/8.);
 vec4 cam=b<48.?vec4(3.13-.49*u,-.07,5.2-u,-.57+u*.36):
 b<56.?vec4(2.42-1.11*u,.48-u*.63,4.2-u*.66,.17):
 b<64.?vec4(1.13-.88*u,-.21-u*.19,5.8-u*1.7,-.19):
 b<72.?vec4(-.47-.95*u,.24+u*.36,3.8-1.73*u,-.38+u*.5):
 b<80.?vec4(-1.64-u*1.48,.67+u*.52,1.96+u*.72,.32+u*.24):
 b<88.?vec4(-.88+.84*u,-.22-u*.16,1.61+.84*u,-.22):
 vec4(.25+(b-88.)*.148,.21,3.3+(b-88.)*.37,.24-.024*(b-88.));
 uv+=vec2(.123*sin((b-40.)*.33),.047*cos(b*.47));
 if(b>=72.&&b<80.)uv+=vec2(.13,.25);
 vec3 eye=vec3(0,0,cam.z),d=normalize(vec3(rot(cam.w)*uv,-1.23));
 eye.yz=rot(-cam.y)*eye.yz;
 d.yz=rot(-cam.y)*d.yz;
 eye.xz=rot(cam.x)*eye.xz;
 d.xz=rot(cam.x)*d.xz;
 vec3 sun=normalize(vec3(0,.16,1));
 float t=hit(eye,d,1.),rim=length(cross(eye,d))-1.;
 vec3 c=sky(d);
 float l=length(d-sun);
 float glare=smoothstep(.96,1.07,length(cross(eye,sun)));
 c+=vec3(1,.76,.5)*glare*.0025/(.000023+l*l);
 vec3 n=eye+t*d;
 float a=dot(n,sun);
 if(t<100.){
  float m=clamp(dot(n,-d),0.,1.);
  c=belts(n,b)*(.0004+1.27*pow(max(0.,a+.043),.77)*pow(m,.26));
  c+=vec3(.28,.65,1)*pow(1.-m,5.)*smoothstep(-.21,.6,a);
  // Rings project narrow converging shadows across the belts
  if(n.y<0.){
   float shadow=length(n-sun*n.y/sun.y);
   c*=1.-.235*smoothstep(1.26,1.56,shadow)*(1.-smoothstep(1.8,2.1,shadow))*
    smoothstep(.003,.053,abs(shadow-1.82));
  }
  // Aurora oval and lightning below the night clouds
  float o=abs(n.y)-.895+fb(n*12.+b*.18)*.031;
  float rays=fb(n*vec3(76,2,76)+b*.7);
  float storm=fb(n*15.+floor(b*4.));
  c+=(1.-smoothstep(-.4,.03,a))*(vec3(.18,.95,1.9)*exp(-abs(o)*108.+3.*rays)*.49+
     vec3(.33,.56,1)*smoothstep(.515,.81,storm)*pow(max(0.,sin(b*25.133)),8.));
 }
 c+=vec3(.39,.68,1)*exp(-abs(rim)*226.)*smoothstep(-.3,.45,dot(normalize(eye-d*dot(eye,d)),sun));
 // Equatorial dust ring, interrupted by Jupiter's shadow
 float h=-eye.y/d.y;
 vec3 q=eye+h*d;
 float r=length(q);
 if(h>0.&&h<t&&b>=56.&&b<64.){
  // Projection of the moons' orbits in the scan
  float arc=abs(fract((r-2.55)/.68+.5)-.5);
  c+=vec3(.061,.32,.49)*(1.-smoothstep(.004,.016,arc))*
    smoothstep(2.4,2.5,r)*(1.-smoothstep(4.64,4.77,r))*smoothstep(0.,2.,min(b-56.,64.-b));
 }
 if(h>0.&&h<t&&r<2.32&&r>1.18){
  float w=fb(vec3(r*58.,2,1));
  float lit=dot(q,sun)>0.?1.:.016+.984*smoothstep(.93,1.04,length(cross(q,sun)));
  float ring=smoothstep(1.18,1.58,r)*(1.-smoothstep(1.83,2.32,r))*
  smoothstep(.012,.029,abs(r-1.82))*(.186+w*.33+.042*sin(r*570.));
  c=mix(c,vec3(1,.84,.59)*lit*(.3+.33/(.12+l)),clamp(ring,0.,.85));
 }
 // The four inner satellites and their shadows
 for(int i=0;i<4;i++){
  float f=float(i),angle=(b-60.)*.17/(1.+f)+f*1.7-.5;
  vec3 moon=vec3(sin(angle),.02*sin(b*.3+f),cos(angle))*(2.55+f*.68);
  float size=.046+f*.009;
  if(t<100.&&dot(moon-n,sun)>0.)c*=.073+.927*smoothstep(.69,1.22,length(cross(n-moon,sun))/size);
  float g=hit(eye-moon,d,size);
  if(g<t){
   vec3 norm=normalize(eye+g*d-moon);
   float rock=.65+fb(norm*4.)+.4*fb(norm*21.);
   vec3 tint=mix(vec3(.9,.54,.2),vec3(.7,.82,.97),min(f,1.));
   c=tint*max(.06,rock)*(.019+max(0.,dot(norm,sun))*(hit(moon,sun,1.)<100.?.01:1.));
   t=g;
  }
 }
 // Lens scatter extends onto the dark limb at first light
 vec3 solar=sun;
 solar.xz=rot(-cam.x)*solar.xz;
 solar.yz=rot(cam.y)*solar.yz;
 if(solar.z<-.78){
  vec2 p=uv-rot(-cam.w)*solar.xy*1.23/(-solar.z);
  float ray=pow(abs(cos(3.*atan(p.y,p.x))),22.);
  c+=glare*vec3(1,.66,.36)*(.041*exp(-4.*l)+(.83+3.*ray)*exp(-30.*l)
    +.37*exp(-164.*abs(p.y)-5.*abs(p.x)));
 }
 O=vec4(c,1);
}