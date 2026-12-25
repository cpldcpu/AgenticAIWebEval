#version 300 es
precision highp float;
out vec4 O;
float hash(vec2 p){
 uvec2 v=uvec2(p)*uvec2(1597334673u,3812015801u);
 return float(((v.x^v.y)*2798796415u)>>8)/16777216.;
}
const float beat=.4615385,L=7.384615;
const vec4 C[26]=vec4[](vec4(55,58,62,65),vec4(55,58,62,65),vec4(55,58,62,65),vec4(55,58,62,65),vec4(55,58,62,65),vec4(55,58,62,65),vec4(51,55,58,62),vec4(53,58,60,65),vec4(55,58,62,65),vec4(51,55,58,62),
vec4(48,55,62,67),vec4(48,55,62,67),vec4(44,51,55,60),vec4(43,51,58,63),vec4(53,56,60,67),vec4(46,51,53,58),vec4(56,60,63,68),vec4(55,58,63,67),vec4(53,56,60,65),vec4(56,61,65,68),vec4(56,60,63,68),vec4(55,58,63,67),vec4(53,56,60,65),vec4(56,61,65,68),vec4(55,59,62,67),vec4(55,59,62,67));
const float roots[26]=float[](31.,31.,31.,31.,31.,31.,27.,29.,31.,27.,36.,34.,32.,31.,29.,34.,32.,31.,29.,37.,32.,39.,29.,37.,31.,31.);
const float arp[12]=float[](0.,12.,7.,0.,10.,15.,0.,12.,7.,3.,12.,10.);
const float M[32]=float[](75.,0.,72.,70.,75.,0.,80.,79.,75.,0.,70.,72.,70.,0.,67.,0.,72.,0.,77.,0.,75.,73.,72.,0.,73.,0.,77.,0.,80.,0.,77.,82.);
int Z;
float nf(float n){return 440.*exp2((n-69.)/12.);}
float g(float x){return exp(-x*x);}
float vn(float x,float s){float i=floor(x),f=fract(x);return mix(hash(vec2(i+65536.,s)),hash(vec2(i+65537.,s)),f*f*(3.-2.*f))*2.-1.;}
float hp(float i,float s){return vn(i*.44,s)-vn(i*.44-.94,s);}
// additive saw: 24dB LP (c=cutoff Hz) + resonance q, v=1 -> "ah" formants
float sy(float p,float f,float c,float q,float v){float s=0.;
 for(float k=float(Z)+1.;k<38.;k++){float h=k*f,r=h/c;if(h>min(3.*c,15e3))break;
  s+=sin(6.2831853*fract(k*p))/k*(mix(1./(1.+r*r*r*r),g((h-700.)/150.)+.5*g((h-1150.)/250.)+.3*g((h-2600.)/400.),v)+q*g(3.*(r-1.)));}
 return s;}
// 3-voice detuned, vibrato, spread L/C/R
vec2 en(float n,float t,float c,float q,float v){vec2 o=vec2(0);
 for(float i=float(Z)-1.;i<2.;i++){float f=nf(n+i*.09);o+=sy(f*(t+2e-4*sin(6.2831853*(4.7+i*.6)*t+i*2.)),f,c*f,q,v)*vec2(1.-i,1.+i);}
 return o*.25;}
// chord bed: strings/pad, choir, brass; crossfades previous chord
vec2 bed(int ci,float tc,float m){vec2 s=vec2(0);float cl=smoothstep(78.,82.,m);
 for(int l=Z;l<3;l++){
  float a=l<1?1.5:l<2?2.5:.15,lv=l<1?(.069+.026*smoothstep(38.,48.,m))*smoothstep(0.,6.,m):l<2?.114*smoothstep(44.,59.,m)*(.6+.4*cl):.059*smoothstep(62.,66.,m)*(.4+.6*cl);
  if(lv>0.)for(int j=Z;j<2;j++){int k=max(ci-j,0);float u=tc+float(j)*L,w=smoothstep(0.,a,tc);w=lv*(j<1?w:1.-w);
   if(w>0.)for(int i=Z;i<4;i++)s+=w*en(C[k][i]+(l==1?12.:0.),u,l<1?2.+2.1*smoothstep(0.,44.,m)+1.2*sin(u*.71)*smoothstep(41.,51.,m):l<2?12.:1.2+1.5*cl+4.*smoothstep(0.,.3,u)*exp(-.4*u),l<1?.3:l<2?0.:.6,l==1?1.:0.);}}
 return s;}
