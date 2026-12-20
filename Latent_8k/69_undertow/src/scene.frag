precision highp float;
precision highp sampler3D;
precision highp sampler2D;
#if PASS!=5
uniform sampler3D A;
#endif
uniform sampler2D B[10];
uniform vec4 R[4];
const float pi=3.14159265;
#if PASS!=5
out vec4 O;
#endif
#if PASS==0
vec3 h3(vec3 p){
 uvec3 q=uvec3(ivec3(p))*uvec3(1597334673u,3812015801u,2798796415u);
 q=(q.x^q.y^q.z)*uvec3(1597334673u,3812015801u,2798796415u);
 return vec3(q>>8)/16777216.;
}
// tiling inverted Worley noise, f cells per tile
float W(vec3 p,float f){
 p*=f;
 vec3 i=floor(p),r=p-i;
 float d=1.;
 for(int k=0;k<27;k++){
  vec3 o=vec3(k%3,k/3%3,k/9)-1.,v=o+h3(mod(i+o+f,f))-r;
  d=min(d,dot(v,v));
 }
 return 1.-sqrt(d);
}
// tiling value noise
float V(vec3 p,float f){
 p*=f;
 vec3 i=floor(p),r=p-i;
 r*=r*(3.-2.*r);
 float s=0.;
 for(int k=0;k<8;k++){
  vec3 o=vec3(k&1,k>>1&1,k>>2),w=mix(1.-r,r,o);
  s+=h3(mod(i+o,f)).x*w.x*w.y*w.z;
 }
 return s;
}
void main(){
  vec3 p=vec3(gl_FragCoord.xy,R[0].w+.5)/128.;
  float w=W(p,4.)*.625+W(p,8.)*.25+W(p,16.)*.125,
        v=V(p,4.)*.5+V(p,8.)*.25+V(p,16.)*.125+V(p,32.)*.125;
  O=vec4(w+v*(1.-w),
         W(p,8.)*.625+W(p,16.)*.25+W(p,32.)*.125,
         V(p,3.)*.5+V(p,6.)*.3+V(p,12.)*.2,
         V(p,8.)*.5+V(p,16.)*.3+V(p,32.)*.2);
}
#elif PASS==1


vec2 band(vec2 n,float scale){
 float dk=2.*pi/scale,k=max(length(n)*dk,.001);
 vec3 seed=fract(vec3(n.xyx+scale)*vec3(.1031,.103,.0973));
 seed+=dot(seed,seed.yzx+33.33);
 vec2 pair=fract((seed.xx+seed.yz)*seed.zy);
 float h=pair.x,r=pair.y;
 float phase=2.*pi*h-R[0].x*sqrt((9.81+(scale<1.?7.4e-5*k*k:0.))*k);
 float wind=max(0.,dot(n*dk/k,vec2(.34,-.94)));
 float peak=scale>10.?.45:scale>1.?4.6:68.;
 float amp=.144*dk/(k*k)*exp(-.63*pow(peak/k,2.))*pow(wind,scale>10.?3.:1.3);
 return amp*sqrt(-2.*log(max(.0001,r)))*vec2(cos(phase),sin(phase));
}
vec4 readAt(ivec2 p,int i){
 return texelFetch(B[0],int(R[0].w)<8?ivec2(i,p.y):ivec2(p.x,i),0);
}
void main(){
 ivec2 p=ivec2(gl_FragCoord.xy);
 if(int(R[0].w)<0){
  vec2 n=vec2((p+128)%256-128);
  vec2 m=vec2((256-p+128)%256-128),conj=vec2(1,-1);
  vec2 r=band(n,6.4)+conj*band(m,6.4);
  vec2 c=band(n,.64)+conj*band(m,.64);
  O=vec4(band(n,64.),.5*r+5.*vec2(-c.y,c.x));return;
 }
 int i=int(R[0].w)<8?p.x:p.y,m=1<<(int(R[0].w)%8),j=i/(2*m)*m+i%m;
 float a=pi*float(i%(2*m))/float(m);
 vec4 z=readAt(p,j+128);
 O=readAt(p,j)+cos(a)*z+sin(a)*z.yxwz*vec4(-1,1,-1,1);
}
#elif PASS==2


