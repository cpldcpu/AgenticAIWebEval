#version 300 es
precision highp float;
uniform vec4 R;
uniform highp sampler3D A;
out vec4 O;
const float pi=3.141593,tau=6.283185;
float t,a,beat,drive;
int s;
vec3 gold=vec3(1,.51,.245),ice=vec3(.16,.56,1.),red=vec3(.67,.135,.108);
float sat(float x){return clamp(x,0.,1.);}
mat2 rot(float x){float c=cos(x),d=sin(x);return mat2(c,d,-d,c);}
float ang(vec2 p){return atan(p.y,p.x);}
float box(vec2 p,vec2 size){vec2 q=abs(p)-size;return min(max(q.x,q.y),0.)+length(max(q,0.));}
float n(vec3 p){return textureLod(A,p/128.,0.).x;}
float fb(vec3 p){return n(p)*.5+n(p*2.03)*.25+n(p*4.06)*.14+n(p*8.15)*.08;}
float phi(vec2 p){
 return min(abs(length(p)-.659)-.103,box(p,vec2(.043,.924))-.048);
}
// Oil film and rectangular photographic lights, shared by every alloy.
float flow(vec3 p){
 p+=.57*sin(2.4*p.yzx+t*.29)+.32*sin(p.zxy*4.7-t*.22);
 return sin(3.*p.x+sin(2.7*p.z-t*.26))+sin(p.y*3.1+cos(p.x+t*.3))+.29*sin(7.*p.z+t*.38);
}
vec3 silk(vec3 p){
 float y=flow(p),x=abs(y);
 vec3 c=mix(vec3(.003,.001,.012),vec3(.37,.036,.069),smoothstep(.12,1.,x));
 c=mix(c,ice*.18,smoothstep(.03,.41,-y));
 c+=gold*1.6*exp(-abs(x-.85)*5.)+vec3(1,.63,.45)*pow(sat(1.-abs(x-1.6)),4.);
 c+=vec3(.75,.28,.66)*.37*exp(-13.*abs(x-.29));
 return c;
}
vec3 studio(vec3 v){
 vec3 c=silk(v*1.15)*.52;
 c+=vec3(1,.84,.66)*9.*smoothstep(.77,.86,v.y)*(1.-smoothstep(.92,.96,v.y));
 c+=vec3(.48,.74,1.)*6.*smoothstep(.84,.9,-v.x);
 c+=vec3(1,.9,.79)*46.*pow(sat(dot(v,normalize(vec3(.48,.62,.56)))),330.);
 c+=vec3(1,.48,.26)*14.*pow(sat(dot(v,normalize(vec3(1,-.38,.25)))),28.);
 return c;
}
float ring(vec3 p,float r){return length(vec2(length(p.xy)-r,p.z));}
mat3 turn;
float map(vec3 q){
 vec3 p=turn*q;
 float r=length(p.xy),w=ang(p.xy),d;
 if(s==0){
   d=length(vec2(max(0.,phi(p.xy)),p.z))-.054;
 }else if(s<4){
   float m=s==1?3.:5.;
   float k=w*m;
   float x=r-.736-(.147+.085*sin(drive))*cos(k)-.035*sin(k*2.+t*2.);
   float z=p.z-.18*sin(k+drive);
   vec2 v=rot(w*(s==3?2.5:.5)+t*1.84)*vec2(x,z);
   float j=.16+.045*cos(k-t)+.03*beat;
   d=(s==2?length(v)-j:box(v,vec2(j,.105))-.055)*.46;
 }else if(s==5){
   float y=p.y;
   p.x-=sin(y*1.7+t*1.4)*.43;
   p.xz=rot(y*2.9+t*1.4)*p.xz;
   p.x=abs(p.x)-.469;
   d=(box(p.xz,vec2(.169,.071))-.088)*.34;
   d=min(d,(length(vec3(p.x+.136,p.z-.202,mod(y+t*.53,.18)-.09))-.067)*.39);
 }else if(s==8||s==11){
   vec2 v=rot(w*(s==11?4./3.:1.5)+t*2.15)*vec2(r-.79,p.z);
   if(s==11)v=rot(floor(ang(v)*.477465+.5)*(-tau/3.))*v;
   else v.x=abs(v.x);
   d=(length(v-vec2(.338+.08*sin(w*5.+t),0))-.146-.035*beat)*.49;
 }else{
   p.xy=rot(t)*p.xy;
   d=min(ring(p-vec3(.39,0,0),.61),ring(p.xzy+vec3(.39,0,0),.61))-.13;
 }
 if(s!=5){
   vec3 u=q;
   u.yz=rot(1.1*sin(t*1.94))*u.yz;
   u.xy=rot(t*1.73)*u.xy;
   float k=floor(ang(u.xy)*12./tau+.5);
   u.xy=rot(-k*tau/12.)*u.xy;
   u.x-=1.397+.074*sin(t+k*pi);
   if(s==8||s==11)u.z-=.62*sin(t*1.6+k*pi*.5);
   d=min(d,length(u)-(.056+.026*cos(k*pi)+.026*beat));
   if(s==3||s==8||s==10){
     u.y=abs(u.y)-.154;
     d=min(d,length(u)-.028);
   }
 }
 return d;
}
vec3 sculpture(vec2 uv,vec3 bg){
 float z=3.48+1.06*sin(drive*.5);
 if(s==0)z=5.6+2.7*cos(drive*.25);
 if(s==1)z=2.2+10.*fract(a*4.);
 if(s==2)z+=.69*smoothstep(22.,22.9,a*8.+16.);
 if(s==3||s==11)z=3.55-1.6*a+.48*sin(drive);
 if(s==5)z=1.98+.57*sin(drive);
 vec3 eye=vec3(0,0,z),v=normalize(vec3(uv,-1.23));
 vec3 c=vec3(0),through=vec3(1);
 for(int j=0;j<3;j++){
   float l=j==0?max(0.,z-1.68):.006,d;
   vec3 p;
   for(int i=0;i<100;i++){
     p=eye+v*l;d=map(p);
     if(l>17.||d<.00072)break;
     l+=d;
   }
   if(d>.003||l>17.){
     c+=through*(j==0?bg:studio(v));break;
   }
   vec2 e=vec2(.001,0);
   vec3 N=normalize(vec3(map(p+e.xyy),map(p+e.yxy),map(p+e.yyx))-d);
   float edge=pow(1.-sat(dot(-v,N)),3.);
   float ao=clamp(map(p+.21*N)*7.5+.17,0.,1.);
   vec3 al=mix(vec3(.94,.29,.12),vec3(.66,.84,1.),.5+.5*sin(p.y*4.+t*.73));
   if(s==10)al=red;
   if(s==8||s==11)al=mix(al,vec3(.76,.19,.56),.55);
   if(s==5)al=mix(ice,gold,smoothstep(-.45,.45,p.y));
   if(s==3)al=mix(al,ice,.61);
   c+=through*(.032*al+edge*vec3(.066,.142,.25))*ao;
   if(s==10) c+=through*gold*pow(sat(dot(reflect(v,N),normalize(vec3(.8,sin(t),1)))),80.)*6.;
   through*=mix(al,vec3(1),edge)*ao;
   v=reflect(v,N);eye=p+N*.002;
 }
 return c;
}

