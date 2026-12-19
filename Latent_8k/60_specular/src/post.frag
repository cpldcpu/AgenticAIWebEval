#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float sdBox(vec2 p,vec2 b){vec2 d=abs(p)-b;return length(max(d,0.))+min(max(d.x,d.y),0.);}
float TX(vec2 p,vec2 c,vec2 wh,float row){
 vec2 v=vec2((p.x-c.x)/wh.x+.5,.5-(p.y-c.y)/wh.y);
 if(max(abs(v.x-.5),abs(v.y-.5))>.5)return 0.;
 return textureLod(B,vec2(v.x,(v.y+row)/8.),.35).a;
}
void main(){
 float T=abs(R.z),B=T/1.6;
 vec2 uv=gl_FragCoord.xy/R.xy,pp=(gl_FragCoord.xy-.5*R.xy)/R.y;
 float lod=log2(float(textureSize(A,0).x)/R.x);
 vec3 c;
 if(float(textureSize(A,0).x)>R.x*1.01){
  vec2 o=.25/R.xy;
  c=(textureLod(A,uv+o*vec2(-1,-1),0.).rgb+textureLod(A,uv+o*vec2(1,-1),0.).rgb+textureLod(A,uv+o*vec2(-1,1),0.).rgb+textureLod(A,uv+o*vec2(1,1),0.).rgb)*.25;
 }else c=textureLod(A,uv,0.).rgb;
 float impact=exp(-abs(T-6.4)*7.)+exp(-abs(T-19.2)*7.)+exp(-abs(T-32.)*7.)+exp(-abs(T-44.8)*7.)+exp(-abs(T-56.)*7.);
 float hit=sat(exp(-fract(B)*12.)+impact);
 vec2 ca=(uv-.5)*.004*hit;
 c.r=mix(c.r,textureLod(A,uv+ca,lod).r,hit*.65);
 c.b=mix(c.b,textureLod(A,uv-ca,lod).b,hit*.65);
 vec3 bloom=textureLod(A,uv,lod+3.).rgb;
 vec3 streak=textureLod(A,uv+vec2(.003,0),lod+4.).rgb+textureLod(A,uv-vec2(.003,0),lod+4.).rgb;
 c+=bloom*.16+streak*.055;
 c+=vec3(4.)*ss(55.70,56.20,T);
 c*=1.10;
 c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
 c=pow(max(c,0.),vec3(.90));
 c*=1.-.18*dot(pp,pp);
 c+=.007*(hs(gl_FragCoord.xy+fract(T)*17.)-.5);
 const float S0[8]=float[8](.4,1.,6.4,19.2,32.,44.8,50.,52.),
             E0[8]=float[8](6.,6.1,19.,31.8,44.5,50.,55.8,55.8);
 for(int i=0;i<8;i++){
  float g=ss(S0[i],S0[i]+.12,T)*(1.-ss(E0[i]-.15,E0[i],T));
  if(i==0)g=max(g,ss(52.,52.15,T)*(1.-ss(55.4,55.7,T)));
  if(g>.001){
   vec2 tc=i==0?vec2(0.,.05):i==6?vec2(0.,-.40):i==7?vec2(0.,.36):vec2(-.42,-.40);
   vec2 wh=i==0?vec2(1.20,.18):i==6?vec2(1.20,.045):i==7?vec2(1.10,.04):vec2(.75,.05);
   if((i==0&&T>50.)||i>=6){
    vec2 bc=i==0?vec2(.62,.11):i==6?vec2(.62,.028):vec2(.55,.025);
    float band=1.-ss(-.002,.002,sdBox(pp-tc,bc));
    c=mix(c,vec3(.005,.008,.012),band*g*.72);
   }
   float sh=TX(pp+vec2(.002,-.002),tc,wh,float(i));
   float tx=TX(pp,tc,wh,float(i));
   float tr=TX(pp+vec2(.004*hit,0),tc,wh,float(i));
   float tb=TX(pp-vec2(.004*hit,0),tc,wh,float(i));
   c=mix(c,vec3(0),sh*g*.8);
   c=mix(c,vec3(1.,.04,.02),tr*g*hit*.55);
   c=mix(c,vec3(.02,.35,1.),tb*g*hit*.55);
   c=mix(c,vec3(.94,.96,1.),tx*g*.94);
  }
 }
 c*=ss(0.,.25,T);
 if(T>=57.6)c=vec3(0);
 O=vec4(c,1.);
}