float H(ivec2 delta){
 vec4 z=texelFetch(B[0],(ivec2(gl_FragCoord.xy)+delta+256)%256,0);
 return R[0].w>10.?z.x:R[0].w>1.?z.z:.1*z.w;
}
void main(){
 float h=H(ivec2(0)),a=H(ivec2(1,0)),b=H(ivec2(-1,0)),c=H(ivec2(0,1)),d=H(ivec2(0,-1));
 O=vec4(h,vec2(a-b,c-d)*128./R[0].w,(4.*h-a-b-c-d)*256./R[0].w);
}
#elif PASS==3



void main(){
 vec2 uv=gl_FragCoord.xy/512.;
 vec4 w=textureLod(B[4],uv,0.);
 vec2 wind=vec2(.34,-.94);
 float lee=dot(w.yz,wind);
 float risk=R[2].w*(w.w+.19*w.x-.28*lee);
 float fresh=smoothstep(.31,.59,risk)*smoothstep(.72,1.8,R[2].w)*smoothstep(-.05,.21,w.x);
 vec2 flow=wind*(.32+.42*w.x)-w.yz*.22;
 float trail=textureLod(B[0],uv-flow*R[0].w/64.,0.).r*exp(-R[0].w*1.27);
 O=vec4(max(trail,fresh),fresh,0,1);
}
#elif PASS==4

float t,base=1.05,span=2.3;

float sat(float v){return clamp(v,0.,1.);}
vec4 data(vec3 p){return textureLod(A,p,0.);}
float density(vec3 p){
 float h=(p.y-base)/span;
 if(h<0.||h>1.||R[1].w<0.)return 0.;
 // Shear, rising air and billows in the lee of the ridge
 p.x+=(t-51.)*.126+.29*h+.78*h*h;
 vec4 weather=data(p.xzy*.023+vec3(0,t*.001,.31));
 p.y-=.46*sin(.67*t+weather.a*7.)*h;
 p.z+=.6*weather.g+.25*sin(t*.4+h*4.);
 vec4 n=data(p*vec3(.113,.087,.113)+weather.gba*.21);
 float d=n.x+.25*n.g+.53*(weather.z-.5)+R[1].w-.94-.34*h-.54*exp(-h*14.)-.36*h*h*h;
 if(d<0.)return 0.;
 p.y-=.073*t;
 p.x+=.094*sin(t*.8+p.z*2.);
 d+=.28*(data(p.zxy*.52).g-.58)+.11*(data(p.yzx*2.7).g-.59);
 return sat(3.6*d)*sat((1.-h)*9.);
}
float shadow(vec3 p){
 if(R[1].w<0.||p.y>=base+span)return 0.;
 float s=0.,r=.038;
 for(int k=0;k<8;k++){
  s+=density(p+R[1].xyz*r)*r;
  r*=1.93;
 }
 return s*8.;
}