// A fluted relief is stamped out of the molten field.
float stamp(vec2 u){
 float r=length(u);
 vec2 p=vec2(abs(u.x),u.y);
 float d=min(phi(u*1.52)/1.52,abs(r-.633)-.019);
 d=min(d,max(abs(r-.707)-.009,.76-cos(44.*ang(u))));
 p.x-=.68;
 p.y-=.03+.09*sin(t*1.4+p.x*4.);
 for(float i=0.;i<7.;i++){
   vec2 v=p-vec2(.055*i,.36-i*.132);
   v=rot(-.26+.098*i)*v;
   v.y-=.17*v.x*v.x;
   float l=.94-.096*i;
   d=min(d,box(v-vec2(l*.5,0),vec2(l*.5,.014+.027*sin(v.x*3.1)))-.019);
 }
 return d;
}
float relief(vec2 u){
 vec3 p=vec3(u*.63,t*.14);
 float y=flow(p);
 float f=.037*sin(y*5.)+.006*sin(y*14.);
 if(s==4){
   vec2 v=rot(t*.18)*u;
   float r=length(v);
   float phase=ang(v)*5.+t;
   float y=r-.59-.16*sin(phase);
   float h=length(vec2(y,sin(phase)*.24));
   return .123*f+.018*sin(13.*r-3.*t+.55*sin(phase))*smoothstep(.2,.8,r)*exp(-r)+.14*exp(-8.*h*h)*smoothstep(.08,.58,r);
 }
 float d=stamp(u);
 return .004*fb(p*9.)+.078*(1.-smoothstep(-.018,.024,d))+f*smoothstep(.03,.29,d);
}
vec3 sheet(vec2 uv){
 if(s>=13)uv.y-=.044;
 vec2 p=rot(.19*sin(2.*a*pi))*uv*(s==4?2.2:s==9?2.45-.51*sin(a*tau):2.43+smoothstep(.01,.5,a)*.57);
 vec2 e=vec2(.002,0);
 float l=relief(p);
 vec2 q=vec2(relief(p+e.xy),relief(p+e.yx))-l;
 vec3 N=normalize(vec3(-q,.0023));
 vec3 v=reflect(normalize(vec3(uv,-1)),N);
 v.xz=rot(t*.73)*v.xz;
 vec3 c=studio(v)*(s==4?vec3(.52,.34,.7):vec3(.83,.42,.24));
 if(s==4){
   c=mix(c,silk(vec3(p*.49+N.xy*.57,t*.18)),.81)*vec3(.69,.45,.83);
   float d=100.;
   for(float j=1.;j<35.;j++){
     vec2 v=rot(j*2.39996+t*.26)*vec2(.237*sqrt(j)*(.92+.26*cos(a*tau)),0.);
     d=min(d,length(p-v)-.054-.041*sin(j+t));
   }
   c*=.64;
   c+=gold*.5*exp(-abs(d)*46.);
   if(d<0.)c+=ice*(.5+.5*cos(d*83.));
 }
 else{
   float d=stamp(p);
   c*=.12+1.12*smoothstep(.01,.07,l);
   c+=gold*(.091+.21*beat)*exp(-abs(d)*27.);
   c+=gold*.12*(1.-smoothstep(.009,.058,abs(fract(length(p)*18.)-.5)));
 }
 return c;
}
float height(vec2 p){
 vec2 q=rot(.36)*p;
 float z=q.y*.58+t*.6;
 return .23*sin(p.x*1.72+sin(z*1.35))+.33*sin(z+q.x*.64)
       +.16*cos(q.y*2.7+.93*sin(p.x*2.43-t*.73))
       +.064*sin(p.x*4.86+sin(q.y*3.1))+.02*sin(q.x*10.4+q.y*5.2+t);
}
vec3 terrain(vec2 uv){
 uv=rot(.124*sin(t*.71))*uv;
 vec3 v=normalize(vec3(uv.x,uv.y-.112,1.)),eye=vec3(sin(t*.83)*1.5,1.13+.2*sin(t*1.3),t*1.49);
 vec3 sun=normalize(vec3(.245*sin(t*.39),.104+.044*cos(t*.64),1));
 float m=length(sun-v);
 float radius=s==12?.157:.116;
 float edge=abs(m-radius);
 vec3 horizon=s==12?ice:gold;
 vec3 sky=silk(v*1.54)*.27+horizon*exp(-abs(v.y)*9.)*.58;
 sky+=horizon*(exp(-10.*m)*1.83+2.6*exp(-edge*105.));
 if(m<radius)sky=s==7?gold*2.8:sky*(.062+pow(m/radius,19.));
 else sky+=horizon*(.33+.32*beat)*exp(-edge*24.)*fb(vec3((v.xy-sun.xy)*86.,t*.82));
 // Blazing point on the moving limb, before the terrain occludes it.
 vec2 q=v.xy-sun.xy-radius*vec2(cos(t*.93),sin(t*.93));
 sky+=horizon*(26.*exp(-length(q)*145.)+2.8*exp(-abs(q.y)*370.-abs(q.x)*5.));
 // Lens ghosts persist across the silhouette of the hills.
 vec3 flare=vec3(0);
 for(float i=-2.;i<=4.;i++){
   float z=length(uv+(v.xy-q+vec2(0,.112))*i*.42);
   float w=.05+.035*cos(14.*i);
   flare+=mix(ice,gold,.5+.5*sin(i*3.))*(.065*(1.-smoothstep(.76*w,w,z))+.08*exp(-abs(z-w)*270.));
 }
 sky+=flare;
 float l=.025;
 vec3 p;
 for(int i=0;i<148;i++){
   p=eye+v*l;float d=p.y-height(p.xz);
   if(d<.002||l>25.)break;
   l+=d*.45;
 }
 if(l>25.||p.y-height(p.xz)>.01)return sky;
 vec2 e=vec2(.008,0);
 vec3 N=normalize(vec3(height(p.xz-e.xy)-height(p.xz+e.xy),.016,height(p.xz-e.yx)-height(p.xz+e.yx)));
 vec3 r=reflect(v,N);
 vec3 c=(silk(r*1.27)+.013)*vec3(.43,.11,.14)+horizon*7.*pow(sat(dot(r,sun)),54.);
 c+=vec3(.21,.045,.089)*sat(dot(N,sun))+.33*sky*pow(sat(1.+dot(N,v)),3.);
 c*=.93+.37*p.y;
 if(s==12)c=vec3(.58,.65,.93)*c.bgr+horizon*.37*smoothstep(.92,.99,sin(p.y*24.+t));
 if(s==6){
   vec2 q=abs(fract(p.xz*12.)-.5);
   float star=1.-smoothstep(.085,.26,length(q));
   c=c*.135+(c+ice*(.82+p.y))*mix(star,.12,smoothstep(3.,11.,l));
 }
 return mix(c+flare,sky,smoothstep(2.,21.,l));
}
void main(){
 float T=abs(R.z),b=T/1.575+clamp((T-75.6)/1.5,0.,16.)/21.+clamp((T-150.)/1.5,0.,8.)/21.;
 drive=b*pi;
 t=T;s=int(b/8.);a=fract(b/8.);
 beat=exp(-5.*fract(b*4.))*.61+R.w*2.;

 vec2 uv=(gl_FragCoord.xy-.5*R.xy)/R.y;
 vec3 col;
 if(R.z<0.)uv.x-=.32;
 if(s==4||s==9||s>=13)col=sheet(uv);
 else if(s==6||s==7||s==12)col=terrain(uv);
 else{
   float x=1.48*sin(drive*.83),y=drive+.57*sin(drive*2.),z=t*1.44;
   if(s==0){x=.64*sin(drive);y=drive;z=.4*sin(t*2.);}
   if(s==5){x=.38*sin(drive);y=0.;z=1.52*sin(t*1.21);}
   if(s==8||s==11)y=1.61*sin(t*1.65);
   mat2 o=rot(x),j=rot(y),k=rot(z);
   turn=mat3(1,0,0,0,o[0],0,o[1])*mat3(j[0].x,0,j[0].y,0,1,0,j[1].x,0,j[1].y)*mat3(k[0],0,k[1],0,0,0,1);
   vec2 q=uv;
   if(s==3||s==11){
     float r=length(q);
     q=rot(r*4.+t*.46)*q;
     q+=.052*cos(q.yx*14.+t*2.);
   }
   vec3 bg=silk(vec3(q*1.91,t*.147))*.257;
   if(s==3||s==5||s==11)bg=bg.brg*vec3(.43,.71,1.);
   if(s==8)bg=bg.bgr*.68;
   bg*=.27+1.37*smoothstep(.1,.78,length(q));
   if(s==10)bg=vec3(.003,.002,.006);
   if(s==0)bg*=.021;
   // Two-bar crossings then alternating high and low sweeps
   if(R.z>=0.){
     if(s==1)uv-=rot(floor(a*4.)*2.4)*vec2(.88-1.55*fract(a*4.),.13*sin(drive));
     else uv-=vec2(.51*sin(drive*.75),.36*cos(drive*1.25))*(s==2?1.18*smoothstep(.0,1.36,abs(b-22.86)):s==0?.46:.72);
   }
   col=sculpture(uv,bg);
 }
 // Isolate specular energy before downsampling so subpixel glints fade smoothly.
 float h=dot(col,vec3(.39,.45,.16));
 O=vec4(col,smoothstep(1.6,6.,h)*min(h,14.));
}