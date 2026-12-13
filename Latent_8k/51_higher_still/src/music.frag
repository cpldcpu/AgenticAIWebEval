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

// A 48 km square, with a glacial trough cutting into a ridged massif
float rand(vec2 p){return h3(vec3(p,17)).x;}
float noise(vec2 p){
 vec2 i=floor(p),f=fract(p);
 f*=f*(3.-2.*f);
 return mix(mix(rand(i),rand(i+vec2(1,0)),f.x),mix(rand(i+vec2(0,1)),rand(i+1.),f.x),f.y);
}
float mountain(vec2 p){
 vec2 q=p*.154+vec2(12.3,1.9);
 float h=0.,w=1.,s=1.;
 for(int i=0;i<8;i++){
  float n=1.-abs(noise(q)*2.-1.);
  n*=n;
  h+=w*n*s;
  s=mix(.43,1.,n);
  q=mat2(1.7,-1.23,1.23,1.7)*q+3.1;
  w*=.47;
 }
 float x=abs(p.x-.87*sin(p.y*.54)+noise(p*.7)-.5);
 float valley=smoothstep(.92,5.3,max(x-4.8*smoothstep(9.,19.,-p.y),p.y+5.));
 float peak=4.83-length(p)*1.41+.34*sin(atan(p.y,p.x)*5.)*min(1.,length(p))-.41*p.x+.32*(noise(p*2.)-.5);
 peak=max(peak,4.31-length(p-vec2(1.02,.52))*1.78);
 return max((.49+2.36*h)*valley-.17,peak+.64*(h-.72));
}
vec4 bake(vec2 p){
 float h=mountain(p);
 vec2 grad=(vec2(mountain(p+vec2(.012,0)),mountain(p+vec2(0,.012)))-h)/.012;
 float weight=smoothstep(.08,1.4,length(grad));
 // Neighbouring wavelets follow the contours from the preceding octave
 for(int i=0;i<5;i++){
  float f=1.5*exp2(float(i));
  vec2 q=p*f,dir=normalize(grad.yx*vec2(-1,1)+.0001);
  vec2 sum=vec2(0);
  float w=0.;
  for(int j=0;j<9;j++){
   vec2 v=vec2(j%3,j/3)-1.;
   vec2 r=fract(q)-.5-v;
   float a=6.28*(dot(r,dir)+rand(floor(q)+v)),k=exp(-2.8*dot(r,r));
   sum+=vec2(cos(a),sin(a))*k;
   w+=k;
  }
  sum*=weight/w;
  h+=sum.x*.127/f;
  grad-=dir*sum.y*.92;
 }
 return vec4(h,grad,weight);
}
// Root and melody are scale degrees in E flat
float freq(int n){
 return 77.7817*exp2(float(int[7](0,2,4,5,7,9,11)[n%7])/12.+float(n/7));
}
int root(int b){
 return int[40](0,4,5,3, 0,4,5,3, 3,5,0,4, 3,1,5,4, 1,3,5,4, 0,4,3,4, 5,3,0,5,3,4, 0,4,5,3,1,4, 3,4,0,0)[b];
}
float bell(float x){return exp(-x*x);}
// Rising vowels on the inside voices, a slower solo over them
vec2 sing(float f,float v,float vowel,float solo){
 vec2 a=vec2(0);
 for(int j=0;j<3;j++){
  float i=float(j-1);
  float p=f*(1.+i*mix(.004,.0015,solo))*v*6.283185+(.12+.15*solo)*sin(v*(33.+2.*i)+f+i)+i*1.6;
  float s=0.;
  for(int k=1;k<15;k++){
   float h=float(k),q=h*f;
   float amp=.67*bell((q-430.-vowel*272.)/245.)+.32*bell((q-1030.)/320.)+.22*bell((q-2720.)/525.)+.44/h;
   s+=sin(p*h)*amp*exp(-q/5800.)/sqrt(h);
  }
  a+=s*(1.+vec2(i,-i)*.79);
 }
 return a;
}
vec4 score(float t){
 int bar=min(39,int(t/3.));
 float swell=smoothstep(4.,35.,t)*(1.-smoothstep(66.,72.,t))+smoothstep(81.,94.,t)*(1.-smoothstep(103.,110.,t));
 vec2 pad=vec2(0),lead=pad,pulse=pad,bass=pad;
 vec2 wide=vec2(.998,1.002);
 // Voice leading within a one-octave compass, overlapping releases
 for(int i=0;i<2;i++){
  int k=bar-i;
  if(k<0)continue;
  int r=root(k);
  float v=t-3.*float(k),f=freq(r)*(r>2?.5:1.);
  float e=smoothstep(0.,1.34,v)*(1.-smoothstep(2.8,4.62,v));
  for(int j=0;j<4;j++){
   int n=(r+int[4](0,2,4,8)[j])%7+7+(j==3?7:0);
   pad+=sing(freq(n),v,swell,0.)*e*(.014+.021*swell)*(j==3?.62:1.);
  }
  pad+=.043*e*sin(v*6.283185*f*2.);
  // High string harmonics enter on the climb, then leave the voice alone
  vec2 p=freq(14+(r+4)%7)*6.283185*v*wide;
  pad+=.047*e*swell*(sin(p+.42*sin(p))+.45*sin(2.013*p)+.19*sin(4.01*p));
  // Keep the low fundamental centered and out of the hall.
  bass+=smoothstep(0.,.2,v)*(1.-smoothstep(2.95,3.4,v))*(.06+.08*swell)*(sin(6.283185*v*f)+.46*sin(12.56637*v*f));
 }
 for(int j=0;j<2;j++){
  int k=int(t/1.5)-j;
  if(k<8||k>=77)continue;
  if(k==15||k==31||k==39||k==47||k==59||k==71)continue;
  float v=t-1.5*float(k);
  int n=int[8](4,7,8,7,9,8,4,5)[k%8];
  if(k>=24&&k<40)n=int[8](7,5,4,2,0,2,1,4)[k%8];
  if(k>=40&&k<48)n+=2;
  if(k>=48&&k<60)n=int[11](2,4,5,9,8,7,4,6,7,9,11)[k-48];
  if(k>=60)n=int[17](11,9,8,7,9,12,11,9,8,5,6,8,7,5,4,1,0)[k-60];
  float e=smoothstep(0.,.31,v)*(1.-smoothstep(1.35,2.1,v));
  lead+=sing(freq(14+n),v,.3+.6*e,1.)*e*.057;
 }
 // Glass tones and their sympathetic partials
 for(int i=0;i<11;i++){
  int k=int(t*4.)-i;
  if(k<0||k>=462)continue;
  int r=root(k/12),j=k%12;
  if(k<96&&j%6!=0||k>=288&&k<336&&j%3!=0||k>=432&&j!=0)continue;
  float v=t-float(k)*.25;
  float f=freq(r+int[12](0,4,7,8,7,4,2,4,7,11,9,7)[j]+(k<96||k>=288&&k<336?21:7));
  vec2 p=f*v*wide*6.283185;
  if(k>=120&&k<288||k>=360&&k<432)pad+=.019*sin(4.*p)*exp(-v*3.)*smoothstep(0.,.12,v);
  pulse+=(sin(p)+(.24*sin(3.008*p)+.08*sin(5.03*p))*exp(-v*3.))*exp(-v*2.)*smoothstep(0.,.125,v)*(.044+.013*cos(4.7*float(k)+vec2(0,3)));
 }
 // Long, slowly beating chimes over the still water
 for(int i=0;i<3;i++){
  int j=bar-i;
  if(j<0||j>2&&j<24||j>29&&j<36)continue;
  float v=t-3.*float(j),f=freq(21+(root(j)+4)%7);
  vec2 p=6.283185*f*v*vec2(.9996,1.0004);
  pad+=.059*(sin(p)+.29*sin(2.708*p)+.14*sin(4.12*p))*smoothstep(0.,.17,v)*exp(-v*.89);
 }
 // Breath across a few cuts
 float ns=h3(vec3(gl_FragCoord.xy,3)).x-.5;
 pad+=ns*.026*(bell((t-47.9)*.74)+bell(t-60.)+bell(t-89.7)+bell(t-107.8));
 return vec4(.53*pad+.54*lead+pulse+bass,pad+lead+.51*pulse)*(1.-smoothstep(113.,119.,t));
}
void main(){
 if(R.y==2.){O=bake((gl_FragCoord.xy/4096.-.5)*48.);return;}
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
O=score((floor(gl_FragCoord.x)+4096.*floor(gl_FragCoord.y))/48000.);
}