void main(){
 t=R[0].x;
 vec2 uv=gl_FragCoord.xy/R[0].yz;
 vec3 origin=vec3(.8,0.,-15.);
 if(R[0].w>0.){
  vec2 q=origin.xz+(uv-.5)*60.;
  float ds=span/(R[1].xyz.y*52.),tau=0.;
  for(int i=0;i<52&&tau<1.6;i++)tau+=ds*density(vec3(q.x,base,q.y)+R[1].xyz*(float(i)+.5)*ds);
  O=vec4(tau*13.);return;
 }
 float theta=(uv.x-.5)*2.*pi,y=uv.y*uv.y;
 vec3 d=vec3(sin(theta)*sqrt(1.-y*y),y,cos(theta)*sqrt(1.-y*y));
 float mu=clamp(dot(d,R[1].xyz),-1.,1.);
 vec3 ambient=vec3(.088,.169,.31)*(1.-.6*exp(-R[1].xyz.y*8.));
 vec3 horizon=mix(vec3(.32,.57,.89),vec3(1,.32,.14),exp(-R[1].xyz.y*8.));
 vec3 clear=mix(horizon,vec3(.012,.068,.205),1.-exp(-y*5.2));
 float alpha=1.,s=0.,jitter=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00583))));
 vec3 sum=vec3(0);
 vec3 phase=vec3(.119/pow(1.59-1.52*mu,1.5),.29/(1.2-.84*mu),.161);
 for(int i=0;i<221&&alpha>.002&&s<68.;i++){
  float ds=.045+.014*s;
  vec3 p=origin+d*(s+jitter*ds);
  if(p.y>base+span)break;
  float thick=13.*density(p);
  float z=sat((p.y-base)/span);
  float depth=p.y<base?textureLod(B[0],(p.xz-origin.xz+R[1].xyz.xz*((base-p.y)/R[1].xyz.y))/60.+.5,0.).x:shadow(p);
  vec3 cloud=ambient*(.18+z)*.85+R[2].xyz*.62*dot(phase,exp(-depth*vec3(1,.26,.061)));
  float haze=.064*exp(-p.y*.83);
  vec3 fog=ambient*.86+R[2].xyz*exp(-depth)*(.18+.019/(1.032-mu));
  float k=thick+haze,f=exp(-ds*k);
  sum+=alpha*(1.-f)*(cloud*thick+fog*haze)/k;
  sum+=vec3(.39,.61,1)*R[3].z*alpha*(1.-f)*exp(-length(p-vec3(-2,1.8,-8))*.57);
  alpha*=f;
  s+=ds;
 }
 float horizonFog=exp(-y*24.);
 O=vec4(mix(sum+alpha*clear,ambient*.95+R[2].xyz*(.081+.039/(1.13-mu)),horizonFog),alpha);
}
#else


const float floorY=-15.,span=32.;
vec2 eye(){return vec2(.4,.35*R[0].x);}
vec2 center(){return floor((eye()+vec2(0,12.))*14.)/14.;}
vec2 current(){vec3 v=refract(-R[1].xyz,vec3(0,1,0),.75);return v.xz/v.y;}
vec2 tile(float j){return vec2(mod(j,3.),floor(j/3.));}


vec4 waves(vec2 x,int count,float footprint){
 vec4 w=textureLod(B[4],x/64.,log2(max(1.,4.*footprint)));
 if(count>6)w+=textureLod(B[5],x/6.4,log2(max(1.,40.*footprint)));
 if(count==32){
  vec2 q=x-.065*w.yz;
  w.yz+=.42*textureLod(B[6],q/.64,log2(max(1.,420.*footprint))).yz;
 }
 w.yz*=1.+.65*w.x;
 w.x+=.325*w.x*w.x;
 return w*R[2].w;
}

#if PASS==5


