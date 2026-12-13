#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float label(vec2 p,float i){
 p*=vec2(.5,-4.);
 return abs(p.y)<.5&&abs(p.x)<.5?textureLod(B,vec2(.5+p.x,(i+.5+p.y)*.25),0.).a:0.;
}
mat2 rotate(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
// A pair of round strands exchange places three times per turn.
float knot(vec3 p){
 float t=R.z*1.14;
 p.xy=rotate(t)*p.xy;
 p.yz=rotate(1.17*sin(t*.71))*p.yz;
 vec2 v=rotate(1.5*atan(p.y,p.x)+t)*vec2(length(p.xy)-.91,p.z);
 v.x=abs(v.x)-.36;
 return length(v)-.194-.054*exp(-5.*fract(R.z*8./3.));
}
void main(){
 vec2 uv=gl_FragCoord.xy/R.xy,p=(uv-.5)*vec2(3.55556,2.);
 float b=R.z*8./3.;
 // Infinite live texture tunnel. Fold six mirrored sectors around a travelling axis.
 float shade=1.,edge=0.;
 // Turn the full frame into the front face of a twisting square beam.
 if(b>116.&&b<132.){
  float k=smoothstep(0.,4.,min(b-116.,132.-b));
  float a=-.785398+k*(sin(p.x*2.7+b*.69)*1.23+b-124.);
  float y=p.y/(1.414-k*.79);
  shade=.09;
  for(int j=0;j<4;j++){
   float lo=sin(a),hi=cos(a);
   if(y>=lo&&y<hi){
    uv.y=(y-lo)/(hi-lo);
    shade=.24+.54*(hi-lo);
    edge=k*(.87*exp(-95.*min(y-lo,hi-y))+.28*pow(abs(sin(uv.y*9.+b)),12.));
   }
   a+=1.570796;
  }
 }
 if(b>=208.&&b<224.||b>=152.&&b<160.){
  vec2 v=p-vec2(.51*sin(b*.63),.28*cos(b*.8));
  float a=atan(v.y,v.x)+b*.42,d=1./(.035+length(v))+.27*cos(a*6.);
  vec2 tunnel=abs(fract(vec2(a*.95493+.23*sin(d+b),d*.64+b*.27)) *2.-1.);
  uv=mix(uv,tunnel,smoothstep(0.,1.5,min(b<160.?b-152.:b-208.,b<160.?160.-b:224.-b)));
 }
 // A pressure wave from the platter on each downbeat of the chorus
 if(b>=96.&&b<116.||b>=224.&&b<244.){
  vec2 v=p+vec2(0,.84);
  float x=length(v)-mod(b,4.)*1.42;
  uv+=v*.062*exp(-9.*abs(x))*sin(22.*x);
 }
 vec3 c=texture(A,uv).rgb;
 float scratch=sin(6.283*max(mod(b,8.)-6.,0.))*step(64.,b);
 vec2 split=p*(.014*scratch);
 c.r=texture(A,uv+.0018+split).r;
 c.b=texture(A,uv-split).b;
 c+=.072*textureLod(A,uv,5.).rgb;
 c=c*shade+edge*(.67+.36*cos(vec3(0,2,4)+p.x*4.+b));
 if(b>172.&&b<192.){
  float rise=smoothstep(0.,4.,min(b-172.,192.-b));
  vec3 ray=normalize(vec3(p,1.93)),pos=vec3(0,0,-3.18-10.*(1.-rise)+.63*sin(b*.76));
  float glow=0.;
  for(int j=0;j<110;j++){
   float d=knot(pos);
   if(d<.001||pos.z>1.7)break;
   glow+=.006/(.02+d);
   pos+=ray*d*.52;
  }
  vec3 base=c;
  c=c*(1.-.78*rise)+vec3(.014,.092,.146)*glow;
  if(pos.z<1.7&&knot(pos)<.006){
   vec2 e=vec2(.002,0.);
   vec3 normal=normalize(vec3(knot(pos+e.xyy),knot(pos+e.yxy),knot(pos+e.yyx))-knot(pos));
   vec3 v=reflect(ray,normal);
   c=textureLod(A,.5+v.xy*.49,1.).rgb*1.14;
   c+=vec3(.19,.62,1.)*pow(1.-abs(dot(ray,normal)),3.);
   c+=vec3(.67,.89,1.)*(.22+.25*v.y+smoothstep(.76,.93,sin(11.*v.y+2.*v.x)));
   c*=.51+.49*smoothstep(-.2,.22,v.y);
  }
  c=mix(base,c,smoothstep(0.,.21,rise));
 }
 // Perspective streaks. Each depth slice has its own moving grid.
 if(b>=80.&&b<96.||b>=144.&&b<160.||b>=176.&&b<192.||b>=208.&&b<224.){
  float t=b*.81;
  for(int j=0;j<9;j++){
   float z=1.+float(j)-fract(t),id=floor(t)+float(j);
   vec2 v=rotate(.21*t)*p*z;
   vec2 cell=floor(v);
   float seed=fract(sin(dot(cell,vec2(23.,71.))+id)*1834.);
   vec2 s=rotate(-atan(p.y,p.x))*(fract(v)-.18-.64*vec2(seed,fract(seed*51.)));
   s.x*=.14+.7/z;
   float f=length(s);
   c+=mix(vec3(.24,.89,1.),vec3(1.,.51,.19),seed)*smoothstep(0.,.9,length(p))*max(0.,1.-z*.1)*(.001/(.001+f*f));
  }
 }
 // Break the eye into a field of coloured LEDs before entering the street
 if(b>72.&&b<84.){
  float k=smoothstep(0.,4.,min(b-72.,84.-b));
  vec2 grid=uv*vec2(128,72);
  c=mix(c,textureLod(A,(floor(grid)+.5)/vec2(128,72),3.).rgb*1.52*(1.-smoothstep(.34,.5,length(fract(grid)-.5))),k);
 }
 float l=dot(c,vec3(.3,.6,.1));
 c*=1.-.25*step(.55,sin((p.x+p.y)*287.)*sin((p.x-p.y)*287.))*(1.-abs(2.*l-1.));
 float t=mod(b+2.,16.);
 if(b>=14.&&t<1.46){
  vec2 v=p-vec2(mod(b,32.)<16.?-1.08:1.08,.54);
  v.y-=.21*v.x;
  v/=.58+.16*exp(-6.*t)-.16*t;
  float d=length(v*vec2(.78,1.6))-.78-.128*sin(atan(v.y,v.x)*17.+t*6.);
  c=mix(c,d<-.08?vec3(1.,.89,.38):vec3(.035,.01,.095),1.-smoothstep(0.,.01,d));
  c=mix(c,vec3(.035,.01,.095),label(v*.84,3.));
 }
 vec2 q=p;
 q.y-=q.x*.124;
 if(b>7.&&b<23.||b>244.){
  q.y+=b>244.?.44:.04;
  q/=1.46+.06*exp(-5.*fract(b));
  if(b<23.){
   float phase=exp(-1.32*(b-7.))+exp(-1.32*(23.-b));
   q.y+=.21*phase*sin(9.*q.x-4.*b);
   q.x+=phase*.3*sin(92.*q.y+4.*b);
  }
  c=mix(c,vec3(.02,.01,.06),label(q+vec2(.018,.021),0.));
  c=mix(c,vec3(1.,.98,.83),label(q,0.)+label((q+vec2(0,.18))*3.,b>244.?2.:1.));
 }
 // Close the shutter on the rewinds
 if(b>90.&&b<96.||b>218.&&b<224.){
  float r=2.3*(1.-smoothstep(28.,31.38,mod(b,32.)));
  if(length(p)>r)c=vec3(.023,.017,.087);
  if(abs(length(p)-r)<.019)c=vec3(1.,.28,.09);
 }
 if(b>251.)c=mix(c,vec3(1.,.88,.54),label((p-vec2(0,.64))*2.,3.));
 float cut=mod(b,16.);
 c+=vec3(.41,.32,.21)*exp(-14.*cut);
 c+=.085*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))+fract(b)))-.5);
 O=vec4(c*smoothstep(0.,2.,b)*(1.-smoothstep(252.,256.,b)),1);
}
