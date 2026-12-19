#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float TX(vec2 p,vec2 c,vec2 wh,float row){
 vec2 v=vec2((p.x-c.x)/wh.x+.5,.5-(p.y-c.y)/wh.y);
 if(max(abs(v.x-.5),abs(v.y-.5))>.5)return 0.;
 return textureLod(B,vec2(v.x,(v.y+row)/8.),.35).a;
}
void main(){
 float T=abs(R.z),B=T/2.;
 vec2 uv=gl_FragCoord.xy/R.xy,pp=(gl_FragCoord.xy-.5*R.xy)/R.y;
 float lens=ss(24.,26.,T)*(1.-ss(38.,40.,T));
 vec2 suv=uv-pp*(.22*lens*dot(pp,pp));
 float lod=max(0.,log2(float(textureSize(A,0).x)/R.x));
 vec3 c;
 if(float(textureSize(A,0).x)>R.x*1.01){
  vec2 o=.25/R.xy;
  c=(textureLod(A,suv+o*vec2(-1,-1),0.).rgb+textureLod(A,suv+o*vec2(1,-1),0.).rgb+textureLod(A,suv+o*vec2(-1,1),0.).rgb+textureLod(A,suv+o*vec2(1,1),0.).rgb)*.25;
 }else c=textureLod(A,suv,0.).rgb;
 float ghost=textureLod(A,suv,lod).a,trail=ss(8.,40.,T)*(1.-ss(40.,50.,T));
 c+=vec3(.12,.3,.7)*ghost*.1*trail;
 vec2 dd=vec2(.0025)*ghost*trail;
 c+=(textureLod(A,suv+dd,lod+1.).rgb+textureLod(A,suv-dd,lod+1.).rgb)*.035;
 float beat=exp(-fract(B)*10.);
 float cut=exp(-abs(T-8.)*10.)+exp(-abs(T-24.)*10.)+exp(-abs(T-40.)*10.);
 vec2 ca=(uv-.5)*(.003*beat+.002*ss(40.,52.,T)+.006*cut);
 c.r=mix(c.r,textureLod(A,suv+ca,lod).r,.35);
 c.b=mix(c.b,textureLod(A,suv-ca,lod).b,.35);
 vec3 bloom=max(textureLod(A,suv,lod+2.5).rgb-.08,0.);
 vec3 wide=textureLod(A,suv,lod+4.).rgb;
 c+=bloom*(.12+.08*cut)+wide*.06;
 vec2 an=vec2(.008,.002);
 c+=(textureLod(A,suv+vec2(an.x,0),lod+3.).rgb+textureLod(A,suv-vec2(an.x,0),lod+3.).rgb)*.035;
 c+=textureLod(A,suv+vec2(0,an.y),lod+2.).rgb*.025;
 vec2 mv=vec2(.006*sin(T*.7),.003*cos(T*.5))*ss(8.,40.,T);
 c+=textureLod(A,suv-mv,lod+1.).rgb*.06;
 c+=textureLod(A,suv-2.*mv,lod+2.).rgb*.03;
 c+=textureLod(A,suv+(uv-.5)*.02*cut,lod+2.).rgb*.12*cut;
 c+=vec3(.1,.2,.4)*cut*.3;
 vec3 shafts=vec3(0);
 for(int i=0;i<48;i++){
  float f=(float(i)+.5)/48.;
  shafts+=textureLod(A,suv+(vec2(.5)-uv)*f*.28,lod+2.).rgb*(1.-f);
 }
 c+=shafts*.025*ss(8.,40.,T)*(1.-ss(40.,50.,T));
 c*=.85;
 c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
 c=pow(max(c,0.),vec3(.90));
 c*=1.-.16*dot(pp,pp);
 c+=.006*(hs(gl_FragCoord.xy+fract(T)*17.)-.5);
 c*=1.-ss(52.2,53.5,T);
 const float S0[8]=float[8](.4,1.,9.,25.,41.,52.,52.,52.),
             E0[8]=float[8](7.5,7.5,23.,39.,51.,55.5,55.5,55.5);
 for(int i=0;i<8;i++){
  float g=ss(S0[i],S0[i]+.15,T)*(1.-ss(E0[i]-.2,E0[i],T));
  if(i==0)g=max(g,ss(52.,52.2,T)*(1.-ss(55.2,55.6,T)));
  if(g>.001){
   vec2 tc=i==0?vec2(0.,.28):i<5?vec2(-.43,-.39):i==5?vec2(0.,-.28):i==6?vec2(0.,-.36):vec2(0.,.36);
   vec2 wh=i==0?vec2(1.35,.17):i<5?vec2(.78,.045):vec2(1.10,.04);
   float tx=TX(pp,tc,wh,float(i)),tr=TX(pp+vec2(.003*beat,0),tc,wh,float(i)),tb=TX(pp-vec2(.003*beat,0),tc,wh,float(i));
   c=mix(c,vec3(1.,.04,.02),tr*g*beat*.22);
   c=mix(c,vec3(.02,.35,1.),tb*g*beat*.22);
   c=mix(c,vec3(.94,.97,1.),tx*g*.94);
  }
 }
 c*=ss(0.,.35,T);
 c+=vec3(3.)*exp(-abs(T-52.)*5.);
 if(T>=56.)c=vec3(0);
 O=vec4(c,1.);
}
