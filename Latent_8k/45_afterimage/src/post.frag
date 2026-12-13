#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A;
out vec4 O;
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float box(vec2 p,vec2 size){
 vec2 q=abs(p)-size;
 return length(max(q,0.))+min(0.,max(q.x,q.y))-.055;
}
void main(){
 float t=R.z,b=t/.375,beat=exp(-fract(b)*5.),r,x,y,a;
 vec2 p=(gl_FragCoord.xy-.5*R.xy)/R.y*2.;
 vec3 c=vec3(0);
 vec2 screen=p;
 // A last ripple across the phosphor as the beam locks
 float ripple=mod(t,12.);
 float radius=length(p);
 if(t>12.&&t<109.)p*=1.+.085*sin(39.*radius-110.*ripple)*exp(-9.*abs(radius-3.*ripple));
 float pull=smoothstep(108.,114.6,t);
 p*=1.+pull*.66;
 p.y-=.12*pull;
 vec2 glass=p;
 float kick=beat*step(24.,t)*step(t,108.);
 p*=1.+.037*dot(p,p)-.039*kick;
 float glitch=exp(-mod(b,32.)*5.)*step(12.,t)*step(t,108.);
 p.x+=glitch*.15*sin(40.*floor(p.y*14.)+t*126.);
 p.y+=.16*glitch;
 float shut=smoothstep(116.9,117.65,t);
 vec2 q=p/vec2(1.-.999*smoothstep(117.65,118.06,t),1.-.999*shut);
 if(t>=48.&&t<60.){
  float k=smoothstep(1.7,4.,mod(t,12.))*(1.-smoothstep(10.,12.,mod(t,12.)));
  r=length(p);
  a=atan(p.y,p.x);
  q=mix(q,vec2(cos(a*3.+t),sin(a*3.+t))*fract(.56/(.05+r)+t*.56)*1.5,k);
 }
 vec2 uv=.5+q/vec2(3.556,2.);
 float l=0.,light=1.;
 if(t>=84.&&t<108.){
  float travel=(t-84.)*1.33333;
  float roll=t*.52+.48*sin(t*1.24);
  light=0.;
  for(float i=0.;i<14.;i++){
   float z=i+1.-fract(travel);
   float id=i+floor(travel);
   vec2 w=rot(roll+id*.43)*p*z*.63;
   w+=vec2(.32*sin(t+id),.31*cos(t*.85+id));
   vec2 cell=floor(w/vec2(2.,1.32)+.5);
   if(max(abs(cell.x),abs(cell.y))>1.||length(cell)<.1)continue;
   vec2 v=w-cell*vec2(2.,1.32);
   float edge=box(v,vec2(.918,.577));
   if(edge>0.)continue;
   vec3 tint=.52+.48*cos(vec3(2,4,0)+id*1.4);
   light=exp(-z*.21);
   q=v*vec2(.567,.934);
   q*=1.+.23*dot(q,q);
   float frame=box(q,vec2(.435));
   if(frame<0.){
    uv=(.5+q+mod(cell+vec2(id,floor(id*.5)),2.))*.5;
    l=clamp(2.-log2(z),0.,3.);
    light*=1.6;
    c+=tint*.45*exp(-abs(frame)*21.)*light;
   }else{
    c+=light*(vec3(.039,.042,.063)+tint*(.008/(.008-edge)+.003/(.012+frame)));
    if(v.y<-.54&&abs(v.x-.71)<.054)c+=vec3(3,.13,.06);
    light=0.;
   }
   break;
  }
  if(t>96.){
   float zoom=(t-96.)*.74;
   vec2 v=rot(sin(t*.9)*.54)*p;
   float ring=max(abs(v.x)*.5625,abs(v.y));
   float depth=log2(max(.0001,ring))-zoom;
   v*=exp2(-floor(depth)-zoom-1.);
   v.x*=.5625;
   float mask=smoothstep(0.,1.8,t-96.)-smoothstep(105.,108.,t);
   if(ring<mask*2.){
    uv=(.5+v+mod(vec2(floor(depth),floor(depth*.5)),2.))*.5;
    l=clamp(-log2(ring+.001),0.,5.);
    light=.86+.19*beat;
    c=vec3(.25,.72,1)*.008/(.012+abs(fract(depth)-.975));
   }
  }
 }
 if(all(lessThan(abs(uv-.5),vec2(.5)))){
  vec2 e=vec2(.0013+.008*glitch,0);
  vec3 s=vec3(textureLod(A,uv+e,l).r,textureLod(A,uv,l).g,textureLod(A,uv-e,l).b);
  for(float i=2.;i<8.;i+=1.)s+=textureLod(A,uv,i).rgb*.26;
  c+=s*light;
 }
 c+=vec3(.24,1,.71)*shut*.012/(.003+abs(p.y)+max(0.,abs(q.x)-1.5));
 c*=1.-smoothstep(118.,118.3,t);
 c+=vec3(.55,1,.84)*smoothstep(117.9,118.2,t)*.017/(.001+length(p))*(1.-smoothstep(118.2,119.9,t));
 c*=.93+.07*sin(p.y*1340.);
 c*=max(0.,1.-.12*dot(p,p));
 // Cabinet, bezel highlights and floor reflection
 float outer=box(glass+vec2(0,.091),vec2(1.9,1.176));
 float edge=box(glass,vec2(1.634,.895));
 float grain=fract(sin(dot(gl_FragCoord.xy,vec2(7.7,79.7)))*4371.);
 float lamp=1.-smoothstep(117.6,117.74,t);
 vec3 cyan=vec3(.13,1.,.75);
 if(t>=108.){
  vec3 shell=vec3(.06,.069,.083)*(.73+.24*glass.y+.33*grain);
  if(outer>0.){
   shell=vec3(.014,.019,.036)*max(0.,1.-screen.y);
   if(glass.y< -1.32){
    shell+=vec3(.029,.033,.052)*(.66+grain*.19);
    shell+=cyan*.062*lamp*exp(-abs(glass.x)*1.67)*(1.-smoothstep(-1.69,-1.43,glass.y));
    if(abs(glass.x)<1.17&&glass.y> -1.49)shell*=.25;
   }else shell+=vec3(.17,.067,.25)*.21/(.22+outer);
  }else{
   shell+=.13*exp(outer*46.);
   if(edge<.156)shell*=.29+.48*smoothstep(.04,.15,edge);
   shell+=cyan*lamp*.047*exp(-edge*31.);
   if(glass.y< -1.09){
    if(abs(glass.x)<1.02&&abs(glass.y+1.191)<.056)shell*=.18+.82*step(.61,fract(glass.x*57.));
    float led=length(glass-vec2(1.17,-1.19));
    shell+=mix(vec3(1,.14,.02),cyan,lamp)*.009/(.001+led*led*14.);
    vec2 k=glass-vec2(1.48,-1.19);
    float wheel=length(k);
    if(wheel<.101)shell*=wheel>.09?.17:1.26+k.y*7.;
    if(abs(k.x)<.004&&k.y>.046&&k.y<.083)shell+=.36;
   }
  }
  c=mix(c,shell,smoothstep(.0,.006,edge)*smoothstep(108.,109.,t));
 }
 // Soft glass reflection and a horizontal sync fault
 if(t>108.&&edge<0.){
  // The empty room in the glass. The other sets are still running.
  vec2 reflection=glass+vec2(.17*glass.y,.54);
  float unit=floor(reflection.x*2.7+.5);
  reflection.x-=unit/2.7;
  reflection.y+=.09*sin(8.*unit);
  float little=box(reflection,vec2(.074,.035));
  c+=vec3(.11,.32,.49)*pull*(.12+.09*sin(51.*unit+t))*exp(-14.*abs(little));
  float glare=dot(glass,vec2(.43,1.))-.63;
  c+=vec3(.044,.067,.089)*pull*exp(-abs(glare)*4.)*smoothstep(.0,.13,-edge);
 }
 c+=glitch*.21*grain;
 if(t<108.){
  float band=fract(.41*p.y+.24*t);
  c*=.93+.09*smoothstep(.04,.23,band);
  c*=.94+.08*cos(vec3(0,2,4)+gl_FragCoord.x*2.0944);
 }
 c+=.015*fract(sin(dot(p,vec2(37,84)))*4375.+t*59.);
 O=vec4((1.-exp(-c*1.52))*smoothstep(0.,.39,min(t,120.-t)),1);
}
