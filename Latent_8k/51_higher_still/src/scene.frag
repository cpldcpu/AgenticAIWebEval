#version 300 es
precision highp float;
precision highp sampler3D;
precision highp sampler2D;
uniform sampler3D A;
uniform sampler2D B[2];
int shot;
uniform vec4 R;
out vec4 O;
float t,base,span,cover,ice,night,warm,elev;
vec3 sun,light,ambient,air;
float sat(float v){return clamp(v,0.,1.);}
vec4 data(vec3 p){return textureLod(A,p,0.);}
float H(vec2 p,float m){return textureLod(B[0],p/48.+.5,m).x;}
float density(vec3 p){
 float h=(p.y-base)/span;
 if(h<0.||h>1.||cover<0.)return 0.;
 // Shear, rising air and billows in the lee of the ridge
 p.x+=(t-51.)*.126+.29*h+.78*h*h;
 vec4 weather=data(p.xzy*.023+vec3(0,t*.001,.31));
 p.y-=.46*sin(.67*t+weather.a*7.)*h;
 p.z+=.6*weather.g+.25*sin(t*.4+h*4.);
 vec4 n=data(p*vec3(.113,.087,.113)+weather.gba*.21);
 float d=n.x+.25*n.g+.53*(weather.z-.5)+cover-.94-.34*h-.54*exp(-h*14.)-.36*h*h*h;
 if(d<0.)return 0.;
 p.y-=.073*t;
 p.x+=.094*sin(t*.8+p.z*2.);
 d+=.28*(data(p.zxy*.52).g-.58)+.11*(data(p.yzx*2.7).g-.59);
 return sat(3.6*d)*sat((1.-h)*9.);
}
float shadow(vec3 p){
 if(cover<0.||p.y>=base+span)return 0.;
 if(p.y<base)return textureLod(B[1],(p.xz+sun.xz*((base-p.y)/sun.y))/48.+.5,0.).x;
 float s=0.,r=.038;
 for(int k=0;k<8;k++){
  s+=density(p+sun*r)*r;
  r*=1.93;
 }
 return s*8.;
}
vec3 gauss(vec3 x){return exp(-x*x);}
vec3 heavens(vec3 d){
 float m=clamp(dot(d,sun),-1.,1.),theta=acos(m),y=max(.0,d.y);
 vec3 c=mix(air,vec3(.005,.069,.206),1.-exp(-y*5.2));
 c+=light*(.15*exp(-theta*3.)+.35*exp(-theta*18.)+.004/(theta+.006));
 vec2 q=d.xz/(y+.04);
 q.x+=.048*t;
 vec4 wind=data(vec3(q*.071,t*.008));
 q+=(wind.ba-.5)*1.24;
 float veil=wind.b*data(vec3(.56*q.x+q.y*.46,q.y*.205,t*.011)).a;
 c+=light*max(.0,veil-.21)*.23*smoothstep(.02,.2,y);
 // A sheet of aurora. Each slice samples the same folded curtain higher up.
 if(night>.5){
  vec3 stars=d*398.;
  float i=fract(sin(dot(floor(stars),vec3(57,113,19)))*458.2);
  c=vec3(.003,.012,.042)+step(.994,i)*exp(-23.*dot(fract(stars)-.5,fract(stars)-.5));
  for(int j=0;j<82;j++){
   float h=float(j)/82.;
   vec2 v=d.xz*(1.+h)/(y+.055);
   float w=data(vec3(v*.19,.036*t)).a;
   v.y+=.55*sin(v.x*2.7+.61*t)+w*1.16;
   float a=abs(v.y-2.94+.28*sin(8.*v.x+w*3.+t));
   float b=data(vec3(v.x*1.6+t*.074,v.y*.12,.07*t)).a;
   c+=mix(vec3(.027,1,.58),vec3(.87,.098,1),smoothstep(.05,.46,h))*b*b*exp(-16.*a-4.9*h)*.55;
  }
  return c;
 }
 // Dispersion through hexagonal columns and plates
 if(ice>0.){
  float az=acos(clamp(dot(normalize(d.xz),normalize(sun.xz)),-1.,1.));
  float a=asin(y),v=a-elev;
  vec3 n=vec3(1.306,1.311,1.317);
  vec3 ring=2.*asin(n*.5)-1.0472;
  vec3 dog=2.*asin(.5*sqrt(n*n-sun.y*sun.y)/cos(elev))-1.0472;
  vec3 z=asin(sqrt(min(vec3(1),n*n-cos(elev)*cos(elev))));
  vec3 x=theta-ring;
  vec3 optics=.23*gauss(x/.011)+.079*gauss((x-.021)/.041);
  optics+=exp(-v*v*1900.)*(2.1*gauss((az-dog)/.016)+.22*gauss((az-dog-.047)/.057));
  optics+=.085*exp(-v*v*15000.)+.38*exp(-az*az*4200.-abs(v)*12.);
  optics+=.32*gauss((v-ring-.34*az+1.6*az*az)/.012)*exp(-23.*az*az);
  optics+=.69*gauss((a-z)/.016)*exp(-2.*az*az);
  optics+=.054*gauss((theta-2.*asin(n*.707107)+1.5708)/.018);
  c+=ice*optics*(.92+veil);
 }
 // A narrow six-ray diffraction star, attenuated by both cloud and terrain
 float phi=atan(d.x*sun.z-d.z*sun.x,d.y-sun.y+.000001);
 float spike=exp(-theta*18.-abs(sin(phi*3.))*theta*380.);
 return c+light*(28.*(1.-smoothstep(.007,.009,theta))+1.57*spike);
}
// Relief, with the elevation mip chain as a scale-dependent horizon
float landscape(vec3 o,vec3 d){
 float r=.001,prev=0.;
 for(int i=0;i<320;i++){
  vec3 p=o+d*r;
  if(p.y>5.6&&d.y>0.||max(abs(p.x),abs(p.z))>23.98)break;
  float h=p.y-H(p.xz,0.);
  if(h<0.){
   for(int j=0;j<6;j++){
    float m=.5*(prev+r);
    vec3 a=o+d*m;
    if(a.y<H(a.xz,0.))r=m;else prev=m;
   }
   return r;
  }
  prev=r;
  r+=max(.00045*r+.001,h*.183);
 }
 return 55.;
}
vec3 rock(vec3 p,vec3 d,float r){
 float h=H(p.xz,0.);
 float l=max(.006,r*1.14/R.y);
 vec3 n=normalize(vec3(H(p.xz-vec2(l,0),0.)-H(p.xz+vec2(l,0),0.),2.*l,H(p.xz-vec2(0,l),0.)-H(p.xz+vec2(0,l),0.)));
 float occ=0.,vis=1.,s=.017;
 for(int i=0;i<21;i++){
  vec3 v=p+sun*s;
  vis=min(vis,sat(.5+22.*(v.y-H(v.xz,max(0.,log2(s*3.))))/s));
  if(i<9)occ+=(H(p.xz,float(i))-h)*exp2(-float(i));
  s*=1.42;
 }
 vec4 g=data(p*3.5);
 float f=data(p*vec3(.81,5.,.81)).b;
 float snow=smoothstep(.55,.81,n.y+.216*(h-1.76)+.41*(g.g-.5)+.23*(f-.5)+occ*3.);
 vec3 albedo=mix(vec3(.112,.107,.116)*(.5+f)*(.33+g.a),vec3(.83,.91,1),snow);
 vec4 scree=data(p*vec3(19,47,19));
 albedo*=.78+.4*scree.g;
 n=normalize(n+(g.rgb-.5)*.43+(.39-.26*snow)*(scree.gab-.5));
 float ao=clamp(exp(-occ*7.),.12,1.16);
 vec3 c=ambient*ao*(.19+.81*n.y)+light*(max(0.,dot(n,sun))+.065*snow)*vis*exp(-shadow(p));
 return c*albedo;
}
vec3 water(vec3 p,vec3 d,float r){
 // Oblique cuts through the volume. Swell bends the shorter ripples.
 vec3 uv=vec3(p.x,p.z*1.7,t*.038+dot(p.xz,vec2(.73,.38)));
 vec2 v=data(uv).ab-.5;
 v+=(data(uv.zxy*4.73+v.x).gb-.5)*.58;
 vec3 n=normalize(vec3(v.x,14.+r*4.,v.y));
 vec3 f=reflect(d,n);
 f.y=abs(f.y);
 return f;
}
void main(){
 t=R.z;
 shot=min(19,int(t/6.));
 float u=fract(t/6.),zoom=1.09,roll=0.;
 u=mix(u,smoothstep(0.,1.,u),.28);
 vec3 o=vec3(0,.1,-11),target=vec3(0,1.9,0);
 float angle=-.8;
 elev= .18;
 cover=.14;base=1.1;span=2.3;ice=0.;night=0.;
 if(shot==0){o=vec3(-.2,.013+.08*u,-14.+1.2*u);target.y=1.5;angle=-1.52;elev=.076;zoom=1.27;cover=.054;}
 if(shot==1){o=vec3(-4.3+u*1.9,4.5,1.4);target=vec3(0,2.3,-4.5);angle=.42;elev=.134;zoom=1.26;}
 if(shot==2){o=vec3(-.25,.126,-9.-5.*u);target=vec3(0,1.66,-22.);angle=3.39;cover=.169;roll=.054*sin(u*6.28);elev=.107;span=1.8;base=1.45;}
 if(shot==3){o=vec3(2.+u*2.,1.42+u*1.35,-8.+4.*u);angle=-.89;target.y=2.9;cover=.112;}
 if(shot==4){o=vec3(-4.3+6.*u,4.24,-3.);target=vec3(0,1.,-5.);roll=-.31+.82*u;zoom=.82;}
 if(shot==5){o=vec3(-3.2,2.95+u*1.2,-4.+5.*u);target=vec3(1,3.73,1);angle=2.88;elev=.23;cover=.34;}
 if(shot==6){float a=1.58*u-.76;o=vec3(1.81*sin(a),4.93,-1.81*cos(a));target=vec3(0,4.57,0);roll=.18;angle=-1.51;}
 if(shot==7){o=vec3(4.,4.25,-3.+u*5.);target=vec3(2.,2.,6.);cover=.277;angle=0.;base=2.;span=3.1;}
 if(shot==8){o=vec3(.8-.69*u,.43,-15.+2.*u);angle=-.31;elev=.44;base=2.15;span=1.96;cover=.32;target.y=3.6;zoom=.88;}
 if(shot==9){o=vec3(-6.,3.68+u*2.7,-3.);target=vec3(-9.,4.,4.);base=1.68;span=4.;cover=.39;}
 if(shot==10){o=vec3(0,6.6-1.6*u,-5.+u*3.);angle=.87;elev=.15;cover=.58;span=2.4;base=1.32;zoom=.91;target.y=4.44;}
 if(shot==11){
  o=vec3(1.2-u*1.6,1.46-u,-6.-2.*u);target=vec3(0.,1.33,-16.);
  angle=3.27;cover=.343;base=2.;zoom=1.;elev=.328;span=2.;
 }
 if(shot>=12&&shot<15){
  cover=-.37;angle=3.1;
  ice=smoothstep(72.,78.,t);
  elev=.165+(t-72.)*.009;
  float a=smoothstep(71.,79.,t),b=smoothstep(82.,91.,t);
  o=vec3(.25,.038,-10.7-.35*sin(.4*t));
  target=vec3(2.-1.9*a,-.64+2.18*a+6.6*b,-16.);
  zoom=1.32-.58*smoothstep(71.,85.,t);
  roll=-.31*b;
 }
 if(shot==15){o=vec3(2.+u*2.,5.,1.);target=vec3(0,3.8,0);angle=2.74;cover=.47;base=1.6;elev=.133;}
 if(shot==16){o=vec3(-1.,3.,-5.-6.*u);angle=.36;elev=.107-.05*u;cover=.29;}
 if(shot==17){o=vec3(-6.,5.18,1.+3.*u);target=vec3(1,3.,0);angle=1.83;elev=.079-.061*u;cover=.55;}
 if(shot>17){
  float a=smoothstep(110.,116.,t);
  o=vec3(.32,.014,-14.-(t-108.)*.1);night=1.;cover=-.13;
  target=vec3(3.-3.*a,7.1-6.86*a,0);zoom=.92-.09*a;
 }
 vec3 front=normalize(target-o),right=normalize(cross(vec3(0,1,0),front));
 vec2 v=(gl_FragCoord.xy-.5*R.xy)/R.y;
 v=mat2(cos(roll),sin(roll),-sin(roll),cos(roll))*v;
 vec3 d=normalize(front*zoom+v.x*right+v.y*cross(front,right));
 sun=vec3(sin(angle)*cos(elev),sin(elev),cos(angle)*cos(elev));
 if(R.w==0.){
  if(cover<0.){O=vec4(0);return;}
  // Solar column density, shared by every point under the cloud base
  vec2 q=(gl_FragCoord.xy/R.xy-.5)*48.;
  float ds=span/(sun.y*52.),tau=0.;
  for(int i=0;i<52;i++){
   tau+=ds*density(vec3(q.x,base,q.y)+sun*(float(i)+.5)*ds);
   if(tau>1.5)break;
  }
  O=vec4(13.*tau);
  return;
 }
 warm=exp(-elev*8.);
 light=mix(2.42*exp(-vec3(.016,.095,.212)/elev),vec3(.095,.21,.34),night);
 ambient=mix(vec3(.088,.169,.31)*(1.-.6*warm),vec3(.026,.069,.118),night);
 air=mix(vec3(.32,.57,.89),vec3(1,.32,.14),warm);
 float r=landscape(o,d);
 float lake=d.y<0.?-o.y/d.y:100.;
 r=min(r,lake);
 vec3 p=o+d*r;
 vec3 f=d;
 if(r==lake){
  f=water(p,d,r);
  float k=landscape(p+vec3(0,.002,0),f);
  p+=f*k;
  r+=k;
 }
 vec3 c=r>54.?heavens(f):rock(p,f,r);
  // Terns crossing the light. The reflected ray also sees their flight.
 if(shot==2||shot>=12&&shot<15){
  float age=shot==2?(t-15.)*.27:(t-78.4)*.21;
  vec2 q=vec2(f.x/-min(f.z,-.01),f.y);
  for(int i=0;i<13;i++){
   float k=float(i)-6.,x=age-.086*abs(k)+.016*sin(3.*k+t);
   vec2 v=(q-vec2(x,.105+.016*k+.023*sin(k*2.+t*1.9)))*(56.+k*3.);
   float w=abs(v.x+.3*v.y),flap=sin(k*28.+t*(16.+sin(k)));
   float y=v.y-w*(.71*flap+.57-w*.59);
   float b=abs(y)-.12+.071*w;
   if(w<1.&&abs(v.y)<1.5)c=mix(c,vec3(.012,.017,.024),1.-smoothstep(-.044,.044,b));
  }
 }
 // Participating media
 float mu=dot(d,sun);
 float a=1.,s=0.,j=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))));
 vec3 sum=vec3(0);
 bool reflected=false;
 for(int i=0;i<324&&s<r&&a>.002;i++){
  float ds=min(r-s,.024+s*.0175);
  float b=s+j*ds;
  vec3 q=o+d*b;
  if(b>lake){
   q+=(b-lake)*(f-d);
   mu=dot(f,sun);
   if(!reflected){
    reflected=true;
    sum+=a*vec3(.002,.016,.029)*(1.-night);
    a*=.115+.67*pow(1.-abs(d.y),4.);
   }
  }
  if(q.y>max(8.,base+span)&&d.y>0.)break;
  float thick=density(q)*13.,airmass=(shot==8?.143:.064)*exp(-q.y*.49)*(1.-.82*ice);
  float depth=0.;
  float z=sat((q.y-base)/span);
  if(thick>.0||airmass>.002)depth=shadow(q);
  float v=1.;
  if(q.y<5.4&&cover>0.)for(int l=0;l<5;l++){
   float w=.56*exp2(float(l));
   vec3 u=q+w*sun;
   v*=smoothstep(-.21,.26,u.y-H(u.xz,3.8+float(l)*.46));
  }
  vec3 beam=light*exp(-depth)*v;
  vec3 phase=vec3(.119/pow(1.59-1.52*mu,1.5),.29/(1.2-.84*mu),.161);
  vec3 cloud=ambient*(.18+z)*.85+light*(.21+.79*v)*.62*dot(phase,exp(-depth*vec3(1,.26,.061)));
  if(shot<=2||shot==8){
   float mist=data(q.xzy*.16+vec3(t*.013,.0,.0)).a;
   airmass+=.23*smoothstep(.42,.76,mist)*exp(-abs(q.y-.136)*12.);
  }
  vec3 fog=ambient*.64+beam*(.23+.025/(1.032-mu))*(shot==8?3.7:shot==2||shot==11?2.45:1.);
  float ext=thick+airmass+.00001,pass=exp(-ds*ext);
  sum+=(a*(1.-pass)/ext)*(cloud*thick+fog*airmass);
  a*=pass;
  s+=ds;
 }
 O=vec4(clamp(c*a+sum,0.,64.),a);
}
