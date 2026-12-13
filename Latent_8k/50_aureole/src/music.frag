#version 300 es
precision highp float;
uniform vec4 R;
out vec4 O;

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

// vowel of the choir (0 = oo, 1 = ah)
float VO;
float hz(float n){return 293.66*exp2(n/12.);}
// additive voice: note n (semitones above D4), time since its start, w = (detune, vibrato, cutoff in Hz, choir formants)
vec2 V(float n,float tn,vec4 w){
 vec2 o=vec2(0);
 float f=hz(n);
 for(int k=1;k<17;k++){
  float fk=f*float(k),
  a=exp(-fk/w.z)/float(k);
  if(w.w>0.)a*=sqrt(float(k))*4.*w.w*(.7*exp(-pow((fk-350.-350.*VO)/200.,2.))+.5*exp(-pow((fk-750.-400.*VO)/250.,2.))+.6*exp(-pow(fk/600.-4.7,2.))+.18);
  for(int c=0;c<3;c++){
   float q=float(c-1);
   o+=a*sin(float(k)*(fract(f*(1.+w.x*q)*tn)*6.2832+w.y*sin(tn*(32.+q*4.)+n*2.+q)))*(1.+vec2(q,-q)*.6);
  }
 }
 return o;
}
float vn(float x){
 float i=floor(x);
 x-=i;
 return mix(h3(vec3(i,1,1)).x,h3(vec3(i+1.,1,1)).x,x*x*(3.-2.*x))-.5;
}
void main(){
 if(R.y>0.){
  vec3 p=vec3(gl_FragCoord.xy,R.x+.5)/128.;
  float w=W(p,4.)*.625+W(p,8.)*.25+W(p,16.)*.125,
        v=V(p,4.)*.5+V(p,8.)*.25+V(p,16.)*.125+V(p,32.)*.125;
  O=vec4(w+v*(1.-w),
         W(p,8.)*.625+W(p,16.)*.25+W(p,32.)*.125,
         V(p,3.)*.5+V(p,6.)*.3+V(p,12.)*.2,
         V(p,8.)*.5+V(p,16.)*.3+V(p,32.)*.2);
  return;
 }
 float sn=floor(gl_FragCoord.x)+4096.*floor(gl_FragCoord.y),t=sn/48e3,ns=h3(vec3(gl_FragCoord.xy,7)).x-.5;
 vec2 dry=vec2(0),wet=vec2(0),x;
 // sustained parts: this bar and the tail of the one before
 for(int j=0;j<2;j++){
  int b=int(t/2.5)-j,cd,sc;
  if(b<0||b>39)continue;
  cd=int[40](0,0,5,7,0,5,25,7,0,5,25,7,5,0,18,4,25,25,5,18,25,5,10,4,0,5,25,7,0,5,25,7,5,0,8,10,0,5,0,0)[b];
  sc=b/4;
  float tn=t-float(b)*2.5,r=float(cd&15),mi=float(cd>>4),
  en=smoothstep(0.,.5,tn)*(1.-smoothstep(2.5,3.2,tn)),
  gc=float[10](.4,.5,.6,.6,.7,.8,.8,.9,.9,.7)[sc],
  go=float[10](.2,.3,.7,.7,.6,.7,0.,1.,1.,.6)[sc];
  VO=smoothstep(2.,6.,float(b)+tn/2.5);
  // choir: bass, tenor, alto, soprano
  x=V(r-24.,tn,vec4(.004,.25,6e3,1))+V(r-5.,tn,vec4(.004,.25,6e3,1))+V(r,tn,vec4(.004,.25,6e3,1))+V(r+4.-mi+(b<2?3.:0.),tn,vec4(.004,.25,6e3,1));
  if(sc>6)x+=V(r+12.,tn,vec4(.004,.25,6e3,1))*.7;
  x*=en*gc*.013;
  dry+=x*.4;wet+=x;
  // high strings
  x=(V(r+12.,tn,vec4(.006,.1,8e3,0))+V(r+19.,tn,vec4(.006,.1,8e3,0)))*en*float[10](.3,.4,.6,.6,.6,.6,.2,1.,1.,.5)[sc]*.035;
  dry+=x*.5;wet+=x;
  // organ with pedal
  if(go>0.){
   x=(V(r-36.,tn,vec4(.001,0,300,0))+V(r-12.,tn,vec4(.002,0,900,0))+V(r-5.,tn,vec4(.002,0,1500,0))+V(r+4.-mi,tn,vec4(.002,0,2500,0))*.7+V(r+12.,tn,vec4(.003,0,5e3,0))*.6)*en*go*.045;
   dry+=x*.6;wet+=x*.7;
  }
 }
 int q=int(t/.625),b=q/4,sc=b/4,cd=int[40](0,0,5,7,0,5,25,7,0,5,25,7,5,0,18,4,25,25,5,18,25,5,10,4,0,5,25,7,0,5,25,7,5,0,8,10,0,5,0,0)[min(b,39)];
 float r=float(cd&15),mi=float(cd>>4),tb=t-float(b)*2.5;
 // horn theme, one note per beat with a legato overlap
 for(int j=0;j<2;j++){
  int k=q-j,bb=k/4,rw;
  if(k<0||bb>39)continue;
  rw=int[40](-1,-1,-1,-1,0,1,2,3,0,1,2,3,4,5,-1,-1,6,7,6,7,6,7,-1,-1,0,1,2,3,0,1,2,3,4,5,8,9,-1,-1,-1,-1)[bb];
  if(rw<0)continue;
  float tn=t-float(k)*.625,
  n=float(int[40](7,7,12,14,12,9,5,7,9,9,12,16,14,14,11,7,9,9,12,17,16,16,12,7,-3,0,-1,-3,-3,0,4,2,12,12,15,15,14,14,17,19)[rw*4+k%4]),
  en=smoothstep(0.,.06,tn)*(1.-smoothstep(.625,.8,tn))*float[10](0.,.5,1.,1.,.9,.9,.5,1.,1.,0.)[bb/4];
  // a solo voice sings the theme over the halo, horns play it elsewhere
  x=V(n-(bb>15&&bb<24?12.:0.),tn,bb>23&&bb<28?vec4(.001,.4,6e3,.7):vec4(.0015,.08,1500.+1500.*en,0))*en*.065;
  if(bb>27)x+=V(n+12.,tn,vec4(.002,.1,4e3,0))*en*.025;
  dry+=x*.6;wet+=x*.6;
 }
 // string ostinato in sixteenths
 if(sc>1&&sc<6||sc>6&&sc<9)for(int j=0;j<2;j++){
  int k=int(t/.15625)-j,d=int[8](0,7,12,7,16,12,7,12)[k%8];
  float tn=t-float(k)*.15625;
  x=V(r-12.+float(d)-(d>15?mi:0.),tn,vec4(.006,0,5e3,0))*exp(-tn*12.)*smoothstep(0.,.008,tn)*.05;
  dry+=x;wet+=x*.3;
 }
 // timpani and drums on a sixteenth grid, pattern bits per section
 for(int j=0;j<8;j++){
  int k=int(t/.15625)-j,pt=int[10](0,0,16705,16705,54601,54601,0,18761,18761,1)[k/64];
  if(k<0||(pt>>k%16&1)<1)continue;
  float tn=t-float(k)*.15625,f=hz(float(int[40](0,0,5,7,0,5,25,7,0,5,25,7,5,0,18,4,25,25,5,18,25,5,10,4,0,5,25,7,0,5,25,7,5,0,8,10,0,5,0,0)[k/16]&15)-(k%16==6||k%16==14?17.:24.));
  x=vec2(sin(6.2832*f*tn+3.*exp(-tn*30.))*exp(-tn*4.)+.4*sin(9.42*f*tn)*exp(-tn*7.)+ns*exp(-tn*50.))*(pt>50000?.1:.15);
  dry+=x;wet+=x*.25;
 }
 // timpani roll and cymbal swell into the big moments, crash on them
 if(b==7||b==15||b==23||b==27||b==35){
  x=vec2(sin(6.2832*hz(r-24.)*tb)*(.6+.4*sin(tb*110.))+ns*.6)*tb*tb*.03;
  dry+=x;wet+=x;
 }
 if(b%8==0||b==36)wet+=ns*exp(-tb*1.6)*.25*vec2(1,-1);
 // bells: arpeggio in the halo, a descending peal in the finale, slow strokes in the coda
 for(int j=0;j<8;j++){
  int k=int(t/.3125)-j,bb=k/8,s2=bb/4;
  if(k<0||s2!=6&&s2!=7&&s2!=8&&s2!=9&&bb!=2&&bb!=3||(s2==6||bb<4)&&k%2>0||s2==9&&k%4>0)continue;
  int c2=int[40](0,0,5,7,0,5,25,7,0,5,25,7,5,0,18,4,25,25,5,18,25,5,10,4,0,5,25,7,0,5,25,7,5,0,8,10,0,5,0,0)[bb];
  float tn=t-float(k)*.3125,
  n=s2==7||s2==8?float(int[8](12,11,9,7,5,4,2,0)[k%8]):float(c2&15)+float(int[4](12,19,24,28)[k/2%4])-(k/2%4>2?float(c2>>4):0.);
  float f=hz(n+12.);
  x=vec2(0);
  for(int i=0;i<5;i++){
   float rt=float[5](.5,1.,1.19,2.,3.01)[i];
   x+=sin(6.2832*f*rt*tn+float(i))*exp(-tn*(1.+rt*1.5))*float[5](.4,1.,.5,.7,.4)[i]*(1.+vec2(sin(float(k)),-sin(float(k)))*.5);
  }
  x*=.09;
  dry+=x*.5;wet+=x;
 }
 // thunder on the beats that carry lightning
 if(t>35.&&t<60.)for(int j=0;j<4;j++){
  float k=floor(t*1.6)-float(j),tn=t-k/1.6;
  if(fract(k*.37)>.5)wet+=(vn(tn*90.+k)+vn(tn*240.)*.6+vn(tn*900.)*.4*exp(-tn*6.))*exp(-tn*1.3)*smoothstep(0.,.02,tn)*.5*vec2(1,.8);
 }
 O=vec4(dry,wet)*smoothstep(100.,94.,t);
}