float env(float t,float a,float l,float r){
 return smoothstep(0.,a,t)*(1.-smoothstep(l-r,l,t));
}
float mv(int i){return i<64?M[i%32]:71.;}
vec4 score(float t){
 Z=min(int(t),0);
 float beats=t/beat,b=beats*.25,v=fract(beats)*beat;
 float drive=env(b,6.,40.,1.);
 int ci=int(b*.25);
 float tc=t-float(ci)*L,cl=smoothstep(78.,82.,b);
 vec2 pad=bed(ci,tc,b)*(1.-drive*.51*exp(-7.*v));
 vec2 dry=pad,send=pad*.61;
 if(b<40.){
  // Pitch bend down to G1, then a different bass voice on the offbeat
  float p=304.*v-9.*exp(-v*15.)-2.*exp(-v*133.);
  float kick=tanh(1.48*sin(p)+.21*sin(p*2.))*exp(-5.1*v)*env(v,.004,.4,.06);
  float x=fract(beats+.5)*beat;
  float sub=nf(roots[int((beats+.5)/16.)]+12.)*6.283*x-1.6*exp(-16.*x);
  float bass=sin(sub+.57*sin(2.*sub)*exp(-9.*x))*env(x,.013,.32,.151);
  dry+=.024*env(b,2.,23.,13.)*sin(1231.52*t+sin(2.4*t));
  dry+=.127*env(b,2.,10.,5.)*sin(307.87*t+.23*sin(615.74*t));
  dry+=drive*(.64*kick+.209*bass);
  float i=floor(gl_FragCoord.x)+floor(gl_FragCoord.y)*4096.;
  float y=fract(beats*4.)*beat*.25;
  float h=hp(i,1.);
  vec2 hats=vec2(h,.5*(h+hp(i,2.)))*(.105*exp(-x*16.)+.05*exp(-y*83.)*smoothstep(14.,21.,b))*env(b-7.9,1.5,30.,4.);
  float snap=(vn(t*3400.,7.)-vn(t*3400.-.5,7.))*exp(-27.*fract((beats+1.)*.5))*env(b-19.,2.,19.,2.);
  dry+=hats+.151*snap;
  send+=hats*.23+.082*snap;
  // A different hat accent on each quarter
  float accent=vec4(1.,.51,.91,.7)[int(mod(beats,4.))];
  dry+=hats*(accent-.73);
  // Dotted stereo echoes around a twelve-step pulse
  for(int j=Z;j<4;j++){
   float f=float(j),z=beats*4.-f*3.;
   float w=fract(z)*beat*.25;
   int stepNo=int(mod(floor(z),12.));
   float n=nf(55.+arp[stepNo]+(stepNo==9&&floor(z)>=384.?-1.:0.));
   float cut=1.+(2.+1.7*sin(b*.66)+smoothstep(16.,32.,b)*3.)*exp(-19.*w);
   vec2 pluck=.164*env(b-10.,10.,30.,2.)*env(w,.002,.115,.019)*sy(n*w,n,cut,.67,0.)*
     exp(-8.*w-f*.69)*(stepNo%3==0?1.:.57)*(1.+vec2(.65,-.65)*sin(2.4*f));
   dry+=pluck;
   send+=pluck*.57;
   // High notes from the suspended chord carry through the arpeggio
   float key=floor(z*.125);
   float u=fract(z*.125)*beat*2.;
   float pitch=nf(12.+C[int(max(0.,floor(z/64.)))][int(mod(key*3.,4.))]);
   vec2 signal=sin(6.2831853*pitch*u*vec2(.999,1.002)+.9*exp(-6.*u)*sin(12.566*pitch*u))*
      exp(-3.3*u-.64*f)*env(u,.018,.92,.19)*env(b-16.,6.,24.,3.);
   dry+=.042*signal;
   send+=.046*signal;
  }
 }
 // Filter sweep across the cut
 if(b>33.&&b<58.){
  float u=t-10.*L;
  float w=u<0.?pow(smoothstep(33.,40.,b),2.):exp(-.34*u);
  vec2 n=vec2(0);
  for(float k=float(Z);k<4.;k++){
   float fr=250.*exp2(1.7*k);
   n+=vec2(vn(t*fr,k),vn(t*fr,k+5.))*clamp(log2((200.+9000.*w*w)/fr)+1.,0.,1.);
  }
  dry+=.054*n*w;
  send+=.079*n*w;
 }
 // A breath of filtered noise swells into each orbital cut
 if(b>39.){
  float u=mod(max(0.,t-10.*L),2.*L);
  float sweep=exp(-abs(u-1.6)*.78)*smoothstep(0.,1.4,u);
  vec2 hiss=vec2(vn(t*11500.,23.),vn(t*12500.,24.));
  send+=hiss*(.013+.091*sweep);
  dry+=hiss*.042*sweep;
  float impact=max(0.,t-10.*L);
  dry+=.27*sin(206.*impact-9.*exp(-14.*impact))*exp(-.85*impact)*smoothstep(0.,.04,impact);
  // Three detuned voices, suspended above the eclipse
  for(int j=Z;j<3;j++){
   float note=vec3(76,81,79)[j];
   float a=env(b-39.-float(j)*2.6,2.,6.,3.5);
   vec2 chord=en(note,t-10.*L,4.7,.45,0.)*a;
   send+=.092*chord;
   dry+=.06*chord;
  }
  for(int j=Z;j<2;j++){
   int k=max(ci-j,10);
   float u=tc+float(j)*L,f=nf(roots[k]),w=smoothstep(0.,.61,tc);
   float bass=.38*sy(f*u,f,f*(2.+2.*cl),.3,0.)+sin(6.2831853*f*u*(roots[k]>33.?.5:1.));
   dry+=.14*bass*(j==0?w:1.-w)*smoothstep(41.,53.,b);
  }
  // Pulse of light under the strings
  if(b<80.){
   float e=floor(beats*2.),x=fract(beats*2.)*beat*.5,h=hash(vec2(e,9.));
   float f=6.2831853*nf(C[ci][int(h*40.)%4]+24.);
   float tone=sin(f*x)+.3*sin(f*2.76*x)*exp(-12.*x);
   vec2 bell=tone*exp(-9.*x)*env(x,.007,.23,.06)*step(.5,h)*vec2(1.-fract(h*7.),fract(h*7.))*env(b-40.,1.,40.,20.);
   dry+=.069*bell;
   send+=.107*bell;
  }
 }
 if(b>64.){
  // Legato horn, easing into the next pitch over 120 ms
  int mi=int((b-64.)*2.);
  int j=min(mi,64);
  if(mv(j)==0.)j--;
  int k=max(j-1,0);
  if(mv(k)==0.)k--;
  float u=t-(256.+float(j)*2.)*beat,du=j==64?L:mv(j+1)==0.?4.*beat:2.*beat;
  float f0=nf(mv(k)),f1=nf(mv(j));
  float p=f0*u+(f1-f0)*(u<.12?u*u/.24:u-.06)+f1*3e-4*sin(34.56*u)*smoothstep(.4,1.2,u);
  float c=f1*(1.5+(3.+3.*cl)*smoothstep(0.,.25,u)*(.6+.4*exp(-u)));
  vec2 horn=vec2(sy(p,f1,c,.7,0.),sy(p*1.006,f1,c,.7,0.));
  horn+=.42*cl*vec2(sy(2.003*p,2.*f1,c,.4,0.),sy(1.997*p,2.*f1,c,.4,0.));
  horn*=env(u,.061,du,.066)*smoothstep(64.,66.,b);
  dry+=.092*horn;
  send+=.066*horn;
 }
 return vec4(dry,send)*env(b,2.,99.4,4.);
}
void main(){
 float t=(floor(gl_FragCoord.x)+4096.*floor(gl_FragCoord.y))/48000.;
 O=score(t);
}