out float A;
void main(){
 float layer=float(gl_InstanceID);
 vec2 p=(vec2(gl_VertexID%448,gl_VertexID/448)+.5)/448.;
 vec2 x=center()+(p-.5)*span;
 vec4 w=waves(x,6,.45);
 w.yz+=.36*R[2].w*textureLod(B[5],x/6.4,3.2).yz;
 vec3 n=normalize(vec3(-w.y,1.,-w.z));
 vec3 d=refract(-R[1].xyz,n,.75);
 float depth=floorY*(layer+1.)/6.;
 vec2 dest=x+d.xz*(depth-w.x)/d.y-depth*current();
 vec2 uv=(dest-center())/span+.5;
 gl_Position=vec4((uv+tile(layer))/vec2(3,2)*2.-1.,0,1);
 gl_PointSize=4.;
 A=(1.-.84*textureLod(B[7],x/64.,1.).r)*max(0.,dot(n,R[1].xyz))/n.y*(1.-pow(1.-max(0.,dot(n,R[1].xyz)),5.));
 if(d.y>-.1||max(abs(uv.x-.5),abs(uv.y-.5))>.496)gl_Position.x=3.;
}
#else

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
float fbm(vec2 p){
 float v=0.,a=.5;
 for(int i=0;i<6;i++){
  v+=a*noise2(p);
  p=mat2(1.7,-1.2,1.2,1.7)*p+5.;
  a*=.5;
 }
 return v;
}
vec4 env(vec3 d,float level){
 return textureLod(B[1],vec2(.5+atan(d.x,d.z)/(2.*pi),sqrt(clamp(d.y,0.,1.))),level);
}
vec3 sky(vec3 d,float rough){
 vec4 c=env(d,max(rough,1.05));
 float delta=length(d-R[1].xyz),dusk=smoothstep(141.,151.,R[0].x);
 c.rgb*=mix(vec3(1),vec3(.88,.4,.48),dusk);
 vec3 cSky=R[2].xyz*max(c.a,dusk*.8)*(.009/(delta+.006)+62.*exp(-delta*delta*22000.)+dusk*8.*(1.-smoothstep(.017,.02,delta)))+c.rgb;
 // Basalt stack and light, projected at a fixed offshore location.
 vec2 q=d.xy/max(.1,d.z)*(182.-eye().y)+vec2(40,R[3].x);
 float x=q.x,y=q.y,a=abs(x);
 if(a<53.&&y> -4.&&y<37.){
  float rock=fbm(vec2(.19*x,4.));
  float ridge=9.-.38*a+9.*(rock-.5)+3.6*sin(.24*x)*smoothstep(3.,16.,a)+1.8*noise2(q*.77);
  float lamp=abs(y-21.);
  if(y<ridge){
   float sea=fbm(q*.64-vec2(0,R[0].x))*.8;
   float spray=smoothstep(.57,.84,noise2(vec2(x*.34,R[0].x*.72)))*exp(-abs(y-sea)*2.);
   cSky=mix(cSky,vec3(.014,.019,.027)+.067*fbm(q*.66)+spray*.37*min(1.,R[2].w),(.72+.21*smoothstep(0.,8.,y))*smoothstep(-1.,1.,y+sea));
  }else if(y>4.&&(a<2.1-.052*y&&y<19.7||a<1.26&&lamp<1.22||a<2.&&abs(y-19.6)<.27||a<1.8-abs(y-22.)*1.7||a<.09&&lamp<3.))
   cSky=.072*cSky+vec3(.012,.017,.024)+(.03+.19*smoothstep(-1.3,1.3,x))*step(y,19.)*step(1.,abs(y-16.))*step(.15,abs(x)+abs(y-13.));
  float spin=R[0].x*1.047;
  vec2 z=q-vec2(0,21);
  float flash=pow(max(0.,cos(spin)),26.);
  cSky+=vec3(1,.54,.17)*(.14+flash*6.)*exp(-.56*length(z))+vec3(1,.7,.32)*step(lamp,.56)*step(a,.96)+
    vec3(1,.72,.44)*.12*exp(-abs(z.y)*1.6/(1.+.12*a)-a*.1)*smoothstep(0.,2.,x*sin(spin));
 }
 return cSky;
}
vec3 water=vec3(.001,.016,.045),extinct=vec3(.41,.152,.113);
float visibility,subpixel;
float illuminance(vec3 p){
 vec2 uv=(p.xz-center()-p.y*current())/span+.5;
 float edge=max(abs(uv.x-.5),abs(uv.y-.5));
 if(edge>.48)return R[1].xyz.y;
 float z=clamp(6.*p.y/floorY-1.,0.,5.);
 float layer=floor(z);
 float a=textureLod(B[9],(tile(layer)+uv)/vec2(3,2),0.).r;
 float b=textureLod(B[9],(tile(min(5.,layer+1.))+uv)/vec2(3,2),0.).r;
 return mix(mix(a,b,fract(z)),R[1].xyz.y,smoothstep(.30,.48,edge));
}
// Rock relief sampled from the cloud noise volume.
float bed(vec2 p){
 return floorY+4.8*textureLod(A,vec3(p*.053,.3),0.).x+textureLod(A,vec3(p*.19,.5),0.).y+.19*noise2(p*8.);
}
vec3 bottom(vec3 ro,vec3 d){
 if(d.y>-.09)return water;
 float l=(floorY+6.-ro.y)/d.y;
 vec3 p;
 for(int i=0;i<42;i++){
  p=ro+d*l;
  float gap=p.y-bed(p.xz);
  if(gap<.012||l>24.)break;
  l+=gap*.36;
 }
 vec2 x=p.xz;
 float h=bed(x),s=fbm(x*6.)+.23*(noise2(x*56.)-.5);
 vec3 n=normalize(vec3(h-bed(x+vec2(.06,0)),.06,h-bed(x+vec2(0,.06))));
 float k=max(0.,dot(n,R[1].xyz));
 vec3 stone=vec3(.09,.24,.28)*(.12+s*s*2.)*(.08+n.y*.23+k*visibility*(.36+.44*illuminance(p)));
 return mix(stone,water,1.-exp(-extinct*l));
}
vec3 submerged(vec3 ro,vec3 d,float dist,bool hit){
 vec3 p=ro+d*dist;
 vec3 rgb=water;
 if(hit){
  vec4 w=waves(p.xz,32,max(.002,dist/R[0].z));
  vec3 n=normalize(vec3(w.y,-1.,w.z));
  vec3 air=refract(d,n,1.333);
  rgb=bottom(p,reflect(d,n));
  if(dot(air,air)>.5){
   float f=.02+.98*pow(1.-clamp(-dot(air,n),0.,1.),5.);
   rgb=mix(sky(air,1.4)*vec3(.39,.73,.85),rgb,f);
  }
  float bubbles=textureLod(B[7],p.xz/64.,0.).x;
  rgb=mix(rgb,vec3(.09,.24,.28),bubbles*.84);
  rgb=mix(rgb,water,1.-exp(-extinct*dist));
 }else rgb=bottom(ro,d);
 float stepLen=min(dist,15.)/32.;
 vec3 scatter=vec3(0);
 float offset=.5+(subpixel<.5?-1.:1.)*(.17+.16*hash(gl_FragCoord.xy));
 for(int j=0;j<32;j++){
  float u=(float(j)+offset)/32.;
  float t=u*(.4+.6*u)*32.*stepLen;
  vec3 x=ro+d*t;
  float focus=illuminance(x);
  scatter+=(.4+1.2*u)*exp(-extinct*(t-x.y))*focus*(.11+.53*min(4.,focus));
 }
 vec3 axis=-refract(-R[1].xyz,vec3(0,1,0),.75);
 return rgb+visibility*stepLen*scatter*vec3(.013,.041,.067)*(.72+5.*pow(max(0.,dot(d,axis)),5.));
}
vec3 render(vec2 uv,vec3 camera,float direct){
 vec3 d=normalize(vec3(uv.x,uv.y+.021+.014*sin(R[0].x*.52),1.04));
 float roll=(.012+.085*R[1].w)*sin(.62*R[0].x);
 d.xy=mat2(cos(roll),-sin(roll),sin(roll),cos(roll))*d.xy;
 d.yz=mat2(cos(R[3].y),-sin(R[3].y),sin(R[3].y),cos(R[3].y))*d.yz;
 float yaw=.30*sin((R[0].x-.5*pow(max(0.,R[0].x-129.),2.)/24.-51.)*.14);
 d.xz=mat2(cos(yaw),-sin(yaw),sin(yaw),cos(yaw))*d.xz;
 vec3 ro=camera+.16*d;
 float side=ro.y>waves(ro.xz,12,0.).x?1.:-1.;
 bool wet=side<0.;
 if(!wet&&d.y>.35&&R[3].x>.75)return sky(d,0.);
 float limit=wet?(d.y<-.001?min(22.,(floorY-ro.y)/d.y):22.):90.;
 float a=0.,b=0.;
 bool hit=false;
 for(int i=0;i<191;i++){
  vec3 p=ro+d*b;
  float gap=side*(p.y-waves(p.xz,12,0.).x);
  if(gap<.0004){hit=true;break;}
  if(b>limit||wet&&p.y< -1.7&&d.y<0.||side*p.y>3.7&&side*d.y>0.)break;
  a=b;b+=gap/(.72*R[2].w+abs(d.y));
 }
 if(b>limit)hit=false;
 if(hit)for(int i=0;i<5;i++){
  float m=.5*(a+b);
  vec3 pt=ro+d*m;
  if(side*(pt.y-waves(pt.xz,12,0.).x)>0.)a=m;else b=m;
 }
 if(wet)return submerged(ro,d,hit?b:limit,hit);
 vec3 distant=sky(d,0.);
 if(!hit)return mix(vec3(.006,.026,.046),distant,smoothstep(-.085,0.,d.y));
 vec3 p=ro+d*b;
 vec4 w=waves(p.xz,32,b/R[0].z*max(1.,.28/max(.03,-d.y)));
 vec3 n=normalize(vec3(-w.y,1.,-w.z));
 float facing=clamp(dot(n,-d),0.,1.);
 vec3 ref=reflect(d,n);
 float fresnel=.0204+.9796*pow(1.-facing,5.);
 // Estimate the distance sunlight travels through the back of a crest.
 float path=.03;
 vec3 start=p-.075*n;
 for(int i=0;i<8;i++){
  vec3 x=start+R[1].xyz*path;
  float gap=waves(x.xz,12,.06).x-x.y;
  if(gap<.003||path>3.)break;
  path+=gap/(R[1].xyz.y+.24);
 }
 float rim=pow(max(0.,dot(normalize(vec3(d.x,.16,d.z)),R[1].xyz)),5.)*smoothstep(-.07,.56,w.x)*direct;
 vec3 sea=vec3(.001,.024,.046)+vec3(.038,.34,.19)*exp(-vec3(3.9,.8,.58)*path)*rim;
 vec3 reflection=sky(ref,.68+smoothstep(8.,60.,b)*1.8);
 vec3 c=mix(sea,reflection,fresnel*smoothstep(-.11,.07,ref.y));
 vec2 f=textureLod(B[7],p.xz/64.,max(0.,log2(b*14./R[0].z))).rg;
 vec2 drift=p.xz+vec2(.36,.67)*p.y-vec2(.34,-.94)*R[0].x*.32;
 vec2 q=vec2(dot(drift,vec2(.94,.34)),dot(drift,vec2(.34,-.94)));
 q=q*vec2(14.,8.)+w.yz*.24;
 float lace=fbm(q+2.*noise2(q*.37));
 float flecks=mix(noise2(drift*64.),.5,smoothstep(4.,19.,b));
 float foam=smoothstep(.22,.74,f.x*(.72+1.9*(lace-.5)+.46*(flecks-.5))+.17*f.y);
 foam*=(.34+.42*flecks+.16*f.y)*(.38+.62*n.y);
 vec3 white=vec3(.32,.4,.49)*(.42+.68*n.y)+R[2].xyz*direct*max(.12,dot(R[1].xyz,n))*.58;
 c=mix(c,white,foam);
 return mix(c,distant,smoothstep(8.,50.,b));
}
void main(){
 vec2 uv=(gl_FragCoord.xy-.5*R[0].yz)/R[0].z;
 vec3 ro=vec3(eye().x,R[3].x,eye().y);
 ro.y+=waves(ro.xz,6,0.).x*.84*smoothstep(-1.6,0.,R[3].x);
 float direct=exp(-textureLod(B[0],.5+R[1].xyz.xz*1.05/R[1].xyz.y/60.,0.).x);
 visibility=.14+.86*direct;
 vec3 rgb=vec3(0);
 int samples=R[3].x<.25?2:3;
 for(int j=0;j<samples;j++){
  vec2 offs=fract(vec2(.5)+vec2(.75487766,.56984029)*float(j))-.5;
  subpixel=float(j);rgb+=render(uv+offs/R[0].z,ro,direct);
 }
 rgb*=1.1/float(samples);
 rgb=rgb*(2.51*rgb+.03)/(rgb*(2.43*rgb+.59)+.14);
 O=vec4(pow(rgb,vec3(.49))*R[3].w*(1.-.24*dot(uv,uv)),1);
}
#endif
#endif
