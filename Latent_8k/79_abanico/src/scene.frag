#version 300 es
precision highp float;
precision highp int;
uniform vec4 R;
uniform highp sampler2D B;
out vec4 O;
mat2 rot(float a){
 float c=cos(a),s=sin(a);
 return mat2(c,s,-s,c);
}

float twig(float x){return -.084+.61*x*x+.017*sin(17.*x);}
float line(float d,float w){return 1.-smoothstep(w,w+.002,abs(d));}
vec4 eventAt(float sec,int i){
 return texelFetch(B,ivec2(max(0,int(sec*8.)),i),0);
}
float drive(vec4 n,float t){
 float age=t-.125*n.y;
 return n.w*(.59+.6*exp(-age*10.))*(1.-smoothstep(0.,.48,age-.125*n.z));
}
int onset(int x){return int(texelFetch(B,ivec2(x,8),0).x);}
int tick(int n){
 int x=0;
 for(int k=512;k>0;k/=2)if(onset(x+k)<=n)x+=k;
 return x;
}
void main(){
 int sampleTime=int(R.z*48e3+.5),x=tick(sampleTime);
 float t=.125*(float(x)+float(sampleTime-onset(x))/float(onset(x+1)-onset(x))),b=t*.5;
 vec2 uv=(gl_FragCoord.xy-.5*R.xy)/R.y;
 vec3 gold=vec3(1,.55,.16),red=vec3(.83,.035,.04),blue=vec3(.022,.24,.25);
 // Hard cuts on the conductor's bar lines.
 bool start=t<8.,theatre=t>=8.&&t<24.,lake=t>=24.&&t<40.,
   ivory=t>=40.&&t<56.,chase=t>=56.&&t<72.,dark=t>=72.&&t<80.,
   climax=t>=80.&&t<96.,walk=t>=96.&&t<104.,sunset=t>=104.;
 float solo=ivory?1.:0.,peak=climax?1.:0.,spin=climax||chase?1.:0.,
   finale=smoothstep(54.97,55.55,b),beat=drive(eventAt(t,2),t),
   fall=dark?smoothstep(78.,78.94,t):0.,
   burst=spin>0.?exp(-(t-(chase?56.:80.))*2.):0.;
 red=mix(red,vec3(.035,.46,.39),finale);
 gold=mix(gold,vec3(1.,.84,.46),finale);
 float blur=0.;
 float water=lake?-.235:-.399,depth=water-uv.y;
 bool mirror=(lake||theatre||walk||dark)&&depth>0.;
 if(mirror){
  float ripple=sin(480.*uv.y+sin(28.*uv.x+3.*t)+t*5.)+sin(715.*uv.y+9.*uv.x-t*8.);
  uv+=vec2(.04*ripple,2.+.095*ripple)*depth;
 }
 vec3 col=vec3(.009,.013,.024)+.23*blue*exp(-3.*dot(uv,uv));
 vec2 grid=uv*12.+t*.08;
 grid.x+=floor(grid.y)*.5;
 col+=gold*.046*line(length(vec2(fract(grid.x)-.5,fract(grid.y)))-.66,.018);
 if(theatre||walk){
  float x1=uv.x+.14*sin(t*.4)+.24*uv.y*uv.x,
   drape=.5+.5*cos(42.*x1+2.*sin(18.*x1));
  col=(walk?blue:red)*(.016+.72*drape*drape)*exp(-4.*length(uv-vec2(.42*sin(t),.4)));
 }
 if(ivory)col=vec3(.039,.011,.021)+gold*.6*exp(-3.*length(uv-vec2(.6*sin(t*.4),.37)));
 if(lake||sunset){
  vec3 backing=col;
  vec2 q=uv-(lake?vec2(.031*sin(.48*t),.245):vec2(0.,.07));
  float disk=lake?.127:.4;

  float moon=length(q);
  col=blue*(.25+1.6*exp(-4.*moon))+gold*(.53*exp(-8.*moon)+1.4*line(moon,disk));
  for(float j=1.;j<5.;j++){
   float z=uv.x*6.+t*.086*j+7.*j;
   col=mix(col,blue*.16/j,smoothstep(-.034/j,.012/j,.16*abs(uv.x)+.05*sin(z)+.014*sin(z*4.)+.008*sin(z*13.)+.004*sin(z*23.)-uv.y-.041*j));
  }
  if(sunset)col=mix(vec3(col.x*2.+col.z*.29,col.y*.37,col.z*.055)+.115*gold*exp(-9.*abs(q.y)),backing,finale);
 }
 if(dark)col=blue*.51*exp(-5.*abs(uv.x+.32*uv.y)/max(.1,.67-uv.y));
 // Enter the first rose through a macro of its jewel. The second opens out from black.
 if(chase)uv*=1.-.965*burst;
 if(climax)uv/=1.-.93*burst;
 // Dust in the light. The out-of-focus planes turn to gold discs.
 if(t>=8.&&spin==0.&&!dark){
  for(float j=1.;j<5.;j++){
   vec2 q=uv*(14.-2.8*j)+vec2(j*7.+t*.09,-t*.14)*j;
   float seed=fract(52.982*fract(dot(floor(q),vec2(.06711,.005837))*j)*71.71);
   float d=length(fract(q)-.5-.3*sin(seed*vec2(27,52)+t*.42));
   col+=gold*pow(seed,6.)*(1.-finale)*(.27+.54*beat)*(.35*line(d,.029*j)+exp(-24.*d));
  }
 }
 for(int i=7;i>=0;i--){
  float h=float(i),side=mod(h,2.)*2.-1.,scale=.78,angle=.24*sin(t*.35),yaw=0.;
  vec2 pivot=vec2(.14*sin(t*.26),-.32);
  if(start){
   if(i<3||i>5)continue;
   pivot=vec2((h-4.)*.52,-.35);
   angle=(4.-h)*.59;
   scale=.69+.13*cos(h*3.);
  }else if(theatre){
   if(i!=0)continue;
   yaw=.87*sin(.56*(t-8.));
   pivot.x=.18*cos(.6*t)-.19*yaw;
   scale=(.71+.1*cos(t*.72))*(1.-.21*abs(yaw));
  }else if(lake){
   if(i>1)continue;
   pivot=vec2(side*(.4+.064*cos(t*.73)),-.152);
   scale=.529;
   angle=-side*(.78+.17*cos(.73*t))+.1*sin(t*2.);
   yaw=side*.45+.32*sin(t*.71);
  }else if(ivory){
   if(i!=1)continue;
   scale=1.48+.65*sin(t*.63);
   pivot=vec2(.6*sin(t*.45),-.62*scale);
   yaw=.76*sin(t*.42);
   angle=.56*sin(t*.39);
  }else if(spin>0.){
   pivot=vec2(0);
   angle=side*(t-56.)*.22+h*.39+side*burst;
   scale=(.156+.077*h)*(1.+.19*peak+.045*peak*cos(t*1.57));
  }else if(dark){
   if(i!=(t<76.?1:0))continue;
   pivot.x=0.;
   scale=.71*(1.-.93*fall);
   pivot.y+=.32*fall;
  }else if(walk){
   float z=floor(h*.5)+1.97-.14*(t-96.);
   scale=1./z;
   pivot=vec2(side*.81,-.32)*scale;
   angle=-side*1.19;
   yaw=side*.85;
  }else{
   if(i>0)continue;
   yaw=.9*sin(t*1.35)*(1.-finale);
   pivot.x=0.;
   scale=.69-.095*abs(yaw);
   angle=.12*sin(t*3.);
  }
  vec4 note=eventAt(t,i);
  vec4 prev=texelFetch(B,ivec2(max(0,int(note.y)-1),i),0);
  float age=t-.125*note.y,hit=note.w*exp(-age*8.)*smoothstep(0.,.056,age),
   slide=smoothstep(0.,.118,age),
   m=mix(prev.x>0.?prev.x:note.x,note.x,slide),
   pressure=mix(drive(prev,t),drive(note,t),slide),
   spread=(i<2?1.03+.032*(m-67.):.79+.24*sin(h+.55*t)+.014*(m-48.))+.27*pressure;
  scale+=spin*(.023*pressure+.00068*(m-60.));
  if(i==0){
   pivot=mix(pivot,vec2(0),finale);
   scale=mix(scale,.445,finale);
  }
  float ring=spin+(i==0?finale:0.);
  spread*=smoothstep(.15,.83,b-.12*(h-3.))*(1.-fall);
  if(sunset)spread*=1.-smoothstep(54.,54.87,b);
  spread=mix(clamp(spread,.055,2.4),3.141593,ring);
  vec2 p=(uv-pivot)/scale;
  float k=1./max(.15,cos(yaw)+.72*sin(yaw)*p.x);
  p=rot(-angle)*(p*k*vec2(1.,cos(yaw)));
  float r=length(p),u=atan(p.x,p.y)/spread,
   wave=.5+.5*cos(u*3.141593*(8.+4.*mod(h,3.))),
   cell=u*14.,f=fract(cell),fold=abs(f-.5)*2.,edge=(abs(u)-1.)*r*spread,
   rim=1.-r-.017*fold+.021*sin(3.14159*f)-ring*(.094+.061*peak)*wave,
   dist=min(r-.085,max(edge-.006*ring,-rim));
  col*=1.-.84*exp(-max(0.,dist)*19.);
  if(dist<.003){
   vec3 base=i==0?red:i==1?mix(blue,vec3(.99,.78,.49),solo):i%3==0?gold*.65:i%3==1?blue:vec3(.21,.008,.035);
   base=mix(base,i%2==0?vec3(.69,.018,.04):vec3(.023,.12,.19),peak*.74);
   float light=.09+.82*(1.-fold)+.27*step(.5,f),
    shine=pow(.5+.5*cos(u*spread*3.+t*1.8+h+fold),8.);
   float sun=exp(-4.*length(uv-vec2(.49*sin(1.13*t),.32*cos(t))));
   if(theatre||ivory||walk||lake){
    shine=pow(.5+.5*cos((u*spread-angle)*3.+t*1.8+h+fold+2.*yaw),12.);
    light*=.26+2.7*sun+shine;
    if(ivory)light*=.37+1.55*pow(.5+.5*cos(u*spread*7.+t*.94),3.);
   }
   vec3 c=base*light*(.23+.72*r);
   if(ivory)c*=.91+.09*cos(f*163.)*cos(r*820.);
   float rib=abs(f-.5)*r*spread/14.;
   if(r<.44){
    c=mix(vec3(.026,.005,.009),gold*.25,line(rib,.001));
    float slot=abs(f-.5)+.095*cos(r*44.);
    c=mix(c,col*.68,smoothstep(.22,.41,slot)*smoothstep(.15,.23,r)*(1.-smoothstep(.37,.41,r)));
    c+=gold*.23*line(r-.37,.003);
   }
   float lace=length(vec2((f-.5)*.136,(r-.907+ring*(.094+.061*peak)*wave)));
   float band=line(rim-.04,.003)+line(r-.44,.01)+line(r-.47,.002)
    +line(lace-.041,.002)+line(lace-.026,.001)+line(rib,.00045)*.55;
   // Eight pairs of petals from the last eight eighth notes
   float j=floor(abs(u)*8.);
   float then=t-.25*j;
   vec4 n=eventAt(then,i),before=eventAt(.125*n.y-.01,i);
   float melody=mix(before.x,n.x,smoothstep(0.,.115,then-.125*n.y));
   float y=.62+.107*clamp((melody-(i<2?71.:i==2?38.:55.))*.075,-1.,1.),q=fract(abs(u)*8.)-.5;
   vec2 z=vec2(q*.12,r-y);
   float petal=cos((6.+2.*h)*atan(z.y,z.x)+t);
   float flower=length(z)-.035-.015*petal;
   if(i==1)flower=abs(z.x)+abs(z.y)*.65-.035;
   if(i>=2&&i<=5)flower=abs(r-y-.029*cos(q*6.283))-.014;
   if(i>5)flower=length(z)-.032;
   c+=gold*(.18+2.*drive(n,max(0.,then)))*line(length(z),.009);
   c+=base*.51*line(flower,.006);
   band+=line(flower,.003)+line(length(z)-.018,.0015)+line(r-.79-.026*cos(50.265*u),.003);
   c=mix(c,gold*(.45+light+2.*shine+hit),min(1.,band));
   c+=base*(shine*.28+hit*.71)*light;
   c+=gold*shine*line(rim-.04,.004)*4.;
   c*=.36+.8*pressure+.4*finale+.12*peak;
   c+=gold*hit*2.*exp(-55.*abs(rim-.04-age*1.6));
   float glint=abs(f-.5)+abs(rim-.04)*9.;
   c+=gold*(hit+.3*peak)*4.*exp(-14.*glint);
   if(ivory){
    float point=length(z),crossLight=min(abs(z.x),abs(z.y));
    c+=gold*pow(shine,2.)*(23.*exp(-250.*point)+3.*exp(-850.*crossLight-38.*point));
   }
   if(sunset)c*=.13+.22*shine+.65*finale+.3*pressure;
   if(r<.085+.123*ring){
    p/=1.+1.45*ring;
    r=length(p);
    float gloss=exp(-4300.*dot(p-vec2(.014,.019),p-vec2(.014,.019)));
    c=gold*(.17+.28*fold+.67*line(r-.075,.003)+1.4*line(r-.055,.003));
    if(r<.05)c=red*(.07+1.2*exp(-680.*dot(p+.026,p+.026)))+gloss*gold*3.;
   }
   float mask=1.-smoothstep(-.002,.002,dist);
   blur=mix(blur,ivory?4.*smoothstep(.15,.83,abs(uv.x+.33*uv.y-.43*sin(t*.72))):walk?.46*h:0.,mask);
   col=mix(col,c,mask);
  }
 }
 // Rays cut through the last full turn, then settle around the last chord.
 float rho=length(uv),az=atan(uv.y,uv.x),rays=pow(.5+.5*cos(16.*az+.52*t),12.);
 col+=gold*(peak*.09+finale*.4)*rays*exp(-7.*abs(rho-.46));
 float halo=rho-.489+.043*cos(8.*az-.33*t);
 col+=gold*finale*(.44*line(halo,.001)+line(halo-.018,.002)+1.4*line(abs(halo)+.09*abs(sin(16.*az- .66*t)),.012));
 // A spray of blossom over the lake. Petals cross in front of the players.
 if(lake||sunset){
  vec2 q=rot(.075*sin(.33*t))*(uv+vec2(.31+.058*cos(.52*t),-.486));
  if(lake&&q.y>-.36){
   float branch=twig(q.x);
   float ink=line(q.y-branch,max(0.,.012-.024*q.x))*step(q.x,.42);
   for(float j=-3.;j<=3.;j++){
    float a=j*.114,b1=twig(a);
    vec2 l=rot(sin(j*2.)*.84)*(q-vec2(a,b1));
    float z=.061+.046*cos(j*3.);
    ink+=line(l.x,.003)*step(-z,l.y)*step(l.y,0.);
    l.y+=z;
    l=rot(j)*l;
    l-=vec2(.019,.016)*sign(l);
    float pet=length(l)-.016-.007*cos(5.*atan(l.y,l.x)+j);
    ink+=line(max(0.,pet),.001)-line(length(l),.003);
    col+=red*line(pet,.003);
   }
   col=mix(col,vec3(.021,.002,.006),min(1.,ink));
  }
  for(float j=1.;j<17.;j++){
   float z=fract(j*.381+.057*t);
   vec2 l=rot(2.*t+j)*(uv-vec2(.73*sin(16.*j)+.1*sin(t*1.6+j)+.45*z-.2,.55-1.1*z));
   l.x*=1.7+.65*sin(j+t*4.);
   float a=length(l)*50./(.4+j*.055);
   col=mix(col,red*(.18+abs(l.x)*27.),.84*(1.-smoothstep(.41,1.,a)));
  }
 }
 if(mirror)col*=.5*exp(-5.*depth);
 if(mirror)blur=1.+depth*6.;
 col+=gold*peak*burst*burst*(.21+4.*exp(-17.*abs(uv.y))+2.*rays);
 col*=1.-fall;
 if(dark)col+=gold*fall*exp(-65.*rho)*(1.-smoothstep(79.,80.,t));
 if(walk)col+=gold*exp(-15.*rho)*(.5+beat);
 O=vec4(col,blur);
}
