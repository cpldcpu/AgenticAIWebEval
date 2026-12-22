precision highp float;
precision highp sampler3D;
precision highp sampler2D;
uniform sampler3D A;
uniform sampler2D B[10];
uniform vec4 R[4];
const float pi=3.14159265;
out vec4 O;
float T,J,H,N,l;vec3 sun;
void init(){T=R[0].x;J=R[2].w;H=R[3].x;N=R[3].z;sun=R[1].xyz;l=T-24.*J;}
float sat(float v){return clamp(v,0.,1.);}
vec4 data(vec3 p){return textureLod(A,p,0.);}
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
void main(){init();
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
void main(){init();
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


float sampleH(ivec2 delta){
 vec4 z=texelFetch(B[0],(ivec2(gl_FragCoord.xy)+delta+256)%256,0);
 return R[0].w>10.?z.x:R[0].w>1.?z.z:.1*z.w;
}
void main(){init();
 float h=sampleH(ivec2(0)),a=sampleH(ivec2(1,0)),b=sampleH(ivec2(-1,0)),c=sampleH(ivec2(0,1)),d=sampleH(ivec2(0,-1));
 O=vec4(h,vec2(a-b,c-d)*128./R[0].w,(4.*h-a-b-c-d)*256./R[0].w);
}
#elif PASS==4

float t,base=1.05,span=2.3;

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

void main(){init();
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
 for(int i=0;i<221&&N<.99&&alpha>.002&&s<68.;i++){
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
  alpha*=f;
  s+=ds;
 }
 vec3 day=mix(sum+alpha*clear,ambient*.95+R[2].xyz*(.081+.039/(1.13-mu)),exp(-y*24.));
 vec3 dark=vec3(.002,.005,.021)+vec3(.049,.045,.086)*exp(-6.*y);
 if(N>.01){
  // Successive thin sheets of light above the clouds.
  vec3 glow=vec3(0);
  for(int i=0;i<128;i++){
   float h=(float(i)+.5)/128.;
   vec2 p=d.xz*(1.+h*1.6)/(y+.07);
   float b=p.y-2.81+.48*sin(p.x*1.7+t*.13)+.58*sin(p.x*.62-t*.09)+.42*data(vec3(p*.053,t*.005)).x;
   float f=fbm(vec2(17.*p.x/(p.y+.01)+.67*sin(p.x*3.+t*.13)+t*.1,t*.16));
   b+=.37*sin(5.*p.x+.54*t)*sin(2.1*p.x)-.27;
   glow+=mix(vec3(.03,1,.46),vec3(.63,.08,.56),smoothstep(.13,.62,h))*exp(-abs(b)*14.-4.*h)*(.26+pow(f,4.)*10.)*smoothstep(0.,.04,h);
  }
  dark+=glow*.12;
 }
 O=vec4(mix(day,dark,N),alpha);
}
#else


vec3 camera(){
 return vec3(J==0.?-26.+l*1.28:J==1.?-17.+l*.95:J==2.?l*1.35-29.:J==3.?l*.65-11.:l*.77-7.,H,J==0.?l*1.19-76.:J==1.?l*.58-48.:J==2.?-49.+l*.45:-46.+l*.68);
}
vec3 ray(vec2 uv){
 float a=R[3].y+.032*sin(.15*T);
 vec3 d=normalize(vec3((uv-.5)*vec2(1.77778,1),1.02));
 d.yz=mat2(cos(a),-sin(a),sin(a),cos(a))*d.yz;
 a=J==0.?.21:J==1.?.32-.021*l:.14*sin(.11*T);
 d.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*d.xz;
 return d;
}
#if PASS==3
float box(vec3 p,vec3 b){
 vec3 d=abs(p)-b;
 return max(d.x,max(d.y,d.z));
}
float shape(vec3 p){
 vec3 q=p;
 float f;
 if(J==0.){
  q.xz=mat2(.8,.6,-.6,.8)*q.xz;
  f=box(q,vec3(6.+.32*q.y,1.42+.07*q.x,1.72-.52*max(0.,q.x-3.)+.09*q.y));
  f=min(f,box(q-vec3(-1,1.8,0),vec3(2.4,1.45,1.53)));
  f=min(f,box(q-vec3(-.2,3.54,0),vec3(1.43,.57,1.76)));
  f=min(f,box(q-vec3(-2,3.8,0),vec3(.49,1.28,.6)));
  f=min(f,box(q-vec3(.43,5,0),vec3(.06,1.84,.06)));
  f=min(f,box(q-vec3(.43,5.55,0),vec3(.09,.065,.84)));
  q.z=abs(q.z);
  f=min(f,length((q-vec3(-2.51,2.24,1.58))*vec3(.39,1,1))-.37);
  f=min(f,box(q-vec3(-.2,3.98,0),vec3(1.63,.08,1.98)));
  f=min(f,box(q-vec3(-4.3,1.3,0),vec3(.76,.67,1.38)));
  f=min(f,box(q-vec3(-4.3,2.5,0),vec3(.061,1.36,.06)));
  if(q.x<3.)f=min(f,box(q-vec3(0,1.78+.07*q.x,1.8),vec3(5.89,.044+.22*step(.89,fract(q.x*1.6)),.055)));
  return min(f,box(q-vec3(3.9,1.8,0),vec3(.52,.46,.74)));
 }
 if(J==1.){
  q.x+=p.y*.32;
  f=max(length(q.xz*vec2(.52,1.))-9.+p.y*.25,p.y-4.+p.x*.12);
  f=min(f,max(length((q.xz+vec2(2,1))*vec2(.78,1.))-8.+p.y*.21,p.y-15.-p.x*.48+1.6*sin(.76*p.x)));
 }else if(J==2.){
  f=max(-p.z-8.+p.x*.32+3.*sin(p.x*.17),p.y-10.-1.4*sin(.093*p.x));
 }else{
  q.x+=J==3.?33.:-27.;
  f=length(q.xz*vec2(.56,1.))-14.+q.y*.75+3.*sin(p.x*.42)+2.*sin(p.z*.64);
 }
 if(J==3.)f+=2.4*(data(p*vec3(.043,.014,.043)).y-.5);
 if(J==4.)f=max(f,9.-length((p.xy-vec2(27,0))*vec2(.78,1.)));
 if(f>8.)return f-5.;
 
 float fissure=abs(data(p*vec3(.086,.009,.074)+.001*p.y).x-.53);
 if(J<3.)f+=.62*exp(-28.*fissure)*smoothstep(3.,10.,p.y);
 return f+3.8*(data(p*.012).x-.54)+.45*(data(p*vec3(.059,.013,.059)).y-.5)+.064*data(p*.24).x;
}
vec3 world(vec3 ro,vec3 d,float start,out float t){
 vec4 c=textureLod(B[1],vec2(.5+atan(d.x,d.z)/(2.*pi),sqrt(max(0.,d.y))),0.);
 float m=length(d-sun);
 vec3 sky=c.rgb+(1.-N)*R[2].xyz*c.a*(.006/(m+.006)+9.*exp(-m*m*16000.));
 vec2 st=d.xy/d.z*320.;
 sky+=N*step(.994,hash(floor(st)))*exp(-23.*dot(fract(st)-.5,fract(st)-.5));
 if(d.y<0.)sky=mix(vec3(.48,.65,.82),vec3(.017,.027,.063),N);
 float a=atan(d.x,d.z);
 float ridge=.002+(.042+.28*pow(fbm(vec2(a*7.,J+3.)),2.)+.05*sin(8.*a)*sin(3.*a))*(J==0.?.23:.74);
 vec3 fog=mix(vec3(.48,.65,.82),vec3(.017,.027,.063),N);
 if(d.y<ridge&&d.y>0.){
  float rock=fbm(vec2(a*31.+d.y*42.,d.y*32.));
  sky=mix(fog,vec3(.18,.29,.45)*(1.-.97*N),smoothstep(.32,.61,rock+1.6*(ridge-d.y))*smoothstep(0.,.043,d.y));
 }
 t=start;
 for(int i=0;i<260;i++){
  vec3 p=ro+d*t;
  if(t>120.||p.y<-.01||p.y>28.&&d.y>0.)break;
  float v=shape(p);
  if(v<.015+.00094*t){
   vec2 e=vec2(.085,0);
   vec3 n=normalize(vec3(shape(p+e.xyy),shape(p+e.yxy),shape(p+e.yyx))-v);
   float b=clamp(.24+.76*n.y,0.,1.),s=max(0.,dot(n,sun)),k=fbm(p.xy*1.35+p.z);
   vec3 ice=mix(vec3(.026,.29,.48),vec3(.89,.97,1),smoothstep(.24,.87,b+k*.29));
   float line=abs(fract(p.y*.39+.063*p.x+k*.21)-.5);
   ice*=.72+.28*smoothstep(.0,.08,line+b*.12);
   ice*=mix(vec3(.32,.68,.82),vec3(1.43,1.24,1.14),smoothstep(.2,12.,p.y));
   if(J==3.)ice=mix(vec3(.055,.058,.068),ice,smoothstep(.71,1.,b+k*.28));
   if(J==0.){
    float x=dot(p.xz,vec2(.8,-.6));
    float z=abs(dot(p.xz,vec2(.6,.8)));
    ice=p.y<.28||p.y>1.+.07*x&&p.y<1.23+.07*x&&fract(x*1.2)>.65?vec3(.016):
     x< -1.5&&p.y>1.91&&p.y<2.64&&z>1.55?vec3(1,.21,.012):
     p.y<1.38+.07*x||x< -1.6&&p.y>3.?vec3(.89,.044,.008):
     p.y>4.75||x< -3.6&&p.y>1.99||p.y>3.32&&p.y<3.86&&fract((p.x+p.z)*2.)>.12||p.y>2.45&&p.y<2.77&&fract(x*1.35)>.42?vec3(.007):vec3(.82);
   }
   vec3 lit=ice*(vec3(.33,.51,.73)*(.49+b)+s*R[2].xyz*.63)*(.59+.64*k);
   if(J>0.&&J<3.){
    // Bend the view inside the ice and sample inclusions behind the surface.
    vec3 u=p+.72*refract(d,n,.76);
    float crack=abs(data(u*vec3(.086,.009,.074)+.001*u.y).x-.53);
    float light=smoothstep(-3.,.1,shape(u+sun*2.));
    lit*=.68+.32*smoothstep(.0,.069,crack);
    lit+=vec3(.026,.21,.31)*(1.-b)*light+vec3(.35,.38,.42)*pow(max(0.,dot(n,normalize(vec3(-1,1,-.48)))),3.);
   }
   lit=mix(lit,ice*vec3(.063,.12,.17)*(.28+.62*b+max(0.,n.x)*.82),N);
   return mix(lit,fog,1.-exp(-t*.0026));
  }
  t+=v*(J==0.?.72:.46);
 }
 t=999.;
 return sky;
}
void main(){init();
 vec2 uv=gl_FragCoord.xy/R[0].yz;
 bool mirror=uv.y>.5;
 vec3 d=ray(vec2(uv.x,fract(uv.y*2.))),p=camera();
 if(mirror){p.y*=-1.;d.y*=-1.;}
 float t;
 vec3 c=world(p,d,mirror?p.y/min(-.0001,-d.y):0.,t);
 O=vec4(c,t);
}
#else
float plate(vec2 p){
 vec2 a=floor(p),u=fract(p);
 float h=2.,k=2.;
 for(int i=0;i<9;i++){
  vec2 q=vec2(i%3,i/3)-1.;
  float d=length(q+.1+.8*vec2(hash(q+a),hash(q+a+23.))-u);
  k=min(k,max(d,h));h=min(h,d);
 }
 return k-h;
}
float floe(vec2 p){
 float h=plate(p/(J==0.?7.:2.)+fbm(p*1.24)*.13)-(J==0.?.055+.4*smoothstep(.29,.83,fbm(p*.054)):.63);
 if(J==0.)h=min(h,length(mat2(.8,.6,-.6,.8)*p/vec2(9.5,3.8))-1.+.38*(noise2(p)-.5));
 if(J==0.)h=min(h,plate(p*.43+.12*noise2(p*3.))+.16-.42*smoothstep(.35,.76,fbm(p*.096)));
 return h;
}
void main(){init();
 vec2 uv=gl_FragCoord.xy/R[0].yz;
 vec4 land=textureLod(B[7],uv*vec2(1,.5),0.);
 vec3 d=ray(uv),c=land.rgb;
 if(d.y<0.){
  float t=-H/d.y;
  vec2 p=camera().xz+t*d.xz;
  float lod=max(0.,log2(t*t/(H*R[0].z)*12.));
  vec2 slope=textureLod(B[4],p/64.,lod).yz+textureLod(B[5],p/6.4,lod+1.).yz+.36*textureLod(B[6],p/.64,lod+3.).yz;
  vec2 q=clamp(uv+slope*vec2(.05,.21)*min(1.,-d.y*12.),.001,.999);
  vec3 reflection=textureLod(B[7],vec2(q.x,.5+.5*q.y),0.).rgb;
  float r=length(p*vec2(.54,1));
  float turquoise=J==1.?exp(-.009*pow(max(0.,r-8.),2.)):J==2.?.36*exp(-.12*abs(p.y+8.-p.x*.32)):0.;
  float F=.065+.73*pow(1.-sat(-d.y+slope.y*.3),4.);
  vec3 sea=mix(vec3(.002,.016,.034)+vec3(0,.24,.31)*turquoise*(.45+.84*fbm(p*.34)),reflection,F);
  if(J==2.)p+=l*vec2(.026,.043-.0017*p.y);
  vec2 push=d.xz*(J==0.?.186:.041)/min(d.y,-.087);
  float h=floe(p),a=floe(p+push),w=1.-smoothstep(65.,268.,t);
  float shadow=smoothstep(-.05,.08,floe(p+sun.xz*(J==0.?.61:.18)));
  float edge=smoothstep(-.012,.013,max(max(h,floe(p+push*.5)),a));
  float f=w*max(edge,smoothstep(.54,.71,plate(p*1.6)*fbm(p*.39)*1.47));
  float k=fbm(p*2.);
  sea*=1.-w*shadow*.68;
  sea+=w*vec3(.006,.038,.049)*exp(-abs(h)*17.)*(1.-N);
  vec3 ice=mix(vec3(.14,.28,.39)*(.67+k-.63*shadow),vec3(.23,.36,.56)+R[2].xyz*(.07+.31*k)*smoothstep(.07,.72,fbm(p*.029)),smoothstep(.0,.018,a+.027*(k-.5)));
  ice+=R[2].xyz*.19*pow(max(0.,dot(reflect(d,vec3(0,1,0)),sun)),18.)*k;
  sea=mix(sea,ice*mix(vec3(1),vec3(.041,.085,.12),N),f);
  if(J==0.)sea*=1.-.41*smoothstep(.03,1.,1.-length((p+vec2(2,4))/vec2(9,6)));
  sea+=vec3(.96,.84,.64)*(1.-N)*(1.-f)*pow(max(0.,dot(reflect(d,normalize(vec3(-slope.x,1,-slope.y))),sun)),930.);
  c=mix(c,sea,step(t,land.w)*(1.-smoothstep(125.,710.,t)));
 }
 if(J==0.){
  float t=min(land.w,H/max(.001,-d.y));
  float mist=fbm((camera().xz+d.xz*min(t,155.))*.027+T*.018);
  c=mix(c,vec3(.48,.65,.82),smoothstep(25.,173.,t+57.*(mist-.5))*.89*exp(-max(0.,d.y)*8.));
 }
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 O=vec4(pow(c,vec3(.49))*R[3].w*(1.-.22*dot(uv-.5,uv-.5)),1);
}
#endif
#endif
