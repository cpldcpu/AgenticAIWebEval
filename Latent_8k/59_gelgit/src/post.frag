#version 300 es
precision highp float;
uniform vec4 R;
uniform sampler2D A,B;
out vec4 O;
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float hs(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f*=f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
float sdBox(vec2 p,vec2 b){vec2 d=abs(p)-b;return length(max(d,0.))+min(max(d.x,d.y),0.);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float TX(vec2 p,vec2 c,vec2 wh,float row){
 vec2 v=vec2((p.x-c.x)/wh.x+.5,.5-(p.y-c.y)/wh.y);
 if(max(abs(v.x-.5),abs(v.y-.5))>.5)return 0.;
 return textureLod(B,vec2(v.x,(v.y+row)/8.),.35).a;
}
void main(){
 float T=abs(R.z);
 vec2 uv=gl_FragCoord.xy/R.xy,pp=(gl_FragCoord.xy-.5*R.xy)/R.y;
 vec3 c=textureLod(A,uv,0.).rgb;
 c+=textureLod(A,uv,5.).rgb*.07;
 c*=1.12;
 c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
 c=pow(max(c,0.),vec3(.90));
 c*=.97+.06*vn(pp*vec2(700.,500.));
 c*=1.-.20*dot(pp,pp);
 c+=.008*(hs(gl_FragCoord.xy+fract(T)*17.)-.5);
 const float S[6]=float[6](.8,5.,14.,28.,42.,55.),
             E[6]=float[6](6.,12.8,26.5,40.,53.5,67.);
 vec3 ivory=vec3(.94,.86,.68),gold=vec3(.90,.60,.25);
 for(int i=0;i<6;i++){
  float g=ss(S[i],S[i]+.55,T)*(1.-ss(E[i]-.55,E[i],T));
  if(g>.001){
   vec2 tc=i==0?vec2(-.25,.06):vec2(-.40,-.405);
   vec2 wh=i==0?vec2(1.05,.15):vec2(.78,.052);
   float sh=TX(pp+vec2(.002,-.002),tc,wh,float(i));
   float tx=TX(pp,tc,wh,float(i));
   c=mix(c,vec3(.008,.018,.025),sh*g*.72);
   c=mix(c,i==0?gold:ivory,tx*g*(i==0?.96:.88));
   if(i>0){
    float rule=1.-ss(.001,.003,sdBox(pp-vec2(-.79,-.405),vec2(.035,.0015)));
    c=mix(c,gold,rule*g*.8);
   }
  }
 }
 // A clean cartouche and credit band belong to the lifted sheet.
 float g=ss(69.,70.,T)*(1.-ss(81.5,83.,T)),po=ss(30.,33.,T/2.25);
 vec2 q=rot(-.045*po)*(pp-vec2(0.,.035*po))/(1.+.07*po);
 float cd=sdBox(q-vec2(0.,.075),vec2(.55,.105)),pm=1.-ss(-.002,.002,cd);
 float cart=pm*g,sh=(1.-ss(0.,.025,cd))*(1.-pm)*g;
 c*=1.-.25*sh;
 vec3 paper=vec3(.91,.85,.70)*(.96+.05*vn(q*200.));
 c=mix(c,paper,cart);
 float border=1.-ss(.001,.003,abs(cd));
 c=mix(c,gold,border*g*.75);
 float tx=TX(q,vec2(0.,.105),vec2(.95,.12),0.);
 c=mix(c,vec3(.035,.075,.16),tx*cart*.95);
 float tag=TX(q,vec2(0.,.005),vec2(.90,.035),7.);
 c=mix(c,vec3(.35,.20,.08),tag*cart*.9);
 float bd=sdBox(q-vec2(0.,-.37),vec2(.62,.032)),band=(1.-ss(-.002,.002,bd))*g;
 c=mix(c,vec3(.020,.045,.060),band*.82);
 float cr=TX(q,vec2(0.,-.37),vec2(1.10,.040),6.);
 c=mix(c,ivory,cr*band*.95);
 vec3 night=vec3(.008,.020,.028);
 c=mix(night,c,ss(0.,1.2,T));
 c=mix(c,night,ss(82.,84.,T));
 O=vec4(c,1.);
}
